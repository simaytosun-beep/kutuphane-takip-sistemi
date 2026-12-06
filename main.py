# Kütüphanem - Sürüm 4.1 (Kod düzeni ve açıklamalar)
# Programlamaya Giriş - Python ile Kütüphane Kayıt ve Takip Sistemi
# V4.0 iş kuralları, JSON veri yapısı ve ekran görünümü korunmuştur.
#
# Okuma sırası: Ayarlar -> Dosya işlemleri -> Yardımcı fonksiyonlar
# -> Kitap işlemleri -> Tkinter bağlantıları ve tasarım -> Başlatma.


# ========================================================================
# 1. KÜTÜPHANELER VE AYARLAR
# Gerekli modüller, dosya yolu, renkler ve pencere boyutları.
# ========================================================================

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from copy import deepcopy
import json
from pathlib import Path

# Kayıt dosyası main.py ile aynı klasörde bulunur.
DOSYA = Path(__file__).resolve().parent / "kitaplar.json"

# Görünümü değiştirmek için öncelikle bu ayarları düzenleyin.
PENCERE_BOYUTU = "1160x720"
MIN_PENCERE_BOYUTU = (850, 690)
IADE_PENCERE_BOYUTU = "400x320"
YAZI_TIPI = "Segoe UI"

RENK_ARKA_PLAN = "#edf2f4"
RENK_BASLIK = "#183b40"
RENK_BEYAZ = "white"
RENK_VURGU = "#21636a"
RENK_AKTIF = "#184c52"
RENK_TABLO_BASLIGI = "#dce7e8"
RENK_ALT_BASLIK = "#c6e0df"
RENK_KENAR = "#d7e1e3"
RENK_IKINCIL_METIN = "#52646b"
RENK_MEVCUT = "#16704b"
RENK_ODUNCTE = "#9a570b"

# ========================================================================
# 2. JSON DOSYA İŞLEMLERİ
# Kayıtları yükleme, doğrulama ve güvenli kaydetme.
# ========================================================================

def kitaplari_yukle():
    """JSON kayıtlarını okur; eski sürüm kayıtlarını yeni yapıya dönüştürür."""
    if not DOSYA.exists():
        return []
    with open(DOSYA, "r", encoding="utf-8") as dosya:
        kitaplar = json.load(dosya)
    if not isinstance(kitaplar, list):
        raise ValueError("Kitap dosyası bir liste içermelidir.")

    # Kayıtları tek tek denetle; bozuk veriyi sessizce silme.
    numaralar = []
    for kitap in kitaplar:
        if not isinstance(kitap, dict):
            raise ValueError("Geçersiz kitap kaydı.")
        if type(kitap.get("id")) is not int or kitap["id"] < 1:
            raise ValueError("Geçersiz kitap numarası.")
        if kitap["id"] in numaralar:
            raise ValueError("Tekrarlanan kitap numarası.")
        numaralar.append(kitap["id"])
        for alan in ["ad", "yazar", "kategori"]:
            if not isinstance(kitap.get(alan), str) or not kitap[alan].strip():
                raise ValueError("Eksik veya geçersiz kitap bilgisi.")

        # Eski sürümde her kayıt yalnızca bir fiziksel kitabı temsil ediyordu.
        if "toplam_adet" not in kitap and "odunc_alanlar" not in kitap:
            durum = kitap.get("durum")
            kisi = kitap.get("odunc_alan")
            if durum not in ["Mevcut", "Ödünçte"] or not isinstance(kisi, str):
                raise ValueError("Geçersiz eski kitap kaydı.")
            if (durum == "Ödünçte") != bool(kisi.strip()):
                raise ValueError("Eski ödünç bilgileri uyuşmuyor.")
            kitap["toplam_adet"] = 1
            kitap["odunc_alanlar"] = [kisi.strip()] if durum == "Ödünçte" else []
            del kitap["durum"]
            del kitap["odunc_alan"]

        adet = kitap.get("toplam_adet")
        alanlar = kitap.get("odunc_alanlar")
        if type(adet) is not int or adet < 1:
            raise ValueError("Geçersiz toplam adet.")
        if not isinstance(alanlar, list):
            raise ValueError("Geçersiz ödünç listesi.")
        if len(alanlar) > adet:
            raise ValueError("Ödünç sayısı toplam adedi aşamaz.")
        for kisi in alanlar:
            if not isinstance(kisi, str) or not kisi.strip():
                raise ValueError("Geçersiz ödünç alan bilgisi.")
    return kitaplar


def kitaplari_kaydet(kitaplar):
    """Önce geçici dosyaya yazar, sonra asıl kayıt dosyasını değiştirir."""
    # Asıl dosyayı, yeni kayıt tamamen yazıldıktan sonra değiştir.
    gecici = DOSYA.with_suffix(".tmp")
    with open(gecici, "w", encoding="utf-8") as dosya:
        json.dump(kitaplar, dosya, ensure_ascii=False, indent=4)
    gecici.replace(DOSYA)


