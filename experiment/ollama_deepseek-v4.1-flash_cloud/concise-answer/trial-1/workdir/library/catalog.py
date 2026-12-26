BOOKS = {
    "b1": {"title": "Dune", "fee_per_day": 25},
    "b2": {"title": "Emma", "fee_per_day": 10},
}


def fee_per_day(book_id: str) -> int:
    return BOOKS[book_id]["fee_per_day"]
