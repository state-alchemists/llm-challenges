"""Server log ETL pipeline.

Extracts events from a server log file, transforms them into error and API
latency aggregates, loads the aggregates into SQLite, and writes an HTML
report containing the error summary, the API latency table and the active
session count.

All configuration comes from environment variables (see :func:`load_config`).
"""

from __future__ import annotations

import datetime
import html
import os
import re
import sqlite3
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

# --- Log format -----------------------------------------------------------
# "<YYYY-MM-DD> <HH:MM:SS> <LEVEL> <message>"
LOG_LINE_RE = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+) (?P<message>.*)$"
)
# "User <id> <action>", e.g. "User 42 logged in"
USER_EVENT_RE = re.compile(r"^User (?P<user_id>\S+) (?P<action>\S.*)$")
# "API <endpoint> [took <n>ms]"
API_CALL_RE = re.compile(r"^API (?P<endpoint>\S+)(?: took (?P<duration_ms>\d+)ms)?$")

LOGIN_ACTION = "logged in"
LOGOUT_ACTION = "logged out"

# --- Environment variable names -------------------------------------------
ENV_DB_PATH = "DB_PATH"
ENV_LOG_FILE = "LOG_FILE"
ENV_REPORT_PATH = "REPORT_PATH"
ENV_DB_HOST = "DB_HOST"
ENV_DB_PORT = "DB_PORT"
ENV_DB_USER = "DB_USER"
ENV_DB_PASS = "DB_PASS"

# --- Defaults (non-sensitive only; credentials have no default) ------------
DEFAULT_DB_PATH = "metrics.db"
DEFAULT_LOG_FILE = "server.log"
DEFAULT_REPORT_PATH = "report.html"
DEFAULT_DB_HOST = "localhost"
DEFAULT_DB_PORT = 5432

DEFAULT_SAMPLE_LOG_LINES = (
    "2024-01-01 12:00:00 INFO User 42 logged in\n",
    "2024-01-01 12:05:00 ERROR Database timeout\n",
    "2024-01-01 12:05:05 ERROR Database timeout\n",
    "2024-01-01 12:08:00 INFO API /users/profile took 250ms\n",
    "2024-01-01 12:09:00 WARN Memory usage at 87%\n",
    "2024-01-01 12:10:00 INFO User 42 logged out\n",
)


@dataclass(frozen=True, slots=True)
class Config:
    """Runtime configuration, sourced from environment variables."""

    db_path: Path
    log_file: Path
    report_path: Path
    db_host: str
    db_port: int
    db_user: str
    db_pass: str


@dataclass(frozen=True, slots=True)
class ErrorEvent:
    """A log line at level ERROR."""

    timestamp: str
    message: str


@dataclass(frozen=True, slots=True)
class WarningEvent:
    """A log line at level WARN."""

    timestamp: str
    message: str


@dataclass(frozen=True, slots=True)
class UserEvent:
    """A log line describing a user action (login/logout)."""

    timestamp: str
    user_id: str
    action: str


@dataclass(frozen=True, slots=True)
class ApiCall:
    """A log line describing one API request and its duration."""

    timestamp: str
    endpoint: str
    duration_ms: int


@dataclass(frozen=True, slots=True)
class ParsedLog:
    """All events parsed out of one log file.

    ``warnings`` are parsed for completeness but are not consumed by the
    report, matching the behaviour of the original pipeline.
    """

    errors: list[ErrorEvent]
    warnings: list[WarningEvent]
    user_events: list[UserEvent]
    api_calls: list[ApiCall]


def _env(environ: Mapping[str, str], name: str, default: str) -> str:
    """Return ``environ[name]`` or ``default`` if unset or empty."""
    return environ.get(name) or default


