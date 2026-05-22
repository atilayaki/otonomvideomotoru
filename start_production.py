import os
import sys
import subprocess
import shutil

def main():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(root_dir, "frontend")
    backend_dir = os.path.join(root_dir, "backend")
    frontend_dist = os.path.join(frontend_dir, "dist")
    
    print("=" * 60)
    print("  Komik Video Otomasyonu - Üretim Ortamı Başlatıcı")
    print("=" * 60)
    
    # 1. Check if frontend build exists
    if not os.path.exists(frontend_dist):
        print("[!] Frontend üretim derlemesi (frontend/dist) bulunamadı.")
        print("[*] Frontend derleniyor...")
        
        # Check if node_modules exists
        if not os.path.exists(os.path.join(frontend_dir, "node_modules")):
            print("[*] Bağımlılıklar yükleniyor (npm install)...")
            try:
                subprocess.run("npm install", shell=True, cwd=frontend_dir, check=True)
            except subprocess.CalledProcessError as e:
                print(f"[ERROR] 'npm install' başarısız oldu: {e}")
                sys.exit(1)
        
        try:
            subprocess.run("npm run build", shell=True, cwd=frontend_dir, check=True)
            print("[✓] Frontend derleme işlemi başarıyla tamamlandı.")
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Frontend derleme hatası: {e}")
            sys.exit(1)
    else:
        print("[✓] Frontend üretim derlemesi (frontend/dist) mevcut.")

    # 2. Check and create backend directories
    dirs_to_create = ["temp", "outputs", "music"]
    for d in dirs_to_create:
        d_path = os.path.join(backend_dir, d)
        if not os.path.exists(d_path):
            os.makedirs(d_path, exist_ok=True)
            print(f"[*] Dizin oluşturuldu: {d_path}")
            
    # 3. Check FFmpeg in PATH
    ffmpeg_found = shutil.which("ffmpeg")
    if not ffmpeg_found:
        print("[!] UYARI: Sisteminizde 'ffmpeg' bulunamadı. Video işleme adımları hata verecektir.")
        print("[!] Lütfen FFmpeg programını bilgisayarınıza veya sunucunuza kurup PATH ortam değişkenine ekleyin.")
    else:
        print("[✓] FFmpeg sisteminizde bulundu.")

    # 4. Get Port from Env
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"[*] Sunucu başlatılıyor: http://{host}:{port}")
    print("[*] Lütfen bu pencereyi kapatmayın...")
    print("-" * 60)
    
    # Change working directory to backend
    os.chdir(backend_dir)
    
    # Run uvicorn
    try:
        subprocess.run(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", host, "--port", str(port)],
            check=True
        )
    except KeyboardInterrupt:
        print("\n[!] Sunucu durduruldu.")
    except Exception as e:
        print(f"\n[ERROR] Sunucu başlatılamadı: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
