# Qərar jurnalı — ID 2026201199

## 1. Vergüllü məbləğlər
Seçim: vergülü nöqtəyə çevirmək. Rədd: sətri atmaq.
Səbəb: 2 748 sətir (0.307%) və 88 681.61 məbləğ itərdi.

## 2. CSV oxumaq
Seçim: `csv.DictReader`. Rədd: `line.split(",")`.
Səbəb: `"Bakı, Nərimanov"` dəyərində vergül var, split sütunları sürüşdürərdi.

## 3. Saxlama formatı
Seçim: Parquet zstd. Rədd: Parquet snappy və JSON Lines.
Səbəb: zstd 4.26 MB, snappy 6.89 MB, JSON Lines 78.37 MB. Zstd həm kiçikdir, həm də yazma (0.293 s) və tam oxuma (0.088 s) daha sürətlidir.

## 4. Böyük datada üsul
Seçim: yaddaş məhdud olduqda generator, sürət lazım olduqda pandas chunksize və ya DuckDB. Rədd: bütün faylı pandas ilə birdən yükləmək.
Səbəb: generator 0.19 MB işlədir (pandas chunksize 49.13 MB), amma 2.180 s çəkir (pandas 0.982 s).