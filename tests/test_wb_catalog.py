from marketplace.wb_catalog import parse_products

# a trimmed-down sample of what the WB search API returns
SAMPLE = {
    "products": [
        {"id": 1, "name": "Подушка", "brand": "Askona", "reviewRating": 4.8,
         "feedbacks": 100, "supplier": "ASKONA",
         "sizes": [{"price": {"product": 159400, "total": 159400}}]},
        {"id": 2, "name": "Одеяло", "brand": "Askona", "feedbacks": 0,
         "sizes": [{"price": {"total": 200000}}]},
    ]
}


def test_parse_basic():
    products = parse_products(SAMPLE)
    assert len(products) == 2
    assert products[0].id == 1
    assert products[0].price == 1594.0        # kopecks -> rubles
    assert products[0].rating == 4.8
    assert products[1].price == 2000.0
    assert products[1].feedbacks == 0


def test_parse_empty():
    assert parse_products({"products": []}) == []
    assert parse_products({}) == []
