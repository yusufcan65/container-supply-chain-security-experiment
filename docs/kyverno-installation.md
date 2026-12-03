\# Kyverno Kurulum Kaydı



\*\*Deney kümesi:\*\* `kind-container-supply-chain-exp`  

\*\*Kubernetes:\*\* v1.37.0  

\*\*Kyverno:\*\* v1.20.0  

\*\*Helm chart:\*\* 3.10.0  

\*\*Tarih:\*\* 3 Aralık 2026



\## İlk kurulum denemesi



İlk kurulum başarısız oldu. `kyverno-check-legacy-policies` ön kurulum görevi, 120 saniyelik çalışma sınırına ulaştı.



Kubernetes olay kayıtlarında `reg.kyverno.io/kyverno/kyverno-cli:v1.20.0` imajının indirilmesinin yaklaşık 187 saniye sürdüğü görüldü.



Başarısız Helm kurulumu kaldırıldı. Yeniden kurulum öncesinde Helm release listesinin boş olduğu, Kyverno namespace'inde varsayılan kaynaklar dışında kaynak bulunmadığı ve Kyverno CRD'lerinin listelenmediği doğrulandı.



\## İkinci kurulum yapılandırması



Kontrol görevi devre dışı bırakılmadan çalışma sınırı 600 saniyeye yükseltilecektir.



```cmd

helm install kyverno kyverno/kyverno --version 3.10.0 --namespace kyverno --create-namespace --kube-context kind-container-supply-chain-exp --set upgrade.legacyPolicyCheck.activeDeadlineSeconds=600 --set reportsServer.enabled=true --wait --timeout 15m

```



Kurulum sonucu ve bileşenlerin durumları ayrıca kaydedilecektir.



\## Nihai kurulum sonucu — 3 Aralık 2026



Kyverno v1.20.0, Helm chart 3.10.0 kullanılarak `kind-container-supply-chain-exp` Kubernetes kümesine kurulmuştur.



İlk kurulum denemesinde `kyverno-check-legacy-policies` görevi, konteyner imajının indirilmesinin uzun sürmesi nedeniyle 120 saniyelik zaman sınırını aşmıştır.



Başarısız kurulumun kaldırılması sırasında `kyverno-scale-to-zero` Helm hook görevi tamamlanamamış, ardından `--no-hooks` seçeneği kullanılarak Helm release'i kaldırılmıştır. Yeniden kurulum öncesinde kalan kaynaklar kontrol edilmiştir.



İkinci kurulum denemesinde `upgrade.legacyPolicyCheck.activeDeadlineSeconds=600` ve `reportsServer.enabled=true` ayarları kullanılmıştır. Ön kontrol görevi başarıyla tamamlanmış; ancak admission controller, ana konteyner imajının geç indirilmesi nedeniyle Helm'in beklediği sürede hazır duruma ulaşamamıştır.



Kubernetes bileşenlerinin daha sonra hazır duruma ulaştığı gözlemlenmiş ve aynı Helm chart sürümü ile `helm upgrade` gerçekleştirilmiştir.



Nihai doğrulamada:



\- Helm release: `deployed`

\- Helm revision: `2`

\- Kyverno deployment'ları: 5/5 hazır

\- Ana Kyverno bileşenleri: `Running`

\- `NamespacedImageValidatingPolicy` CRD: mevcut



Kullanılan Helm yapılandırması, Kubernetes bileşenlerinin durumları ve CRD tanımı `evidence/environment/` dizininde saklanmıştır.



Bu doğrulama yalnızca Kyverno altyapısının kurulumunu kapsamaktadır. İmaj imzası, imzalayan kimliği ve köken doğrulama politikalarının doğru çalıştığı henüz deneysel olarak doğrulanmamıştır.





