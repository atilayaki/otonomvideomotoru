# AI Destekli Komik Video Otomasyonu - Tasarım Dokümanı

Bu doküman, Reddit'ten popüler paylaşımları çekerek yapay zeka destekli Türkçe/İngilizce seslendirmeli ve otomatik altyazılı dikey (9:16) videolar oluşturan web tabanlı uygulamanın mimarisini ve detaylarını içerir.

## Proje Klasör Yapısı

```text
komik-video-otomasyonu/
├── backend/
│   ├── main.py                 # FastAPI Uygulaması ve API Uç Noktaları
│   ├── reddit_client.py        # Reddit posts çekici (Anonymous API)
│   ├── gemini_client.py        # Gemini API entegrasyonu (Senaryo yazımı)
│   ├── tts_client.py           # Edge-TTS ile kelime zamanlamalı ses üretimi
│   ├── video_processor.py      # FFmpeg ile video işleme ve altyazı yakma
│   ├── requirements.txt        # Python bağımlılıkları
│   └── music/                  # Arka plan müzikleri (.mp3)
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx             # Ana arayüz (Dashboard)
│   │   ├── App.css             # Glassmorphism ve Dark-mode stilleri
│   │   └── components/
│   │       ├── RedditFeed.jsx  # Reddit post listesi
│   │       ├── Editor.jsx      # Senaryo ve ses ayarları
│   │       └── Renderer.jsx    # Video üretimi ve önizleme
└── docs/
    └── plans/
        └── 2026-05-22-komik-video-otomasyonu-design.md
```

## Bileşen Detayları

### 1. Reddit Veri Çekici (`reddit_client.py`)
*   Reddit API anahtarı gerektirmeden çalışır.
*   `https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}` adresine HTTP isteği atar.
*   Gelen JSON'dan `title`, `url` (resim veya video linki), `is_video`, `permalink` ve `id` bilgilerini ayıklar.

### 2. Gemini Yapay Zeka Entegrasyonu (`gemini_client.py`)
*   Gemini API ücretsiz katmanını kullanır.
*   Sistem Rolü/Prompt: *"Sen popüler bir sosyal medya içerik üreticisisin. Sana verilen komik görsel/video başlığına göre, dikey videolarda seslendirilmek üzere 15-30 saniyelik, eğlenceli, dinamik ve esprili bir Türkçe seslendirme metni yaz. Metin sadece seslendirilecek kısımları içermeli, parantez içi ifadeler barındırmamalıdır."*

### 3. Edge-TTS Seslendirme Entegrasyonu (`tts_client.py`)
*   `edge-tts` kütüphanesini kullanır.
*   Seslendirilen metindeki her bir kelimenin başlangıç ve bitiş zamanını (milisaniye cinsinden) alır.
*   Zamanlama verilerinden `.ass` formatında animasyonlu altyazı dosyası üretir.

### 4. FFmpeg Video İşleme (`video_processor.py`)
*   **Arka Plan:** Yatay görseller/videolar için arkaya 9:16 formatında bulanıklaştırılmış (blur) bir arka plan katmanı koyar. Orijinal medyayı merkeze yerleştirir.
*   **Ken Burns Efekti:** Hareketsiz resimler için hafif bir yakınlaştırma/kaydırma efekti ekleyerek videoyu canlandırır.
*   **Ses Miksajı:** TTS ses dosyası ile arka plan müziğini birleştirir. Müziğin ses seviyesini -15dB düşürür.
*   **Altyazı Yakma:** FFmpeg'in `subtitles` filtresini kullanarak `.ass` altyazısını videonun üzerine entegre eder.

### 5. Frontend Kullanıcı Paneli (`App.jsx` & `components/`)
*   Modern, koyu tema (dark mode), neon mavi/mor renk tonları, cam efekti (glassmorphism).
*   Seçilen postun görselini, başlığını gösterir.
*   Gemini tarafından yazılan senaryoyu düzenlemeye olanak tanıyan metin editörü sunar.
*   Ses tonu (Erkek/Kadın, Türkçe/İngilizce) ve müzik seçimi yapıldıktan sonra render sürecini tetikler ve biten videoyu oynatır.
