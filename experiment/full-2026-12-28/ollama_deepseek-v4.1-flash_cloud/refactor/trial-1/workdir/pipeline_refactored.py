"""Server-log metrics pipeline.

Parses a server log, aggregates error counts, API latency and active sessions,
persists the aggregates to SQLite, and renders ``report.html``.

The work is split into the classic three stages plus rendering:

    extract   -> read the log file, parse each line into a typed event
    transform -> aggregate events into :class:`ReportData`
    load      -> write the aggregates with parameterised SQL statements
    render    -> turn :class:`ReportData` into HTML

All configuration comes from the environment (see :meth:`Config.from_env`)::

    LOG_FILE       path to the server log           (default: server.log)
    DB_PATH        path to the SQLite database      (default: metrics.db)
    REPORT_PATH    path to the HTML report          (default: report.html)
    DB_HOST        metrics store host, if remote    (default: empty)
    DB_PORT        metrics store port, if remote    (default: unset)
    DB_USER        metrics store user, if required  (default: empty)
    DB_PASSWORD    metrics store password           (default: empty, never logged)
    SEED_DEMO_LOG  1/0 - write a sample log when LOG_FILE is missing (default: 1)
"""

from __future__ import annotations

import html
import logging
import os
import re
import sqlite3
from collections.abc import Iterable, Mapping
from contextlib import closing
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

LOGGER = logging.getLogger("pipeline")

# --------------------------------------------------------------------------- #
# Log format
# --------------------------------------------------------------------------- #

ERROR_LEVEL = "ERROR"
INFO_LEVEL = "INFO"

#: ``2024-01-01 12:05:00 ERROR Database timeout``
LOG_LINE_PATTERN = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>[A-Z]+)\s+(?P<message>.*)$"
)

#: ``User 42 logged in``
USER_ACTION_PATTERN = re.compile(r"\bUser\s+(?P<user_id>\S+)\s+(?P<action>.*)$")

#: ``API /users/profile took 250ms`` (the duration is optional)
API_CALL_PATTERN = re.compile(
    r"\bAPI\s+(?P<endpoint>\S+)"
    r"(?:\s+took\s+(?P<duration_ms>\d+(?:\.\d+)?)\s*ms)?"
)

SIGN_IN_PATTERN = re.compile(r"\blogged in\b")
SIGN_OUT_PATTERN = re.compile(r"\blogged out\b")

# --------------------------------------------------------------------------- #
# Storage schema
# --------------------------------------------------------------------------- #

ERRORS_SCHEMA = "CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)"
API_METRICS_SCHEMA = "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"

#: Placeholders keep log content out of the SQL text, so quotes in a log message
#: can never change the statement.
INSERT_ERROR = "INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)"
INSERT_API_METRIC = "INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)"

# --------------------------------------------------------------------------- #
# Report layout
# --------------------------------------------------------------------------- #

REPORT_HEADER = "<html>\n<head><title>System Report</title></head>\n<body>\n"

DEMO_LOG_LINES = (
    "2024-01-01 12:00:00 INFO User 42 logged in",
    "2024-01-01 12:05:00 ERROR Database timeout",
    "2024-01-01 12:05:05 ERROR Database timeout",
    "2024-01-01 12:08:00 INFO API /users/profile took 250ms",
    "2024-01-01 12:09:00 WARN Memory usage at 87%",
    "2024-01-01 12:10:00 INFO User 42 logged out",
)

DEFAULT_LOG_FILE = Path("server.log")
DEFAULT_DB_PATH = Path("metrics.db")
DEFAULT_REPORT_PATH = Path("report.html")


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """Settings for the metrics store.

    Only ``path`` is used by the bundled SQLite backend; the remote fields exist
    for a future client/server store. ``password`` is excluded from ``repr`` so
    a traceback or log line cannot leak it.
    """

    path: Path
    host: str = ""
    port: int | None = None
    user: str = ""
    password: str = field(default="", repr=False)


@dataclass(frozen=True, slots=True)
class Config:
    """Everything one pipeline run needs, read from the environment."""

    log_file: Path
    db: DatabaseConfig
    report_path: Path
    seed_demo_log: bool

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> Config:
        """Build a configuration from ``environ`` (default: :data:`os.environ`).

        Raises:
            ValueError: if a variable is set but is not a valid integer.
        """
        env = os.environ if environ is None else environ
        return cls(
            log_file=_env_path(env, "LOG_FILE", DEFAULT_LOG_FILE),
            db=DatabaseConfig(
                path=_env_path(env, "DB_PATH", DEFAULT_DB_PATH),
                host=env.get("DB_HOST", "").strip(),
                port=_env_int(env, "DB_PORT"),
                user=env.get("DB_USER", "").strip(),
                password=env.get("DB_PASSWORD", ""),
            ),
            report_path=_env_path(env, "REPORT_PATH", DEFAULT_REPORT_PATH),
            seed_demo_log=_env_flag(env, "SEED_DEMO_LOG", default=True),
        )


