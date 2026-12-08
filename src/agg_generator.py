"""Tapşırıq 3: generator ilə sətir-sətir aqreqasiya (pandas olmadan)."""
import csv
import time
import tracemalloc
from collections import defaultdict

PATH = "sales_2026201199.csv"


def read_rows(path):
    """Faylı bütöv yaddaşa yükləmədən sətirləri bir-bir qaytarır."""
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)   # dırnaq içindəki vergülü düzgün oxuyur


def aggregate(path):
    totals = defaultdict(float)
    rows = bad = 0
    bad_sum = 0.0
    for row in read_rows(path):
        rows += 1
        try:
            amount = float(row["amount"])
        except ValueError:
            # Səbəb: onluq ayırıcı nöqtə əvəzinə vergüldür ("12,5")
            amount = float(row["amount"].replace(",", "."))
            bad += 1
            bad_sum += amount
        totals[(row["category"], row["store"])] += amount
    return totals, rows, bad, bad_sum


if __name__ == "__main__":
    tracemalloc.start()
    start = time.perf_counter()
    totals, rows, bad, bad_sum = aggregate(PATH)
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    for (category, store), value in sorted(totals.items()):
        print(f"{category:12} {store:18} {value:14.2f}")
    total = sum(totals.values())
    print(f"\nSətir: {rows}\nVergüllü sətir: {bad} ({bad / rows:.3%})")
    print(f"Ümumi məbləğ: {total:.2f}")
    print(f"Vergüllü sətirlərin məbləği: {bad_sum:.2f} ({bad_sum / total:.3%})")
    print(f"Müddət (tracemalloc ilə): {seconds:.2f} s")
    print(f"Pik yaddaş: {peak / 1024**2:.2f} MB")
