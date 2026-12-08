# Stratum v1.0.2 teslim listesi

`check`, hiç modül bulunmadığında veya katman kapsamı eksik olduğunda çıkış kodu `2` döndürür. `--allow-unmatched` katmansız modüllere izin verir. Hiç modül bulunmazsa çıkış kodu yine `2` olur.

| Teslim | Konum ve doğrulama |
|---|---|
| Kurulum ve CLI | [README](../../README.md), `stratum --help`, `python -m pytest -q` |
| Tek komutla demo | `python examples/build_demo_repo.py --report-dir examples/demo_repo/reports` |
| Demo yedekleri | [Konsol](../../docs/demo-logs/console.txt), [JSON](../../docs/demo-logs/report.json), [HTML](../../reports/demo.html) |
| Self-audit | [stratum.yaml](../../stratum.yaml) ve [negatif kontrol](../../tests/test_self_audit.py) |
| CI | [GitHub Actions tanımı](../../.github/workflows/ci.yml) |
| Mimari belgeler | [6 temel UML diyagramı](../../README.md#mimariyi-kodla-karşılaştırma), [11 ADR](../../docs/adr), [izlenebilirlik](../../docs/traceability.md) |
| Sunum | [7 slayt](../../docs/presentation/Stratum-v1.0-Sunum.pptx), [konuşma notları](../../docs/presentation/sunum-notlari.md) |
| Kapsam ve ölçüm | [Bilinen sınırlar](../../docs/limitations.md), [performans deneyi](../../docs/performance.md) |

Demo kontrolünde K1 ihlali 4. commit'te başlar ve 7. commit'te çözülür. K2 ihlali 6. commit'te başlar ve 8. commit'te çözülür. Son commit'te her iki kural için aktif ihlal sayısı sıfırdır.

Teslim tarihi ve hocanın istediği dosya yükleme biçimi ders üzerinden ayrıca teyit edilir.
