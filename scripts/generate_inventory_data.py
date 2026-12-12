
import csv
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "data" / "generated" / "inventory"

STATUSES = ["IN_STOCK", "LOW_STOCK", "OUT_OF_STOCK", "RESERVED"]


def generate_inventory(start_product, count):
    records = []

    for product_id in range(start_product, start_product + count):
        for warehouse_id in range(1, 4):
            if len(records) >= count:
                break

            available = random.randint(0, 1000)
            reserved = random.randint(0, min(available, 200))

            if available == 0:
                status = "OUT_OF_STOCK"
            elif available < 100:
                status = "LOW_STOCK"
            else:
                status = random.choice(["IN_STOCK", "RESERVED"])

            records.append({
                "product_id": product_id,
                "warehouse_id": warehouse_id,
                "available_quantity": available,
                "reserved_quantity": reserved,
                "inventory_status": status
            })

    return records


def write_sql(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        file.write("USE retail_source_db;\nGO\n\n")
        file.write(
            "INSERT INTO dbo.inventory "
            "(product_id, warehouse_id, available_quantity, "
            "reserved_quantity, inventory_status)\nVALUES\n"
        )

        values = []

        for row in records:
            values.append(
                f"({row['product_id']}, "
                f"{row['warehouse_id']}, "
                f"{row['available_quantity']}, "
                f"{row['reserved_quantity']}, "
                f"'{row['inventory_status']}')"
            )

        file.write(",\n".join(values) + ";\nGO\n")

    print(f"Created {filename}: {len(records)} records")


def write_csv(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Created {filename}: {len(records)} records")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    initial = generate_inventory(5001, 600)
    incremental = generate_inventory(6001, 100)

    # Reuse existing product/warehouse combinations.
    duplicates = initial[:30]

    invalid = [
        {
            "product_id": 900001 + i,
            "warehouse_id": 1,
            "available_quantity": -100,
            "reserved_quantity": 0,
            "inventory_status": "IN_STOCK"
        }
        for i in range(20)
    ]

    write_sql("inventory_initial.sql", initial)
    write_sql("inventory_incremental.sql", incremental)

    write_csv("inventory_duplicates.csv", duplicates)
    write_csv("inventory_invalid.csv", invalid)

    print("\nInventory data generation completed.")


if __name__ == "__main__":
    main()
