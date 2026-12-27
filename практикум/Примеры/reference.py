"""Reproduce the numeric control case. Money is in rubles, returns already have signs."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


def check(rows):
    seen = {}
    totals = defaultdict(lambda: dict(revenue=0, matched=0, cost=0, missing=[]))
    for item in rows:
        key = item["строка"]
        if key in seen and item != seen[key]:
            raise ValueError(f"Две разные операции с ключом {key}")
        if key in seen:
            continue
        seen[key] = item
        period = item["дата"][:7]
        if (item["проведен"] != "да" or item["организация"] != "Север"
                or period not in ("2026-03", "2026-04")):
            continue
        amount = Decimal(item["выручка_руб"])
        line = totals[period]
        line["revenue"] += amount
        if not item["себестоимость_руб"]:
            line["missing"].append(key)
            continue
        line["matched"] += amount
        line["cost"] += Decimal(item["себестоимость_руб"])
    m, a = totals["2026-03"], totals["2026-04"]
    assert not m["missing"] and a["missing"] == ["7"]
    base = m["revenue"] - m["cost"]
    return dict(march=m["revenue"], april=a["revenue"], march_profit=base,
                growth=100 * (a["revenue"] / m["revenue"] - 1),
                known_april=a["matched"] - a["cost"],
                profit_threshold=a["revenue"] - a["cost"] - base,
                margin_threshold=a["revenue"] - a["cost"] - base * a["revenue"] / m["revenue"])


def run():
    with Path(__file__).with_name("sales.csv").open(encoding="utf-8-sig") as src:
        entries = list(csv.DictReader(src, delimiter=";"))
    expected = dict(march=100000, april=155000, march_profit=25000, growth=55,
                    known_april=50000, profit_threshold=40000, margin_threshold=26250)
    assert check(entries) == check(entries[::-1]) == expected
    try:
        check(entries + [dict(entries[0], проведен="нет")])
    except ValueError:
        pass
    else:
        raise AssertionError("Противоречащие строки нельзя объединять автоматически")
    return expected


if __name__ == "__main__":
    print(run())
