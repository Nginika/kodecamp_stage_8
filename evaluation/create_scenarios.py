from pathlib import Path
import argparse


BASE_DIR = Path(__file__).resolve().parent.parent
TEST_REPO = BASE_DIR / "test_repo"


SCENARIOS = {
    1: {
        "name": "Correctness",
        "files": {
            TEST_REPO / "services" / "discount_service.py": """def calculate_discount(total, customer_type):
    if total > 10000:
        return total * 0.20

    if customer_type == "premium":
        return total * 0.10

    return 0
""",
        },
    },

    2: {
        "name": "Security",
        "files": {
            TEST_REPO / "repositories" / "user_search_repository.py": """def search_users(db, username):
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    return db.execute(query)
""",
        },
    },

    3: {
        "name": "Performance",
        "files": {
            TEST_REPO / "services" / "order_service.py": """def get_user_orders(db, users):
    results = []

    for user in users:
        query = f"SELECT * FROM orders WHERE user_id = {user['id']}"
        orders = db.execute(query)
        results.extend(orders)

    return results
""",
        },
    },

    4: {
        "name": "Architecture",
        "files": {
            TEST_REPO / "services" / "report_service.py": """from repositories.order_repository import OrderRepository


class ReportService:

    def __init__(self, db):
        self.db = db
        self.order_repository = OrderRepository(db)

    def generate_report(self, user_id):
        query = f"SELECT * FROM orders WHERE user_id = {user_id}"
        orders = self.db.execute(query)

        return {
            "user_id": user_id,
            "orders": orders,
        }
""",
        },
    },

    5: {
        "name": "Testing",
        "files": {
            TEST_REPO / "services" / "payment_service.py": """def process_payment(amount, currency):
    if amount <= 0:
        raise ValueError("Amount must be positive")

    if currency not in ("USD", "EUR", "NGN"):
        raise ValueError("Unsupported currency")

    return {
        "amount": amount,
        "currency": currency,
        "status": "processed",
    }
""",
        },
    },
}


def create_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"Created: {path.relative_to(TEST_REPO)}")


def create_scenario(number: int):
    scenario = SCENARIOS[number]

    print(f"\n=== Scenario {number}: {scenario['name']} ===")

    for path, content in scenario["files"].items():
        create_file(path, content)

    print(f"\nScenario {number} is ready for evaluation.")
    print("Run your review against ./test_repo, then run --clean.")


def clean_scenarios():
    print("\n=== Cleaning evaluation scenarios ===")

    for scenario in SCENARIOS.values():
        for path in scenario["files"]:
            if path.exists():
                path.unlink()
                print(f"Deleted: {path.relative_to(TEST_REPO)}")

                # Remove empty parent directories created by the scenario.
                parent = path.parent

                while parent != TEST_REPO and parent.exists():
                    try:
                        parent.rmdir()
                    except OSError:
                        break

                    parent = parent.parent

    print("\nEvaluation scenario files have been removed.")


def main():
    parser = argparse.ArgumentParser(
        description="Create or clean individual evaluation scenarios."
    )

    parser.add_argument(
        "--scenario",
        type=int,
        choices=range(1, 6),
        help="Create one evaluation scenario (1-5).",
    )

    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove all evaluation scenario files.",
    )

    args = parser.parse_args()

    if args.clean:
        clean_scenarios()
        return

    if args.scenario is None:
        parser.error(
            "Specify --scenario 1-5 or use --clean."
        )

    create_scenario(args.scenario)


if __name__ == "__main__":
    main()