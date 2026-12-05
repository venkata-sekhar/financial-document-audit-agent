
from src.reconciliation.reconciliation import calculate_quantity_discrepancy


# Sample transactions for testing our reconciliation function
test_transactions = [
    {
        "name": "Transaction A",
        "ordered_quantity": 100,
        "received_quantity": 95,
        "invoiced_quantity": 100,
        "unit_price": 40000
    },
    {
        "name": "Transaction B",
        "ordered_quantity": 50,
        "received_quantity": 50,
        "invoiced_quantity": 55,
        "unit_price": 15000
    },
    {
        "name": "Transaction C",
        "ordered_quantity": 200,
        "received_quantity": 200,
        "invoiced_quantity": 200,
        "unit_price": 3000
    },
    {
        "name": "Transaction D",
        "ordered_quantity": 30,
        "received_quantity": 28,
        "invoiced_quantity": 30,
        "unit_price": 12000
    }
]


def main():
    for transaction in test_transactions:

        result = calculate_quantity_discrepancy(
            ordered_quantity=transaction["ordered_quantity"],
            received_quantity=transaction["received_quantity"],
            invoiced_quantity=transaction["invoiced_quantity"],
            unit_price=transaction["unit_price"]
        )

        print(f"\n{transaction['name']}")
        print("-" * 45)

        for key, value in result.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
