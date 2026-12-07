# ADR-09 — HTML raporunu çevrimdışı ve tek dosya üretmek

## Durum

Kabul edildi ve Faz 10'da uygulandı.

## Bağlam

Sunum sırasında ağ bağlantısı bulunmayabilir. Kullanıcı, bir commit'i seçip bağımlılık grafını ve ihlalin kaynak kanıtını aynı raporda görebilmelidir. Git mesajları ve kaynak satırları, rapora analiz verisi olarak girer.

## Karar

`HtmlReporter`, JSON raporuyla ortak olay ve kapsam verilerini kullanır. `AnalysisService`, graf görüntülerini yalnızca HTML istenince rapor modelinde saklar. Görüntüleyici, seçilen commit için verilen düğümleri ve kenarları çizer ve ihlal olaylarını gösterir.

CSS, JavaScript ve JSON verisi tek HTML dosyasına gömülür. Gömülü JSON'daki HTML işaretleri kaçırılır. Tarayıcı, depo verisini metin düğümleriyle gösterir. İçerik güvenlik politikası raporun kendi CSS ve JavaScript kaynaklarını SHA-256 özetleriyle sınırlar.

## Değerlendirilen alternatifler

- CDN üzerinden grafik kütüphanesi yüklemek daha fazla yerleşim seçeneği sağlar. Raporun açılması ağ erişimine bağlanır.
- Her commit için hazır SVG gömmek grafik verisini JavaScript çalıştırmadan sunabilir. Tekrarlanan SVG sözdizimi, uzun geçmişlerde rapor boyutunu artırır.

## Sonuçlar ve doğrulama

HTML raporunun boyutu incelenen graf görüntüleriyle birlikte büyür. Konsol ve JSON akışları graf görüntülerini biriktirmeden çalışır. `test_html_reporter.py` olay verisi eşitliğini, metin kaçırmayı ve güvenlik politikası özetlerini doğrular. Tarayıcı kontrolü [çevrimdışı rapor notunda](../offline-report-check.md) kayıtlıdır.
