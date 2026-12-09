# Həftə 1 hesabatı

Ad, soyad: Gunay Gojayeva· Tələbə ID: 2026201199 · Qrup: M656a

## Data və emal
Fayl: 894 881 sətir (+1 başlıq), 36.13 MB. Generator ilə ümumi məbləğ 29 639 998.61, pik yaddaş (tracemalloc) 0.19 MB.

## Formatlar (3 ölçmənin ortası, mənim kompüterimdə)

| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|---|---|---|---|---|
| CSV | 36.13 | 1.944 | 0.300 | 0.265 |
| JSON Lines | 78.37 | 2.830 | 3.832 | 3.546 |
| Parquet snappy | 6.89 | 0.589 | 0.122 | 0.005 |
| Parquet zstd | 4.26 | 0.293 | 0.088 | 0.006 |

## Üç üsul

| Üsul | Müddət (s) | tracemalloc pik (MB) | Proses pik RSS (MB) |
|---|---|---|---|
| generator | 2.180 | 0.19 | 14.0 |
| pandas chunksize | 0.982 | 49.13 | 155.2 |
| DuckDB | 1.157 | 8.13 | 113.9 |

Üç nəticə eynidir. Generatordan maksimum fərq pandas üçün 1.5e-8, DuckDB üçün 1.9e-8-dir. Bu, `float` toplamasında toplama sırasının fərqindən yaranan yuvarlaqlaşdırma xətasıdır və real fərq deyil.
Generator ən az yaddaşı işlədir (0.19 MB, RSS 14 MB), amma pandas-dan 2.2 dəfə yavaşdır (2.180 s, pandas 0.982 s). Pandas ən sürətlidir, amma 49.13 MB tracemalloc və 155.2 MB RSS işlədir. DuckDB-nin Python tərəfi yalnız 8.13 MB görünür, çünki tracemalloc onun C++ yaddaşını görmür. Real yaddaşı RSS göstərir (113.9 MB).

## (a) Ən səmərəli format
Mənim datamda **Parquet zstd** ən səmərəlidir: 4.26 MB, yəni CSV-dən 8.5 dəfə, JSON Lines-dan 18.4 dəfə kiçikdir. Yazma 0.293 s (CSV 1.944 s), tam oxuma 0.088 s (CSV 0.300 s, JSON 3.832 s). Yalnız `amount` sütunu 0.006 s-də oxunur, CSV-də 0.265 s, JSON-da 3.546 s. Snappy daha çox yer tutur (6.89 MB) və zstd-dən yavaşdır (yazma 0.589 s, tam oxuma 0.122 s). JSON Lines CSV-dən 2.2 dəfə böyükdür (78.37 MB), çünki hər sətirdə 5 sütun adı təkrarlanır. Parquet sütun-sütun saxlayır, təkrarlanan dəyərləri (6 kateqoriya, 4 mağaza) sıxır və yalnız lazım olan sütunu oxuyur.

## (b) store sütunundakı vergül
`Bakı, Nərimanov` CSV-də `"Bakı, Nərimanov"` kimi dırnaq içində saxlanılıb. `csv.writer` ayırıcı simvol olan dəyəri avtomatik dırnağa alır, oxuyan parser dırnaq içindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür. Sadə `split(",")` istifadə etsəydim, bu sətirlər 6 sütun kimi oxunardı.

## (c) Ədədə çevrilməyən sətirlər
2 748 sətirdə (0.307%) onluq ayırıcı nöqtə əvəzinə vergüldür (məsələn `12,5`), ona görə `float()` ValueError verir. Vergülü nöqtə ilə əvəz edib hesaba daxil etdim. Bu sətirlərin cəmi 88 681.61-dir (ümumi məbləğin 0.299%-i). Atsaydım, nəticə bu qədər az çıxardı.

## Sınadığım alətlər
- `wc -l` və `du -h`: faylı açmadan sətir sayını (894 882 sətir, başlıqla) və ölçünü gördüm.
- pyarrow `metadata`: zstd Parquet faylının 5 sütun, 894 881 sətir (CSV ilə eyni) və 1 row group-dan ibarət olduğunu gördüm. Row group sayının 1 olması bütün datanın bir blokda saxlandığını göstərir. Sütunlar ayrıca saxlandığı üçün yalnız `amount` oxunanda digər sütunlar oxunmur.