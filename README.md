# ATAM / Çınar Okul Zili & Müzik Otomasyonu — v1.3.0

Okullar için sıfırdan tasarlanmış, **sade, hızlı ve tamamen yerel** okul zil, teneffüs müziği, Türkçe metin seslendirme (TTS) anons ve MEB özel gün duyuru otomasyonu — **Windows Masaüstü** ve **Bağımsız Android (APK)** sürümleriyle.

---

## ⬇️ İndir (Hazır Kurulumlar)

En güncel **Windows Taşınabilir ZIP (`.exe`)** ve **Android Mobil (`.apk`)** dosyalarını doğrudan Releases sayfasından indirebilirsiniz:

👉 **[v1.3.0 Sürüm Dosyalarını İndir](https://github.com/merakediyoruzcom/ATAM-Okul-Zili/releases/latest)**

* **Windows (`CinarZil_v1.3.0_Windows_Portable.zip`):** ZIP'i bir klasöre çıkarın ve `CinarZilOtomasyonu.exe` dosyasını çalıştırın (kurulum gerektirmez).
* **Android (`CinarZil_v1.3.0_Android.apk`):** Telefon/tablete indirip yükleyin; bilgisayara gerek kalmadan AUX veya Bluetooth ile okul amfisine bağlayarak kullanın.

---

## 🌟 Öne Çıkan Özellikler

1. **📅 Haftalık Ders Çizelgesi & Otomatik Sihirbaz:**
   * Pazartesi–Pazar günleri için **Öğrenci Giriş**, **Öğretmen Ders** ve **Teneffüs / Çıkış** saatleri.
   * **🪄 Otomatik Program Oluşturucu:** İlk ders saati, ders/teneffüs süresi ve öğle molası girilerek tüm hafta tek tıkla hazırlanır.
   * **🏁 Son Ders (Paydos) Ayrımı:** Günün son dersinde *"Okul Çıkışı"* işaretlendiğinde teneffüs müziği başlamaz; özel paydos zili ve uğurlama anonsu çalar.

2. **🎙️ Metin Seslendirme (TTS) Anons Merkezi:**
   * **Anlık Sesli Anons:** Yazılan Türkçe metni doğal Kadın/Erkek sesle anında hoparlöre okur; isteğe bağlı **Ding-Dong** giriş melodisi çalar ve teneffüs müziğini duraklatıp anons sonrası devam ettirir.
   * **Hazır Şablonlar:** Nöbetçi öğrenci, bahçe toplanma, öğretmenler odası, sınav başlangıcı, kayıp eşya ve veli/misafir duyuruları hazır gelir.
   * **Zamanlı Anonslar:** İleri bir tarih/saat için tek seferlik veya haftanın seçili günlerinde tekrarlanan otomatik sesli anonslar tanımlanabilir.
   * **Yerel Ses Önbelleği:** Masaüstünde `sounds/tts_cache/` altında önbelleğe alınan duyurular internet olmadan da çalar; Android sürümü cihazın yerel Türkçe TTS motoruyla tamamen çevrimdışı çalışır.

3. **🎉 Özel Günler & MEB Duyuru Takvimi:**
   * **16 Hazır MEB Belirli Gün ve Haftası:** 19 Eylül, 28–29 Ekim, 10 Kasım, 24 Kasım, 3 Aralık, 10 Aralık, 12 Aralık (Yerli Malı), 12 Mart, 18 Mart, 21 Mart, 23 Nisan, 19 Mayıs, 5 Haziran, 15 Temmuz ve 30 Ağustos hazır duyuru metinleriyle gelir.
   * **Yeni Özel Gün Ekleme & Otomatik Yayın:** Her yıl tekrarlayan (`AA-GG`) veya tek seferlik (`YYYY-AA-GG`) özel günler eklenebilir; belirlenen saatte otomatik yayınlanır.

4. **🎵 Akıllı Teneffüs Müzik Yayını:**
   * Teneffüs zili biter bitmez seçtiğiniz müzik listesinden otomatik yayın başlar.
   * **Öğrenci Giriş Zili** ve **Anons** sırasında müzik duraklatılır, bitince devam eder.
   * **Öğretmen Ders Zili** çalmadan 5 saniye önce müzik yumuşak geçişle (fade-out) susar.

5. **🇹🇷 Tören, Acil Siren & Sınav Modu:**
   * **İstiklal Marşı**, **1 Dk Saygı Duruşu + İstiklal Marşı**, **Saygı Duruşu (Ti Sesi)** ve **Acil Durum Sireni** için tek tıkla başlat/durdur kartları.
   * **⏸ Sınav / Tatil Modu** ile ziller tek tıkla duraklatılabilir.
   * Windows'ta **Sistem Tepsisi (System Tray)**, Android'de ise ekran kilitliyken bile çalışan **Ön Plan Servisi (Foreground Service)** bulunur.

---

## 🛠️ Kaynak Koddan Çalıştırma ve Derleme

### Windows Masaüstü (Python 3.12+)
* Gerekli paketler: `customtkinter`, `pygame`, `pystray`, `pillow`, `edge-tts`
* Çalıştırmak için `Baslat.bat` dosyasına çift tıklayın veya:
  ```bash
  python main.py
  ```
* Taşınabilir `.exe` derlemek için:
  ```bash
  python -m PyInstaller --noconfirm CinarZilOtomasyonu.spec
  ```

### Android Mobil (`mobile_android/`)
* Kotlin + Jetpack Compose (Material 3), `minSdk 24`, `compileSdk 36`
* APK derlemek için:
  ```bash
  cd mobile_android
  ./gradlew assembleDebug
  ```
