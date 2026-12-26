"""Server-log metrics pipeline: extract, transform, load, render.

Reads a plain-text server log, aggregates error counts, API latency and
active login sessions, persists those aggregates to SQLite, and writes an
HTML summary report.

Configuration is read from the environment -- nothing is hardcoded:

=====================  ==============  ===========================
Environment variable   Default         Meaning
=====================  ==============  ===========================
``PIPELINE_LOG_FILE``  ``server.log``  Log file to parse
``PIPELINE_DB_PATH``   ``metrics.db``  SQLite database to write
``PIPELINE_REPORT_PATH`` ``report.html`` HTML report to write
=====================  ==============  ===========================

The metrics store is SQLite, a local file with no user or password, so
this module never handles credentials.  If the store later becomes a
network database, put its DSN and secret in environment variables here
rather than in the source.

Expected log line format (one event per line)::

    2024-01-01 12:08:00 INFO API /users/profile took 250ms
    2024-01-01 12:09:00 WARN Memory usage at 87%
    2024-01-01 12:05:00 ERROR Database timeout
    2024-01-01 12:00:00 INFO User 42 logged in

Usage::

    python3 pipeline_refactored.py
"""

from __future__ import annotations

import datetime
import html
import logging
import os
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Mapping, Sequence

LOGGER = logging.getLogger("pipeline")

# --------------------------------------------------------------------------
# Log line grammar
# --------------------------------------------------------------------------

#: ``<date> <time> <LEVEL> <message>``.  The level is restricted to the
#: words seen in these logs so that a message word is never mistaken for a
#: level; fractional seconds are tolerated and dropped.
_LOG_LINE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})[T ]"
    r"(?P<time>\d{2}:\d{2}:\d{2})(?:[.,]\d+)?\s+"
    r"(?P<level>DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\s+"
    r"(?P<message>.*)$"
)

#: ``API <endpoint> took <duration>ms`` -- the message of an API call event.
_API_CALL_RE = re.compile(
    r"^API\s+(?P<endpoint>\S+)\s+took\s+(?P<duration>\d+(?:\.\d+)?)\s*ms\b",
    re.IGNORECASE,
)

#: ``User <id> <action>`` -- the message of a user activity event.
_USER_EVENT_RE = re.compile(r"^User\s+(?P<user>\S+)\s+(?P<action>.+)$")

_LOGIN_PREFIX = "logged in"
_LOGOUT_PREFIX = "logged out"

#: Log levels that carry an error message to summarise.
_ERROR_LEVELS = frozenset({"ERROR", "CRITICAL", "FATAL"})


# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Config:
    """File locations for one pipeline run.

    Attributes:
        log_path: Server log to parse.
        db_path: SQLite database that receives the aggregates.
        report_path: HTML report to write.
    """

    log_path: Path
    db_path: Path
    report_path: Path

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Config":
        """Build a config from environment variables.

        Args:
            env: Mapping to read; defaults to :data:`os.environ`.  Tests can
                pass a literal mapping instead.

        Returns:
            A :class:`Config` with defaults applied for unset variables.
        """
        source = os.environ if env is None else env
        return cls(
            log_path=Path(source.get("PIPELINE_LOG_FILE", "server.log")),
            db_path=Path(source.get("PIPELINE_DB_PATH", "metrics.db")),
            report_path=Path(source.get("PIPELINE_REPORT_PATH", "report.html")),
        )


# --------------------------------------------------------------------------
# Extract
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class LogRecord:
    """One parsed log line.

    Attributes:
        timestamp: Date and time the event was logged (no timezone in these
            logs, so the value is naive local time).
        level: Upper-case log level, e.g. ``"ERROR"``.
        message: Everything after the level, with outer whitespace removed.
    """

    timestamp: datetime.datetime
    level: str
    message: str


def parse_log_line(line: str) -> LogRecord | None:
    """Parse a single log line into a :class:`LogRecord`.

    Args:
        line: Raw line, with or without its trailing newline.

    Returns:
        The parsed record, or ``None`` if the line is blank or does not
        match the expected ``date time LEVEL message`` shape.
    """
    match = _LOG_LINE_RE.match(line.strip())
    if match is None:
        return None
    timestamp = datetime.datetime.fromisoformat(
        f"{match['date']}T{match['time']}"
    )
    return LogRecord(
        timestamp=timestamp,
        level=match["level"].upper(),
        message=match["message"].strip(),
    )


