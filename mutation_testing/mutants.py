MUTANTS = [
    {
        "id": "M01",
        "file": "pricing.py",
        "operator": "Relational",
        "description": "Premium discount boundary",
        "original": "subtotal >= 10000",
        "mutated": "subtotal > 10000"
    },
    {
        "id": "M02",
        "file": "orders.py",
        "operator": "Relational",
        "description": "Stock quantity boundary",
        "original": "quantity > self.stock[sku]",
        "mutated": "quantity >= self.stock[sku]"
    },
    {
        "id": "M03",
        "file": "pricing.py",
        "operator": "Arithmetic",
        "description": "Discount calculation",
        "original": "subtotal - discount",
        "mutated": "subtotal + discount"
    },
    {
        "id": "M04",
        "file": "orders.py",
        "operator": "Arithmetic",
        "description": "Inventory update",
        "original": "self.stock[sku] -= quantity",
        "mutated": "self.stock[sku] += quantity"
    },
    {
        "id": "M05",
        "file": "pricing.py",
        "operator": "Boolean",
        "description": "Premium discount condition",
        "original": "premium and subtotal >= 10000",
        "mutated": "premium or subtotal >= 10000"
    },
    {
        "id": "M06",
        "file": "orders.py",
        "operator": "Boolean",
        "description": "Coupon eligibility",
        "original": (
            "order_total(quantity * unit_price, "
            "premium, coupon, express)"
        ),
        "mutated": (
            "order_total(quantity * unit_price, "
            "premium, premium and coupon, express)"
        )
    },
    {
        "id": "M07",
        "file": "pricing.py",
        "operator": "Constant",
        "description": "Standard shipping fee",
        "original": "return 1000",
        "mutated": "return 1200"
    },
    {
        "id": "M08",
        "file": "pricing.py",
        "operator": "Constant",
        "description": "Premium shipping fee",
        "original": "return 500",
        "mutated": "return 750"
    }
]