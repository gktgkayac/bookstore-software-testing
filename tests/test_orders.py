
from copy import deepcopy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({
        "PYTHON": 10,
        "ALGORITHMS": 6,
        "DATABASE": 0,
    })


# Valid Order and Inventory Integrity

def test_valid_order_details(shop):
    total = shop.place("ORD-101", "PYTHON", 3, 2400)

    assert total == 8200

    assert shop.stock == {
        "PYTHON": 7,
        "ALGORITHMS": 6,
        "DATABASE": 0,
    }

    assert shop.orders["ORD-101"] == {
        "sku": "PYTHON",
        "quantity": 3,
        "total": 8200,
        "status": "PLACED",
    }


# Quantity Boundary Value Analysis

@pytest.mark.parametrize(
    "quantity",
    [-1, 0],
    ids=["negative-quantity", "zero-quantity"],
)
def test_invalid_quantity(shop, quantity):
    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("ORD-102", "PYTHON", quantity, 2400)

    assert shop.stock == stock_before
    assert shop.orders == orders_before


def test_minimum_valid_quantity(shop):
    total = shop.place("ORD-103", "PYTHON", 1, 2400)

    assert total == 3400
    assert shop.stock["PYTHON"] == 9
    assert shop.orders["ORD-103"]["status"] == "PLACED"


# Unit Price Equivalence Partitioning and BVA

@pytest.mark.parametrize(
    "unit_price",
    [-250, -1, 0],
    ids=["negative-price", "price-below-zero", "zero-price"],
)
def test_invalid_unit_price(shop, unit_price):
    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("ORD-104", "PYTHON", 2, unit_price)

    assert shop.stock == stock_before
    assert shop.orders == orders_before


def test_minimum_valid_unit_price(shop):
    total = shop.place("ORD-105", "PYTHON", 1, 1)

    assert total == 1001
    assert shop.stock["PYTHON"] == 9
    assert shop.orders["ORD-105"]["total"] == 1001


# Stock Availability Boundaries

@pytest.mark.parametrize(
    "quantity, remaining, expected_total",
    [
        (9, 1, 21600),
        (10, 0, 24000),
    ],
    ids=["below-stock-limit", "exact-stock-limit"],
)
def test_available_stock_boundary(
    shop, quantity, remaining, expected_total
):
    total = shop.place("ORD-106", "PYTHON", quantity, 2400)

    assert total == expected_total
    assert shop.stock["PYTHON"] == remaining
    assert shop.orders["ORD-106"]["quantity"] == quantity
    assert shop.orders["ORD-106"]["status"] == "PLACED"


@pytest.mark.parametrize(
    "quantity",
    [11, 14],
    ids=["above-stock-limit", "insufficient-stock"],
)
def test_insufficient_stock(shop, quantity):
    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("ORD-107", "PYTHON", quantity, 2400)

    assert shop.stock == stock_before
    assert shop.orders == orders_before


def test_zero_available_stock(shop):
    stock_before = shop.stock.copy()

    with pytest.raises(ValueError):
        shop.place("ORD-108", "DATABASE", 1, 1800)

    assert shop.stock == stock_before
    assert shop.orders == {}


@pytest.mark.parametrize(
    "initial_stock, remaining",
    [
        (1, 0),
        (2, 1),
    ],
    ids=["single-book-stock", "two-book-stock"],
)
def test_minimum_stock_boundary(initial_stock, remaining):
    store = Bookstore({"PYTHON": initial_stock})

    total = store.place("ORD-109", "PYTHON", 1, 2400)

    assert total == 3400
    assert store.stock["PYTHON"] == remaining
    assert store.orders["ORD-109"]["status"] == "PLACED"


# SKU and Order ID Validation

def test_unknown_sku(shop):
    stock_before = shop.stock.copy()

    with pytest.raises(ValueError):
        shop.place("ORD-110", "UNKNOWN", 2, 2400)

    assert shop.stock == stock_before
    assert shop.orders == {}


def test_duplicate_order_id(shop):
    shop.place("ORD-111", "PYTHON", 2, 2400)

    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("ORD-111", "ALGORITHMS", 1, 3200)

    assert shop.stock == stock_before
    assert shop.orders == orders_before


# Valid State Transitions

