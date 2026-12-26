"""Server-log ETL pipeline: parse logs, aggregate metrics, emit an HTML report.

Structured as Extract -> Transform -> Load:

* :func:`extract_log_records` (Extract) parses the log file into typed
  :class:`LogRecord` objects with regular expressions.
* :func:`transform` (Transform) aggregates records into error counts,
  per-endpoint API latency samples and the set of active user sessions.
* :func:`load_metrics` (Load) persists those aggregates into SQLite using
  parameterized queries (no string-formatted SQL).
* :func:`render_report` turns the aggregates into ``report.html``.

Configuration comes exclusively from environment variables; see
:meth:`Config.from_env`. No credentials live in this file.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import html
import os
import re
import sqlite3
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

# Defaults for path settings only, so the pipeline still runs unattended.
# Credentials deliberately have no default: they must come from the environment.
DEFAULT_DB_PATH = "metrics.db"
DEFAULT_LOG_FILE = "server.log"
DEFAULT_REPORT_PATH = "report.html"
DEFAULT_DB_HOST = "localhost"
DEFAULT_DB_PORT = 5432

LOGGED_IN_ACTION = "logged in"
LOGGED_OUT_ACTION = "logged out"

# "2024-01-01 12:00:00 INFO User 42 logged in"
LOG_LINE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<clock>\d{2}:\d{2}:\d{2})"
    r"\s+(?P<level>[A-Z]+)\s+(?P<message>\S.*)$"
)
USER_EVENT_RE = re.compile(r"\bUser\s+(?P<user_id>\S+)\s+(?P<action>.+)$")
API_CALL_RE = re.compile(
    r"\bAPI\s+(?P<endpoint>\S+)(?:.*?\btook\s+(?P<duration_ms>\d+)\s*ms)?"
)

CREATE_ERRORS_SQL = "CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)"
CREATE_API_METRICS_SQL = "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"
INSERT_ERROR_SQL = "INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)"
INSERT_API_METRIC_SQL = "INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)"

SAMPLE_LOG_LINES = (
    "2024-01-01 12:00:00 INFO User 42 logged in\n",
    "2024-01-01 12:05:00 ERROR Database timeout\n",
    "2024-01-01 12:05:05 ERROR Database timeout\n",
    "2024-01-01 12:08:00 INFO API /users/profile took 250ms\n",
    "2024-01-01 12:09:00 WARN Memory usage at 87%\n",
    "2024-01-01 12:10:00 INFO User 42 logged out\n",
)


@dataclass(frozen=True, slots=True)
class Config:
    """Runtime configuration, resolved entirely from environment variables.

    Environment variables: ``DB_PATH``, ``LOG_FILE``, ``REPORT_PATH``,
    ``DB_HOST``, ``DB_PORT``, ``DB_USER``, ``DB_PASS``. ``DB_USER``/``DB_PASS``
    are accepted for deployment parity with a networked database; SQLite
    ignores them and they are never logged or written to disk.
    """

    db_path: Path
    log_file: Path
    report_path: Path
    db_host: str
    db_port: int
    db_user: str
    db_pass: str

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> "Config":
        """Build a :class:`Config` from ``environ`` (defaults to ``os.environ``).

        Raises:
            ValueError: if ``DB_PORT`` is set but is not an integer.
        """
        env = os.environ if environ is None else environ
        raw_port = env.get("DB_PORT", str(DEFAULT_DB_PORT))
        try:
            db_port = int(raw_port)
        except ValueError as exc:
            raise ValueError(f"DB_PORT must be an integer, got {raw_port!r}") from exc
        return cls(
            db_path=Path(env.get("DB_PATH", DEFAULT_DB_PATH)),
            log_file=Path(env.get("LOG_FILE", DEFAULT_LOG_FILE)),
            report_path=Path(env.get("REPORT_PATH", DEFAULT_REPORT_PATH)),
            db_host=env.get("DB_HOST", DEFAULT_DB_HOST),
            db_port=db_port,
            db_user=env.get("DB_USER", ""),
            db_pass=env.get("DB_PASS", ""),
        )

    @property
    def connection_banner(self) -> str:
        """Human-readable connection status line; never includes the password."""
        target = f"{self.db_host}:{self.db_port}"
        return f"Connecting to {target} as {self.db_user}..." if self.db_user else f"Connecting to {target}..."


@dataclass(frozen=True, slots=True)
class LogRecord:
    """One parsed log line."""

    timestamp: str  # "YYYY-MM-DD HH:MM:SS"
    level: str  # ERROR | INFO | WARN | ...
    message: str  # everything after the level


@dataclass(slots=True)
class ParsedMetrics:
    """Aggregates produced by :func:`transform`.

    Attributes:
        error_counts: error message -> number of occurrences.
        endpoint_durations: API endpoint -> latency samples in milliseconds.
        active_sessions: user id -> timestamp of their most recent login.
    """

    error_counts: dict[str, int] = field(default_factory=dict)
    endpoint_durations: dict[str, list[int]] = field(default_factory=dict)
    active_sessions: dict[str, str] = field(default_factory=dict)

    @property
    def endpoint_averages(self) -> dict[str, float]:
        """Average latency per endpoint, in insertion order of first appearance."""
        return {
            endpoint: sum(samples) / len(samples)
            for endpoint, samples in self.endpoint_durations.items()
        }


def parse_log_line(line: str) -> LogRecord | None:
    """Parse a single log line, returning ``None`` if it does not match the format."""
    match = LOG_LINE_RE.match(line.rstrip("\n"))
    if match is None:
        return None
    return LogRecord(
        timestamp=f"{match['date']} {match['clock']}",
        level=match["level"],
        message=match["message"].strip(),
    )


def extract_log_records(log_file: Path) -> list[LogRecord]:
    """EXTRACT: read ``log_file`` and return its well-formed lines as records.

    A missing file yields an empty list rather than an error.

    Returns:
        Parsed records in file order; unparseable lines are skipped.
    """
    if not log_file.exists():
        return []
    with log_file.open("r", encoding="utf-8") as handle:
        records = [record for line in handle if (record := parse_log_line(line)) is not None]
    return records


def _apply_user_event(record: LogRecord, metrics: ParsedMetrics) -> bool:
    """Apply a ``User <id> <action>`` line to the session map.

    Returns:
        ``True`` when the line was a user event, ``False`` otherwise.
    """
    match = USER_EVENT_RE.search(record.message)
    if match is None:
        return False
    user_id = match["user_id"]
    action = match["action"]
    if LOGGED_IN_ACTION in action:
        metrics.active_sessions[user_id] = record.timestamp
    elif LOGGED_OUT_ACTION in action:
        metrics.active_sessions.pop(user_id, None)
    return True


def _apply_api_event(record: LogRecord, metrics: ParsedMetrics) -> bool:
    """Record the latency sample of an ``API <endpoint> [took <n>ms]`` line.

    Returns:
        ``True`` when the line was an API call, ``False`` otherwise.
    """
    match = API_CALL_RE.search(record.message)
    if match is None:
        return False
    duration = int(match["duration_ms"]) if match["duration_ms"] else 0
    metrics.endpoint_durations.setdefault(match["endpoint"], []).append(duration)
    return True


def _apply_record(record: LogRecord, metrics: ParsedMetrics) -> None:
    """Fold one log record into ``metrics`` according to its level.

    WARN lines are parsed but, as before the refactor, are not surfaced in
    the report or the database.
    """
    if record.level == "ERROR":
        metrics.error_counts[record.message] = metrics.error_counts.get(record.message, 0) + 1
    elif record.level == "INFO" and not _apply_user_event(record, metrics):
        _apply_api_event(record, metrics)


def transform(records: Iterable[LogRecord]) -> ParsedMetrics:
    """TRANSFORM: aggregate raw records into error, latency and session metrics.

    User events take precedence over API events when a line matches both,
    preserving the original script's branch order.
    """
    metrics = ParsedMetrics()
    for record in records:
        _apply_record(record, metrics)
    return metrics


def load_metrics(db_path: Path, metrics: ParsedMetrics, now: dt.datetime | None = None) -> None:
    """LOAD: write aggregates into the SQLite database at ``db_path``.

    All statements use ``?`` placeholders, so log-derived values are bound as
    data and can never be interpreted as SQL.

    Args:
        db_path: SQLite database file, created if absent.
        metrics: aggregates to persist.
        now: timestamp stamped on the rows; defaults to the current time.
    """
    timestamp = str(now if now is not None else dt.datetime.now())
    error_rows = [(timestamp, message, count) for message, count in metrics.error_counts.items()]
    api_rows = [(timestamp, endpoint, avg) for endpoint, avg in metrics.endpoint_averages.items()]
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        with conn:  # transaction: commit on success, roll back on error
            conn.execute(CREATE_ERRORS_SQL)
            conn.execute(CREATE_API_METRICS_SQL)
            conn.executemany(INSERT_ERROR_SQL, error_rows)
            conn.executemany(INSERT_API_METRIC_SQL, api_rows)


def _latency_row(endpoint: str, average_ms: float) -> str:
    """Render one table row of the API latency table."""
    return f"<tr><td>{html.escape(endpoint)}</td><td>{round(average_ms, 1)}</td></tr>"


def render_report(metrics: ParsedMetrics) -> str:
    """Render the HTML report: error summary, API latency table, session count.

    Returns:
        The complete report document as a string (no trailing newline).
    """
    lines = ["<html>", "<head><title>System Report</title></head>", "<body>", "<h1>Error Summary</h1>", "<ul>"]
    lines += [f"<li><b>{html.escape(msg)}</b>: {count} occurrences</li>" for msg, count in metrics.error_counts.items()]
    lines += ["</ul>", "<h2>API Latency</h2>", "<table border='1'>", "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>"]
    lines += [_latency_row(endpoint, avg) for endpoint, avg in metrics.endpoint_averages.items()]
    lines += ["</table>", "<h2>Active Sessions</h2>"]
    lines += [f"<p>{len(metrics.active_sessions)} user(s) currently active</p>", "</body>", "</html>"]
    return "\n".join(lines)


def write_report(report_path: Path, content: str) -> None:
    """Write the rendered report to ``report_path``."""
    report_path.write_text(content, encoding="utf-8")


def ensure_sample_log(log_file: Path) -> None:
    """Create a small sample log at ``log_file`` if it does not exist yet."""
    if log_file.exists():
        return
    log_file.write_text("".join(SAMPLE_LOG_LINES), encoding="utf-8")


def run(config: Config) -> Path:
    """Run the full Extract -> Transform -> Load pipeline and write the report.

    Returns:
        The path of the report file that was written.
    """
    records = extract_log_records(config.log_file)
    metrics = transform(records)
    print(config.connection_banner)
    load_metrics(config.db_path, metrics)
    write_report(config.report_path, render_report(metrics))
    return config.report_path


def main() -> None:
    """Entry point: load config from the environment and run the pipeline."""
    config = Config.from_env()
    ensure_sample_log(config.log_file)
    run(config)
    print(f"Job finished at {dt.datetime.now()}")


if __name__ == "__main__":
    main()
