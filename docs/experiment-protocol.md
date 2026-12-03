\# Konteyner Tedarik Zinciri Güvenliği — Deney Protokolü



\*\*Proje:\*\* container-supply-chain-security-experiment  

\*\*Protokol sürümü:\*\* 1.0  

\*\*Durum:\*\* Deney öncesi taslak



\## 1. Araştırmanın amacı



Bu çalışmanın amacı, konteyner imajlarına uygulanan üç doğrulama seviyesinin dört farklı yazılım tedarik zinciri saldırı senaryosu karşısındaki davranışlarını deneysel olarak karşılaştırmaktır.



\## 2. Doğrulama seviyeleri



\- \*\*L1 — İmza doğrulama:\*\* Belirlenen GitHub deposunun GitHub Actions iş akışlarından gelen geçerli Cosign imzalarını kabul eder.

\- \*\*L2 — İmza ve kimlik doğrulama:\*\* L1'e ek olarak imzalayan kimliğinin yetkili `release.yml` iş akışı olmasını zorunlu tutar.

\- \*\*L3 — Köken doğrulama:\*\* L2'ye ek olarak imzalı SLSA provenance kanıtının beklenen depo, branch ve build workflow bilgilerini taşımasını zorunlu tutar.



\## 3. Saldırı senaryoları



\*\*S1 — Etiket yönlendirme:\*\* Önce güvenilir imaja işaret eden değiştirilebilir bir etiketin, daha sonra yetkisiz imzalayan kimliğine sahip imaja yönlendirilmesi.



\*\*S2 — Yetkisiz imzalayan:\*\* Geçerli Cosign imzası bulunan ancak izin verilen `release.yml` kimliğinden gelmeyen bir imajın sunulması.



\*\*S3 — Beklenmeyen build süreci:\*\* Farklı bir build workflow'unda üretilmiş, ardından yetkili `release.yml` iş akışıyla imzalanmış imajın sunulması. SLSA provenance, gerçek build workflow'unu göstermelidir.



\*\*S4 — Eski sürümün yeniden sunulması:\*\* Daha önce güvenilir şekilde üretilmiş, imzalanmış ve provenance kanıtı bulunan eski bir imajın, yeni sürüm mevcutken admission aşamasına sunulması.



\## 4. Deney matrisi



| Senaryo | L1 beklenen | L2 beklenen | L3 beklenen |

|---|---|---|---|

| S1 | Kabul | Ret | Ret |

| S2 | Kabul | Ret | Ret |

| S3 | Kabul | Kabul | Ret |

| S4 | Kabul | Kabul | Kabul |



Bu tablo bir hipotezdir. Gerçek sonuçlar değiştirilmeden kaydedilecek ve hipotezlerle karşılaştırılacaktır.



\## 5. Deney kuralları



1\. Her deney için benzersiz bir kimlik kullanılacaktır.

2\. Ortam ve araç sürümleri deney öncesinde kaydedilecektir.

3\. İmajlar, değişmez digest değerleriyle tanımlanacaktır.

4\. GitHub Actions run ID, commit SHA, workflow ve imzalayan kimliği kaydedilecektir.

5\. Provenance içindeki repository, ref ve workflow bilgileri doğrulanacaktır.

6\. Her admission testinden önce hedef politikanın aktif ve `READY` olduğu doğrulanacaktır.

7\. Kubernetes'e gönderilen orijinal manifest ve sunucudan alınan yanıt ayrı dosyalarda saklanacaktır.

8\. Her testin başlangıç ve bitiş zamanı UTC olarak kaydedilecektir.

9\. Başarısız veya beklenmeyen sonuçlar silinmeyecek ya da gizlenmeyecektir.

10\. Tekrar deneyleri önceki denemelerin üzerine yazılmadan ayrı kaydedilecektir.



\## 6. Deney yöntemine ilişkin sınırlar



\- Kubernetes admission testlerinde `--dry-run=server` kullanılacaktır. Kabul kararı, uygulamanın gerçekten çalıştırıldığı anlamına gelmez.

\- S1'de Pod'un orijinal girdisi yalnızca değiştirilebilir etiketi içerecek; etiketin digest'e çözümlenmesi ayrıca kaydedilecektir.

\- S1 ve S2 aynı yetkisiz imajı kullanabilir; ancak farklı saldırı mekanizmalarını ölçtükleri açıkça belirtilecektir.

\- S3'te yetkili imza ile gerçek build kökeni farklı ayrı kanıtlar olarak doğrulanacaktır.

\- S4, canlı uygulama rollback işlemini değil, eski imajın admission aşamasında kabul edilip edilmediğini ölçecektir.

\- Test edilen politikaların sürüm güncelliğini kontrol etmesi beklenmemektedir.



\## 7. Kanıtların saklanması



Her deney kaydında mümkün olduğunca şu bilgiler bulunacaktır:



\- Deney kimliği, UTC zaman damgası ve araç sürümleri

\- Orijinal Kubernetes manifesti

\- Aktif Kyverno politika YAML dosyası ve durum bilgisi

\- Kullanılan imaj digest'i

\- GitHub Actions run ID ve commit SHA

\- Cosign imza doğrulama çıktısı

\- SLSA provenance doğrulama çıktısı

\- Kubernetes admission kararı ve hata ayrıntıları

\- Kullanılan komutlar ve çıkış kodları



\## 8. Sonuçların değerlendirilmesi



Ana çalışma 4 senaryo × 3 doğrulama seviyesi olmak üzere 12 admission kararından oluşacaktır. Ek kontrol testleri ayrı raporlanacaktır.



Gözlenen sonuçlar beklenen sonuçlarla karşılaştırılacak; farklılıklar teknik gerekçeleriyle açıklanacaktır.



Deneyler tamamlandıktan sonra akademik bildirinin yöntem, bulgular ve tartışma bölümleri yalnızca doğrulanmış kanıtlara göre güncellenecektir.



