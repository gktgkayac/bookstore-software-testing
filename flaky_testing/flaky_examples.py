BEFORE_FIX = '''
from bookstore.orders import Bookstore


shared_shop = Bookstore({"PYTHON": 10})


def test_place_order():
    shared_shop.place("ORD-1", "PYTHON", 3, 2000)
    assert shared_shop.stock["PYTHON"] == 7


def test_initial_stock():
    assert shared_shop.stock["PYTHON"] == 10
'''


AFTER_FIX = '''
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({"PYTHON": 10})


def test_place_order(shop):
    shop.place("ORD-1", "PYTHON", 3, 2000)
    assert shop.stock["PYTHON"] == 7


def test_initial_stock(shop):
    assert shop.stock["PYTHON"] == 10
'''