def _env_path(env: Mapping[str, str], name: str, default: Path) -> Path:
    """Return ``name`` from ``env`` as a :class:`Path`, or ``default`` when unset."""
    raw = env.get(name, "").strip()
    return Path(raw).expanduser() if raw else default


def _env_int(env: Mapping[str, str], name: str) -> int | None:
    """Return ``name`` from ``env`` as an ``int``, or ``None`` when unset."""
    raw = env.get(name, "").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from error


def _env_flag(env: Mapping[str, str], name: str, *, default: bool) -> bool:
    """Return ``name`` from ``env`` as a boolean flag."""
    raw = env.get(name, "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "on"}


# --------------------------------------------------------------------------- #
# Events and aggregates
# --------------------------------------------------------------------------- #


@dataclass(frozen=True, slots=True)
class ErrorEvent:
    """One ``ERROR`` log line."""

    timestamp: str
    message: str


@dataclass(frozen=True, slots=True)
class ApiCall:
    """One ``API <endpoint> took <n>ms`` log line."""

    timestamp: str
    endpoint: str
    duration_ms: float


@dataclass(frozen=True, slots=True)
class SessionEvent:
    """A ``User <id> logged in`` (or ``logged out``) log line."""

    timestamp: str
    user_id: str
    signed_in: bool


LogEvent = ErrorEvent | ApiCall | SessionEvent


@dataclass(frozen=True, slots=True)
class LogEvents:
    """Everything worth keeping from one pass over the log."""

    errors: tuple[ErrorEvent, ...] = ()
    api_calls: tuple[ApiCall, ...] = ()
    session_events: tuple[SessionEvent, ...] = ()


@dataclass(frozen=True, slots=True)
class ReportData:
    """Aggregated metrics for a single run, ready to store and render."""

    recorded_at: str
    error_counts: dict[str, int]
    latency_ms: dict[str, float]
    active_sessions: dict[str, str]


# --------------------------------------------------------------------------- #
# Extract
# --------------------------------------------------------------------------- #


def extract(log_file: Path) -> LogEvents:
    """Parse ``log_file`` into typed events.

    A missing log file is not an error: the run continues with no events and the
    report shows empty sections, which is what the original script did.
    """
    if not log_file.is_file():
        LOGGER.warning("Log file %s not found; reporting no events", log_file)
        return LogEvents()

    errors: list[ErrorEvent] = []
    api_calls: list[ApiCall] = []
    session_events: list[SessionEvent] = []

    with log_file.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            event = parse_line(line)
            if isinstance(event, ErrorEvent):
                errors.append(event)
            elif isinstance(event, ApiCall):
                api_calls.append(event)
            elif isinstance(event, SessionEvent):
                session_events.append(event)

    return LogEvents(
        errors=tuple(errors),
        api_calls=tuple(api_calls),
        session_events=tuple(session_events),
    )


def parse_line(line: str) -> LogEvent | None:
    """Parse one log line, returning ``None`` for lines this pipeline ignores.

    ``WARN`` lines and informational lines without a recognised payload are
    skipped: nothing downstream ever consumed them.
    """
    match = LOG_LINE_PATTERN.match(line.rstrip("\r\n"))
    if match is None:
        return None

    timestamp = f"{match['date']} {match['time']}"
    message = match["message"].strip()
    level = match["level"]

    if level == ERROR_LEVEL:
        return ErrorEvent(timestamp=timestamp, message=message)
    if level != INFO_LEVEL:
        return None

    user_match = USER_ACTION_PATTERN.search(message)
    if user_match is None:
        return _parse_api_call(timestamp, message)
    return _parse_session(timestamp, user_match["user_id"], user_match["action"])


def _parse_session(timestamp: str, user_id: str, action: str) -> SessionEvent | None:
    """Turn a ``User <id> <action>`` line into a session event when it reports a login/logout."""
    signed_in = SIGN_IN_PATTERN.search(action) is not None
    signed_out = SIGN_OUT_PATTERN.search(action) is not None
    if signed_in:
        return SessionEvent(timestamp=timestamp, user_id=user_id, signed_in=True)
    if signed_out:
        return SessionEvent(timestamp=timestamp, user_id=user_id, signed_in=False)
    return None


def _parse_api_call(timestamp: str, message: str) -> ApiCall | None:
    """Turn an ``API <endpoint> took <n>ms`` line into an :class:`ApiCall`.

    A line without a ``took <n>ms`` clause counts as 0 ms, as it did before.
    """
    match = API_CALL_PATTERN.search(message)
    if match is None:
        return None
    return ApiCall(
        timestamp=timestamp,
        endpoint=match["endpoint"],
        duration_ms=float(match["duration_ms"] or 0.0),
    )


# --------------------------------------------------------------------------- #
# Transform
# --------------------------------------------------------------------------- #


def count_errors(errors: Iterable[ErrorEvent]) -> dict[str, int]:
    """Count errors per message, in the order the messages first appeared."""
    counts: dict[str, int] = {}
    for error in errors:
        counts[error.message] = counts.get(error.message, 0) + 1
    return counts


def average_latency_by_endpoint(calls: Iterable[ApiCall]) -> dict[str, float]:
    """Average the response time (in ms) per endpoint, in first-seen order."""
    samples: dict[str, list[float]] = {}
    for call in calls:
        samples.setdefault(call.endpoint, []).append(call.duration_ms)
    return {endpoint: sum(times) / len(times) for endpoint, times in samples.items()}


def active_sessions(events: Iterable[SessionEvent]) -> dict[str, str]:
    """Replay login/logout events; return user id -> timestamp of their last login.

    A logout for a user who is not signed in is ignored, as before.
    """
    sessions: dict[str, str] = {}
    for event in events:
        if event.signed_in:
            sessions[event.user_id] = event.timestamp
        else:
            sessions.pop(event.user_id, None)
    return sessions


def transform(events: LogEvents) -> ReportData:
    """Aggregate parsed events into the numbers the report and the store need."""
    return ReportData(
        recorded_at=_run_timestamp(),
        error_counts=count_errors(events.errors),
        latency_ms=average_latency_by_endpoint(events.api_calls),
        active_sessions=active_sessions(events.session_events),
    )


def _run_timestamp() -> str:
    """Return the current local time as a sortable SQLite text value."""
    return datetime.now().isoformat(sep=" ", timespec="microseconds")


# --------------------------------------------------------------------------- #
# Load
# --------------------------------------------------------------------------- #


def load(db_path: Path, data: ReportData) -> None:
    """Append the run's aggregates to the SQLite database at ``db_path``.

    Every value is bound as a parameter: log content never becomes SQL.
    """
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute(ERRORS_SCHEMA)
        connection.execute(API_METRICS_SCHEMA)
        connection.executemany(
            INSERT_ERROR,
            [(data.recorded_at, message, count) for message, count in data.error_counts.items()],
        )
        connection.executemany(
            INSERT_API_METRIC,
            [(data.recorded_at, endpoint, avg) for endpoint, avg in data.latency_ms.items()],
        )


# --------------------------------------------------------------------------- #
# Render
# --------------------------------------------------------------------------- #


def render_report(data: ReportData) -> str:
    """Render the HTML report for ``data``."""
    parts = [
        REPORT_HEADER,
        "<h1>Error Summary</h1>\n<ul>\n",
        *(
            f"<li><b>{html.escape(message)}</b>: {count} occurrences</li>\n"
            for message, count in data.error_counts.items()
        ),
        "</ul>\n<h2>API Latency</h2>\n<table border='1'>\n",
        "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>\n",
        *(
            f"<tr><td>{html.escape(endpoint)}</td><td>{round(average, 1)}</td></tr>\n"
            for endpoint, average in data.latency_ms.items()
        ),
        "</table>\n<h2>Active Sessions</h2>\n",
        f"<p>{len(data.active_sessions)} user(s) currently active</p>\n",
        "</body>\n</html>",
    ]
    return "".join(parts)


def write_report(report_path: Path, report: str) -> None:
    """Write ``report`` to ``report_path``, creating the directory if needed."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #


def seed_demo_log(log_file: Path) -> None:
    """Write a synthetic log so a run against a fresh directory has input.

    This is demo scaffolding, not real data; it warns loudly so a forgotten
    ``SEED_DEMO_LOG=1`` cannot quietly produce a report from invented lines.
    """
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text("\n".join(DEMO_LOG_LINES) + "\n", encoding="utf-8")
    LOGGER.warning("Log file %s was missing; wrote %d demo lines", log_file, len(DEMO_LOG_LINES))


def run(config: Config) -> ReportData:
    """Run extract -> transform -> load -> render for one configuration."""
    if config.seed_demo_log and not config.log_file.exists():
        seed_demo_log(config.log_file)

    events = extract(config.log_file)
    data = transform(events)
    load(config.db.path, data)
    write_report(config.report_path, render_report(data))
    return data


def main() -> int:
    """Read configuration from the environment, run the pipeline, report a summary."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    config = Config.from_env()
    LOGGER.info(
        "Reading %s; writing %s to %s", config.log_file, config.db.path, config.report_path
    )
    data = run(config)
    LOGGER.info(
        "Done: %d error type(s), %d endpoint(s), %d active user(s)",
        len(data.error_counts),
        len(data.latency_ms),
        len(data.active_sessions),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
