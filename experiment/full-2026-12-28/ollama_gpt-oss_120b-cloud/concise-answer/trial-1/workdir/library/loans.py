from datetime import date

from library.catalog import fee_per_day
from library.members import Member
from library.policy import overdue_charge


def checkout(member: Member, book_id: str, due: date) -> dict:
    return {"member": member.member_id, "book": book_id, "due": due}


def return_book(loan: dict, member: Member, returned: date) -> dict:
    days_late = max(0, (returned - loan["due"]).days)
    charge = overdue_charge(days_late, fee_per_day(loan["book"]), member.is_premium())
    return {"loan": loan, "charge_cents": charge}
