# Funny Video Automation - Dağıtım (Deployment) Kılavuzu

Bu kılavuz, uygulamanızı yerel geliştirme ortamından canlı sunucu ortamlarına nasıl taşıyacağınızı adım adım açıklamaktadır.

Kullanıcının isteği doğrultusunda, arayüz (Frontend) **Vercel** üzerinden, arka plan işlemleri (Backend) ise video işleme ve FFmpeg bağımlılığı nedeniyle **Render.com** veya **Ubuntu VPS** üzerinden çalışacak şekilde yapılandırılmıştır.

---

## Model 1: Arayüz Vercel + Backend Render.com (Tavsiye Edilen)

Bu modelde statik dosyalar Vercel CDN üzerinden çok hızlı servis edilirken, API ve FFmpeg işlemleri Render.com üzerinde barındırılır.

### A. Backend Hazırlığı (Render.com)

Render.com, Python web servislerini kolayca barındırır ve sisteme `ffmpeg` kurulmasına izin verir.

1. **GitHub Deponuzu Oluşturun:**
   Proje kodlarınızı bir GitHub deposuna (repository) yükleyin.
   
2. **Render üzerinde Yeni Web Service Oluşturun:**
   * Render paneline gidin ve **New > Web Service** seçin.
   * Projenizin GitHub deposunu bağlayın.
   
3. **Ayarları Yapılandırın:**
   * **Root Directory:** `backend` (FastAPI kodları bu klasörde)
   * **Runtime:** `Python 3`
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`
   
4. **Çevre Değişkenlerini (Environment Variables) Ekleyin:**
   **Environment** sekmesinden şu değişkenleri ekleyin:
   * `GEMINI_API_KEY`: Gemini API Anahtarınız
   * `ELEVENLABS_API_KEY`: (Kullanılıyorsa) ElevenLabs API Anahtarınız

5. **FFmpeg Bağımlılığını Ekleme:**
   * Render servis ayarlarından **Advanced** bölümüne gidin.
   * **Build Filter / Native Dependencies** kısmında `apt-get` paketleri kurulabilmesi için bir Dockerfile kullanabilir veya Render'ın hazır ortamı yerine **Docker** tabanlı dağıtım seçebilirsiniz.
   * **En Kolay Yol (Docker ile Dağıtım):**
     Backend klasörünün içine `Dockerfile` ekleyerek sistemi başlatabilirsiniz. (Dockerfile örneği aşağıdadır).

#### Backend Dockerfile (Render veya Railway için `backend/Dockerfile`):
```dockerfile
FROM python:3.10-slim

# FFmpeg ve FFprobe kurulumu
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Gerekli dizinleri önceden oluşturma
RUN mkdir -p temp outputs music

ENV PORT=8000
EXPOSE 8000

CMD uvicorn main:app --host 0.0.0.0 --port $PORT
```
*Docker seçildiğinde Render paneline build command veya start command yazmanıza gerek kalmaz, Dockerfile otomatik olarak algılanır.*

6. Dağıtım tamamlandığında Render size bir URL verecektir (Örn: `https://komik-video-backend.onrender.com`). Bu URL'yi kopyalayın.

---

### B. Frontend Hazırlığı (Vercel)

Vercel üzerinden arayüzü yayına almak oldukça basittir.

1. **Vercel Paneline Gidin:**
   * Vercel hesabınıza giriş yapın ve **Add New > Project** seçin.
   * Aynı GitHub deposunu bağlayın.
   
2. **Proje Ayarlarını Düzenleyin:**
   * **Root Directory:** `frontend`
   * **Framework Preset:** `Vite`
   * **Build Command:** `npm run build`
   * **Output Directory:** `dist`
   
3. **Çevre Değişkenini (Environment Variable) Ekleyin:**
   * **Environment Variables** bölümüne gidin ve şu değişkeni ekleyin:
     * **Key:** `VITE_API_URL`
     * **Value:** `https://komik-video-backend.onrender.com` (Az önce kopyaladığınız Render API URL'niz)
     
4. **Deploy Et:**
   * **Deploy** butonuna tıklayın. Vercel uygulamanızı derleyecek ve size canlı arayüz URL'nizi verecektir (Örn: `https://komik-video-frontend.vercel.app`).

Artık Vercel siteniz üzerinden canlı backend sisteminize bağlanarak videoları üretebilirsiniz!

---

## Model 2: Tek Bir Sunucuda (Monolith VPS) Dağıtım

Eğer uygulamayı tek bir Ubuntu VPS (DigitalOcean, AWS EC2 vb.) üzerinde barındırmak isterseniz:

1. **Sunucuya Bağlanın ve FFmpeg Yükleyin:**
   ```bash
   sudo apt update
   sudo apt install -y ffmpeg git nodejs npm python3-pip python3-venv
   ```

2. **Projeyi Çekin ve Python Sanal Ortamı Oluşturun:**
   ```bash
   git clone <depo-url> komik-video-otomasyonu
   cd komik-video-otomasyonu
   python3 -m venv venv
   source venv/bin/activate
   pip install -r backend/requirements.txt
   ```

3. **Uygulamayı Derleyin ve Başlatın:**
   Kök dizindeki `start_production.py` scripti hem arayüzü derleyecek hem de sunucuyu başlatacaktır:
   ```bash
   export GEMINI_API_KEY="api-anahtariniz"
   python start_production.py
   ```

4. **Uygulama Çalıştı:**
   Uygulama varsayılan olarak `http://sunucu-ip:8000` adresinden hizmet verecektir. Bu porta gittiğinizde React arayüzü karşınıza çıkacak ve backend API ile entegre çalışacaktır.