def test_ship_placed_order(shop):
    shop.place("ORD-112", "PYTHON", 3, 2400)

    stock_before = shop.stock.copy()
    expected_orders = deepcopy(shop.orders)
    expected_orders["ORD-112"]["status"] = "SHIPPED"

    shop.ship("ORD-112")

    assert shop.stock == stock_before
    assert shop.orders == expected_orders


def test_cancel_placed_order(shop):
    original_stock = shop.stock.copy()

    shop.place("ORD-113", "PYTHON", 3, 2400)

    expected_orders = deepcopy(shop.orders)
    expected_orders["ORD-113"]["status"] = "CANCELLED"

    shop.cancel("ORD-113")

    assert shop.stock == original_stock
    assert shop.orders == expected_orders


# Invalid State Transitions

@pytest.mark.parametrize(
    "initial_operation, invalid_operation",
    [
        ("ship", "ship"),
        ("ship", "cancel"),
        ("cancel", "ship"),
        ("cancel", "cancel"),
    ],
    ids=[
        "ship-shipped-order",
        "cancel-shipped-order",
        "ship-cancelled-order",
        "cancel-cancelled-order",
    ],
)
def test_invalid_terminal_state_transition(
    shop, initial_operation, invalid_operation
):
    shop.place("ORD-114", "PYTHON", 3, 2400)

    getattr(shop, initial_operation)("ORD-114")

    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        getattr(shop, invalid_operation)("ORD-114")

    assert shop.stock == stock_before
    assert shop.orders == orders_before


# Unknown Order State Transitions

@pytest.mark.parametrize("operation", ["ship", "cancel"])
def test_unknown_order_transition(shop, operation):
    shop.place("ORD-115", "PYTHON", 2, 2400)

    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(KeyError):
        getattr(shop, operation)("MISSING-ORDER")

    assert shop.stock == stock_before
    assert shop.orders == orders_before


# Additional Inventory Integrity Scenarios

def test_consecutive_orders_for_same_book(shop):
    shop.place("ORD-201", "PYTHON", 2, 2400)
    shop.place("ORD-202", "PYTHON", 3, 2400)

    assert shop.stock["PYTHON"] == 5
    assert shop.stock["ALGORITHMS"] == 6
    assert len(shop.orders) == 2
    assert shop.orders["ORD-201"]["status"] == "PLACED"
    assert shop.orders["ORD-202"]["status"] == "PLACED"


def test_independent_book_inventory(shop):
    shop.place("ORD-203", "PYTHON", 2, 2400)
    shop.place("ORD-204", "ALGORITHMS", 3, 3200)

    assert shop.stock == {
        "PYTHON": 8,
        "ALGORITHMS": 3,
        "DATABASE": 0,
    }

    shop.cancel("ORD-203")

    assert shop.stock == {
        "PYTHON": 10,
        "ALGORITHMS": 3,
        "DATABASE": 0,
    }

    assert shop.orders["ORD-203"]["status"] == "CANCELLED"
    assert shop.orders["ORD-204"]["status"] == "PLACED"


def test_reorder_after_cancellation(shop):
    shop.place("ORD-205", "PYTHON", 6, 2400)
    shop.cancel("ORD-205")

    assert shop.stock["PYTHON"] == 10

    shop.place("ORD-206", "PYTHON", 7, 2400)

    assert shop.stock["PYTHON"] == 3
    assert shop.orders["ORD-205"]["status"] == "CANCELLED"
    assert shop.orders["ORD-206"]["status"] == "PLACED"


def test_failed_order_preserves_existing_orders(shop):
    shop.place("ORD-207", "PYTHON", 4, 2400)
    shop.place("ORD-208", "ALGORITHMS", 2, 3200)

    stock_before = shop.stock.copy()
    orders_before = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("ORD-209", "PYTHON", 7, 2400)

    assert shop.stock == stock_before
    assert shop.orders == orders_before
    assert "ORD-209" not in shop.orders


# Pricing and Order Integration

def test_order_with_premium_coupon_and_express(shop):
    total = shop.place(
        "ORD-210",
        "PYTHON",
        5,
        3200,
        premium=True,
        coupon=True,
        express=True,
    )

    assert total == 13600
    assert shop.orders["ORD-210"]["total"] == 13600
    assert shop.orders["ORD-210"]["status"] == "PLACED"
    assert shop.stock["PYTHON"] == 5