# Ham import önbelleği ölçümü

Faz 9 örneği 200 first-parent commit'ten oluşur ve her commit'te 14 Python dosyası bulunur. Bir dosya her commit'te değişir. Ölçüm, aynı Git geçmişi ve `demo.yaml` kurallarıyla `AnalysisService.analyze()` çağrısını kapsar. Depo oluşturma ve raporu metne dönüştürme ölçümün dışındadır.

Her tekrarda ilk analiz boş bir disk önbelleğiyle başlar. İkinci analiz aynı önbelleği yeniden kullanır. Betik iki analizin sonuçlarının eşit olduğunu denetler.

```powershell
python examples/benchmark_cache.py --commits 200 --runs 3
```

Ölçüm ortamı Windows 11 (10.0.26300), Python 3.13.5 ve Git 2.53.0.windows.2.

| Tekrar | Soğuk önbellek (s) | Sıcak önbellek (s) |
|---|---:|---:|
| 1 | 1,903 | 1,459 |
| 2 | 1,876 | 1,389 |
| 3 | 2,031 | 1,649 |
| **Medyan** | **1,903** | **1,459** |

Sıcak önbellekle medyan analiz süresi bu örnekte **%23,3** azaldı. Soğuk çalıştırmada 212 ham import ayrıştırması gerekti. Sıcak çalıştırmada ham import kayıtlarına 2.800 önbellek isabeti gerçekleşti. Süre, değişen dosya oranına ve kullanılan diske bağlıdır.

Faz 9 doğrulamasında 52 test geçti ve CLI alt süreçleri de ölçüldüğünde `stratum` paketinin satır kapsamı %95 oldu. Güncel test sayısı ve sonuçları CI çalışmasında görülür.
