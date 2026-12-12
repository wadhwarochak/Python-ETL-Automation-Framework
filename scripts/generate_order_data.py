
import copy
import json
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "data" / "generated" / "orders"

PRODUCT_FILE = (
    ROOT / "data" / "generated" / "products" / "products_initial.json"
)

DISCOUNTS = [0, 5, 10, 15, 20]


def load_products():
    if not PRODUCT_FILE.exists():
        raise FileNotFoundError(
            f"Product file not found: {PRODUCT_FILE}"
        )

    with PRODUCT_FILE.open(encoding="utf-8") as file:
        products = json.load(file)

    if not products:
        raise ValueError("Product catalog is empty.")

    return products


def generate_order(order_id, catalog):
    line_count = random.randint(1, 3)
    selected_products = random.sample(catalog, line_count)

    items = []

    for line_number, product in enumerate(selected_products, start=1):
        quantity = random.randint(1, 5)
        unit_price = round(float(product["price"]), 2)

        total_amount = round(quantity * unit_price, 2)
        discount = random.choice(DISCOUNTS)
        discounted_total = round(
            total_amount * (1 - discount / 100), 2
        )

        items.append({
            "line_number": line_number,
            "product_id": product["product_id"],
            "product_title": product["product_title"],
            "quantity": quantity,
            "unit_price": unit_price,
            "total_amount": total_amount,
            "discount_percentage": discount,
            "discounted_total": discounted_total
        })

    return {
        "order_id": order_id,
        "user_id": random.randint(1, 500),
        "total_amount": round(
            sum(item["total_amount"] for item in items), 2
        ),
        "discounted_total": round(
            sum(item["discounted_total"] for item in items), 2
        ),
        "total_products": len(items),
        "total_quantity": sum(item["quantity"] for item in items),
        "products": items
    }


def write_json(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    print(f"Created {filename}: {len(records)} orders")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    catalog = load_products()

    # Initial orders align with the initial payment order IDs.
    initial = [
        generate_order(order_id, catalog)
        for order_id in range(10001, 12001)
    ]

    # Incremental orders align with the first 200 incremental payments.
    incremental = [
        generate_order(order_id, catalog)
        for order_id in range(12001, 12201)
    ]

    # Reuse existing order IDs for duplicate testing.
    duplicates = copy.deepcopy(initial[:30])

    # Create deliberately invalid API payloads.
    invalid = []

    for number in range(20):
        order = copy.deepcopy(initial[number])
        order["order_id"] = 900001 + number

        item = order["products"][0]
        test_type = number % 5

        if test_type == 0:
            order["products"] = []
            order["total_products"] = 0
            order["total_quantity"] = 0
            order["total_amount"] = 0
            order["discounted_total"] = 0

        elif test_type == 1:
            item["quantity"] = 0

        elif test_type == 2:
            item["quantity"] = -1

        elif test_type == 3:
            item["unit_price"] = -100.00

        elif test_type == 4:
            item["discount_percentage"] = 150.00

        invalid.append(order)

    write_json("orders_initial.json", initial)
    write_json("orders_incremental.json", incremental)
    write_json("orders_duplicates.json", duplicates)
    write_json("orders_invalid.json", invalid)

    total_items = sum(
        len(order["products"]) for order in initial
    )

    print("\nOrder data generation completed.")
    print(f"Initial orders: {len(initial)}")
    print(f"Initial order items: {total_items}")
    print(f"Incremental orders: {len(incremental)}")
    print(f"Duplicate orders: {len(duplicates)}")
    print(f"Invalid orders: {len(invalid)}")


if __name__ == "__main__":
    main()
