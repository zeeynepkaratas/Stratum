# ADR-12 — GitHub entegrasyonunu SARIF, job summary ve composite Action ile kurmak

## Durum

Kabul edildi ve v1.1'de uygulandı.

## Bağlam

`stratum check` çıkış koduyla CI'yi durdurabiliyordu, ancak pull request'te geliştirici yalnızca kırmızı bir adım ve konsol çıktısı görüyordu. İhlalin hangi dosya ve satırdan geldiğini görmek için log açmak gerekiyordu. Ayrıca her depoda Stratum'u kurup çalıştırmak için aynı adımlar tekrar yazılıyordu.

## Karar

- `SarifReporter`, son commit'teki aktif ihlalleri SARIF 2.1.0 biçiminde yazar. Birincil konum ilk kanıt satırıdır; diğer kanıtlar `relatedLocations` olarak eklenir. `partialFingerprints.stratumViolation/v1` ihlal kimliğini taşır, böylece code scanning aynı ihlali commit'ler arasında tek uyarı olarak izler.
- `MarkdownReporter`, özet tablo, aktif bulgular ve gerekirse geçmiş tablosu üretir. `check --summary DOSYA` bu çıktıyı dosyaya ekler; GitHub Actions'ta dosya `$GITHUB_STEP_SUMMARY` olur.
- `check --sarif DOSYA` ve `--summary` çıktıları kapsam kontrolünden önce yazılır. Böylece kapsam hatasıyla (`2`) biten bir çalıştırma da rapor bırakır.
- Depo kökündeki `action.yml` bir composite Action'dır: Python kurar, Stratum'u Action'ın kendi kaynağından yükler ve `check`'i SARIF ve özet çıktılarıyla çalıştırır. Girdiler ortam değişkenleriyle aktarılır; kullanıcı girdisi kabuk komutuna doğrudan gömülmez.
- İki raportör de `Reporter[ReportModel]` sözleşmesini uygular ve Domain'i içe aktarmaz (SA08). Durum simgeleri, `ViolationStatus` yerine değer dizgileriyle eşlenir.

## Değerlendirilen alternatifler

- GitHub Checks API ile doğrudan açıklama yazmak: token ve ağ erişimi gerektirir, yerel çalıştırmayı karmaşıklaştırır.
- Docker tabanlı Action: başlatma süresi uzar ve Windows runner'larda çalışmaz.
- Yalnızca JSON üretip dönüşümü kullanıcıya bırakmak: her depoda aynı betik tekrar yazılır.

## Sonuçlar

Pull request'te ihlal, ilgili import satırında code scanning uyarısı olarak görünür ve iş özeti sayfasında tablo halinde okunur. SARIF yüklemesi için depo herkese açık olmalı ya da GitHub Advanced Security etkin olmalıdır; özet her depoda çalışır. Başka depoların Action'ı `uses: zeeynepkaratas/Stratum@v1.1.0` gibi yayımlanmış bir sürüm etiketiyle kullanabilmesi için depo herkese açık olmalıdır. Davranış `tests/test_github_outputs.py` ile doğrulanır; Action, CI'daki `action` işinde Stratum'un kendi kurallarıyla çalıştırılır.