def extract_records(log_path: Path) -> list[LogRecord]:
    """Read the log file and return its records.

    Malformed lines are skipped and counted, so a single bad line never
    aborts the run.

    Args:
        log_path: File to read.  A missing file yields no records.

    Returns:
        Parsed records in file order.
    """
    if not log_path.is_file():
        LOGGER.warning("Log file %s does not exist; no events to process", log_path)
        return []

    records: list[LogRecord] = []
    skipped = 0
    with log_path.open("r", encoding="utf-8", errors="replace") as handle:
        for line_number, line in enumerate(handle, start=1):
            record = parse_log_line(line)
            if record is None:
                if line.strip():
                    skipped += 1
                    LOGGER.debug("Skipping malformed line %d: %r", line_number, line)
                continue
            records.append(record)

    LOGGER.info("Read %d records from %s (%d malformed lines skipped)",
                len(records), log_path, skipped)
    return records


# --------------------------------------------------------------------------
# Transform
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ApiStats:
    """Latency summary for one endpoint.

    Attributes:
        endpoint: Request path, e.g. ``"/users/profile"``.
        call_count: Number of calls observed.
        average_ms: Mean duration in milliseconds.
    """

    endpoint: str
    call_count: int
    average_ms: float


@dataclass(frozen=True)
class TransformResult:
    """Aggregates rendered into the report and stored in the database.

    Attributes:
        error_counts: Error message to occurrence count, in first-seen order.
        api_stats: Per-endpoint latency, in first-seen order.
        active_sessions: Users still logged in at end of log.
    """

    error_counts: Mapping[str, int] = field(default_factory=dict)
    api_stats: Sequence[ApiStats] = field(default_factory=tuple)
    active_sessions: Sequence[str] = field(default_factory=tuple)


def _count_errors(records: Iterable[LogRecord]) -> dict[str, int]:
    """Count error messages, keeping first-seen order."""
    counts: dict[str, int] = {}
    for record in records:
        if record.level in _ERROR_LEVELS:
            counts[record.message] = counts.get(record.message, 0) + 1
    return counts


def _api_latencies(records: Iterable[LogRecord]) -> dict[str, list[float]]:
    """Group API call durations by endpoint."""
    durations: dict[str, list[float]] = {}
    for record in records:
        if record.level != "INFO":
            continue
        match = _API_CALL_RE.match(record.message)
        if match is None:
            continue
        durations.setdefault(match["endpoint"], []).append(float(match["duration"]))
    return durations


def _update_sessions(
    sessions: dict[str, datetime.datetime],
    user: str,
    action: str,
    timestamp: datetime.datetime,
) -> None:
    """Apply one login/logout action to the active-session map."""
    normalised = action.lower()
    if normalised.startswith(_LOGIN_PREFIX):
        sessions[user] = timestamp
    elif normalised.startswith(_LOGOUT_PREFIX):
        sessions.pop(user, None)


def _active_sessions(records: Iterable[LogRecord]) -> dict[str, datetime.datetime]:
    """Replay login/logout events and return users active at end of log."""
    sessions: dict[str, datetime.datetime] = {}
    for record in records:
        if record.level != "INFO":
            continue
        match = _USER_EVENT_RE.match(record.message)
        if match is None:
            continue
        _update_sessions(sessions, match["user"], match["action"], record.timestamp)
    return sessions


def transform(records: Iterable[LogRecord]) -> TransformResult:
    """Aggregate parsed records into report-ready statistics.

    Args:
        records: Records produced by :func:`extract_records`.

    Returns:
        A :class:`TransformResult` holding error counts, per-endpoint API
        latency and the users still logged in.
    """
    materialised = list(records)

    latencies = _api_latencies(materialised)
    api_stats = tuple(
        ApiStats(
            endpoint=endpoint,
            call_count=len(durations),
            average_ms=sum(durations) / len(durations),
        )
        for endpoint, durations in latencies.items()
    )

    sessions = _active_sessions(materialised)
    return TransformResult(
        error_counts=_count_errors(materialised),
        api_stats=api_stats,
        active_sessions=tuple(sessions),
    )


