import os
import google.generativeai as genai

class GeminiClient:
    """
    A client to interact with the Gemini API to generate funny voiceover scripts.
    """
    def __init__(self, api_key: str = None):
        # Load API key: parameter first, then environment variable
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.is_configured = False
        
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.is_configured = True
            except Exception as e:
                # Log error but don't crash, allow fallback
                print(f"Error configuring google-generativeai: {e}")
        else:
            print("Warning: Gemini API Key is missing. Fallback scripts will be used.")

    def generate_script(self, post_title: str, media_path: str = None, is_video: bool = False, duration: float = None) -> str:
        """
        Generates a short, funny Turkish voiceover script reacting to a Reddit/YouTube post title and visual media.
        If the API call fails or key is missing, returns a clean fallback script.
        """
        if not self.is_configured:
            return self._get_fallback_script(post_title)
            
        uploaded_file = None
        try:
            model = genai.GenerativeModel("gemini-flash-latest")
            
            # Setup multimodal content if media path is valid
            if media_path and os.path.exists(media_path):
                print(f"Uploading media file to Gemini Files API: {media_path}")
                uploaded_file = genai.upload_file(media_path)
                
                # If it's a video, wait for it to process
                if is_video:
                    import time
                    print("Waiting for video to be processed by Gemini Files API...")
                    # Poll state
                    while uploaded_file.state.name == "PROCESSING":
                        time.sleep(1)
                        uploaded_file = genai.get_file(uploaded_file.name)
                    if uploaded_file.state.name == "FAILED":
                        raise RuntimeError("Uploaded video file processing failed in Gemini.")
                    print("Video is now active in Gemini Files API.")
                else:
                    print("Image uploaded and ready in Gemini Files API.")

            # Create appropriate prompt based on media type
            if uploaded_file and is_video:
                vid_duration = duration or 20.0
                prompt = (
                    "Sen Instagram Reels, TikTok ve YouTube Shorts için Türkçe komik videolar üreten son derece eğlenceli, samimi ve enerjik bir içerik üreticisisin (streamer/yayıncı).\n"
                    "Sana verdiğim videoyu izle ve analiz et. Bu videoda neler yaşandığını anla.\n"
                    f"Video başlığı: '{post_title}'\n"
                    f"Video süresi: {vid_duration:.1f} saniye.\n\n"
                    "GÖREV:\n"
                    f"Bu videonun içeriğiyle, görsel detaylarıyla ve aksiyonlarıyla doğrudan bağlantılı, anlamlı, komik ve samimi bir dış ses (voiceover) metni yaz. Yazdığın metin videodaki olaylara ve başlığa göre şekillenmelidir.\n\n"
                    "Önemli Kurallar:\n"
                    f"1. UZUNLUK VE SÜRE UYUMU: Video tam olarak {vid_duration:.1f} saniye sürmektedir. Konuşma hızını 1 saniyede yaklaşık 2.5 kelime olarak hesaplarsak, ürettiğin metin KESİNLİKLE {int(vid_duration * 2.0)} ile {int(vid_duration * 3.0)} kelime arasında olmalıdır. Bu kurala kesinlikle uy!\n"
                    "2. İNGİLİZCE BAŞLIKLARI VE VİDEOLARI UYARLA: Eğer video içi yazılar veya başlık İngilizce ise, Türkçe anlamlarına göre yorumla ve tepki ver. İngilizce başlığı aynen okuma, onun anlattığı duruma Türkçe tepki ver.\n"
                    "3. İNGİLİZCE KELİMELER KULLANMA: Metin içinde 'vibe', 'post', 'like', 'random', 'meme', 'edit', 'streamer' gibi kelimeleri KESİNLİKLE kullanma. Tamamen Türkçe kelimeler kullan. Örneğin 'vibe' yerine 'ortam/hava', 'post' yerine 'gönderi/paylaşım', 'meme' yerine 'mizah/caps', 'like' yerine 'beğeni' de.\n"
                    "4. SAMİMİ KÜFÜR VE ARGO KULLAN: Türkiye internet gençliğinin ve yayıncılarının diline uygun olarak, samimiyeti ve komikliği artırmak için cümle aralarına doğal argo ve hafif küfürler serpiştir (örn: 'lan', 'amk', 'hasiktir', 'anasını satayım', 'oğlum', 'bok', 'göt'). Bu küfürleri birine hakaret etmek için değil, sadece şaşırma veya tepki ünlemi olarak doğal bir şekilde kullan. Ancak bunu aşırıya kaçıp her kelimede yapma, izleyiciyi sıkmasın ve yapay durmasın.\n"
                    "5. SADECE konuşulacak düz metni döndür. Kesinlikle parantez içi açıklamalar, sahne yönlendirmeleri (örn: *gülme*, [müzik yükselir]), başlıklar veya markdown kalın/italik biçimlendirmeleri (*, **) ekleme. Sadece okunacak düz metin olmalıdır.\n"
                    "6. Kendi kendine konuşur veya izleyiciyle sohbet eder gibi, dinamik, akıcı ve yüksek enerjili bir tonda yaz."
                )
                contents = [uploaded_file, prompt]
            elif uploaded_file: # Image
                prompt = (
                    "Sen Instagram Reels, TikTok ve YouTube Shorts için Türkçe komik videolar üreten son derece eğlenceli, samimi ve enerjik bir içerik üreticisisin (streamer/yayıncı).\n"
                    "Sana verdiğim görseli detaylıca incele. Görseldeki komik detayları, karakterleri, ifadeleri ve durumu anla.\n"
                    f"Görsel başlığı: '{post_title}'\n\n"
                    "GÖREV:\n"
                    "Bu görselin içeriğiyle, görseldeki komik unsurlarla doğrudan bağlantılı, son derece detaylı, komik ve samimi bir dış ses (voiceover) metni yaz. Yazdığın metin görseldeki duruma tepki vermelidir.\n\n"
                    "Önemli Kurallar:\n"
                    "1. UZUNLUK VE SÜRE UYUMU: Ürettiğin metin okunma süresi olarak 15-25 saniyeye denk gelecek şekilde KESİNLİKLE 45-70 kelime arasında olmalıdır. Bu kurala kesinlikle uy!\n"
                    "2. İNGİLİZCE BAŞLIKLARI VE GÖRSELLERİ UYARLA: Eğer gönderi başlığı veya görseldeki yazılar İngilizce ise, Türkçe anlamlarına göre yorumla ve tepki ver. İngilizce başlığı aynen okuma, onun anlattığı duruma Türkçe tepki ver.\n"
                    "3. İNGİLİZCE KELİMELER KULLANMA: Metin içinde 'vibe', 'post', 'like', 'random', 'meme', 'edit', 'streamer' gibi kelimeleri KESİNLİKLE kullanma. Tamamen Türkçe kelimeler kullan. Örneğin 'vibe' yerine 'ortam/hava', 'post' yerine 'gönderi/paylaşım', 'meme' yerine 'mizah/caps', 'like' yerine 'beğeni' de.\n"
                    "4. SAMİMİ KÜFÜR VE ARGO KULLAN: Türkiye internet gençliğinin ve yayıncılarının diline uygun olarak, samimiyeti ve komikliği artırmak için cümle aralarına doğal argo ve hafif küfürler serpiştir (örn: 'lan', 'amk', 'hasiktir', 'anasını satayım', 'oğlum', 'bok', 'göt'). Bu küfürleri birine hakaret etmek için değil, sadece şaşırma veya tepki ünlemi olarak doğal bir şekilde kullan. Ancak bunu aşırıya kaçıp her kelimede yapma, izleyiciyi sıkmasın ve yapay durmasın.\n"
                    "5. SADECE konuşulacak düz metni döndür. Kesinlikle parantez içi açıklamalar, sahne yönlendirmeleri (örn: *gülme*, [müzik yükselir]), başlıklar veya markdown kalın/italik biçimlendirmeleri (*, **) ekleme. Sadece okunacak düz metin olmalıdır.\n"
                    "6. Kendi kendine konuşur veya izleyiciyle sohbet eder gibi, dinamik, akıcı ve yüksek enerjili bir tonda yaz."
                )
                contents = [uploaded_file, prompt]
            else: # Title only fallback prompt
                prompt = (
                    "Sen Instagram Reels, TikTok ve YouTube Shorts için Türkçe komik videolar üreten son derece eğlenceli, samimi ve enerjik bir içerik üreticisisin (streamer/yayıncı).\n"
                    f"Aşağıdaki gönderi başlığına tepki veren, Türkiye internet mizahına uygun, son derece komik, samimi ve doğal bir dış ses (voiceover) metni yaz.\n\n"
                    f"Gönderi Başlığı: \"{post_title}\"\n\n"
                    "Önemli Kurallar:\n"
                    "1. İNGİLİZCE BAŞLIKLARI UYARLA: Eğer gönderi başlığı İngilizce ise, kafanda onu doğal bir şekilde Türkçe'ye çevir ve tepkini o Türkçe anlama göre ver. İngilizce başlığı aynen okuma, onun anlattığı duruma Türkçe tepki ver.\n"
                    "2. İNGİLİZCE KELİMELER KULLANMA: Metin içinde 'vibe', 'post', 'like', 'random', 'meme', 'link', 'edit', 'streamer' gibi İngilizce kelimeleri veya bunların Türkçeleştirilmiş hallerini KESİNLİKLE kullanma. Tamamen Türkçe kelimeler kullan. Örneğin 'vibe' yerine 'ortam/hava', 'post' yerine 'gönderi/paylaşım', 'meme' yerine 'mizah/caps', 'like' yerine 'beğeni' de.\n"
                    "3. SAMİMİ KÜFÜR VE ARGO KULLAN: Türkiye internet gençliğinin ve yayıncılarının diline uygun olarak, samimiyeti ve komikliği artırmak için cümle aralarına doğal argo ve hafif küfürler serpiştir (örn: 'lan', 'amk', 'hasiktir', 'anasını satayım', 'oğlum', 'bok', 'göt'). Bu küfürleri birine hakaret etmek için değil, sadece şaşırma veya tepki ünlemi olarak doğal bir şekilde kullan. Ancak bunu aşırıya kaçıp her kelimede yapma, izleyiciyi sıkmasın ve yapay durmasın.\n"
                    "4. HEDEF SÜRE: Metin 15-30 saniye uzunluğunda okunacak şekilde, yaklaşık 45-75 kelime arasında olmalıdır.\n"
                    "5. SADECE konuşulacak düz metni döndür. Kesinlikle parantez içi açıklamalar, sahne yönlendirmeleri (örn: *gülme sesi*, [müzik yükselir]), başlıklar veya markdown kalın/italik biçimlendirmeleri (*, **) ekleme. Sadece okunacak düz metin olmalıdır.\n"
                    "6. Kendi kendine konuşur veya izleyiciyle sohbet eder gibi, dinamik, akıcı ve yüksek enerjili bir tonda yaz."
                )
                contents = prompt
                
            response = model.generate_content(contents)
            if response and response.text:
                script = response.text.strip()
                # Clean up any leftover markdown blockquotes or code blocks if Gemini accidentally wraps them
                if script.startswith("```"):
                    lines = script.split("\n")
                    if lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines and lines[-1].startswith("```"):
                        lines = lines[:-1]
                    script = "\n".join(lines).strip()
                return script
            else:
                raise ValueError("Empty response received from Gemini API.")
        except Exception as e:
            print(f"Gemini API call failed: {e}. Using fallback script.")
            return self._get_fallback_script(post_title)
        finally:
            if uploaded_file:
                try:
                    print(f"Deleting temp media file from Gemini Files API: {uploaded_file.name}")
                    genai.delete_file(uploaded_file.name)
                except Exception as delete_err:
                    print(f"Failed to delete file from Gemini Files API: {delete_err}")

    def _get_fallback_script(self, post_title: str) -> str:
        """
        Generates a clean, natural, dynamic, and localized Turkish fallback script in case of failures/missing keys.
        """
        import random
        templates = [
            f"Lan şaka mı bu ya? Başlığa bak: '{post_title}'. Resmen hayatta tam olarak bu boktan durumdayım şu an. Birisi beni kameraya mı alıyor nedir, efsane komik anasını satayım!",
            f"Oğlum delireceğim, hasiktir bu ne lan! '{post_title}' yazmışlar amk. Ulan okudukça patladım resmen. Ortam efsane, bayıldım!",
            f"Aga yok artık diyorum ya! '{post_title}'. Bunu yapan arkadaş harbi kafayı yemiş lan, aşırı iyi komik amk. Türkiye şartlarında bundan daha iyi mizah olamazdı, yıkıldım!",
            f"Dayı bu ne ya? '{post_title}'. Hasiktir gülmemek için kendimi zor tutuyorum amk. İnternet her gün başka bir seviyeye ulaşıyor valla, kafayı yersin!",
            f"Ulan şunu her gördüğümde başa sarıp sarıp gülüyorum anasını satayım. '{post_title}'. Tam bir kaos ortamı ama bok gibi komik ya. Yok böyle bir şey!"
        ]
        return random.choice(templates)
