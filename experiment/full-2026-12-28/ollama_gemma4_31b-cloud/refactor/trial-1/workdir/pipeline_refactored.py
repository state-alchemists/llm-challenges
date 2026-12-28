import datetime
import os
import re
import sqlite3
from typing import List, Dict, Tuple, Any, Optional

# Configuration from environment variables
DB_PATH = os.environ.get("DB_PATH", "metrics.db")
LOG_FILE = os.environ.get("LOG_FILE", "server.log")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASS = os.environ.get("DB_PASS", "password123")

# Regex patterns for log parsing
LOG_PATTERN = re.compile(r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (?P<level>INFO|ERROR|WARN) (?P<message>.*)$")
USER_PATTERN = re.compile(r"User (?P<user_id>\d+) (?P<action>logged in|logged out)")
API_PATTERN = re.compile(r"API (?P<endpoint>\S+) took (?P<latency>\d+)ms")

def extract_logs(file_path: str) -> List[Dict[str, Any]]:
    """
    Reads the server log file and extracts entries using regex.
    
    Args:
        file_path: Path to the log file.
        
    Returns:
        A list of dictionaries containing timestamp, level, and message for each log line.
    """
    logs = []
    if not os.path.exists(file_path):
        return logs

    with open(file_path, "r") as f:
        for line in f:
            match = LOG_PATTERN.match(line.strip())
            if match:
                logs.append(match.groupdict())
    return logs

def transform_logs(logs: List[Dict[str, Any]]) -> Tuple[Dict[str, int], Dict[str, List[int]], int]:
    """
    Processes extracted log entries to aggregate errors, API latency, and active sessions.
    
    Args:
        logs: List of log entries.
        
    Returns:
        A tuple containing:
        - error_summary: Map of error messages to their occurrence counts.
        - api_metrics: Map of endpoints to a list of latency values.
        - active_sessions: Count of users currently logged in.
    """
    error_summary: Dict[str, int] = {}
    api_metrics: Dict[str, List[int]] = {}
    sessions: set = set()

    for entry in logs:
        level = entry["level"]
        message = entry["message"]

        if level == "ERROR":
            error_summary[message] = error_summary.get(message, 0) + 1
        
        elif level == "WARN":
            # Original code treated warnings as separate entries in d_list but 
            # only summed ERRORs in the final report. 
            # Based on original: r[msg] = r.get(msg, 0) + 1 only if x["t"] == "ERR"
            pass
        
        elif level == "INFO":
            # Check for User actions
            user_match = USER_PATTERN.search(message)
            if user_match:
                uid = user_match.group("user_id")
                action = user_match.group("action")
                if action == "logged in":
                    sessions.add(uid)
                elif action == "logged out":
                    sessions.discard(uid)
            
            # Check for API calls
            api_match = API_PATTERN.search(message)
            if api_match:
                endpoint = api_match.group("endpoint")
                latency = int(api_match.group("latency"))
                api_metrics.setdefault(endpoint, []).append(latency)

    return error_summary, api_metrics, len(sessions)

def load_metrics(db_path: str, error_summary: Dict[str, int], api_metrics: Dict[str, List[int]]) -> None:
    """
    Persists aggregated metrics into the SQLite database using parameterized queries.
    
    Args:
        db_path: Path to the SQLite database.
        error_summary: Map of error messages to counts.
        api_metrics: Map of endpoints to latency lists.
    """
    now = datetime.datetime.now().isoformat()
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)")
        cursor.execute("CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)")

        # Load errors
        for msg, count in error_summary.items():
            cursor.execute("INSERT INTO errors (dt, message, count) VALUES (?, ?, ?)", (now, msg, count))

        # Load API metrics
        for endpoint, latencies in api_metrics.items():
            avg_latency = sum(latencies) / len(latencies)
            cursor.execute("INSERT INTO api_metrics (dt, endpoint, avg_ms) VALUES (?, ?, ?)", (now, endpoint, avg_latency))
        
        conn.commit()

def generate_report(error_summary: Dict[str, int], api_metrics: Dict[str, List[int]], active_sessions: int, output_path: str) -> None:
    """
    Generates an HTML report from the aggregated metrics.
    
    Args:
        error_summary: Map of error messages to counts.
        api_metrics: Map of endpoints to latency lists.
        active_sessions: Number of active sessions.
        output_path: Path where the HTML report will be saved.
    """
    html = ["<html>", "<head><title>System Report</title></head>", "<body>"]
    
    # Error Summary
    html.append("<h1>Error Summary</h1>")
    html.append("<ul>")
    for msg, count in error_summary.items():
        html.append(f"<li><b>{msg}</b>: {count} occurrences</li>")
    html.append("</ul>")
    
    # API Latency
    html.append("<h2>API Latency</h2>")
    html.append("<table border='1'>")
    html.append("<tr><th>Endpoint</th><th>Avg (ms)</th></tr>")
    for endpoint, latencies in api_metrics.items():
        avg = sum(latencies) / len(latencies)
        html.append(f"<tr><td>{endpoint}</td><td>{round(avg, 1)}</td></tr>")
    html.append("</table>")
    
    # Active Sessions
    html.append("<h2>Active Sessions</h2>")
    html.append(f"<p>{active_sessions} user(s) currently active</p>")
    
    html.append("</body>")
    html.append("</html>")
    
    with open(output_path, "w") as f:
        f.write("\n".join(html))

def run_pipeline() -> None:
    """
    Main orchestration function for the ETL pipeline.
    """
    print(f"Connecting to {DB_HOST}:{DB_PORT} as {DB_USER}...")
    
    # Extract
    logs = extract_logs(LOG_FILE)
    
    # Transform
    error_summary, api_metrics, active_sessions = transform_logs(logs)
    
    # Load
    load_metrics(DB_PATH, error_summary, api_metrics)
    
    # Report
    generate_report(error_summary, api_metrics, active_sessions, "report.html")
    
    print(f"Job finished at {datetime.datetime.now()}")

if __name__ == "__main__":
    # Ensure a sample log file exists for demonstration purposes, matching original script behavior
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            f.write("2024-01-01 12:00:00 INFO User 42 logged in\n")
            f.write("2024-01-01 12:05:00 ERROR Database timeout\n")
            f.write("2024-01-01 12:05:05 ERROR Database timeout\n")
            f.write("2024-01-01 12:08:00 INFO API /users/profile took 250ms\n")
            f.write("2024-01-01 12:09:00 WARN Memory usage at 87%\n")
            f.write("2024-01-01 12:10:00 INFO User 42 logged out\n")
    
    run_pipeline()