# ========================================================================
# 3. YARDIMCI KONTROL FONKSİYONLARI
# Kitap bulma, metin karşılaştırma, benzersizlik ve adet kontrolleri.
# ========================================================================

def kitap_bul(kitaplar, kitap_id):
    """Kitap numarasına göre sözlüğü bulur; kayıt yoksa hata verir."""
    for kitap in kitaplar:
        if kitap["id"] == kitap_id:
            return kitap
    raise ValueError("Bu numaraya ait kitap bulunamadı.")


def metni_duzenle(metin):
    """Aramada boşluk ve büyük/küçük harf farklılıklarını yok sayar."""
    # Türkçe ve yabancı isimlerde I, İ, ı, i aynı kabul edilir.
    return " ".join(metin.split()).replace("İ", "i").replace("ı", "i").casefold()


def ayni_kitaplari_bul(kitaplar, ad, yazar, haric_id=None):
    """Adı ve yazarı eşleşen kayıtları bulur; güncellemede seçili kaydı dışarıda tutar."""
    sonuclar = []
    for kitap in kitaplar:
        if kitap["id"] == haric_id:
            continue
        if (metni_duzenle(kitap["ad"]) == metni_duzenle(ad)
                and metni_duzenle(kitap["yazar"]) == metni_duzenle(yazar)):
            sonuclar.append(kitap)
    return sonuclar


def tekrar_kontrolu(kitaplar, ad, yazar, haric_id=None):
    """Aynı kitap-yazar ikilisinin ikinci kez kaydedilmesini önler."""
    if ayni_kitaplari_bul(kitaplar, ad, yazar, haric_id):
        raise ValueError("Bu kitap ve yazar zaten kayıtlı.")


def pozitif_adet_kontrolu(adet):
    """Adedin pozitif bir tam sayı olmasını zorunlu kılar."""
    if type(adet) is not int or adet < 1:
        raise ValueError("Adet pozitif bir tam sayı olmalıdır.")


def mevcut_adet(kitap):
    """Toplam kopyadan ödünçteki kopyaları çıkarır."""
    # Mevcut stok ayrıca kaydedilmez; her zaman yeniden hesaplanır.
    return kitap["toplam_adet"] - len(kitap["odunc_alanlar"])


# ========================================================================
# 4. KİTAP VE STOK İŞLEMLERİ
# Tkinter olmadan da çalışan asıl iş kuralları.
# ========================================================================

def kitap_ekle(kitaplar, ad, yazar, kategori, adet=1):
    """Geçerli ve benzersiz bir kitap kaydı oluşturur, listeye ekler."""
    ad, yazar, kategori = ad.strip(), yazar.strip(), kategori.strip()
    if not ad or not yazar or not kategori:
        raise ValueError("Kitap adı, yazar ve kategori boş bırakılamaz.")
    pozitif_adet_kontrolu(adet)
    tekrar_kontrolu(kitaplar, ad, yazar)
    # Var olan en büyük kitap numarasının bir fazlasını kullan.
    yeni_id = 1
    for kitap in kitaplar:
        if kitap["id"] >= yeni_id:
            yeni_id = kitap["id"] + 1
    # Her kitap bir sözlük, bütün kayıtlar ise bir liste içinde tutulur.
    yeni_kitap = {
        "id": yeni_id, "ad": ad, "yazar": yazar, "kategori": kategori,
        "toplam_adet": adet, "odunc_alanlar": []
    }
    kitaplar.append(yeni_kitap)
    return yeni_kitap


def kitap_ara(kitaplar, aranan, alan):
    """Seçilen alanda büyük/küçük harf duyarsız, kısmi arama yapar."""
    aranan = metni_duzenle(aranan)
    if not aranan:
        raise ValueError("Arama metni boş olamaz.")
    if alan not in ["yazar", "ad", "kategori"]:
        raise ValueError("Geçersiz arama alanı.")
    sonuclar = []
    for kitap in kitaplar:
        if aranan in metni_duzenle(kitap[alan]):
            sonuclar.append(kitap)
    return sonuclar


def kitap_guncelle(kitaplar, kitap_id, ad, yazar, kategori):
    """Kitabın adını, yazarını ve türünü günceller; stok bilgisine dokunmaz."""
    kitap = kitap_bul(kitaplar, kitap_id)
    ad, yazar, kategori = ad.strip(), yazar.strip(), kategori.strip()
    if not ad or not yazar or not kategori:
        raise ValueError("Kitap adı, yazar ve kategori boş bırakılamaz.")
    tekrar_kontrolu(kitaplar, ad, yazar, kitap_id)
    kitap["ad"] = ad
    kitap["yazar"] = yazar
    kitap["kategori"] = kategori


