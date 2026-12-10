"""Command-line entry point for the Smart Travel Budget Planner (Lab 4).

Examples:
    python main.py
    python main.py --budget 10000
    python main.py --data data/sample_expenses.json --budget 20000 --quiet
    python main.py --demo
"""

import argparse
import asyncio
import sys
from pathlib import Path

from service_wrapper import TravelBudgetService, TravelBudgetServiceError

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA = BASE_DIR / "data" / "sample_expenses.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smart Travel Budget Planner using Semantic Kernel")
    parser.add_argument("--data", default=str(DEFAULT_DATA), help="path to a JSON expense file")
    parser.add_argument("--budget", type=float, default=15000, help="total travel budget in rupees")
    parser.add_argument("--quiet", action="store_true", help="print only the final report")
    parser.add_argument("--save", metavar="FILE", help="also save the final report to this text file")
    parser.add_argument("--demo", action="store_true",
                        help="run several budgets and invalid inputs to show validation and error handling")
    return parser


async def run_demo(service: TravelBudgetService, data_path: str) -> None:
    print("DEMO 1: the same data with different budgets")
    for budget in (20000, 14100, 10000):
        result = await service.run_chain(data_path, budget, show_steps=False)
        a = result["analysis"]
        print(f"  Budget Rs. {budget:>9,.2f} | Expenses Rs. {a['total_expenses']:,.2f} "
              f"| {a['budget_status']}")

    print("\nDEMO 2: invalid inputs are reported clearly")
    bad_cases = [
        ("Empty data", "[]", 5000),
        ("Missing 'amount' column", '[{"expense_id": 1, "date": "2026-11-14", "category": "Food", '
                                    '"description": "Lunch"}]', 5000),
        ("Zero budget", data_path, 0),
        ("Negative budget", data_path, -500),
        ("File not found", "data/does_not_exist.json", 5000),
    ]
    for label, source, budget in bad_cases:
        try:
            await service.run_chain(source, budget, show_steps=False)
            print(f"  {label}: accepted (unexpected)")
        except TravelBudgetServiceError as exc:
            print(f"  {label}: handled -> {exc}")

    print("\nDEMO 3: messy records (bad rows are excluded, not silently changed)")
    messy = [
        {"expense_id": 101, "date": "2026-11-13", "category": "Hotel", "description": "Room", "amount": "2500"},
        {"expense_id": 102, "date": "2026-11-13", "category": "Food", "description": "Meal", "amount": None},
        {"expense_id": 103, "date": "2026-11-13", "category": "Shopping", "description": "Refund", "amount": -200},
        {"expense_id": 104, "date": "2026-11-13", "category": "Food", "description": "Snack", "amount": "many"},
        {"expense_id": 105, "date": "2026-11-13", "category": "", "description": "Water", "amount": 50},
    ]
    result = await service.run_chain(messy, 5000, show_steps=True)
    print("\nIssues found:", len(result["analysis"]["issues"]))


async def async_main(args: argparse.Namespace) -> int:
    service = TravelBudgetService()
    print(f"Semantic Kernel plugin registered: {service.plugin.name}")
    print("Functions:", ", ".join(service.plugin.functions.keys()))
    try:
        if args.demo:
            await run_demo(service, args.data)
            return 0
        result = await service.run_chain(args.data, args.budget, show_steps=not args.quiet)
        if args.quiet:
            print()
            print(result["report"])
        if args.save:
            out_path = Path(args.save)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(result["report"] + "\n", encoding="utf-8")
            print(f"\nReport saved to {out_path}")
        return 0
    except TravelBudgetServiceError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        return 1


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return asyncio.run(async_main(args))


if __name__ == "__main__":
    sys.exit(main())
