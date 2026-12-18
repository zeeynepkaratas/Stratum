# Çevrimdışı HTML raporu doğrulaması

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --no-cache --output reports/demo.html
```

v1.1.2 için yapılan bağımsız doğrulamada `reports/demo.html`, Chrome for Testing 158.0.8127.107 tarayıcısında ağ kapalıyken yerel dosya olarak açıldı. Tek istek HTML dosyasının kendisiydi. Konsolda hata görülmedi.

- Açılışta en çok aktif ihlal içeren 6. commit seçili. Zaman çizelgesinde sekiz commit görünür ve son commit’in aktif ihlal sayısı 0’dır.
- 6. commit’te K1 ve K2 gösterilir. Graf bir kırmızı yasak ok ve servis döngüsünün iki yönlü kenarını çizer.
- K2 ayrıntısı açılınca iki kaynak dosya ve satır kanıtı görüldü.
- 390 piksel genişlikte sayfa yatay taşma yapmadan çalıştı. Graf kendi alanında kaydırılabilir.
- Otomatik testler HTML'ye gömülen olay ve kapsam verilerini JSON çıktısıyla karşılaştırdı. HTML işareti içeren kaynak metni görünümde veri olarak kaldı.

Aşağıdaki görsel, aynı sekiz commit’lik demonun `stratum serve` üzerinden açılan v1.1.2 raporunu gösterir. Çevrimdışı raporun HTML çıktısı yukarıdaki komutla üretilir.

![Altıncı commit grafı ve servis döngüsünün kaynak kanıtı](screenshots/demo-html.png)
