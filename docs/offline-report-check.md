# Çevrimdışı HTML raporu doğrulaması

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --no-cache --output reports/demo.html
```

`reports/demo.html`, Chromium 158.0.8127.91 tarayıcısında çevrimdışı ağ bağlamıyla yerel dosya olarak açıldı. Tarayıcının tek isteği HTML dosyasını açmaktı. Konsol hatası görülmedi.

- Açılışta en çok aktif ihlal içeren 6. commit seçili. Zaman çizelgesinde sekiz commit görünür ve son commit’in aktif ihlal sayısı 0’dır.
- 6. commit’te K1 ve K2 gösterilir. Graf bir kırmızı yasak ok ve servis döngüsünün iki yönlü kenarını çizer.
- K2 ayrıntısı açılınca iki kaynak dosya ve satır kanıtı görüldü.
- 390 piksel genişlikte sayfa yatay taşma yapmadan çalıştı. Graf kendi alanında kaydırılabilir.
- Otomatik testler HTML'ye gömülen olay ve kapsam verilerini JSON çıktısıyla karşılaştırdı. HTML işareti içeren kaynak metni görünümde veri olarak kaldı.

![Altıncı commit grafı ve servis döngüsünün kaynak kanıtı](screenshots/demo-html.png)
