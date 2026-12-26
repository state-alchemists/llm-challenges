from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class Entry:
    account: str
    amount_cents: int
    memo: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
