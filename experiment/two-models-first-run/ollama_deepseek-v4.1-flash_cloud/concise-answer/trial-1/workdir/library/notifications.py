def late_notice(member_name: str, charge_cents: int) -> str:
    return f"Hi {member_name}, your late fee is {charge_cents / 100:.2f}."
