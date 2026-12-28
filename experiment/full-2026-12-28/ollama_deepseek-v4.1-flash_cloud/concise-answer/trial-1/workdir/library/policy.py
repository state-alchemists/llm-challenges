GRACE_DAYS = 2
PREMIUM_DISCOUNT = 0.5
MAX_CHARGE_CENTS = 2000


def renewal_limit(member_tier: str) -> int:
    return 5 if member_tier == "premium" else 2


def overdue_charge(days_late: int, fee_per_day_cents: int, premium: bool) -> int:
    billable = max(0, days_late - GRACE_DAYS)
    charge = billable * fee_per_day_cents
    if premium:
        charge = int(charge * PREMIUM_DISCOUNT)
    return min(charge, MAX_CHARGE_CENTS)
