# CONTENT_REQUIRED · Berke Tekstil web sitesi

Sitede yalnızca doğrulanmış bilgi yayınlanıyor. Aşağıdaki bilgiler gelene kadar ilgili alanlar gizli kalır ya da ziyaretçiyi teklif formuna yönlendirir.
Bilgilerin girileceği yer her maddenin yanında yazıyor. Değiştirdikten sonra `python3 build.py` çalıştırıp commit edin.

Son güncelleme: 17 Aralık 2026

---

## Öncelik 1 · Yayın öncesi veya hemen sonrası

| # | Gerekli bilgi | Neden | Nereye |
|---|---|---|---|
| 1 | **Form entegrasyonu** (ör. Formspree endpoint URL'si) | Şu an form bağlı değil. Ziyaretçi "çevrimiçi form bağlı değil" uyarısı ve hazır e-posta taslağı görüyor; talep otomatik iletilmiyor. | `content/site.yml` → `form_endpoint` |
| 2 | Taleplerin düşeceği **e-posta adresi** (Formspree hesabındaki alıcı) | Formun nereye ulaşacağı | Formspree panelinde |
| 3 | **Tam ticari unvan** (ör. "… Tekstil San. ve Tic. Ltd. Şti.") | Footer telif satırı ve yapılandırılmış veri (`legalName`) | `content/site.yml` → `company_legal_name` |
| 4 | **KVKK aydınlatma metni** ve **gizlilik politikası** (hukuken onaylı) | Form kişisel veri topluyor; aydınlatma metni gerekli | Metinler hazır olunca sayfa eklenir, `content/site.yml` → `legal[].url` |
| 5 | **Çerez politikası** (gerekiyorsa) | Şu an analitik ya da çerez kullanılmıyor. Google Maps gömülü harita üçüncü taraf çerezi bırakabilir. | `content/site.yml` → `legal` |

### Form entegrasyonu için gereken değişken
- `form_endpoint`: Formspree (ya da eşdeğer) form URL'si. Gizli anahtar gerekmez, URL herkese açıktır.
- Sunucu tarafında API anahtarı veya SMTP bilgisi **kullanılmıyor**; sitede de saklanmıyor.
- Formspree kurulursa: hesapta reCAPTCHA ya da honeypot açık olmalı. Formda `_gotcha` alanı hazır.
- Dosya ekleri: Formspree'de dosya yükleme plan türüne bağlı. Plan seçerken kontrol edin; desteklenmiyorsa ziyaretçiye e-posta yolu önerilir (form notunda yazıyor).

## Öncelik 2 · Ürün ve teknik bilgiler (ürün grubu başına)

Ürün sayfalarındaki "Teknik bilgiler ve özelleştirme" bölümü şu an yalnızca mevcut onaylı metinlerden oluşuyor. Aşağıdakiler gelince satır olarak eklenir:

| Bilgi | Ev | Otel | Bebek | Hoodie | Deniz & Spa | Çanta |
|---|---|---|---|---|---|---|
| Minimum sipariş miktarı (MOQ) | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Numune süresi | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Üretim süresi | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Kumaş içeriği (ör. %100 pamuk) | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Gramaj / GSM aralığı | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Standart ölçüler | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| Renk seçenekleri | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |

- Nereye: `content/tr.yml` ve `content/en.yml` → `products.<grup>.specs` listesine `[alan, değer]` satırı. Alan anahtarları: `material`, `composition`, `gsm`, `dimensions`, `colors`, `embroidery`, `printing`, `labeling`, `packaging`, `moq`, `sampling_lead`, `production_lead`, `quality_control`.
- MOQ ve süreler girildiğinde şablondaki "bilgi alın" satırları kaldırılmalı (`src/templates/product.html`).
- **Bebek önlüğü:** İngilizce açıklamada "cotton" kullanılmadı; kumaş içeriği doğrulanırsa "Soft terry cotton bib…" yapılabilir.
- **SSS cevapları:** MOQ, süre ve sevkiyat cevapları bu bilgiler gelince netleştirilmeli (`content/*.yml` → `faq`).
- **Yurt dışı sevkiyat:** SSS'te "Almanya dahil farklı pazarlardaki markalarla çalışıyoruz" yazıyor. Bu ifade sitenin önceki onaylı metninden alındı; Berke Tekstil tarafından teyit edilmeli.

## Öncelik 3 · Güven ve kalite

Hepsi `content/site.yml` → `verified` altına girilir. Boş alanlar sitede görünmez.

- Aylık üretim kapasitesi (`capacity`)
- İhracat pazarları (`markets`)
- Makine parkı, ör. nakış makinesi sayısı veya kafa sayısı (`equipment`)
- Tesis alanı (`factory_size`)
- **Sertifikalar** (`certificates`): yalnızca geçerli belgesi olanlar. PDF'ler `assets/docs/` altına konur.
  OEKO-TEX, GOTS, ISO, BSCI gibi hiçbir sertifika **belge görülmeden eklenmemeli**.
- **Seçili üretim projeleri** (`projects`): yalnızca müşterinin yayın onayı verdiği işler. Görsel, kısa başlık ve açıklama (TR ve EN). Liste boşken bölüm gizli.
- Müşteri adı, logo, referans ve yorum: yazılı onay olmadan yayınlanmamalı.

## Öncelik 4 · Görseller

### 4.1 Gerçek atölye fotoğrafları (fotoğraf brifi)
Şu an Hakkımızda bölümü yalnızca metinden oluşuyor. Tesis ve çalışanlarla ilgili hiçbir iddiada yapay zekâ ya da stok görsel kullanılmamalı.

| Konu | Oran | Kompozisyon | Kullanım yeri |
|---|---|---|---|
| Atölye genel görünüm | 3:2 yatay | Doğal ışık, derinlik; makineler ve masa düzeni. Yüz zorunlu değil. | Hakkımızda bölümü (sağ sütun) |
| Nakış makinesi | 4:5 dikey | Yakın plan: kasnak, iğne, işlenen logo | Ürün sayfası "Teknik bilgiler" (şu anki video yerine) |
| Dikim | 4:5 dikey | Eller ve kumaş; makine ayağı ve dikiş hattı net | Üretim bölümü |
| Kumaş kontrolü | 5:4 yatay | Kontrol masası, ışık, ölçüm | Kalite bölümü |
| Paketleme | 5:4 yatay | Etiketli ürün, katlama, koli | Kalite / süreç |
| Sevkiyata hazırlık | 3:2 yatay | Etiketli koliler, palet | Süreç |

- Teknik: en az 2400 px uzun kenar, JPG, renk profili sRGB. Çalışanlar görünecekse yazılı izin alınmalı.
- Dosyalar `assets/media/atelier/` klasörüne konur, ardından `python3 tools/make_variants.py` çalıştırılır.

### 4.2 Telif ve kaynak kontrolü (yayın öncesi)
- `assets/media/hero/01-el-iscilik*`: el işçiliği fotoğrafı üçüncü taraf kaynaklı. Kullanım izni alınmalı ya da kendi çekimimizle değiştirilmeli.
- `assets/media/hero/02-made-in-turkiye*` ve `03-etiket*`: kaynak görseller üçüncü taraf kaynaklıydı (logo temizlendi). Lisans durumu teyit edilmeli.
- Brief'te "Sizin etiketiniz" karesi için boş dokuma etiket tercih ediliyor. Şu an karede, daha önce istendiği gibi Berke logolu etiket var. Onaylı bir boş etiket fotoğrafı gelirse `assets/media/hero/03-etiket.jpg` (ve `-m.jpg`) aynı adla değiştirilir.
- Ürün ve kapak görselleri temsili görsellerdir. Gerçek ürün fotoğrafları geldikçe aynı dosya adlarıyla değiştirilebilir.

### 4.3 Fronte Home
- Resmî Fronte Home logosu, ürün ve ambalaj fotoğrafları
- Resmî web sitesi veya mağaza URL'si. Doğrulanana kadar bağlantı verilmiyor.

## Öncelik 5 · Kurumsal katalog (PDF)
- Dosya yolu: `assets/docs/berke-textile-company-profile.pdf`
- Dosya bu yolda olduğunda "Kurumsal Kataloğu İndir / Download Company Profile" düğmesi teklif bölümünde kendiliğinden görünür. Dosya yokken düğme gizli.
- İçerik önerisi (8–12 sayfa, İngilizce): kapak · şirket özeti · üretim yetkinlikleri · koleksiyonlar · kumaş ve özelleştirme · üretim süreci · kalite güvencesi · doğrulanmış sertifikalar · atölye fotoğrafları · numune ve sipariş koşulları · iletişim.
- Yalnızca bu dosyada listelenen ve doğrulanmış bilgiler kullanılmalı.

## Diğer
- Almanca sürüm: `content/de.yml` hazırlanıp `site.yml` → `languages` listesine `de` eklenince menüde görünür. Pasif "DE" bağlantısı kaldırıldı.
- Google Search Console: doğrulama etiketi eklendi (`site.yml` → `google_site_verification`). Doğrulamadan sonra `sitemap.xml` gönderilmeli.
- Harita: işaretçinin konumu `site.yml` → `company.maps_q` ile belirleniyor; yerinde kontrol edilmeli.