def _env_int(environ: Mapping[str, str], name: str, default: int) -> int:
    """Return ``environ[name]`` as an int, or ``default`` if unset.

    Raises:
        ValueError: if the variable is set but is not an integer.
    """
    raw = environ.get(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer, got {raw!r}") from exc


def load_config(environ: Mapping[str, str] | None = None) -> Config:
    """Load pipeline configuration from environment variables.

    Recognised variables: ``DB_PATH``, ``LOG_FILE``, ``REPORT_PATH``,
    ``DB_HOST``, ``DB_PORT``, ``DB_USER`` and ``DB_PASS``. Credentials
    (``DB_USER``, ``DB_PASS``) have no built-in default.

    Args:
        environ: Environment mapping to read from; defaults to ``os.environ``.

    Returns:
        The resolved configuration.

    Raises:
        ValueError: if ``DB_PORT`` is set to a non-integer value.
    """
    env = os.environ if environ is None else environ
    return Config(
        db_path=Path(_env(env, ENV_DB_PATH, DEFAULT_DB_PATH)),
        log_file=Path(_env(env, ENV_LOG_FILE, DEFAULT_LOG_FILE)),
        report_path=Path(_env(env, ENV_REPORT_PATH, DEFAULT_REPORT_PATH)),
        db_host=_env(env, ENV_DB_HOST, DEFAULT_DB_HOST),
        db_port=_env_int(env, ENV_DB_PORT, DEFAULT_DB_PORT),
        db_user=env.get(ENV_DB_USER, ""),
        db_pass=env.get(ENV_DB_PASS, ""),
    )


# --- EXTRACT ---------------------------------------------------------------


def extract(log_file: Path) -> ParsedLog:
    """Read and parse the server log file.

    Lines that do not match the log format, or whose level/message combination
    is not recognised, are skipped.

    Args:
        log_file: Path to the log file. A missing file yields empty results.

    Returns:
        The events parsed from the file.
    """
    errors: list[ErrorEvent] = []
    warnings: list[WarningEvent] = []
    user_events: list[UserEvent] = []
    api_calls: list[ApiCall] = []

    if not log_file.exists():
        return ParsedLog(errors, warnings, user_events, api_calls)

    with log_file.open("r", encoding="utf-8") as handle:
        for line in handle:
            _collect_line(line, errors, warnings, user_events, api_calls)
    return ParsedLog(errors, warnings, user_events, api_calls)


def _collect_line(
    line: str,
    errors: list[ErrorEvent],
    warnings: list[WarningEvent],
    user_events: list[UserEvent],
    api_calls: list[ApiCall],
) -> None:
    """Classify a single raw log line into one of the event buckets."""
    match = LOG_LINE_RE.match(line.rstrip("\n"))
    if match is None:
        return
    timestamp = match["timestamp"]
    level = match["level"]
    message = match["message"].strip()

    if level == "ERROR":
        errors.append(ErrorEvent(timestamp, message))
        return
    if level == "WARN":
        warnings.append(WarningEvent(timestamp, message))
        return
    if level != "INFO":
        return

    user_match = USER_EVENT_RE.match(message)
    if user_match is not None:
        user_events.append(
            UserEvent(timestamp, user_match["user_id"], user_match["action"].strip())
        )
        return

    api_match = API_CALL_RE.match(message)
    if api_match is not None:
        duration = api_match["duration_ms"]
        api_calls.append(
            ApiCall(timestamp, api_match["endpoint"], int(duration) if duration else 0)
        )


# --- TRANSFORM -------------------------------------------------------------


def summarize_errors(parsed: ParsedLog) -> dict[str, int]:
    """Count occurrences of each distinct error message.

    Args:
        parsed: Events extracted from the log.

    Returns:
        Mapping of error message to occurrence count, in first-seen order.
    """
    counts: dict[str, int] = {}
    for error in parsed.errors:
        counts[error.message] = counts.get(error.message, 0) + 1
    return counts


def average_api_latency(parsed: ParsedLog) -> dict[str, float]:
    """Compute the average response time per API endpoint.

    Args:
        parsed: Events extracted from the log.

    Returns:
        Mapping of endpoint to average duration in milliseconds, in
        first-seen order.
    """
    durations: dict[str, list[int]] = {}
    for call in parsed.api_calls:
        durations.setdefault(call.endpoint, []).append(call.duration_ms)
    return {endpoint: sum(values) / len(values) for endpoint, values in durations.items()}


def count_active_sessions(parsed: ParsedLog) -> int:
    """Count users currently logged in.

    A login adds the user, a logout removes them; a logout without a matching
    login is ignored.

    Args:
        parsed: Events extracted from the log.

    Returns:
        Number of users with an open session at the end of the log.
    """
    sessions: dict[str, str] = {}
    for event in parsed.user_events:
        if LOGIN_ACTION in event.action:
            sessions[event.user_id] = event.timestamp
        elif LOGOUT_ACTION in event.action:
            sessions.pop(event.user_id, None)
    return len(sessions)


# --- LOAD ------------------------------------------------------------------


def load_to_database(
    config: Config,
    error_counts: Mapping[str, int],
    endpoint_averages: Mapping[str, float],
) -> None:
    """Persist the aggregates into the SQLite database.

    Inserts use parameterised queries (``?`` placeholders), so log-derived
    values are never interpreted as SQL.

    Args:
        config: Runtime configuration supplying the database path.
        error_counts: Error message to occurrence count.
        endpoint_averages: Endpoint to average duration in milliseconds.

    Raises:
        sqlite3.Error: if the database cannot be opened or written.
    """
    # Explicit ISO string: same text the (now deprecated) default datetime
    # adapter produced, without relying on it.
    now = datetime.datetime.now().isoformat(sep=" ")
    conn = sqlite3.connect(config.db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"
        )
        conn.executemany(
            "INSERT INTO errors VALUES (?, ?, ?)",
            [(now, message, count) for message, count in error_counts.items()],
        )
        conn.executemany(
            "INSERT INTO api_metrics VALUES (?, ?, ?)",
            [(now, endpoint, average) for endpoint, average in endpoint_averages.items()],
        )
        conn.commit()
    finally:
        conn.close()


def render_report(
    error_counts: Mapping[str, int],
    endpoint_averages: Mapping[str, float],
    active_sessions: int,
) -> str:
    """Render the HTML report.

    Args:
        error_counts: Error message to occurrence count.
        endpoint_averages: Endpoint to average duration in milliseconds.
        active_sessions: Number of users with an open session.

    Returns:
        The report as an HTML document.
    """
    lines = ["<html>", "<head><title>System Report</title></head>", "<body>"]
    lines += ["<h1>Error Summary</h1>", "<ul>"]
    for message, count in error_counts.items():
        lines.append(f"<li><b>{html.escape(message)}</b>: {count} occurrences</li>")
    lines.append("</ul>")

    lines += ["<h2>API Latency</h2>", "<table border='1'>"]
    lines.append("<tr><th>Endpoint</th><th>Avg (ms)</th></tr>")
    for endpoint, average in endpoint_averages.items():
        lines.append(f"<tr><td>{html.escape(endpoint)}</td><td>{round(average, 1)}</td></tr>")
    lines.append("</table>")

    lines += ["<h2>Active Sessions</h2>", f"<p>{active_sessions} user(s) currently active</p>"]
    lines += ["</body>", "</html>"]
    return "\n".join(lines)


def write_report(report_path: Path, content: str) -> None:
    """Write the rendered report to disk.

    Args:
        report_path: Destination file path.
        content: Full HTML document.
    """
    report_path.write_text(content, encoding="utf-8")


# --- Orchestration ---------------------------------------------------------


def ensure_sample_log(log_file: Path) -> None:
    """Create a small sample log file if none exists.

    Args:
        log_file: Path of the log file to create when missing.
    """
    if log_file.exists():
        return
    log_file.write_text("".join(DEFAULT_SAMPLE_LOG_LINES), encoding="utf-8")


def run(config: Config) -> None:
    """Run the full Extract → Transform → Load pipeline.

    Args:
        config: Runtime configuration.
    """
    print(f"Connecting to {config.db_host}:{config.db_port} as {config.db_user}...")

    parsed = extract(config.log_file)
    error_counts = summarize_errors(parsed)
    endpoint_averages = average_api_latency(parsed)
    active_sessions = count_active_sessions(parsed)

    load_to_database(config, error_counts, endpoint_averages)
    write_report(config.report_path, render_report(error_counts, endpoint_averages, active_sessions))

    print(f"Job finished at {datetime.datetime.now()}")


def main() -> None:
    """Entry point: load config, seed a sample log if needed, run the pipeline."""
    config = load_config()
    ensure_sample_log(config.log_file)
    run(config)


if __name__ == "__main__":
    main()
