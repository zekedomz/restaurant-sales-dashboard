"""Create made-up sales data for a fictional hot pot restaurant.

Nothing here comes from a real business. A fixed random seed means the
same numbers come out every time.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2027)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

# item_id, name, category, price, cost to make
MENU = [
    (1, "Classic Bone Broth", "Broth", 6.50, 1.60),
    (2, "Spicy Mala Broth", "Broth", 7.50, 2.10),
    (3, "Tomato Broth", "Broth", 7.00, 1.70),
    (4, "Sliced Ribeye", "Meat", 14.00, 6.90),
    (5, "Pork Belly", "Meat", 11.00, 4.10),
    (6, "Lamb Shoulder", "Meat", 13.50, 6.60),
    (7, "Shrimp Plate", "Seafood", 13.00, 6.20),
    (8, "Fish Balls", "Seafood", 7.50, 2.30),
    (9, "Vegetable Platter", "Vegetable", 9.00, 2.40),
    (10, "Mushroom Trio", "Vegetable", 8.50, 2.60),
    (11, "Udon Noodles", "Side", 4.50, 0.80),
    (12, "Fried Rice", "Side", 8.00, 1.90),
    (13, "Milk Tea", "Drink", 5.50, 1.10),
    (14, "Draft Beer", "Drink", 6.50, 1.70),
    (15, "House Cocktail", "Drink", 12.00, 3.00),
]
POPULARITY = {4: 9, 5: 7, 6: 4, 7: 5, 8: 5, 9: 6, 10: 5, 11: 7, 12: 4}
DRINKS = {13: 6, 14: 4, 15: 3}

# Average orders per open day (Mon..Sun) and share of orders by hour
ORDERS_PER_DAY = [26, 24, 28, 32, 52, 64, 50]
HOUR_WEIGHT = {11: 4, 12: 8, 13: 7, 14: 3, 15: 2, 16: 3,
               17: 9, 18: 15, 19: 18, 20: 15, 21: 9}
# Servers scheduled per hour. Deliberately flat, so the analysis has
# something to find.
STAFF_WEEKDAY = {h: (4 if h < 17 else 5) for h in HOUR_WEIGHT}
STAFF_WEEKEND = {h: (6 if h < 17 else 7) for h in HOUR_WEIGHT}

START, END = date(2026, 1, 1), date(2026, 6, 30)


def pick(weights):
    return random.choices(list(weights), list(weights.values()))[0]


def main():
    orders, items, staffing = [], [], []
    order_id = 0
    day = START
    while day <= END:
        weekend = day.weekday() >= 4  # Friday to Sunday
        staff = STAFF_WEEKEND if weekend else STAFF_WEEKDAY
        staffing += [(day.isoformat(), h, n) for h, n in staff.items()]

        base = ORDERS_PER_DAY[day.weekday()]
        base *= {1: 1.10, 2: 1.12, 3: 1.0, 4: 0.96, 5: 0.90, 6: 0.86}[day.month]
        for _ in range(max(5, round(random.gauss(base, base * 0.12)))):
            order_id += 1
            hour = pick(HOUR_WEIGHT)
            party = random.choices([1, 2, 3, 4, 5, 6, 8], [6, 34, 20, 22, 8, 7, 3])[0]
            orders.append((order_id, day.isoformat(), hour, party))
            basket = {}
            for _ in range(party):
                choices = [random.choices([1, 2, 3], [4, 5, 3])[0]]
                choices += [pick(POPULARITY) for _ in range(random.choice([1, 2, 2, 3]))]
                if random.random() < (0.62 if hour >= 17 else 0.45):
                    choices.append(pick(DRINKS))
                for item in choices:
                    basket[item] = basket.get(item, 0) + 1
            items += [(order_id, i, q) for i, q in sorted(basket.items())]
        day += timedelta(days=1)

    for name, header, rows in [
        ("menu_items", ["item_id", "item_name", "category", "price", "unit_cost"], MENU),
        ("orders", ["order_id", "order_date", "order_hour", "party_size"], orders),
        ("order_items", ["order_id", "item_id", "quantity"], items),
        ("staffing", ["work_date", "work_hour", "servers"], staffing),
    ]:
        with open(OUT / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        print(f"{name}: {len(rows):,} rows")


if __name__ == "__main__":
    main()
