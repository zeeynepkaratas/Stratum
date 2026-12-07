# ADR-10 — Analiz kapsamını statik Python importlarıyla sınırlamak

## Durum

Kabul edildi ve uygulandı.

## Bağlam

Stratum, Git geçmişindeki kaynak görüntülerinden mimari bağımlılık çıkarmalıdır. Eski commit'lerin çalışması, kurulumlarının yeniden oluşturulabilmesi veya paketlerinin günümüzde bulunabilmesi garanti değildir.

## Karar

`AstImportExtractor`, Python kaynaklarını AST ile tarar. `ModuleResolver`, her kaydı incelenen commit'in yerel modül dizinine göre çözer. `TYPE_CHECKING` ve fonksiyon gövdelerindeki statik importlar da bağımlılık kanıtı oluşturur. Dinamik import, çalışma zamanı çağrı grafı ve üçüncü taraf paket çözümlemesi kapsam dışındadır.

## Değerlendirilen alternatifler

- Uygulamayı çalıştırarak import izlemek, yalnızca yürütülen yolları kapsar ve her commit için çalışır bir ortam gerektirir.
- Python AST yerine metin eşleştirme kullanmak daha az kod gerektirir. Çok satırlı importlar, takma adlar ve sözdizimi ayrıntıları ek kurallar ister.

## Sonuçlar ve doğrulama

Rapor, incelenen kaynak görüntüsündeki statik bağımlılıkları kanıtlar. Göreli import çözümlemesinde belirsizlik oluşursa kaynak konumu uyarıda gösterilir. Sözdizimi hatası commit, dosya ve satır bilgisiyle bildirilir. `test_ast_import_extractor.py`, `test_module_resolver.py` ve `test_analysis_service.py` sınırları doğrular.
