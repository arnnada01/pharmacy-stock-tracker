"""Pharmacy Stock Tracker: add, search, sell and remove medicines, with alerts."""
import csv
import math
from datetime import date, datetime

FILE_NAME = "medicines.csv"
FIELDS = ["name", "qty", "price", "expiry"]
LOW_STOCK = 10
EXPIRY_DAYS = 30
medicines = []  # each entry is one batch


def ask_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("This cannot be empty.")


def ask_number(prompt, kind):
    while True:
        try:
            value = kind(input(prompt))
            if value >= 0 and math.isfinite(value):
                return value
        except ValueError:
            pass
        print("Enter a number, 0 or more.")


def ask_date(prompt):
    while True:
        text = input(prompt).strip()
        try:
            return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Use YYYY-MM-DD, like 2027-03-15.")


def days_left(medicine):
    return (date.fromisoformat(medicine["expiry"]) - date.today()).days


def find(name):
    """All batches with this name, earliest expiry first."""
    matches = [m for m in medicines if m["name"].lower() == name.lower()]
    return sorted(matches, key=lambda m: m["expiry"])


def save_data():
    with open(FILE_NAME, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(medicines)


def load_data():
    try:
        with open(FILE_NAME, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                row["qty"] = int(row["qty"])
                row["price"] = float(row["price"])
                medicines.append(row)
    except FileNotFoundError:
        pass  # first run, no file yet


def show(batches):
    if not batches:
        print("Nothing found.")
        return
    print(f"{'Name':<20}{'Qty':>6}{'Price':>10}  Expiry")
    for m in batches:
        print(f"{m['name']:<20}{m['qty']:>6}{m['price']:>10.2f}  {m['expiry']}")


def add_medicine():
    medicines.append({
        "name": ask_text("Medicine name: "),
        "qty": ask_number("Quantity: ", int),
        "price": ask_number("Price per unit (₹): ", float),
        "expiry": ask_date("Expiry (YYYY-MM-DD): "),
    })
    save_data()
    print("Medicine added.")


def view_medicines():
    show(medicines)


def search_medicine():
    word = ask_text("Search name: ").lower()
    show([m for m in medicines if word in m["name"].lower()])


def sell_medicine():
    batches = find(ask_text("Medicine to sell: "))
    if not batches:
        print("Medicine not found.")
        return

    usable = [m for m in batches if days_left(m) >= 0]
    available = sum(m["qty"] for m in usable)
    if available == 0:
        print("No unexpired stock. Cannot sell.")
        return

    qty = ask_number("Quantity to sell: ", int)
    if qty == 0:
        print("Nothing sold.")
        return
    if qty > available:
        print("Not enough stock. Available:", available)
        return

    remaining, total = qty, 0
    for m in usable:  # sell the batch that expires first
        taken = min(remaining, m["qty"])
        m["qty"] -= taken
        total += taken * m["price"]
        remaining -= taken

    save_data()
    print(f"Total: ₹{total:.2f}")
    print("Stock left:", available - qty)


def remove_expired():
    expired = [m for m in medicines if days_left(m) < 0]
    if not expired:
        print("No expired medicines.")
        return
    show(expired)
    if input("Remove these? (y/n): ").strip().lower() == "y":
        for m in expired:
            medicines.remove(m)
        save_data()
        print("Removed.")


def show_alerts():
    found = False
    for name in sorted({m["name"].lower() for m in medicines}):
        batches = find(name)
        total = sum(m["qty"] for m in batches if days_left(m) >= 0)
        if total <= LOW_STOCK:
            print("LOW STOCK:", batches[0]["name"], "-", total, "left")
            found = True

    for m in medicines:
        days = days_left(m)
        if m["qty"] == 0:
            continue
        if days < 0:
            print("EXPIRED:", m["name"], m["expiry"])
            found = True
        elif days <= EXPIRY_DAYS:
            print("EXPIRING SOON:", m["name"], "-", days, "days")
            found = True

    if not found:
        print("No alerts.")


def main():
    load_data()
    actions = {
        "1": ("Add medicine", add_medicine),
        "2": ("View medicines", view_medicines),
        "3": ("Search medicine", search_medicine),
        "4": ("Sell medicine", sell_medicine),
        "5": ("Show alerts", show_alerts),
        "6": ("Remove expired", remove_expired),
    }
    while True:
        print("\n--- Medicine Menu ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("7. Exit")

        choice = input("Enter your choice: ").strip()
        if choice == "7":
            print("Goodbye!")
            break
        if choice in actions:
            actions[choice][1]()
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
