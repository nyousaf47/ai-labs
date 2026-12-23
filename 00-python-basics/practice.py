"""T00 syntax practice: lists, dicts, tuples, if, loops, comprehensions, functions."""

# --- Task 1: lists ---
# Python lists are JS arrays. Negative indexes count from the end.
prices = [12.5, 3.0, 8.75, 20.0]
prices.append(5.5)
print(prices[0])
print(prices[-1])
print(len(prices))

# --- Task 2: dicts ---
# Python dicts are JS objects. Read keys with ["key"]; .get() returns None for a missing key.
product = {"name": "pen", "price": 2.5, "in_stock": True}
print(product["name"])
product["price"] = 3.0
product["color"] = "blue"
print(product)
print(product.get("size"))

# --- Task 3: tuples ---
# A tuple is a list that cannot change. Round brackets. Unpack it into names in one line.
# point[0] = 5 would raise a TypeError.
point = (10, 20)
print(point[0])
x, y = point
print(x, y)

lowest, highest = min(prices), max(prices)
print(lowest, highest)

# --- Task 4: if / elif / else ---
# == compares values, and elif means "else if". Blocks use a colon and an indent.
stock: int = 50

if stock == 0:
    print("Out of stock")
elif stock < 10:
    print("Low stock")
else:
    print("In stock")

# --- Task 5: loops ---
# for loops over lists, enumerate(), dict items and range(). The end of range() is not included.
# while repeats until the condition is false. Lines that are not indented run after the loop.
for p in prices:
    print(p)

for i, item in enumerate(prices):
    print(i, item)

for key, value in product.items():
    print(key, value)

for i in range(1, 6):
    print(i)

count = 3
while count > 0:
    print(count)
    count -= 1
print("Go")

# --- Task 6: comprehensions ---
# One-line loops that build a new list, like map() and filter() in JS.
# Read as: [keep  for each item in list  if condition]
cheap = [p for p in prices if p < 10]
print(cheap)

expensive = [p for p in prices if p > 10]
print(expensive)

with_tax = [p * 1.1 for p in prices]
print(with_tax)

items = [{"name": "Pen", "price": 2.5}, {"name": "Book", "price": 12.0}]
names = [item["name"] for item in items]
print(names)

expensive_names = [item["name"] for item in items if item["price"] > 10]
print(expensive_names)


# --- Task 7: functions ---
# def, type hints, a docstring, a default value and return. Call with keyword arguments by name.
def add_tax(price: float) -> float:
    """Return the price with 10% tax, rounded to 2 places."""
    return round(price * 1.1, 2)


def label(name: str, in_stock: bool = True) -> str:
    """Return whether the product is available or sold out."""
    if in_stock:
        return f"{name}: available"
    return f"{name}: sold out"


print(add_tax(10))
print(label("Pen"))
print(label("Book", in_stock=False))
