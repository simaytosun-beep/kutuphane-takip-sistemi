# Kütüphanem – Kütüphane Kayıt ve Takip Sistemi

Python ile geliştirilen, kitap kayıtlarını ve stok durumunu yönetmeye yarayan bir masaüstü uygulamasıdır. Sakarya Üniversitesi Programlamaya Giriş dersi proje ödevi kapsamında hazırlanmıştır.

**Sürüm:** 4.1

## Projenin amacı

Kütüphanedeki kitapların kayıt altına alınmasını, aranmasını, güncellenmesini, stoklarının takip edilmesini ve ödünç verme/iade işlemlerinin yapılmasını kolaylaştırmak amaçlanmıştır. Proje ile Python'un temel programlama kavramlarının günlük hayatta karşılığı olan bir uygulama üzerinde kullanılması hedeflenmiştir.

## Uygulama ekranı

![Kütüphanem masaüstü uygulaması](screenshots/arayuz.png)

*Ekran görüntüsündeki kitap ve ödünç bilgileri örnek verilerdir.*

## Özellikler

- Kitap adı, yazar, tür ve adet bilgisiyle yeni kitap kaydı oluşturma.
- Kitapları tablo halinde listeleme.
- Yazar, kitap adı veya türe göre kısmi arama yapma.
- Kitap bilgilerini güncelleme ve mükerrer kayıtları engelleme.
- Aynı kitap ve yazar tekrar girildiğinde yeni kayıt yerine stok artırımı önerme.
- Stok miktarını güncelleme ve mevcut kopyaları adet bazında silme.
- Mevcut stoktan bir kopyayı kişi adıyla ödünç verme ve seçilen ödünç kaydını iade alma.
- Kitap çeşidi, toplam kitap, mevcut kitap ve ödünçteki kitap sayılarını gösterme.
- Hatalı ve boş girişleri kontrol etme, iptal ve onay seçenekleri sunma.
- Verileri JSON dosyasına kaydetme ve program yeniden açıldığında yükleme.

## Kullanılan teknolojiler

| Teknoloji / modül | Kullanım amacı |
| --- | --- |
| Python | Uygulamanın temel programlama dili |
| `tkinter`, `ttk` | Pencere, giriş alanları, butonlar ve tablo |
| `messagebox`, `simpledialog` | Uyarı, onay ve bilgi giriş pencereleri |
| `json` | Kitap kayıtlarını dosyadan okuma ve dosyaya yazma |
| `pathlib` | Kayıt dosyasının konumunu belirleme |
| `copy.deepcopy` | Kayıt sırasında hata oluşursa bellekteki veriyi geri alabilmek için yedekleme |

## Kurulum ve çalıştırma

Proje Python 3 ve Tkinter ile çalışır. Geliştirme sürecinde Windows üzerinde Python 3.13 kullanılmıştır. Harici Python paketi kurulmasına gerek yoktur.

1. Python'u [resmî indirme sayfasından](https://www.python.org/downloads/) kurun. Windows'ta klasik kurulum kullanıyorsanız Python'u PATH'e ekleme seçeneğini işaretleyin.
2. GitHub deposunu ZIP olarak indirin ve arşivi bir klasöre çıkartın.
3. Terminali `main.py` dosyasının bulunduğu klasörde açın.
4. Aşağıdaki komutla uygulamayı çalıştırın:

```bash
python main.py
```

Sisteminizde Python komutu `python3` veya `py` olarak tanımlıysa ilgili komutu kullanabilirsiniz.

Tkinter kurulumunu kontrol etmek için `python -m tkinter` komutu kullanılabilir. Tkinter'ın ayrı bir işletim sistemi paketi olduğu Linux kurulumlarında ilgili paket gerekebilir.

İlk çalıştırmada kayıtlı kitap yoksa boş bir tablo açılır. İlk başarılı veri değişikliğinde `kitaplar.json` dosyası otomatik oluşturulur.

## Kullanım rehberi

| İşlem | Uygulama adımı |
| --- | --- |
| Kitap ekle | Formu doldurun ve **Kitap ekle** butonuna basın. |
| Aynı kitaptan stok ekle | Aynı kitap adı ve yazarıyla ekleme yapın, stok artışını onaylayın. |
| Kitap ara | Arama türünü seçin, arama metnini yazın ve **Ara** butonuna basın. |
| Tüm kitapları göster | **Tüm kitaplar** butonuyla arama filtresini kaldırın. |
| Kitap güncelle | Tablodan kitabı seçin, ad/yazar/tür bilgilerini düzenleyin ve **Kitap güncelle** butonuna basın. |
| Kitap sil | Kitabı seçin, silinecek mevcut kopya adedini girin ve onaylayın. |
| Ödünç ver | Kitabı seçin ve ödünç alan kişinin adını girin. Her işlem bir kopyayı temsil eder. |
| İade al | Kitabı seçin, açılan listeden iade eden kişinin ödünç kaydını seçin. |
| Stok güncelle | Kitabı seçin ve yeni toplam adedi girin. |
| Formu temizle | Yeni bir kayıt oluşturmak için formu ve tablo seçimini temizleyin. |

Üstteki istatistikler arama sonuçlarını değil, tüm kütüphanenin güncel durumunu gösterir.

