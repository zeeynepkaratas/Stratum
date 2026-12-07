# Stratum sunum notları

| Süre | Slayt | Anlatım |
|---|---|---|
| 0:00–0:35 | 1 | Projenin sorusu. Python'da bir mimari ihlal hangi commit'te ortaya çıktı ve nasıl kanıtlanabilir? |
| 0:35–1:20 | 2 | UI katmanının doğrudan veriye bağlandığı örneği kur. Statik Python importları ve first-parent kapsamını belirt. |
| 1:20–2:25 | 3 | Bağımlılık oklarını göster. `AnalysisService` ile `CommitSource` arasındaki sözleşmeyi ve CLI'daki composition root'u açıkla. |
| 2:25–3:25 | 4 | `GraphRule.evaluate()` sözleşmesini anlat. K1 tek kenarı değerlendirir, K2 güçlü bağlı bileşeni bulur. YAML fabrikası kuralı oluşturur. |
| 3:25–4:20 | 5 | Kırpılmış geçmişte `baseline_present` kararını ve dosya taşıma örneğinde ham import önbelleğini savun. |
| 4:20–6:05 | 6 | HTML raporunda 4., 6., 7. ve 8. commit'leri seç. 6. commit'te K2'yi aç ve iki kanıt satırını göster. |
| 6:05–7:00 | 7 | Temiz self-audit ile kasıtlı ters importun farklı çıkış kodlarını anlat. Mimari kararların bedellerini belirt. |

## Savunma soruları

- **Neden SCC?** Birbirine ulaşabilen modül grubunu tek bulgu olarak raporluyoruz. Bir grubun içinde örtüşen çok sayıda basit döngü bulunabilir. SCC üyeliği değiştiğinde ihlal kimliği de değişir.
- **Neden baseline?** Kırpılmış geçmişte ilk görülen ihlal daha eski bir commit'te oluşmuş olabilir. `baseline_present` bu farkı rapora taşır.
- **Neden açık Registry?** YAML'daki `tur` değeri açık bir fabrika kaydına bağlanır. Kural motoru yalnızca `GraphRule.evaluate()` sözleşmesini çağırır. Yeni bir tür eklerken sınıf ve kayıt değişir.
- **Neden ham kayıt önbelleği?** Dosya taşındığında blob SHA aynı kalabilir ve göreli import yeni hedefe çözülür. Önbellekteki AST kaydı yeniden kullanılır, çözümleme commit'in güncel yoluyla yapılır.

Canlı demodan önce [HTML yedeğini](../../reports/demo.html) bir tarayıcıda aç. Terminal demosu için komut `python examples/build_demo_repo.py --report-dir examples/demo_repo/reports`.
