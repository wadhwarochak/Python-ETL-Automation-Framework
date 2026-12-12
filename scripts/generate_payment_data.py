
import csv
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "data" / "generated" / "payments"

METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Wallet"]
STATUSES = ["SUCCESS", "SUCCESS", "SUCCESS", "PENDING", "FAILED"]


def generate_payments(start, count):
    records = []

    for number in range(start, start + count):
        records.append({
            "order_id": 10000 + number,
            "payment_amount": round(random.uniform(100, 25000), 2),
            "payment_method": random.choice(METHODS),
            "payment_status": random.choice(STATUSES),
            "payment_reference": f"PAY-2026-{number:06d}"
        })

    return records


def write_csv(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Created {filename}: {len(records)} records")


def write_sql(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        file.write("USE retail_source_db;\n\n")
        file.write(
            "INSERT INTO payments "
            "(order_id, payment_amount, payment_method, "
            "payment_status, payment_reference)\nVALUES\n"
        )

        values = []

        for row in records:
            values.append(
                f"({row['order_id']}, "
                f"{row['payment_amount']:.2f}, "
                f"'{row['payment_method']}', "
                f"'{row['payment_status']}', "
                f"'{row['payment_reference']}')"
            )

        file.write(",\n".join(values) + ";\n")

    print(f"Created {filename}: {len(records)} INSERT records")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    initial = generate_payments(1, 2000)
    incremental = generate_payments(2001, 200)

    # Reuse existing references to test duplicate detection.
    duplicates = initial[:50]

    # Keep invalid records outside the database.
    invalid = [
        {
            "order_id": 30001,
            "payment_amount": -500.00,
            "payment_method": "UPI",
            "payment_status": "SUCCESS",
            "payment_reference": "INVALID-001"
        },
        {
            "order_id": 30002,
            "payment_amount": 1000.00,
            "payment_method": "UNKNOWN",
            "payment_status": "SUCCESS",
            "payment_reference": "INVALID-002"
        },
        {
            "order_id": 30003,
            "payment_amount": 1500.00,
            "payment_method": "UPI",
            "payment_status": "UNKNOWN",
            "payment_reference": "INVALID-003"
        }
    ]

    # Add more invalid records for testing.
    for number in range(4, 21):
        invalid.append({
            "order_id": 30000 + number,
            "payment_amount": -number * 100.00,
            "payment_method": "UPI",
            "payment_status": "SUCCESS",
            "payment_reference": f"INVALID-{number:03d}"
        })

    write_sql("payments_initial.sql", initial)
    write_sql("payments_incremental.sql", incremental)

    write_csv("payments_duplicates.csv", duplicates)
    write_csv("payments_invalid.csv", invalid)

    print("\nPayment data generation completed.")


if __name__ == "__main__":
    main()
