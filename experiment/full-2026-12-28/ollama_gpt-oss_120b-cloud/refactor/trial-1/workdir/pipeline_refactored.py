"""Refactored pipeline script with environment‑based configuration, safe SQL, clear ETL structure, and regex log parsing.

The script reads a server log, extracts error entries, user session events, and API latency metrics,
aggregates the data, stores summary information in a SQLite database, and generates an HTML report
(`report.html`) containing:

* Error summary – count of each distinct error message
* API latency table – average latency per endpoint
* Active session count – number of users currently logged in

Configuration is read from environment variables:

* ``DB_PATH`` – path to the SQLite database (default: ``metrics.db``)
* ``LOG_FILE`` – path to the server log file (default: ``server.log``)

Other database‑related variables are retained for compatibility but not used with SQLite.
"""

import datetime
import os
import re
import sqlite3
from collections import defaultdict
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Configuration – read from environment variables with sensible defaults
# ---------------------------------------------------------------------------
DB_PATH: str = os.getenv("DB_PATH", "metrics.db")
LOG_FILE: str = os.getenv("LOG_FILE", "server.log")
# Retained for compatibility; not used with SQLite but kept in case of future change
DB_HOST: str = os.getenv("DB_HOST", "localhost")
DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
DB_USER: str = os.getenv("DB_USER", "admin")
DB_PASS: str = os.getenv("DB_PASS", "password123")

# ---------------------------------------------------------------------------
# Regular expressions used for log line parsing
# ---------------------------------------------------------------------------
LOG_LINE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+(?P<level>\w+)\s+(?P<msg>.*)$"
)
USER_ACTION_RE = re.compile(r"User\s+(?P<uid>\d+)\s+(?P<action>logged in|logged out)")
API_CALL_RE = re.compile(r"API\s+(?P<endpoint>\S+)\s+took\s+(?P<duration>\d+)ms")

# ---------------------------------------------------------------------------
# ETL functions
# ---------------------------------------------------------------------------

def extract_log(log_path: str) -> Tuple[List[Dict], Dict[str, str], List[Dict]]:
    """Parse *log_path* and return extracted records.

    Returns a tuple ``(errors, sessions, api_calls)`` where:

    * ``errors`` – a list of ``{"dt": datetime, "message": str}`` for each ERROR line.
    * ``sessions`` – a mapping from ``user_id`` to the timestamp of the most recent
      login (users that have not logged out yet).
    * ``api_calls`` – a list of ``{"dt": datetime, "endpoint": str, "ms": int}``.

    The function is tolerant of malformed lines – they are simply ignored.
    """
    errors: List[Dict] = []
    sessions: Dict[str, str] = {}
    api_calls: List[Dict] = []

    if not os.path.exists(log_path):
        return errors, sessions, api_calls

    with open(log_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            m = LOG_LINE_RE.match(line)
            if not m:
                continue
            dt = f"{m.group('date')} {m.group('time')}"
            level = m.group("level")
            msg = m.group("msg")

            if level == "ERROR":
                errors.append({"dt": dt, "message": msg})
            elif level == "INFO":
                # User‑related events
                user_match = USER_ACTION_RE.search(msg)
                if user_match:
                    uid = user_match.group("uid")
                    action = user_match.group("action")
                    if action == "logged in":
                        sessions[uid] = dt
                    elif action == "logged out" and uid in sessions:
                        sessions.pop(uid)
                    continue
                # API latency events
                api_match = API_CALL_RE.search(msg)
                if api_match:
                    endpoint = api_match.group("endpoint")
                    duration = int(api_match.group("duration"))
                    api_calls.append({"dt": dt, "endpoint": endpoint, "ms": duration})
            # WARN level could be processed similarly if needed – omitted for brevity
    return errors, sessions, api_calls


def transform_errors(errors: List[Dict]) -> Dict[str, int]:
    """Aggregate error messages into a count dictionary.

    ``errors`` is a list produced by :func:`extract_log`. The return value maps each
    distinct error message to the number of occurrences.
    """
    agg: Dict[str, int] = {}
    for e in errors:
        msg = e["message"]
        agg[msg] = agg.get(msg, 0) + 1
    return agg


def transform_api_metrics(api_calls: List[Dict]) -> Dict[str, List[int]]:
    """Group API call durations by endpoint.

    Returns a mapping ``endpoint -> list of ms values``.
    """
    stats: Dict[str, List[int]] = defaultdict(list)
    for call in api_calls:
        stats[call["endpoint"]].append(call["ms"])
    return stats


def load_to_db(
    error_counts: Dict[str, int],
    api_stats: Dict[str, List[int]],
    db_path: str = DB_PATH,
) -> None:
    """Persist aggregated data into SQLite using parameterised statements.

    Two tables are created if they do not exist:

    * ``errors`` – ``dt`` (timestamp), ``message`` (text), ``count`` (int)
    * ``api_metrics`` – ``dt`` (timestamp), ``endpoint`` (text), ``avg_ms`` (real)
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)"
    )

    now = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")

    for msg, cnt in error_counts.items():
        cur.execute(
            "INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)",
            (now, msg, cnt),
        )

    for ep, times in api_stats.items():
        avg = sum(times) / len(times)
        cur.execute(
            "INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)",
            (now, ep, avg),
        )

    conn.commit()
    conn.close()


def generate_report(
    error_counts: Dict[str, int],
    api_stats: Dict[str, List[int]],
    active_sessions: Dict[str, str],
    output_path: str = "report.html",
) -> None:
    """Write an HTML report summarising the processed data.

    The output format matches the original script so downstream consumers are unaffected.
    """
    out_lines = [
        "<html>",
        "<head><title>System Report</title></head>",
        "<body>",
        "<h1>Error Summary</h1>",
        "<ul>",
    ]
    for msg, cnt in error_counts.items():
        out_lines.append(f"<li><b>{msg}</b>: {cnt} occurrences</li>")
    out_lines.extend([
        "</ul>",
        "<h2>API Latency</h2>",
        "<table border='1'>",
        "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>",
    ])
    for ep, times in api_stats.items():
        avg = sum(times) / len(times)
        out_lines.append(
            f"<tr><td>{ep}</td><td>{round(avg, 1)}</td></tr>"
        )
    out_lines.extend([
        "</table>",
        "<h2>Active Sessions</h2>",
        f"<p>{len(active_sessions)} user(s) currently active</p>",
        "</body>",
        "</html>",
    ])
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines))


def main() -> None:
    """Entry point – orchestrates the ETL pipeline.

    If ``LOG_FILE`` does not exist a tiny sample log is created (mirroring the
    original script's behaviour) so the pipeline can be exercised immediately.
    """
    if not os.path.exists(LOG_FILE):
        sample = [
            "2024-01-01 12:00:00 INFO User 42 logged in",
            "2024-01-01 12:05:00 ERROR Database timeout",
            "2024-01-01 12:05:05 ERROR Database timeout",
            "2024-01-01 12:08:00 INFO API /users/profile took 250ms",
            "2024-01-01 12:09:00 WARN Memory usage at 87%",
            "2024-01-01 12:10:00 INFO User 42 logged out",
        ]
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            for line in sample:
                f.write(line + "\n")

    errors, sessions, api_calls = extract_log(LOG_FILE)
    error_counts = transform_errors(errors)
    api_stats = transform_api_metrics(api_calls)
    load_to_db(error_counts, api_stats)
    generate_report(error_counts, api_stats, sessions)
    print(f"Job finished at {datetime.datetime.now()}")


if __name__ == "__main__":
    main()