# --------------------------------------------------------------------------
# Load
# --------------------------------------------------------------------------


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open the metrics database, creating its parent directory if needed."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialise_schema(connection: sqlite3.Connection) -> None:
    """Create the aggregate tables if they do not exist yet."""
    connection.execute(
        "CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"
    )


def load(result: TransformResult, db_path: Path, run_at: datetime.datetime) -> None:
    """Persist the aggregates to SQLite in a single transaction.

    All values are bound as query parameters, so log content is data and can
    never be executed as SQL.

    Args:
        result: Aggregates from :func:`transform`.
        db_path: Database file to write.
        run_at: Timestamp recorded against every row of this run.
    """
    stamp = run_at.isoformat(sep=" ", timespec="seconds")
    connection = _connect(db_path)
    try:
        with connection:  # commits on success, rolls back on error
            initialise_schema(connection)
            connection.executemany(
                "INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)",
                [(stamp, message, count) for message, count in result.error_counts.items()],
            )
            connection.executemany(
                "INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)",
                [(stamp, stat.endpoint, stat.average_ms) for stat in result.api_stats],
            )
    finally:
        connection.close()
    LOGGER.info(
        "Wrote %d error rows and %d api_metrics rows to %s",
        len(result.error_counts), len(result.api_stats), db_path,
    )


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------


def render_report(result: TransformResult) -> str:
    """Render the HTML report.

    The sections and wording match the original script exactly; values taken
    from the log are HTML-escaped, so a message containing markup cannot
    alter the page.

    Args:
        result: Aggregates from :func:`transform`.

    Returns:
        A complete HTML document as a string.
    """
    error_items = "".join(
        f"<li><b>{html.escape(message)}</b>: {count} occurrences</li>\n"
        for message, count in result.error_counts.items()
    )
    latency_rows = "".join(
        f"<tr><td>{html.escape(stat.endpoint)}</td>"
        f"<td>{round(stat.average_ms, 1)}</td></tr>\n"
        for stat in result.api_stats
    )

    return (
        "<html>\n<head><title>System Report</title></head>\n<body>\n"
        "<h1>Error Summary</h1>\n<ul>\n"
        f"{error_items}"
        "</ul>\n"
        "<h2>API Latency</h2>\n<table border='1'>\n"
        "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>\n"
        f"{latency_rows}"
        "</table>\n"
        "<h2>Active Sessions</h2>\n"
        f"<p>{len(result.active_sessions)} user(s) currently active</p>\n"
        "</body>\n</html>"
    )


def write_report(html_text: str, report_path: Path) -> None:
    """Write the rendered report to disk, creating its directory."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(html_text, encoding="utf-8")
    LOGGER.info("Report written to %s", report_path)


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------


SAMPLE_LOG_LINES = (
    "2024-01-01 12:00:00 INFO User 42 logged in",
    "2024-01-01 12:05:00 ERROR Database timeout",
    "2024-01-01 12:05:05 ERROR Database timeout",
    "2024-01-01 12:08:00 INFO API /users/profile took 250ms",
    "2024-01-01 12:09:00 WARN Memory usage at 87%",
    "2024-01-01 12:10:00 INFO User 42 logged out",
)


def seed_sample_log_if_missing(log_path: Path) -> None:
    """Write a small demo log when the configured log file is absent.

    This only exists so a fresh checkout has something to process; delete
    the call in :func:`main` if a missing log should be an error instead.
    """
    if log_path.exists():
        return
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text("\n".join(SAMPLE_LOG_LINES) + "\n", encoding="utf-8")
    LOGGER.info("No log file at %s; wrote a %d-line sample log",
                log_path, len(SAMPLE_LOG_LINES))


def run(config: Config) -> TransformResult:
    """Run the whole pipeline for one config.

    Args:
        config: Resolved file locations.

    Returns:
        The aggregates that were stored and rendered.
    """
    run_at = datetime.datetime.now()
    records = extract_records(config.log_path)
    result = transform(records)
    load(result, config.db_path, run_at)
    write_report(render_report(result), config.report_path)
    LOGGER.info("Job finished at %s", run_at.isoformat(sep=" ", timespec="seconds"))
    return result


def main() -> int:
    """Entry point: read config from the environment and run once.

    Returns:
        Process exit status: ``0`` on success.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    config = Config.from_env()
    seed_sample_log_if_missing(config.log_path)
    run(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
