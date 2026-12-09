"""Tapşırıq 5: generator, pandas chunksize və DuckDB müqayisəsi.

Hər üsul ayrı prosesdə işləyir ki, yaddaş ölçmələri bir-birinə qarışmasın.
tracemalloc DuckDB-nin C++ yaddaşını görmür, ona görə prosesin pik RSS dəyəri
də ölçülür (Linux).
"""
import json
import resource
import subprocess
import sys
import time
import tracemalloc

from agg_generator import aggregate

CSV = "sales_2026201199.csv"


def with_generator():
    return dict(aggregate(CSV)[0])


def with_pandas():
    import pandas as pd
    totals = {}
    for chunk in pd.read_csv(CSV, chunksize=100_000, dtype={"amount": str}):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype(float)
        for key, value in chunk.groupby(["category", "store"])["amount"].sum().items():
            totals[key] = totals.get(key, 0.0) + value
    return totals


def with_duckdb():
    import duckdb
    query = f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE))
        FROM read_csv('{CSV}', header=true, types={{'amount': 'VARCHAR'}})
        GROUP BY category, store
    """
    return {(c, s): t for c, s, t in duckdb.sql(query).fetchall()}


METHODS = {"generator": with_generator, "pandas": with_pandas, "duckdb": with_duckdb}


def run_one(name, mode):
    if mode == "memory":
        tracemalloc.start()
    start = time.perf_counter()
    totals = METHODS[name]()
    out = {"seconds": time.perf_counter() - start,
           "rss": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
           "totals": [[c, s, t] for (c, s), t in totals.items()]}
    if mode == "memory":
        out["traced"] = tracemalloc.get_traced_memory()[1] / 1024**2
    print(json.dumps(out))


def child(name, mode):
    cmd = [sys.executable, __file__, name, mode]
    return json.loads(subprocess.check_output(cmd, text=True))


def main():
    results = {}
    print("| Üsul | Müddət (s, 3 ölçmə) | tracemalloc pik (MB) | Proses pik RSS (MB) |")
    print("|---|---|---|---|")
    for name in METHODS:
        runs = [child(name, "time") for _ in range(3)]
        mem = child(name, "memory")
        results[name] = {(c, s): t for c, s, t in runs[0]["totals"]}
        seconds = sum(r["seconds"] for r in runs) / 3
        rss = sum(r["rss"] for r in runs) / 3
        print(f"| {name} | {seconds:.3f} | {mem['traced']:.2f} | {rss:.1f} |")

    base = results["generator"]
    for name, res in results.items():
        assert res.keys() == base.keys(), f"{name}: qruplar fərqlidir"
        diff = max(abs(res[k] - base[k]) for k in base)
        print(f"{name}: generator ilə maksimum fərq = {diff:.10f}")
        assert diff < 0.005, f"{name}: nəticə fərqlidir"


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_one(sys.argv[1], sys.argv[2])
    else:
        main()