## Veri yapısı ve stok mantığı

Kitaplar bir Python listesinde, her kitap ise bir sözlük olarak tutulur. Örnek JSON kaydı:

```json
[
    {
        "id": 1,
        "ad": "Küçük Prens",
        "yazar": "Antoine de Saint-Exupéry",
        "kategori": "Hikâye",
        "toplam_adet": 5,
        "odunc_alanlar": ["Örnek Okur"]
    }
]
```

Mevcut adet ayrı bir veri olarak saklanmaz. Aşağıdaki hesaplama ile bulunur:

```python
mevcut = kitap["toplam_adet"] - len(kitap["odunc_alanlar"])
```

Örnekte toplam 5 kopya vardır; 1 kopya ödünçte, 4 kopya mevcuttur. Ödünç verirken listeye bir kişi adı eklenir, iade alırken ilgili kayıt listeden çıkarılır. Ödünçteki kopyalar silinemez ve toplam stok ödünçteki kopya sayısının altına düşürülemez.

Kitap adı ve yazar birlikte kontrol edilerek mükerrer kayıt engellenir. Arama ve benzersizlik kontrollerinde harf büyüklüğü ve fazladan boşluklar dikkate alınmaz.

Veriler `main.py` ile aynı klasördeki `kitaplar.json` dosyasına UTF-8 biçiminde yazılır. Dosya yazma hatalarına karşı geçici dosya ve bellek yedeği kullanılır. Geçersiz kayıt dosyası açılırsa uygulama uyarı verir ve dosyanın üzerine yazmadan kapanır.

## Kaynak kodunun yapısı

Uygulama başlangıç düzeyinde okunabilirliği korumak için tek bir Python dosyasında geliştirilmiştir. `main.py` şu bölümlere ayrılmıştır:

1. **Kütüphaneler ve ayarlar:** Modüller, dosya yolu, renk ve pencere ayarları.
2. **JSON dosya işlemleri:** Kayıtların yüklenmesi, doğrulanması ve saklanması.
3. **Yardımcı kontrol fonksiyonları:** Kitap bulma, metin karşılaştırma, benzersizlik ve adet kontrolü.
4. **Kitap ve stok işlemleri:** Temel kitap ekleme, arama, güncelleme, silme, ödünç verme, iade ve istatistik fonksiyonları.
5. **Görsel arayüz:** Arayüz yardımcıları, buton işlemleri, tasarım ve olay bağlantıları.
6. **Programı başlatma:** Uygulamanın ana penceresini açma.

Projede değişkenler, listeler, sözlükler, koşullar (`if`), döngüler (`for`, `while`), fonksiyonlar (`def`), hata yönetimi (`try`, `except`) ve dosya işlemleri kullanılmıştır.

## Yapay zeka kullanımı ve geliştirme süreci

Projenin geliştirilmesinde **ChatGPT** kullanılmıştır. Yapay zeka; proje fikrinin oluşturulması, algoritmanın planlanması, Python kodlarının üretilmesi, hata ayıklama, test senaryoları, Tkinter arayüzü, kodun yeniden düzenlenmesi ve README dosyasının hazırlanması aşamalarında yardımcı olmuştur.

İlk olarak terminal üzerinden çalışan bir sürüm geliştirilmiştir. Yapılan denemeler ve geri bildirimler sonucunda boş kütüphane kontrolleri, tekrar eden kayıtlar, hatalı girişlerin yeniden sorulması, stok yönetimi ve ödünçteki kopyaların korunması gibi özellikler eklenmiştir. Daha sonra temel kitap işlemleri korunarak görsel arayüz oluşturulmuş ve kaynak kodu Türkçe açıklamalarla düzenlenmiştir.

| Sürüm | Geliştirme |
| --- | --- |
| 1.0 | Temel kitap işlemleri ve terminal menüsü |
| 2.0 | Girdi doğrulama ve mükerrer kayıt kontrolleri |
| 3.0 | Stok yönetimi ve birden fazla ödünç kaydı |
| 3.1–3.2 | Hatalı girişlerin tekrar sorulması ve işlem iptalinin standartlaştırılması |
| 3.3–3.6 | Ayrıntılı arama, kitap numarası ve menü seçim kontrolleri |
| 3.7 | Adet bazlı silme ve ödünçteki kopyaların korunması |
| 3.8 | Değişiklik yapılmayan güncellemelerin tespiti |
| 4.0 | Tkinter masaüstü arayüzü |
| 4.1 | Kod bölümlerinin ve Türkçe açıklamaların düzenlenmesi |

## Dosya yapısı

```text
kutuphane-takip-sistemi/
├── main.py
├── README.md
├── kitaplar.json
├── .gitignore
└── screenshots/
    └── arayuz.png
```

`kitaplar.json` dosyası, uygulamanın ilk kullanımında örnek kitap kayıtlarının görüntülenebilmesi için projeye dahil edilmiştir. Yapılan değişiklikler bu dosyaya otomatik olarak kaydedilir. Örnek kayıtlar dışında gerçek kişisel veriler içermez.

Uygulama yerel ve tek kullanıcılıdır; okur üyeliği, çevrimiçi veritabanı ve ödünç geçmişi arşivi içermez.
