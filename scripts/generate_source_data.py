
import csv
import json
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "generated"

CUSTOMER_CITIES = [
    ("Ambala", "India"),
    ("Chandigarh", "India"),
    ("Delhi", "India"),
    ("Mumbai", "India"),
    ("Bengaluru", "India"),
    ("Pune", "India"),
    ("Patiala", "India"),
    ("Mohali", "India"),
]

PRODUCT_CATEGORIES = [
    "Electronics", "Clothing", "Home",
    "Sports", "Books", "Accessories"
]

BRANDS = [
    "NovaTech", "UrbanStyle", "HomePlus",
    "FitPro", "AlphaGear", "PrimeStore"
]


def generate_customers(start_id, count):
    records = []

    for customer_id in range(start_id, start_id + count):
        city, country = random.choice(CUSTOMER_CITIES)

        records.append({
            "customer_id": customer_id,
            "customer_name": f"Customer {customer_id}",
            "email": f"customer{customer_id}@example.com",
            "phone": f"+91{random.randint(6000000000, 9999999999)}",
            "city": city,
            "country": country
        })

    return records


def generate_products(start_id, count):
    records = []

    for product_id in range(start_id, start_id + count):
        records.append({
            "product_id": product_id,
            "product_title": f"Product {product_id}",
            "category": random.choice(PRODUCT_CATEGORIES),
            "price": round(random.uniform(100, 50000), 2),
            "stock": random.randint(0, 1000),
            "brand": random.choice(BRANDS)
        })

    return records


def write_csv(filename, records):
    if not records:
        return

    path = DATA_DIR / "customers" / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Created {path.relative_to(ROOT)}: {len(records)} records")


def write_json(filename, records):
    path = DATA_DIR / "products" / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    print(f"Created {path.relative_to(ROOT)}: {len(records)} records")


def main():
    # Initial batches
    customers = generate_customers(1001, 1000)
    products = generate_products(5001, 300)

    # Incremental batches: entirely new business IDs
    new_customers = generate_customers(2001, 100)
    new_products = generate_products(6001, 50)

    # Duplicate test batches: reuse existing business IDs
    duplicate_customers = customers[:20]
    duplicate_products = products[:10]

    # Invalid test batches
    invalid_customers = [
        {
            "customer_id": 900001,
            "customer_name": "",
            "email": "invalid@example.com",
            "phone": "9876543210",
            "city": "Ambala",
            "country": "India"
        },
        {
            "customer_id": 900002,
            "customer_name": "Invalid Email Customer",
            "email": "not-an-email",
            "phone": "9876543210",
            "city": "Delhi",
            "country": "India"
        }
    ]

    invalid_products = [
        {
            "product_id": 900001,
            "product_title": "",
            "category": "Electronics",
            "price": 1000,
            "stock": 10,
            "brand": "NovaTech"
        },
        {
            "product_id": 900002,
            "product_title": "Negative Price Product",
            "category": "Electronics",
            "price": -500,
            "stock": 10,
            "brand": "NovaTech"
        },
        {
            "product_id": 900003,
            "product_title": "Negative Stock Product",
            "category": "Home",
            "price": 500,
            "stock": -10,
            "brand": "HomePlus"
        }
    ]

    # Write customer CSV files
    write_csv("customers_initial.csv", customers)
    write_csv("customers_incremental.csv", new_customers)
    write_csv("customers_duplicates.csv", duplicate_customers)
    write_csv("customers_invalid.csv", invalid_customers)

    # Write product JSON files
    write_json("products_initial.json", products)
    write_json("products_incremental.json", new_products)
    write_json("products_duplicates.json", duplicate_products)
    write_json("products_invalid.json", invalid_products)

    print("\nSource data generation completed.")


if __name__ == "__main__":
    main()
