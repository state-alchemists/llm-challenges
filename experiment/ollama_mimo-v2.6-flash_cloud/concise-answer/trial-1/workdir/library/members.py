from dataclasses import dataclass


@dataclass
class Member:
    member_id: str
    name: str
    tier: str = "standard"

    def is_premium(self) -> bool:
        return self.tier == "premium"
