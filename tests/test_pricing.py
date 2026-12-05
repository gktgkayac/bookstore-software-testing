
import pytest

from bookstore.pricing import discount_rate, shipping_fee, order_total


# Discount: Equivalence Partitioning and Decision Table

@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected",
    [
        (12400, True, True, 15),
        (12400, True, False, 15),
        (12400, False, True, 5),
        (12400, False, False, 0),
        (6400, True, True, 10),
        (6400, True, False, 10),
        (6400, False, True, 5),
        (6400, False, False, 0),
    ],
    ids=[
        "D-R1", "D-R2", "D-R3", "D-R4",
        "D-R5", "D-R6", "D-R7", "D-R8",
    ],
)
def test_discount_rules(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# Discount: Boundary Value Analysis

@pytest.mark.parametrize(
    "subtotal, expected",
    [
        (9999, 10),
        (10000, 15),
        (10001, 15),
    ],
)
def test_premium_discount_threshold(subtotal, expected):
    assert discount_rate(subtotal, True, False) == expected


# Shipping: Equivalence Partitioning and Decision Table

@pytest.mark.parametrize(
    "subtotal, premium, express, expected",
    [
        (18400, True, True, 0),
        (18400, True, False, 0),
        (18400, False, True, 0),
        (18400, False, False, 0),
        (8200, True, True, 500),
        (8200, True, False, 500),
        (8200, False, True, 1500),
        (8200, False, False, 1000),
    ],
    ids=[
        "S-R1", "S-R2", "S-R3", "S-R4",
        "S-R5", "S-R6", "S-R7", "S-R8",
    ],
)
def test_shipping_rules(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# Shipping: Boundary Value Analysis

@pytest.mark.parametrize(
    "subtotal, expected",
    [
        (14999, 1000),
        (15000, 0),
        (15001, 0),
    ],
)
def test_free_shipping_threshold(subtotal, expected):
    assert shipping_fee(subtotal, False, False) == expected


# Invalid Subtotal: Equivalence Partitioning and BVA

@pytest.mark.parametrize("subtotal", [-275, -1])
@pytest.mark.parametrize(
    "function, flags",
    [
        (discount_rate, (False, False)),
        (shipping_fee, (False, False)),
        (order_total, (False, False, False)),
    ],
    ids=["discount", "shipping", "total"],
)
def test_negative_subtotal(function, flags, subtotal):
    with pytest.raises(ValueError):
        function(subtotal, *flags)


# Minimum Valid Subtotal

@pytest.mark.parametrize("subtotal", [0, 1])
def test_minimum_valid_subtotal(subtotal):
    assert discount_rate(subtotal, False, False) == 0
    assert shipping_fee(subtotal, False, False) == 1000
    assert order_total(
        subtotal, False, False, False
    ) == subtotal + 1000


# Order Total Calculations

@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        (6400, False, False, False, 7400),
        (6400, True, True, False, 6260),
        (10000, True, False, False, 9000),
        (15000, True, False, True, 12750),
        (8200, False, True, True, 9290),
    ],
    ids=[
        "standard-order",
        "premium-with-coupon",
        "discount-threshold",
        "free-shipping-after-discount",
        "coupon-with-express",
    ],
)
def test_order_total(subtotal, premium, coupon, express, expected):
    assert order_total(
        subtotal, premium, coupon, express
    ) == expected


# Discount Rounding

@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        (137, False, True, False, 1131),
        (9999, True, False, False, 9500),
        (10007, True, True, True, 9006),
    ],
    ids=[
        "coupon-rounding",
        "premium-ten-percent-rounding",
        "premium-fifteen-percent-rounding",
    ],
)
def test_discount_rounding(
    subtotal, premium, coupon, express, expected
):
    assert order_total(
        subtotal, premium, coupon, express
    ) == expected