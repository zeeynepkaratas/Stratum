# ADR-08 — Ham importları blob kimliği ve ayrıştırıcı sürümüyle saklamak

## Durum

Kabul edildi ve Faz 6'da uygulandı.

## Bağlam

Bir dosyanın içeriği birçok commit'te aynı kalabilir. Git aynı içeriği aynı blob SHA ile tanır. Dosya taşındığında içeriği değişmese bile göreli importun hedefi değişebilir.

## Karar

`CommitImportReader`, `(blob SHA, ayrıştırıcı şema sürümü)` ile `ParseCache` üzerinden ham AST import kayıtlarını arar. İsabet varsa blob yeniden ayrıştırılmaz. Dosya yolu, paket katmanı ve çözülmüş modül adı cache girdisine eklenmez. `ModuleResolver`, her commit'te modül dizinini yeniden kurup ham kaydı o commit'teki dosya yoluna göre çözer.

Disk adaptörü JSON girdilerini geçici dosya üzerinden tek adımda yerleştirir. Bozuk girdiler yeniden ayrıştırılır. Boş import listesi geçerli bir isabettir.

## Değerlendirilen alternatifler

- Her commit'te tüm dosyaları yeniden ayrıştırmak daha az bileşen gerektirir ve aynı AST işini tekrarlar.
- Çözülmüş modül adlarını blob SHA ile saklamak dosya taşındığında eski hedefin kullanılmasına yol açar. Bağlamı anahtara eklemek bu hatayı önler ve taşınan dosyalarda cache isabetini azaltır.

## Sonuçlar ve doğrulama

Ham ayrıştırma sözleşmesi değiştiğinde şema sürümü artar. `test_disk_cache.py`, aynı blob başka pakete taşındığında yeni hedefin bulunduğunu ve kıyaslanan kural bulgularının cache açık ve kapalıyken aynı JSON'u ürettiğini doğrular.
