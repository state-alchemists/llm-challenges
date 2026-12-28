from orders.text.slug import slugify


def test_ascii_title():
    assert slugify("Blue Denim Jacket") == "blue-denim-jacket"


def test_punctuation_is_dropped():
    assert slugify("Tea & Coffee, 2kg!") == "tea-coffee-2kg"


def test_accents_become_plain_letters():
    assert slugify("Crème Brûlée") == "creme-brulee"