def stok_guncelle(kitaplar, kitap_id, yeni_toplam):
    """Toplam adedi değiştirir; ödünçteki kopyaları korur."""
    kitap = kitap_bul(kitaplar, kitap_id)
    pozitif_adet_kontrolu(yeni_toplam)
    if yeni_toplam < len(kitap["odunc_alanlar"]):
        raise ValueError("Toplam adet ödünçteki kitap sayısından az olamaz.")
    kitap["toplam_adet"] = yeni_toplam


def kitap_sil(kitaplar, kitap_id, adet):
    """Yalnızca mevcut kopyaları siler; stok sıfırlanırsa kaydı kaldırır."""
    kitap = kitap_bul(kitaplar, kitap_id)
    pozitif_adet_kontrolu(adet)
    if adet > mevcut_adet(kitap):
        raise ValueError("Yeterli mevcut stok yok. Ödünçteki kitaplar silinemez.")
    # Yalnızca mevcut kopyalar çıkarılır. Son kopyada kayıt silinir.
    kitap["toplam_adet"] -= adet
    if kitap["toplam_adet"] == 0:
        kitaplar.remove(kitap)


def odunc_ver(kitaplar, kitap_id, kisi):
    """Mevcut stoktan bir kopyayı kişinin adına ödünç kaydeder."""
    kitap = kitap_bul(kitaplar, kitap_id)
    if mevcut_adet(kitap) == 0:
        raise ValueError("Mevcut stok yok.")
    kisi = kisi.strip()
    if not kisi:
        raise ValueError("Ödünç alan kişinin adı boş olamaz.")
    # Her liste elemanı bir fiziksel kopyayı temsil eder.
    kitap["odunc_alanlar"].append(kisi)


def iade_al(kitaplar, kitap_id, sira):
    """Seçilen ödünç kaydını listeden çıkararak bir kopyayı iade alır."""
    kitap = kitap_bul(kitaplar, kitap_id)
    alanlar = kitap["odunc_alanlar"]
    if not alanlar:
        raise ValueError("Bu kitaptan ödünç verilmiş kopya yok.")
    if type(sira) is not int or not 1 <= sira <= len(alanlar):
        raise ValueError("Geçersiz ödünç kayıt numarası.")
    # Ekrandaki sıra 1'den, Python liste indeksi 0'dan başlar.
    alanlar.pop(sira - 1)


def istatistikler(kitaplar):
    """Toplam, mevcut ve ödünçteki fiziksel kopya sayılarını döndürür."""
    toplam = 0
    oduncte = 0
    for kitap in kitaplar:
        toplam += kitap["toplam_adet"]
        oduncte += len(kitap["odunc_alanlar"])
    return toplam, toplam - oduncte, oduncte

# ========================================================================
# 5. GÖRSEL ARAYÜZ (TKINTER)
# Buton işlemleri ile ekran tasarımı ayrı alt bölümlerde yer alır.
# ========================================================================

