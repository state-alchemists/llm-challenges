import datetime
import os
import re
import sqlite3
from dataclasses import dataclass
from typing import List, Dict, Set, Optional, Tuple

# --- Configuration ---

@dataclass
class Config:
    """Configuration loaded from environment variables."""
    db_path: str = os.environ.get("DB_PATH", "metrics.db")
    log_file: str = os.environ.get("LOG_FILE", "server.log")
    db_host: str = os.environ.get("DB_HOST", "localhost")
    db_port: int = int(os.environ.get("DB_PORT", 5432))
    db_user: str = os.environ.get("DB_USER", "admin")
    db_pass: str = os.environ.get("DB_PASS", "password123")

# --- Data Models ---

@dataclass
class LogEvent:
    """Represents a single parsed log entry."""
    timestamp: str
    level: str
    message: str
    event_type: str  # 'ERR', 'WARN', 'USR', 'API'
    metadata: Optional[Dict] = None

# --- Extract ---

def extract_logs(log_path: str) -> List[LogEvent]:
    """
    Parses the server log file using regex and extracts events.
    
    Args:
        log_path: Path to the log file.
        
    Returns:
        A list of LogEvent objects.
    """
    events = []
    # Pattern: YYYY-MM-DD HH:MM:SS LEVEL MESSAGE
    line_pattern = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (\w+) (.+)$")
    user_pattern = re.compile(r"User (\d+) (.*)$")
    api_pattern = re.compile(r"API (\S+) took (\d+)ms$")

    if not os.path.exists(log_path):
        return events

    with open(log_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            match = line_pattern.match(line)
            if not match:
                continue
                
            ts, lvl, msg = match.groups()
            
            if lvl == "ERROR":
                events.append(LogEvent(ts, lvl, msg, "ERR", {"message": msg}))
            elif lvl == "WARN":
                events.append(LogEvent(ts, lvl, msg, "WARN", {"message": msg}))
            elif lvl == "INFO":
                # Check for User events
                user_match = user_pattern.match(msg)
                if user_match:
                    uid, action = user_match.groups()
                    events.append(LogEvent(ts, lvl, msg, "USR", {"uid": uid, "action": action}))
                    continue
                
                # Check for API events
                api_match = api_pattern.match(msg)
                if api_match:
                    endpoint, duration = api_match.groups()
                    events.append(LogEvent(ts, lvl, msg, "API", {"endpoint": endpoint, "ms": int(duration)}))
                    continue
            
    return events

# --- Transform ---

def transform_errors(events: List[LogEvent]) -> Dict[str, int]:
    """Counts occurrences of each unique error message."""
    summary = {}
    for e in events:
        if e.event_type == "ERR":
            msg = e.metadata["message"]
            summary[msg] = summary.get(msg, 0) + 1
    return summary

def transform_api_metrics(events: List[LogEvent]) -> Dict[str, List[int]]:
    """Groups API latencies by endpoint."""
    metrics = {}
    for e in events:
        if e.event_type == "API":
            ep = e.metadata["endpoint"]
            ms = e.metadata["ms"]
            metrics.setdefault(ep, []).append(ms)
    return metrics

def transform_active_sessions(events: List[LogEvent]) -> Set[str]:
    """Tracks currently active user sessions."""
    sessions = set()
    for e in events:
        if e.event_type == "USR":
            uid = e.metadata["uid"]
            action = e.metadata["action"]
            if "logged in" in action:
                sessions.add(uid)
            elif "logged out" in action:
                sessions.discard(uid)
    return sessions

# --- Load ---

def load_metrics_to_db(db_path: str, error_summary: Dict[str, int], api_metrics: Dict[str, List[int]]) -> None:
    """Stores the processed metrics into the SQLite database using parameterized queries."""
    conn = sqlite3.connect(db_path)
    try:
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS errors (dt TEXT, message TEXT, count INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS api_metrics (dt TEXT, endpoint TEXT, avg_ms REAL)")
        
        now = datetime.datetime.now().isoformat()
        
        for msg, count in error_summary.items():
            c.execute("INSERT INTO errors VALUES (?, ?, ?)", (now, msg, count))
            
        for ep, times in api_metrics.items():
            avg = sum(times) / len(times) if times else 0
            c.execute("INSERT INTO api_metrics VALUES (?, ?, ?)", (now, ep, avg))
            
        conn.commit()
    finally:
        conn.close()

def generate_html_report(report_path: str, error_summary: Dict[str, int], api_metrics: Dict[str, List[int]], active_sessions_count: int) -> None:
    """Generates the HTML system report."""
    out = "<html>\n<head><title>System Report</title></head>\n<body>\n"
    
    out += "<h1>Error Summary</h1>\n<ul>\n"
    for err_msg, count in error_summary.items():
        out += f"<li><b>{err_msg}</b>: {count} occurrences</li>\n"
    out += "</ul>\n"
    
    out += "<h2>API Latency</h2>\n<table border='1'>\n"
    out += "<tr><th>Endpoint</th><th>Avg (ms)</th></tr>\n"
    for ep, times in api_metrics.items():
        avg = sum(times) / len(times) if times else 0
        out += f"<tr><td>{ep}</td><td>{round(avg, 1)}</td></tr>\n"
    out += "</table>\n"
    
    out += "<h2>Active Sessions</h2>\n"
    out += f"<p>{active_sessions_count} user(s) currently active</p>\n"
    out += "</body>\n</html>"
    
    with open(report_path, "w") as f:
        f.write(out)

# --- Main Orchestrator ---

def run_pipeline():
    """Orchestrates the ETL process for server logs."""
    config = Config()
    
    print(f"Connecting to {config.db_host}:{config.db_port} as {config.db_user}...")
    
    # Extract
    events = extract_logs(config.log_file)
    
    # Transform
    error_summary = transform_errors(events)
    api_metrics = transform_api_metrics(events)
    active_sessions = transform_active_sessions(events)
    
    # Load
    load_metrics_to_db(config.db_path, error_summary, api_metrics)
    generate_html_report("report.html", error_summary, api_metrics, len(active_sessions))
    
    print(f"Job finished at {datetime.datetime.now()}")

if __name__ == "__main__":
    # For demonstration/testing, ensure log file exists as in the original script
    log_file_path = os.environ.get("LOG_FILE", "server.log")
    if not os.path.exists(log_file_path):
        with open(log_file_path, "w") as f:
            f.write("2024-01-01 12:00:00 INFO User 42 logged in\n")
            f.write("2024-01-01 12:05:00 ERROR Database timeout\n")
            f.write("2024-01-01 12:05:05 ERROR Database timeout\n")
            f.write("2024-01-01 12:08:00 INFO API /users/profile took 250ms\n")
            f.write("2024-01-01 12:09:00 WARN Memory usage at 87%\n")
            f.write("2024-01-01 12:10:00 INFO User 42 logged out\n")
            
    run_pipeline()
