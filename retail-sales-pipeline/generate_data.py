"""Create small, deliberately messy CSV files in data/raw (made-up data)."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

RAW = Path(__file__).parent / "data" / "raw"
CITIES = ["Hyderabad", "Bengaluru", "Chennai", "Mumbai", "Delhi"]
PRODUCTS = [
    (1, "Notebook", "Stationery", 60), (2, "Pen Pack", "Stationery", 120),
    (3, "Desk Lamp", "Home", 899), (4, "Water Bottle", "Home", 349),
    (5, "Backpack", "Bags", 1499), (6, "Laptop Sleeve", "Bags", 699),
    (7, "Wireless Mouse", "Electronics", 799), (8, "Headphones", "Electronics", 1999),
]


def write(name, header, rows):
    with open(RAW / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"wrote {name}: {len(rows)} rows")


def main():
    rng = random.Random(42)  # fixed seed: everyone gets the same data
    RAW.mkdir(parents=True, exist_ok=True)

    customers = []
    for i in range(1, 51):
        city = rng.choice(CITIES)
        # Mess 1: city names with stray spaces and mixed upper/lower case
        city = rng.choice([city, city, city.upper(), f" {city.lower()} "])
        customers.append((i, f"Customer {i:02d}", city))

    orders = []
    for i in range(1, 501):
        day = date(2026, 1, 1) + timedelta(days=rng.randrange(180))
        # Mess 2: two date formats, YYYY-MM-DD and DD/MM/YYYY
        text = day.isoformat() if rng.random() < 0.8 else day.strftime("%d/%m/%Y")
        orders.append([i, rng.randint(1, 50), rng.randint(1, 8), rng.randint(1, 5), text])

    bad = rng.sample(range(500), 20)
    for i in bad[:10]:
        orders[i][1] = ""  # Mess 3: missing customer
    for i in bad[10:]:
        orders[i][3] = -1  # Mess 4: impossible quantity
    orders += [list(o) for o in rng.sample(orders, 15)]  # Mess 5: duplicates
    rng.shuffle(orders)

    write("customers.csv", ["customer_id", "customer_name", "city"], customers)
    write("products.csv", ["product_id", "product_name", "category", "unit_price"], PRODUCTS)
    write("orders.csv", ["order_id", "customer_id", "product_id", "quantity", "order_date"], orders)


if __name__ == "__main__":
    main()
