import subprocess
import sys
import os

def main():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root_dir)

    print("=" * 60)
    print("  GitHub'a Yükleme Yardımcısı (Push Assistant)")
    print("=" * 60)
    
    print("\nAdım 1: Tarayıcınızdan GitHub hesabınıza girip yeni bir repository oluşturun.")
    print("Önemli: Repository'yi 'Private' (Gizli) seçebilirsiniz.")
    print("Önemli: README, .gitignore veya License dosyaları EKLEMEYİN (boş bırakın).")
    
    repo_url = input("\nAdım 2: Oluşturduğunuz repository linkini girin\n(Örn: https://github.com/atila/komik-video-otomasyonu.git):\n> ").strip()
    
    if not repo_url.startswith("https://") and not repo_url.startswith("git@"):
        print("[ERROR] Geçersiz repo linki formatı. Lütfen https:// veya git@ ile başlayan linki girin.")
        sys.exit(1)
        
    print("\n[*] Git remote ayarlanıyor...")
    
    # Remove existing origin if it exists
    subprocess.run("git remote remove origin", shell=True, stderr=subprocess.DEVNULL)
    
    # Add new origin
    res = subprocess.run(f"git remote add origin {repo_url}", shell=True)
    if res.returncode != 0:
        print("[ERROR] Git remote eklenemedi.")
        sys.exit(1)
        
    print("[✓] Remote 'origin' olarak ayarlandı.")
    
    print("\n[*] Kodlar GitHub'a gönderiliyor (git push)...")
    print("[*] Eğer kimlik doğrulama penceresi açılırsa lütfen giriş yapın veya tarayıcı onayını tamamlayın.")
    print("-" * 60)
    
    # Rename branch to main and push
    subprocess.run("git branch -M main", shell=True)
    push_res = subprocess.run("git push -u origin main", shell=True)
    
    print("-" * 60)
    if push_res.returncode == 0:
        print("[✓] BAŞARILI! Kodlarınız GitHub'a yüklendi.")
        print("\nŞimdi yapmanız gerekenler:")
        print("1. Vercel paneline gidin (https://vercel.com/new).")
        print("2. Bu repoyu seçip import edin. Root directory olarak 'frontend' seçin.")
        print("3. VITE_API_URL çevre değişkenini ayarlamayı unutmayın.")
        print("\nDetaylı adımlar için docs/deployment.md dosyasını inceleyebilirsiniz.")
    else:
        print("[!] HATA: Push işlemi başarısız oldu.")
        print("[!] Lütfen terminal yetkilendirmenizi kontrol edip manuel olarak 'git push -u origin main' komutunu çalıştırın.")

if __name__ == "__main__":
    main()
