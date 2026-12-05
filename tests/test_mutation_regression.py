from bookstore.orders import Bookstore


def test_non_premium_order_with_coupon():
    shop = Bookstore({"PYTHON": 10})

    total = shop.place(
        order_id="ORD-M06",
        sku="PYTHON",
        quantity=3,
        unit_price=2000,
        premium=False,
        coupon=True,
        express=False
    )

    assert total == 6700
    assert shop.orders["ORD-M06"]["total"] == 6700
    assert shop.orders["ORD-M06"]["status"] == "PLACED"
    assert shop.stock["PYTHON"] == 7