def arayuz_baslat():
    """Pencereyi hazırlar, işlemleri butonlara bağlar ve uygulamayı çalıştırır."""
    pencere = tk.Tk()
    # Ekrana geçmeden önce kayıtları yükle. Dosya bozuksa üzerine yazma.
    try:
        kitaplar = kitaplari_yukle()
    except (OSError, ValueError) as hata:
        messagebox.showerror("Dosya hatası", f"Kayıtlar korunarak program kapatılacak.\n{hata}", parent=pencere)
        pencere.destroy()
        return

    # ========================================================================
    # 5.1. ARAYÜZ YARDIMCI FONKSİYONLARI
    # Ekranı yenileme, veri alma, uyarılar ve kayıt işlemleri.
    # ========================================================================

    # Fonksiyonlar burada tanımlanır; aşağıda oluşturulan bileşenleri
    # ancak kullanıcı etkileşime geçtiğinde kullanırlar.

    def detay_goster(metin):
        """Ödünç alanlar metin alanını yeniler ve elle değiştirilmesini önler."""
        detay_yazi.configure(state="normal")
        detay_yazi.delete("1.0", "end")
        detay_yazi.insert("1.0", metin)
        detay_yazi.configure(state="disabled")

    def hata_goster(metin):
        """Kullanıcıya uyarı penceresi gösterir."""
        messagebox.showwarning("Uyarı", str(metin), parent=pencere)

    def form_temizle():
        """Giriş alanlarını ve tablo seçimini yeni kayıt için sıfırlar."""
        ad_var.set("")
        yazar_var.set("")
        kategori_var.set("")
        adet_var.set("1")
        secili_bilgi.set("Yeni kayıt için formu doldurun.")
        if tablo.selection():
            tablo.selection_remove(*tablo.selection())
        detay_goster("Ödünç bilgileri için tablodan bir kitap seçin.")

    def tablo_yenile(sonuclar=None):
        """Kitap tablosunu ve tüm kütüphanenin sayaçlarını yeniler."""
        # İstatistikler her zaman tüm kütüphaneyi, tablo ise arama sonucunu gösterir.
        for satir in tablo.get_children():
            tablo.delete(satir)
        if sonuclar is None:
            sonuclar = kitaplar
        for kitap in sonuclar:
            tablo.insert("", "end", iid=str(kitap["id"]), values=(kitap["id"], kitap["ad"], kitap["yazar"], kitap["kategori"], kitap["toplam_adet"], mevcut_adet(kitap), len(kitap["odunc_alanlar"])), tags=("tukendi",) if mevcut_adet(kitap) == 0 else ())
        toplam, mevcut, oduncte = istatistikler(kitaplar)
        for etiket, deger in zip(sayaclar, [len(kitaplar), toplam, mevcut, oduncte]):
            etiket.config(text=str(deger))
        form_temizle()

    def secili_kitap():
        """Tabloda seçili kitabı bulur; seçim yoksa uyarı verir."""
        if not kitaplar:
            hata_goster("Kütüphanede kayıtlı kitap yok.")
            return None
        secim = tablo.selection()
        if not secim:
            hata_goster("Lütfen tablodan bir kitap seçiniz.")
            return None
        return kitap_bul(kitaplar, int(secim[0]))

    def kitap_secildi(olay=None):
        """Seçilen kitabın bilgilerini formda ve ödünç alanlar bölümünde gösterir."""
        secim = tablo.selection()
        if not secim:
            return
        kitap = kitap_bul(kitaplar, int(secim[0]))
        ad_var.set(kitap["ad"])
        yazar_var.set(kitap["yazar"])
        kategori_var.set(kitap["kategori"])
        adet_var.set("1")
        secili_bilgi.set(f'Seçili kitap: {kitap["id"]} numaralı kayıt')
        # V3.8'deki gibi her ödünç kopyası ayrı kayıt olarak gösterilir.
        detay_goster(", ".join(kitap["odunc_alanlar"]) or "Bu kitaptan ödünç verilen kopya yok.")

    def islemi_kaydet(fonksiyon, *parametreler):
        """İş fonksiyonunu çağırır ve JSON dosyasına yazar; hata olursa geri alır."""
        # Dosya yazılamazsa bellekteki değişikliği de geri al.
        yedek = deepcopy(kitaplar)
        try:
            fonksiyon(kitaplar, *parametreler)
            kitaplari_kaydet(kitaplar)
        except (OSError, ValueError) as hata:
            kitaplar[:] = yedek
            hata_goster(f"İşlem tamamlanamadı: {hata}")
            return False
        return True

    def sonuc_goster(metin):
        """Başarılı işlem sonrası ekranı yeniler ve sonuç mesajını gösterir."""
        arama_var.set("")
        tablo_yenile()
        durum.set(metin)
        messagebox.showinfo("Kütüphanem", metin, parent=pencere)

    def adet_iste(baslik, mesaj, en_az=1, en_cok=None, ilk=None):
        """Geçerli adet girilene veya kullanıcı vazgeçene kadar sayı ister."""
        # Geçersiz girişte aynı pencere tekrar açılır; seçilen kitap korunur.
        while True:
            giris = simpledialog.askstring(baslik, mesaj, initialvalue=ilk if ilk is not None else "", parent=pencere)
            if giris is None:
                return None
            try:
                adet = int(giris)
            except ValueError:
                hata_goster("Lütfen bir tam sayı giriniz.")
                continue
            if adet < en_az:
                hata_goster(f"En az {en_az} girilmelidir.")
            elif en_cok is not None and adet > en_cok:
                hata_goster(f"Yeterli mevcut stok yok. En fazla {en_cok} adet seçilebilir.")
            else:
                return adet

    # ========================================================================
    # 5.2. BUTONLARIN İŞLEM FONKSİYONLARI
    # Her butonun yaptığı işlem; asıl kitap fonksiyonları burada çağrılır.
    # ========================================================================

    def ekle_tikla():
        """Formdan yeni kayıt oluşturur veya mevcut kitabın stok artışını onaylatır."""
        ad, yazar, kategori = ad_var.get().strip(), yazar_var.get().strip(), kategori_var.get().strip()
        if not ad or not yazar:
            hata_goster("Kitap adı ve yazar boş bırakılamaz.")
            return
        try:
            adet = int(adet_var.get())
            pozitif_adet_kontrolu(adet)
        except ValueError:
            hata_goster("Kitap adedi pozitif bir tam sayı olmalıdır.")
            form_girisleri[3].focus_set()
            return
        ayni = ayni_kitaplari_bul(kitaplar, ad, yazar)
        if len(ayni) > 1:
            hata_goster("Birden fazla eski kayıt bulundu. Tablodan seçip Stok güncelle kullanın.")
            return
        if ayni:
            kitap = ayni[0]
            if not messagebox.askyesno("Mevcut kayıt", f'Bu kitap zaten kayıtlı. Mevcut toplam {kitap["toplam_adet"]}. Stok {adet} adet artırılsın mı?', parent=pencere):
                return
            if islemi_kaydet(stok_guncelle, kitap["id"], kitap["toplam_adet"] + adet):
                sonuc_goster("Stok artırıldı.")
        else:
            if not kategori:
                hata_goster("Kitap türü boş bırakılamaz.")
                return
            if islemi_kaydet(kitap_ekle, ad, yazar, kategori, adet):
                sonuc_goster("Kitap eklendi.")

    def guncelle_tikla():
        """Seçili kitabın değişen bilgilerini kaydeder; değişiklik yoksa bildirir."""
        kitap = secili_kitap()
        if kitap is None:
            return
        # Seçilen kitabın mevcut bilgileri formda görünür. Boşluk kabul edilmez.
        yeni = [ad_var.get().strip(), yazar_var.get().strip(), kategori_var.get().strip()]
        if not all(yeni):
            hata_goster("Kitap adı, yazar ve tür boş bırakılamaz.")
            return
        if yeni == [kitap["ad"], kitap["yazar"], kitap["kategori"]]:
            durum.set("Kitap bilgilerinde herhangi bir değişiklik yapılmadı.")
            messagebox.showinfo("Kütüphanem", durum.get(), parent=pencere)
            return
        if islemi_kaydet(kitap_guncelle, kitap["id"], *yeni):
            sonuc_goster("Kitap güncellendi.")

    def sil_tikla():
        """Silinebilecek adedi kontrol eder ve kullanıcıdan onay ister."""
        kitap = secili_kitap()
        if kitap is None:
            return
        mevcut = mevcut_adet(kitap)
        if mevcut == 0:
            hata_goster("Silinebilecek mevcut kopya yok. Ödünçteki kitaplar silinemez.")
            return
        adet = adet_iste("Kitap sil", f'{kitap["ad"]}\nSilinebilecek adet: {mevcut}\nÖdünçteki kopyalar korunur.\nSilinecek adet:', en_cok=mevcut)
        if adet is None:
            return
        mesaj = f'{kitap["ad"]} kitabından {adet} adet silinsin mi?'
        if adet == kitap["toplam_adet"]:
            mesaj += "\nTüm kopyalar silinecek ve kitap kaydı kaldırılacak."
        if messagebox.askyesno("Silme onayı", mesaj, parent=pencere):
            if islemi_kaydet(kitap_sil, kitap["id"], adet):
                sonuc_goster(f"{adet} adet kitap silindi.")

    def odunc_tikla():
        """Stok ve kişi adı kontrolünden sonra bir kopya ödünç verir."""
        kitap = secili_kitap()
        if kitap is None:
            return
        if mevcut_adet(kitap) == 0:
            hata_goster("Ödünç verilebilecek mevcut stok yok.")
            return
        while True:
            kisi = simpledialog.askstring("Ödünç ver", f'{kitap["ad"]}\nÖdünç alan kişinin adı:', parent=pencere)
            if kisi is None:
                return
            if kisi.strip():
                break
            hata_goster("Ödünç alan kişinin adı boş olamaz.")
        if islemi_kaydet(odunc_ver, kitap["id"], kisi):
            sonuc_goster("Kitap ödünç verildi.")

    def iade_tikla():
        """Seçili kitap için iade penceresini açar ve iade işlemini kaydeder."""
        kitap = secili_kitap()
        if kitap is None:
            return
        if not kitap["odunc_alanlar"]:
            hata_goster("Bu kitaptan ödünç verilmiş kopya yok.")
            return
        # İade penceresi yalnızca seçilen sıra numarasını bu işleme iletir.
        def iadeyi_onayla(diyalog, sira):
            if islemi_kaydet(iade_al, kitap["id"], sira):
                diyalog.destroy()
                sonuc_goster("Kitap iade alındı.")

        iade_penceresi_ac(kitap, iadeyi_onayla)

    def stok_tikla():
        """Yeni toplam adedi ister; ödünçteki kopyaların korunmasını sağlar."""
        kitap = secili_kitap()
        if kitap is None:
            return
        oduncte = len(kitap["odunc_alanlar"])
        yeni = adet_iste("Stok güncelle", f'{kitap["ad"]}\nMevcut toplam: {kitap["toplam_adet"]} | Ödünçte: {oduncte}\nYeni toplam adet (en az {max(1, oduncte)}):', en_az=max(1, oduncte), ilk=str(kitap["toplam_adet"]))
        if yeni is None:
            return
        if yeni == kitap["toplam_adet"]:
            durum.set("Stokta herhangi bir değişiklik yapılmadı.")
            messagebox.showinfo("Kütüphanem", durum.get(), parent=pencere)
            return
        if yeni < kitap["toplam_adet"] and not messagebox.askyesno("Stok onayı", "Toplam stok azaltılsın mı?", parent=pencere):
            return
        if islemi_kaydet(stok_guncelle, kitap["id"], yeni):
            sonuc_goster("Stok güncellendi.")

    def ara_tikla():
        """Seçilen arama türüne göre tabloyu filtreler."""
        if not kitaplar:
            hata_goster("Kütüphanede kayıtlı kitap yok.")
            return
        alanlar = {"Yazara göre": "yazar", "Kitap adına göre": "ad", "Kitap türüne göre": "kategori"}
        try:
            sonuclar = kitap_ara(kitaplar, arama_var.get(), alanlar[alan_var.get()])
        except ValueError as hata:
            hata_goster(hata)
            return
        tablo_yenile(sonuclar)
        durum.set(f"{len(sonuclar)} kitap kaydı bulundu." if sonuclar else "Aramanıza uygun kitap bulunamadı.")

    def hepsini_goster():
        """Aramayı temizler ve tüm kitapları yeniden gösterir."""
        arama_var.set("")
        tablo_yenile()
        durum.set(f"{len(kitaplar)} kitap kaydı listeleniyor.")

    # ========================================================================
    # 5.3. TASARIM VE YERLEŞİM
    # Pencere, stiller, form, tablo, düğmeler ve iade penceresi.
    # ========================================================================

    def iade_penceresi_ac(kitap, onay_fonksiyonu):
        """İade penceresini çizer; seçilen sıra numarasını işlem fonksiyonuna verir."""
        diyalog = tk.Toplevel(pencere)
        diyalog.title("İade al")
        diyalog.geometry(IADE_PENCERE_BOYUTU)
        diyalog.transient(pencere)
        ttk.Label(diyalog, text=f'{kitap["ad"]}\nİade eden kişiyi seçiniz:', wraplength=350).pack(padx=12, pady=10, anchor="w")
        cerceve = ttk.Frame(diyalog)
        cerceve.pack(fill="both", expand=True, padx=12)
        liste = tk.Listbox(cerceve, font=(YAZI_TIPI, 11), exportselection=False)
        kaydir = ttk.Scrollbar(cerceve, orient="vertical", command=liste.yview)
        liste.configure(yscrollcommand=kaydir.set)
        liste.pack(side="left", fill="both", expand=True)
        kaydir.pack(side="right", fill="y")
        for sira, kisi in enumerate(kitap["odunc_alanlar"], 1):
            liste.insert("end", f"{sira}. {kisi}")
        def iadeyi_onayla():
            secim = liste.curselection()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir kişi seçiniz.", parent=diyalog)
                return
            onay_fonksiyonu(diyalog, secim[0] + 1)
        alt = ttk.Frame(diyalog)
        alt.pack(fill="x", padx=12, pady=10)
        ttk.Button(alt, text="İade al", command=iadeyi_onayla).pack(side="left")
        ttk.Button(alt, text="Vazgeç", command=diyalog.destroy).pack(side="right")
        diyalog.bind("<Escape>", lambda olay: diyalog.destroy())
        diyalog.grab_set()
        liste.focus_set()

    pencere.title("Kütüphanem | Kütüphane Kayıt ve Takip Sistemi")
    pencere.geometry(PENCERE_BOYUTU)
    pencere.minsize(*MIN_PENCERE_BOYUTU)
    pencere.configure(bg=RENK_ARKA_PLAN)

    # A) Pencere teması ve ortak bileşen stilleri
    stil = ttk.Style(pencere)
    stil.theme_use("clam")
    stil.configure("TButton", padding=(10, 5), font=(YAZI_TIPI, 10))
    stil.configure("Treeview", rowheight=30, font=(YAZI_TIPI, 10), background=RENK_BEYAZ, fieldbackground=RENK_BEYAZ)
    stil.configure("Treeview.Heading", font=(YAZI_TIPI, 10, "bold"), padding=6, background=RENK_TABLO_BASLIGI, foreground=RENK_BASLIK)
    stil.map("Treeview", background=[("selected", RENK_VURGU)], foreground=[("selected", RENK_BEYAZ)])
    stil.configure("TEntry", padding=3)
    stil.configure("TCombobox", padding=5)
    stil.configure("TLabelframe", background=RENK_ARKA_PLAN)
    stil.configure("TLabelframe.Label", background=RENK_ARKA_PLAN, foreground=RENK_BASLIK, font=(YAZI_TIPI, 10, "bold"))
    stil.configure("TLabel", background=RENK_ARKA_PLAN, font=(YAZI_TIPI, 10))
    stil.configure("Primary.TButton", background=RENK_VURGU, foreground=RENK_BEYAZ)
    stil.map("Primary.TButton", background=[("active", RENK_AKTIF)], foreground=[("active", RENK_BEYAZ)])

    # B) Üst başlık
    baslik = tk.Frame(pencere, bg=RENK_BASLIK, padx=22, pady=10)
    baslik.pack(fill="x")
    tk.Label(baslik, text="KÜTÜPHANEM", bg=RENK_BASLIK, fg=RENK_BEYAZ, font=(YAZI_TIPI, 23, "bold")).pack(anchor="w")
    tk.Label(baslik, text="Kütüphane kayıt ve takip sistemi", bg=RENK_BASLIK, fg=RENK_ALT_BASLIK, font=(YAZI_TIPI, 11)).pack(anchor="w")

    # C) Dört istatistik kartı
    ozet = tk.Frame(pencere, bg=RENK_ARKA_PLAN)
    ozet.pack(fill="x", padx=18, pady=(8, 5))
    sayaclar = []
    for i, (ad, renk) in enumerate([("Kitap çeşidi", RENK_BASLIK), ("Toplam kitap", RENK_BASLIK), ("Mevcut", RENK_MEVCUT), ("Ödünçte", RENK_ODUNCTE)]):
        ozet.columnconfigure(i, weight=1, uniform="ozet")
        kart = tk.Frame(ozet, bg=RENK_BEYAZ, padx=13, pady=5, highlightbackground=RENK_KENAR, highlightthickness=1)
        kart.grid(row=0, column=i, sticky="nsew", padx=4)
        tk.Label(kart, text=ad, bg=RENK_BEYAZ, fg=RENK_IKINCIL_METIN, font=(YAZI_TIPI, 10)).pack(anchor="w")
        deger = tk.Label(kart, text="0", bg=RENK_BEYAZ, fg=renk, font=(YAZI_TIPI, 23, "bold"))
        deger.pack(anchor="w")
        sayaclar.append(deger)

    # D) Ana yerleşim: solda form, sağda arama ve kitap tablosu
    govde = tk.Frame(pencere, bg=RENK_ARKA_PLAN)
    govde.pack(fill="both", expand=True, padx=22, pady=5)
    sol = ttk.LabelFrame(govde, text="Kitap bilgileri", padding=10)
    sol.pack(side="left", fill="y", padx=(0, 12))
    sag = tk.Frame(govde, bg=RENK_ARKA_PLAN)
    sag.pack(side="left", fill="both", expand=True)

    # E) Kitap bilgileri formu: StringVar, giriş alanındaki metni tutar.
    ad_var, yazar_var, kategori_var, adet_var = [tk.StringVar() for _ in range(4)]
    adet_var.set("1")
    form_girisleri = []
    for etiket, degisken in [("Kitap adı", ad_var), ("Yazar", yazar_var), ("Kitap türü / kategori", kategori_var), ("Eklenecek adet", adet_var)]:
        ttk.Label(sol, text=etiket).pack(anchor="w", pady=(3, 2))
        giris = ttk.Entry(sol, textvariable=degisken, width=25)
        giris.pack(fill="x")
        form_girisleri.append(giris)
    secili_bilgi = tk.StringVar(value="Yeni kayıt için formu doldurun.")
    ttk.Label(sol, textvariable=secili_bilgi, wraplength=205).pack(anchor="w", pady=(7, 3))
    ttk.Label(sol, text="Güncellemek için tablodan kitap seçin. Adet değişimi için Stok güncelle kullanın.", wraplength=205).pack(anchor="w", pady=(3, 5))

    # F) Arama alanı ve üç arama türü
    arama_kutusu = ttk.LabelFrame(sag, text="Kitap arama", padding=8)
    arama_kutusu.pack(fill="x", pady=(0, 8))
    alan_var = tk.StringVar(value="Kitap adına göre")
    arama_var = tk.StringVar()
    ttk.Combobox(arama_kutusu, textvariable=alan_var, values=["Yazara göre", "Kitap adına göre", "Kitap türüne göre"], state="readonly", width=18).pack(side="left", padx=(0, 5))
    arama_girisi = ttk.Entry(arama_kutusu, textvariable=arama_var, width=14)
    arama_girisi.pack(side="left", fill="x", expand=True, padx=(0, 5))

    # G) Kitap tablosu (Treeview) ve kaydırma çubukları
    liste_cerceve = tk.Frame(sag, bg=RENK_ARKA_PLAN)
    liste_cerceve.pack(fill="both", expand=True)
    kolonlar = ("id", "ad", "yazar", "kategori", "toplam", "mevcut", "oduncte")
    tablo = ttk.Treeview(liste_cerceve, columns=kolonlar, show="headings", selectmode="browse", height=8)
    for kolon, bas, genislik, minimum in zip(kolonlar, ["No", "Kitap adı", "Yazar", "Tür", "Toplam", "Mevcut", "Ödünçte"], [42, 210, 155, 100, 65, 65, 70], [35, 100, 85, 65, 55, 55, 60]):
        tablo.heading(kolon, text=bas)
        tablo.column(kolon, width=genislik, minwidth=minimum, anchor="w" if kolon in ["ad", "yazar", "kategori"] else "center", stretch=kolon in ["ad", "yazar", "kategori"])
    dikey = ttk.Scrollbar(liste_cerceve, orient="vertical", command=tablo.yview)
    yatay = ttk.Scrollbar(liste_cerceve, orient="horizontal", command=tablo.xview)
    tablo.configure(yscrollcommand=dikey.set, xscrollcommand=yatay.set)
    liste_cerceve.columnconfigure(0, weight=1)
    liste_cerceve.rowconfigure(0, weight=1)
    tablo.grid(row=0, column=0, sticky="nsew")
    dikey.grid(row=0, column=1, sticky="ns")
    yatay.grid(row=1, column=0, sticky="ew")
    tablo.tag_configure("tukendi", foreground=RENK_ODUNCTE)
    # H) Ödünç alanlar bölümü, işlem düğmeleri ve alt durum çubuğu
    detay_cerceve = ttk.LabelFrame(sag, text="Ödünç alanlar", padding=8)
    detay_cerceve.pack(fill="x", pady=7, side="bottom", before=liste_cerceve)
    detay_yazi = tk.Text(detay_cerceve, height=2, wrap="word", font=(YAZI_TIPI, 10), bg=RENK_BEYAZ, relief="flat", padx=5, pady=4)
    detay_yazi.pack(side="left", fill="x", expand=True)
    detay_kaydir = ttk.Scrollbar(detay_cerceve, orient="vertical", command=detay_yazi.yview)
    detay_kaydir.pack(side="right", fill="y")
    detay_yazi.configure(yscrollcommand=detay_kaydir.set)
    detay_goster("Ödünç bilgileri için tablodan bir kitap seçin.")
    islemler = tk.Frame(sag, bg=RENK_ARKA_PLAN)
    islemler.pack(fill="x", side="bottom", before=detay_cerceve)
    durum = tk.StringVar(value="Hazır.")
    tk.Label(pencere, textvariable=durum, bg=RENK_BASLIK, fg=RENK_BEYAZ, anchor="w", padx=22, pady=8, font=(YAZI_TIPI, 10)).pack(fill="x", side="bottom", pady=(5, 0), before=govde)

    # I) Butonların görünümü ve command ile ilgili fonksiyona bağlanması
    ttk.Button(sol, text="Kitap ekle", style="Primary.TButton", command=ekle_tikla).pack(fill="x", pady=3)
    ttk.Button(sol, text="Kitap güncelle", command=guncelle_tikla).pack(fill="x", pady=3)
    ttk.Button(sol, text="Formu temizle", command=form_temizle).pack(fill="x", pady=3)
    ttk.Button(arama_kutusu, text="Ara", command=ara_tikla).pack(side="left", padx=3)
    ttk.Button(arama_kutusu, text="Tüm kitaplar", command=hepsini_goster).pack(side="left")
    for i, (metin, fonksiyon) in enumerate([("Kitap sil", sil_tikla), ("Ödünç ver", odunc_tikla), ("İade al", iade_tikla), ("Stok güncelle", stok_tikla)]):
        islemler.columnconfigure(i, weight=1)
        ttk.Button(islemler, text=metin, command=fonksiyon).grid(row=0, column=i, sticky="ew", padx=2)

    # ========================================================================
    # 5.4. OLAY BAĞLANTILARI VE EKRANI BAŞLATMA
    # Tablo seçimi, Enter ile arama ve ilk ekranın doldurulması.
    # ========================================================================

    tablo.bind("<<TreeviewSelect>>", kitap_secildi)
    arama_girisi.bind("<Return>", lambda olay: ara_tikla())
    tablo_yenile()
    for kitap in kitaplar:
        if ayni_kitaplari_bul(kitaplar, kitap["ad"], kitap["yazar"], kitap["id"]):
            durum.set("Uyarı: Eski kayıtlarda mükerrer kitap var. Kayıtları kontrol edin.")
            break
    pencere.mainloop()

# ========================================================================
# 6. PROGRAMI BAŞLATMA
# Dosya doğrudan çalıştırılırsa pencere açılır.
# ========================================================================

if __name__ == "__main__":
    arayuz_baslat()
