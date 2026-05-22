# 🎬 Yapay Zeka Destekli Komik Video Otomasyonu (AI Video Automation)

Bu proje, Reddit üzerindeki popüler komik gönderileri (görsel/video) otomatik olarak çeken, yapay zeka (Gemini) ile Türkçe eğlenceli seslendirme metinleri yazan, `edge-tts` ile seslendirip neon yeşil kelime vurgulu altyazılar hazırlayan ve bunları arka plan müziğiyle harmanlayarak 9:16 dikey formatta (Shorts/TikTok/Reels) çıktılar üreten tamamen ücretsiz bir web uygulamasıdır.

## 🚀 Proje Yapısı

Proje iki ana bileşenden oluşur:

1. **Backend (FastAPI)**: Reddit scraping, Gemini API entegrasyonu, Edge-TTS ses sentezi, ASS altyazı üretimi ve FFmpeg ile video işleme/renderlama işlerini yürütür.
2. **Frontend (React + Vite)**: Glassmorphism tasarım diline ve bento-grid yapısına sahip, tamamen Türkçe ve son derece şık bir yönetim paneli sunar.

---

## 🛠️ Kurulum ve Çalıştırma

### 1. Sistem Gereksinimleri
* **Python 3.10+**
* **Node.js 18+**
* **FFmpeg**: Sisteminizde FFmpeg kurulu olmalı ve `PATH` ortam değişkenine eklenmiş olmalıdır. (Uygulama FFmpeg sürümünü ve `libass` desteğini otomatik doğrular).

### 2. Backend Kurulumu
1. `backend` klasörüne gidin:
   ```bash
   cd backend
   ```
2. Bağımlılıkları yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. `.env` dosyasını düzenleyin ve Gemini API Anahtarınızı ekleyin:
   * `backend/.env` dosyasını açıp `GEMINI_API_KEY=your_api_key_here` şeklinde düzenleyin. (Ücretsiz API anahtarı almak için [Google AI Studio](https://aistudio.google.com/)'yu kullanabilirsiniz).
   * *Not: Eğer API anahtarı eklemezseniz, uygulama otomatik olarak akıllı Türkçe taslak metinler (fallback) üretmeye devam edecektir.*

4. Backend sunucusunu başlatın:
   ```bash
   uvicorn main:app --reload
   ```
   * Sunucu `http://localhost:8000` adresinde çalışmaya başlayacaktır. API dökümantasyonuna `http://localhost:8000/docs` adresinden erişebilirsiniz.

### 3. Frontend Kurulumu
1. `frontend` klasörüne gidin:
   ```bash
   cd ../frontend
   ```
2. Bağımlılıkları yükleyin (daha önce yüklendiyse geçebilirsiniz):
   ```bash
   npm install
   ```
3. Geliştirici sunucusunu başlatın:
   ```bash
   npm run dev
   ```
   * Arayüz `http://localhost:5173` adresinde açılacaktır.

---

## 🎨 Özellikler ve Kullanım Kılavuzu

* **Reddit Gönderi Tarayıcısı (Sol Panel)**: İstediğiniz subreddit adını girerek (örn: `memes`, `funny`, `turkish_memes`) sıcak (hot) gönderileri çekin. Gönderiler görsel veya video olmasına göre filtrelenir ve listelenir.
* **Yapay Zeka Metin Yazarı (Orta Panel)**: Seçtiğiniz gönderiye uygun olarak Gemini otomatik olarak eğlenceli bir Türkçe metin hazırlar. Metni beğenmezseniz "Yeniden Üret" butonuna basabilir veya metin alanı üzerinden kendiniz düzenleyebilirsiniz.
* **Ses & Müzik Özelleştirme (Orta Panel)**:
  * **TTS Ses Seçimi**: Edge-TTS'in sunduğu yüksek kaliteli Türkçe erkek/kadın (`AhmetNeural`, `EmelNeural`) veya İngilizce seslerden birini seçin.
  * **Müzik Karıştırma**: Sunucuya eklediğimiz `spazzmatica_polka.mp3` veya `sneaky_snitch.mp3` gibi eğlenceli arka plan müziklerini seçip ses seviyesini ayarlayın. (Yeni müzikler eklemek için `.mp3` dosyalarınızı `backend/music/` klasörüne atmanız yeterlidir).
* **Video Oluştur & Çıktı Al (Sağ Panel)**:
  * **Videoyu Üret**: Butona bastığınızda indirme, seslendirme, video birleştirme ve altyazı yakma adımları sırayla işlenir ve ilerleme çubuğunda gösterilir.
  * **9:16 Önizleme ve İndirme**: Render işlemi tamamlandığında, dikey telefon mockup'ı içerisinde videonuz otomatik oynatılır. Tek tıkla bilgisayarınıza indirebilirsiniz.

---

## 🧪 Testleri Çalıştırma

Geliştirme aşamasında backend modüllerinin doğruluğunu test etmek için `backend` klasöründe pytest çalıştırabilirsiniz:
```bash
cd backend
python -m pytest
```
Bütün entegrasyon testleri başarıyla geçmektedir.
