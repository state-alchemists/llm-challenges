# -*- coding: utf-8 -*-
"""Refactored pipeline for processing server logs.

This script extracts data from a log file, transforms it into aggregated metrics,
and loads the results into a SQLite database and an HTML report.

Configuration is provided via environment variables:
- ``DB_PATH``: path to the SQLite database (default ``metrics.db``)
- ``LOG_FILE``: path to the server log file (default ``server.log``)
- ``DB_USER`` and ``DB_PASS``: retained for compatibility; not used by SQLite but
  available for future extensions.

The implementation follows an **Extract → Transform → Load** structure,
uses regular expressions for robust log parsing, and employs parameterized
SQL statements to avoid injection vulnerabilities.
"""

import os
import re
import datetime
import sqlite3
from typing import List, Dict, Tuple, Any

# ---------------------------------------------------------------------------
# Configuration (environment variables)
# ---------------------------------------------------------------------------
DB_PATH: str = os.getenv("DB_PATH", "metrics.db")
LOG_FILE: str = os.getenv("LOG_FILE", "server.log")
# Credentials are kept for backward‑compatibility; they are not required for SQLite.
DB_USER: str = os.getenv("DB_USER", "admin")
DB_PASS: str = os.getenv("DB_PASS", "password123")

# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------
# Example log line:
# 2024-01-01 12:05:00 ERROR Database timeout
_LOG_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2})\s+"
    r"(?P<time>\d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>\w+)\s+"
    r"(?P<message>.*)"
)

# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------

def _extract_logs() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, datetime.datetime]]:
    """Read **LOG_FILE** and return three collections:

    1. ``errors`` – list of ``{"dt": datetime, "msg": str}``
    2. ``api_calls`` – list of ``{"dt": datetime, "endpoint": str, "ms": int}``
    3. ``sessions`` – mapping of active ``user_id`` → ``login datetime``

    The function is tolerant of malformed lines – they are ignored.
    """
    errors: List[Dict[str, Any]] = []
    api_calls: List[Dict[str, Any]] = []
    sessions: Dict[str, datetime.datetime] = {}

    if not os.path.exists(LOG_FILE):
        return errors, api_calls, sessions

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            match = _LOG_PATTERN.match(line)
            if not match:
                continue
            dt_str = f"{match.group('date')} {match.group('time')}"
            try:
                dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            level = match.group("level")
            msg = match.group("message")

            if level == "ERROR":
                errors.append({"dt": dt, "msg": msg})
            elif level == "INFO":
                # User login/logout handling
                if "User" in msg:
                    # Expected format: "User <uid> logged in" or "logged out"
                    user_match = re.search(r"User\s+(?P<uid>\S+)\s+(?P<action>logged in|logged out)", msg)
                    if user_match:
                        uid = user_match.group("uid")
                        action = user_match.group("action")
                        if action == "logged in":
                            sessions[uid] = dt
                        else:  # logged out
                            sessions.pop(uid, None)
                # API call handling
                elif "API" in msg:
                    api_match = re.search(r"API\s+(?P<endpoint>\S+)\s+.*took\s+(?P<dur>\d+)ms", msg)
                    if api_match:
                        endpoint = api_match.group("endpoint")
                        dur = int(api_match.group("dur"))
                        api_calls.append({"dt": dt, "endpoint": endpoint, "ms": dur})
            # WARN lines are ignored for aggregation – they are not required for the report.
    return errors, api_calls, sessions

# ---------------------------------------------------------------------------
# Transformation
# ---------------------------------------------------------------------------

def _aggregate_errors(errors: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count occurrences of each error message.

    Returns a dictionary ``message -> count``.
    """
    counts: Dict[str, int] = {}
    for entry in errors:
        msg = entry["msg"]
        counts[msg] = counts.get(msg, 0) + 1
    return counts


def _aggregate_api_metrics(api_calls: List[Dict[str, Any]]) -> Dict[str, float]:
    """Compute the average latency per API endpoint.

    Returns a dictionary ``endpoint -> average_ms``.
    """
    stats: Dict[str, List[int]] = {}
    for call in api_calls:
        ep = call["endpoint"]
        stats.setdefault(ep, []).append(call["ms"])
    avg_stats: Dict[str, float] = {ep: sum(times) / len(times) for ep, times in stats.items()}
    return avg_stats

# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def _load_to_db(error_counts: Dict[str, int], api_avgs: Dict[str, float]) -> None:
    """Persist aggregated data to the SQLite database.

    Parameterized queries are used for safety.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"
    )

    now_str = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
    for msg, cnt in error_counts.items():
        cur.execute(
            "INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)",
            (now_str, msg, cnt),
        )
    for ep, avg in api_avgs.items():
        cur.execute(
            "INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)",
            (now_str, ep, avg),
        )
    conn.commit()
    conn.close()


def _render_html(
    error_counts: Dict[str, int],
    api_avgs: Dict[str, float],
    active_sessions: Dict[str, datetime.datetime],
) -> str:
    """Generate the HTML report string.
    """
    out = [
        "<html>",
        "<head><title>System Report</title></head>",
        "<body>",
        "<h1>Error Summary</h1>",
        "<ul>",
    ]
    for msg, cnt in error_counts.items():
        out.append(f"<li><b>{msg}</b>: {cnt} occurrences</li>")
    out.append("</ul>")

    out.extend([
        "<h2>API Latency</h2>",
        "<table border='1'>",
        "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>",
    ])
    for ep, avg in api_avgs.items():
        out.append(f"<tr><td>{ep}</td><td>{round(avg, 1)}</td></tr>")
    out.append("</table>")

    out.extend([
        "<h2>Active Sessions</h2>",
        f"<p>{len(active_sessions)} user(s) currently active</p>",
        "</body>",
        "</html>",
    ])
    return "\n".join(out)


def _write_report(html: str, path: str = "report.html") -> None:
    """Write the HTML string to *path*.
    """
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

# ---------------------------------------------------------------------------
# Main orchestration
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the full ETL pipeline.

    The function prints a short status line and produces ``report.html`` in the
    current working directory.
    """
    print(f"Starting pipeline – DB: {DB_PATH}, Log: {LOG_FILE}")
    errors, api_calls, sessions = _extract_logs()
    error_counts = _aggregate_errors(errors)
    api_avgs = _aggregate_api_metrics(api_calls)
    _load_to_db(error_counts, api_avgs)
    html = _render_html(error_counts, api_avgs, sessions)
    _write_report(html)
    print("Job finished at " + str(datetime.datetime.now()))


if __name__ == "__main__":
    # Ensure a demo log exists when the script is run directly in an empty repo.
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write("2024-01-01 12:00:00 INFO User 42 logged in\n")
            f.write("2024-01-01 12:05:00 ERROR Database timeout\n")
            f.write("2024-01-01 12:05:05 ERROR Database timeout\n")
            f.write("2024-01-01 12:08:00 INFO API /users/profile took 250ms\n")
            f.write("2024-01-01 12:09:00 WARN Memory usage at 87%\n")
            f.write("2024-01-01 12:10:00 INFO User 42 logged out\n")
    main()
