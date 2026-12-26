import os

MAX_PAGE_SIZE = int(os.environ.get("LEDGER_MAX_PAGE_SIZE", "100"))
STORAGE_PATH = os.environ.get("LEDGER_STORAGE_PATH", "ledger.jsonl")
