from dataclasses import dataclass

TAX_RATE = 0.10
LOYALTY_RATE = 0.05


@dataclass
class Line:
    price: float
    qty: int


@dataclass
class Customer:
    name: str
    loyalty: bool = False


def loyalty_discount(customer: Customer, subtotal: float) -> float:
    return subtotal * LOYALTY_RATE if customer.loyalty else 0.0


def invoice_total(lines: list[Line], customer: Customer) -> float:
    subtotal = sum(line.price * line.qty for line in lines)
    discount = loyalty_discount(customer, subtotal)
    taxable_amount = subtotal - discount
    tax = taxable_amount * TAX_RATE
    return round(taxable_amount + tax, 2)
