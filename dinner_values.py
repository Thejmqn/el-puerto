"""Run with Python 3 to print the comparison and produce dinner_values.csv."""
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

# All prices are in cents. Set either missing price to its value to include
# that dinner in the ranking. Use 0 if the item is included free of charge.
DINNER = 1400
PRICES = {
    "enchilada": 255, "chicken enchilada": 255, "hard taco": 250,
    "rice": 350, "beans": 350, "chile relleno": 399, "chalupa": 425,
    "burrito": 450, "cheese burrito": 450, "tamal": 399, "tostada": 475,
    "chicken quesadilla": 425, "chile con queso with beef": None,
    "lettuce, tomatoes and sour cream": None,
}
# The single price for burritos is cheaper than the printed pair price.
BUNDLES = {"chicken enchilada": (3, 750)}
MENU = {
    1: "enchilada/enchilada/hard taco/rice",
    2: "enchilada/chalupa/hard taco",
    3: "enchilada/chile relleno/hard taco",
    4: "enchilada/hard taco/hard taco/chile con queso with beef",
    5: "enchilada/enchilada/rice/beans",
    6: "enchilada/hard taco/rice/beans",
    7: "hard taco/hard taco/rice/beans",
    8: "enchilada/tamal/rice/beans",
    9: "burrito/enchilada/hard taco",
    10: "enchilada/chile relleno/rice/beans",
    11: "burrito/chicken quesadilla/rice",
    12: "burrito/chile relleno/chalupa",
    13: "cheese burrito/enchilada/rice",
    14: "chalupa/chile relleno/chicken quesadilla",
    15: "burrito/chile relleno/tamal",
    16: "burrito/enchilada/rice/beans",
    17: "enchilada/chalupa/chile relleno",
    18: "enchilada/chalupa/burrito",
    19: "burrito/chalupa/hard taco",
    20: "chile relleno/enchilada/hard taco/rice/beans",
    21: "burrito/chile relleno/hard taco",
    22: "burrito/hard taco/rice/beans",
    23: "burrito/burrito/beans",
    24: "burrito/enchilada/chile relleno",
    25: "cheese burrito/chalupa/hard taco",
    26: "burrito/chile relleno/rice/beans",
    27: "burrito/burrito/hard taco/rice",
    28: "tostada/enchilada/hard taco/rice",
    29: "enchilada/enchilada/hard taco/rice/beans",
    30: "burrito/chile relleno/chile relleno",
    31: "chicken enchilada/chicken enchilada/chicken enchilada/rice/lettuce, tomatoes and sour cream",
}


def dollars(cents):
    return f"{Decimal(cents) / 100:.2f}"


def calculate():
    results = []
    for number, items in MENU.items():
        subtotal, detail, missing = 0, [], []
        for name, qty in Counter(items.split("/")).items():
            unit = PRICES[name]
            if unit is None:
                missing.append(name)
                continue
            size, price = BUNDLES.get(name, (1, unit))
            groups, singles = divmod(qty, size)
            cost = groups * min(price, size * unit) + singles * unit
            subtotal += cost
            detail.append(f"{qty} x {name} (${dollars(cost)})")
        results.append((number, subtotal, " + ".join(detail), ", ".join(missing)))

    results.sort(key=lambda r: (bool(r[3]), -r[1], r[0]))
    previous = None
    for position, (number, subtotal, detail, missing) in enumerate(results, 1):
        if subtotal != previous:
            rank = position
            previous = subtotal
        yield {
            "Rank": "" if missing else rank,
            "Combo": number,
            "Combo USD": dollars(DINNER),
            "A la carte USD": "" if missing else dollars(subtotal),
            "Savings with combo USD": "" if missing else dollars(subtotal - DINNER),
            "Priced items USD": dollars(subtotal),
            "Price breakdown": detail,
            "Unpriced item": missing,
            "Missing price to break even USD": dollars(DINNER - subtotal) if missing else "",
        }


if __name__ == "__main__":
    rows = list(calculate())
    output = Path(__file__).with_suffix(".csv")
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        value = row["Savings with combo USD"]
        note = f"savings {value}" if value else "unpriced " + row["Unpriced item"]
        print(f'{row["Rank"]!s:>2}  #{row["Combo"]:>2}  {row["Priced items USD"]:>5}  {note}')
