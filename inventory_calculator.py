#!/usr/bin/env python3
"""برنامج بسيط لإدارة حركة المنتجات (دخالات/خارجات/مسترجع) وتقرير شهري."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List

DATA_FILE = Path("transactions.csv")
DATE_FORMAT = "%Y-%m-%d"


@dataclass
class Transaction:
    date: str
    product: str
    tx_type: str
    quantity: int


VALID_TYPES = {"in", "out", "return"}


def ensure_data_file(path: Path) -> None:
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "product", "type", "quantity"])


def validate_date(date_text: str) -> str:
    datetime.strptime(date_text, DATE_FORMAT)
    return date_text


def load_transactions(path: Path) -> List[Transaction]:
    ensure_data_file(path)
    transactions: List[Transaction] = []
    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            transactions.append(
                Transaction(
                    date=row["date"],
                    product=row["product"],
                    tx_type=row["type"],
                    quantity=int(row["quantity"]),
                )
            )
    return transactions


def save_transaction(path: Path, tx: Transaction) -> None:
    ensure_data_file(path)
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([tx.date, tx.product, tx.tx_type, tx.quantity])


def calculate_stock(transactions: Iterable[Transaction]) -> Dict[str, int]:
    stock: Dict[str, int] = defaultdict(int)
    for tx in transactions:
        if tx.tx_type in {"in", "return"}:
            stock[tx.product] += tx.quantity
        elif tx.tx_type == "out":
            stock[tx.product] -= tx.quantity
    return dict(stock)


def monthly_report(transactions: Iterable[Transaction], month: str) -> Dict[str, Dict[str, int]]:
    report: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"in": 0, "out": 0, "return": 0}
    )
    for tx in transactions:
        if tx.date.startswith(month):
            report[tx.product][tx.tx_type] += tx.quantity

    stock = calculate_stock(transactions)
    for product in report:
        report[product]["remaining"] = stock.get(product, 0)
    return dict(report)


def cmd_add(args: argparse.Namespace) -> None:
    tx = Transaction(
        date=validate_date(args.date),
        product=args.product.strip(),
        tx_type=args.tx_type,
        quantity=args.quantity,
    )
    save_transaction(DATA_FILE, tx)
    print("✅ تم تسجيل العملية بنجاح")


def cmd_stock(_: argparse.Namespace) -> None:
    transactions = load_transactions(DATA_FILE)
    stock = calculate_stock(transactions)
    if not stock:
        print("لا توجد حركات مسجلة بعد.")
        return

    print("\n📦 المخزون الحالي:")
    for product, qty in sorted(stock.items()):
        print(f"- {product}: {qty}")


def cmd_month(args: argparse.Namespace) -> None:
    datetime.strptime(args.month, "%Y-%m")
    transactions = load_transactions(DATA_FILE)
    report = monthly_report(transactions, args.month)

    if not report:
        print("لا توجد بيانات لهذا الشهر.")
        return

    print(f"\n📅 تقرير شهر {args.month}")
    for product, values in sorted(report.items()):
        print(
            f"- {product}: دخالات={values['in']}, خارجات={values['out']}, "
            f"مسترجع={values['return']}, المتبقي={values['remaining']}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="برنامج حساب حركة المنتجات (دخالات/خارجات/مسترجع/متبقي)."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="إضافة حركة منتج")
    add_parser.add_argument("--date", required=True, help="التاريخ بصيغة YYYY-MM-DD")
    add_parser.add_argument("--product", required=True, help="اسم المنتج")
    add_parser.add_argument(
        "--type",
        required=True,
        dest="tx_type",
        choices=sorted(VALID_TYPES),
        help="نوع الحركة: in أو out أو return",
    )
    add_parser.add_argument("--quantity", required=True, type=int, help="الكمية")
    add_parser.set_defaults(func=cmd_add)

    stock_parser = subparsers.add_parser("stock", help="عرض المتبقي لكل منتج")
    stock_parser.set_defaults(func=cmd_stock)

    month_parser = subparsers.add_parser("month", help="تقرير شهر محدد")
    month_parser.add_argument("--month", required=True, help="الشهر بصيغة YYYY-MM")
    month_parser.set_defaults(func=cmd_month)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
