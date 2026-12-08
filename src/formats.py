"""Tapşırıq 4: JSON Lines, Parquet snappy və zstd müqayisəsi."""
import os
import time

import pandas as pd

SID = "2026201199"
CSV = f"sales_{SID}.csv"
REPEAT = 3


def avg_time(func):
    times = []
    for _ in range(REPEAT):
        start = time.perf_counter()
        func()
        times.append(time.perf_counter() - start)
    return sum(times) / REPEAT


def load_clean():
    df = pd.read_csv(CSV, dtype={"amount": str})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype("float64")
    return df


def main():
    df = load_clean()
    jsonl = f"sales_{SID}.jsonl"
    snappy = f"sales_{SID}_snappy.parquet"
    zstd = f"sales_{SID}_zstd.parquet"

    # (ad, fayl, yazma, tam oxuma, yalnız amount oxuma)
    formats = [
        ("CSV", CSV,
         lambda: df.to_csv("tmp_write.csv", index=False),
         lambda: pd.read_csv(CSV, dtype={"amount": str}),
         lambda: pd.read_csv(CSV, usecols=["amount"], dtype={"amount": str})),
        ("JSON Lines", jsonl,
         lambda: df.to_json(jsonl, orient="records", lines=True, force_ascii=False),
         lambda: pd.read_json(jsonl, lines=True),
         # JSON Lines sütun seçə bilmir: hamısını oxuyub sonra seçirik
         lambda: pd.read_json(jsonl, lines=True)["amount"]),
        ("Parquet snappy", snappy,
         lambda: df.to_parquet(snappy, compression="snappy", index=False),
         lambda: pd.read_parquet(snappy),
         lambda: pd.read_parquet(snappy, columns=["amount"])),
        ("Parquet zstd", zstd,
         lambda: df.to_parquet(zstd, compression="zstd", index=False),
         lambda: pd.read_parquet(zstd),
         lambda: pd.read_parquet(zstd, columns=["amount"])),
    ]

    print("| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |")
    print("|---|---|---|---|---|")
    for name, path, write, read, read_col in formats:
        w = avg_time(write)
        r = avg_time(read)
        c = avg_time(read_col)
        size = os.path.getsize(path) / 1024**2
        print(f"| {name} | {size:.2f} | {w:.3f} | {r:.3f} | {c:.3f} |")
    os.remove("tmp_write.csv")


if __name__ == "__main__":
    main()
