# 🎓 AÖF YBS 1. Sınıf Çalışma Platformu & Sınav Simülatörü

Anadolu Üniversitesi Açıköğretim Fakültesi (AÖF) **Yönetim Bilişim Sistemleri (YBS)** 1. sınıf güz dönemi 5 temel dersi için geliştirilmiş; çevrimdışı çalışabilen (PWA), interaktif sınav simülatörlü ve kapsamlı ders notu ekosistemi.

🔗 **Canlı Web Platformu:** [https://asklepios0.github.io/aof-ybs/](https://asklepios0.github.io/aof-ybs/)

---

## 📚 Kapsanan Dersler (1-8. Üniteler Tamamı)

1. **BİLİŞİM TEKNOLOJİLERİ** (*YBS101U*)
2. **GENEL MUHASEBE** (*MUH101U*)
3. **MATEMATİK I** (*MAT105U*)
4. **İKTİSADA GİRİŞ** (*İKT101U*)
5. **İŞLETME İLKELERİ** (*İŞL101U*)

---

## 🚀 Platform Özellikleri

- 📱 **PWA & Çevrimdışı Destek:** Telefonunuzda Safari veya Chrome üzerinden *"Ana Ekrana Ekle"* diyerek internetsiz çalışan bir mobil uygulama gibi kullanabilirsiniz.
- ⏱️ **AÖF Uyumlu Deneme Sınavları:** 
  - 20 soru, 30 dakika süre sayacı.
  - AÖF 4 yanlış 1 doğruyu götürür ceza puanlama motoru ($Net = D - Y/4$, $Puan = Net \times 5$).
  - Sınav bitiminde pedagojik detaylı çözüm açıklamaları.
- 🗂️ **3D Çevrilebilir Flashcardlar:** 150 adet dijital soru-cevap kavram kartı.
- 🧮 **İnteraktif Finans & Matematik Hesaplayıcıları:**
  - Genel Muhasebe Amortisman Hesaplayıcı (Normal ve Azalan Bakiyeler)
  - İktisat Keynesyen Çarpan Hesaplayıcı ($k = 1 / (1 - MPC)$)
  - Matematik Parabol Tepe Noktası & Kök Analizörü
  - AÖF %30 Vize + %70 Final Harf Notu ve Baraj Hesaplayıcı
- 📖 **A-Z Kavramlar ve Formüller Sözlüğü:** Derslerin tüm teknik terimlerini içeren anında aranabilir sözlük.

---

## 📂 Depo İçeriği

- `index.html` - İnteraktif Çalışma Platformu
- `dersler/` - Her ders için Vize/Final Hap Bilgileri, Sınav Tuzakları, 20'şer soruluk çözümlü denemeler ve Flashcardlar
- `public/data/` - 5 dersin yapılandırılmış JSON veritabanları
- `sw.js` & `manifest.json` - Progressive Web App (PWA) yapılandırması
- `scripts/build_data.py` - Veri üretim betiği (aşağıya bakın)

---

## 🛠️ Veriyi Güncelleme

Ders içeriğinin **tek kaynağı** `dersler/<Ders>/ders_verisi.json` dosyalarıdır. `public/data/*.json` ve `public/data/bundled_data.js` bu dosyalardan üretilir; elle düzenlemeyin.

```bash
python3 scripts/build_data.py          # üret + doğrula
python3 scripts/build_data.py --check  # üretilen dosyalar güncel mi?
```

Betik; geçersiz doğru cevap, eksik alan ve şık harfine atıf yapan açıklamaları (uygulama şıkları karıştırdığı için) hata olarak raporlar.

---

*Başarılar dileriz!*
