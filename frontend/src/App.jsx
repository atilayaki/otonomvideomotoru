import { useState, useEffect, useRef } from 'react';
import {
  Sparkles,
  RefreshCw,
  Search,
  Loader2,
  Music,
  Volume2,
  Video,
  Download,
  Play,
  Flame,
  VolumeX,
  FileText,
  CheckCircle,
  AlertCircle,
  ExternalLink,
  ChevronRight
} from 'lucide-react';
import './App.css';

const PREDEFINED_CATEGORIES = [
  {
    title: 'Türkçe Mizah',
    subs: ['turkeyjerky', 'burdurland', 'ZargoryanGalaksisi', 'tamamkanka', 'ghg']
  },
  {
    title: 'Global Mizah',
    subs: ['memes', 'funny', 'dankmemes', 'wholesomememes', 'me_irl', 'shitposting', 'unexpected']
  }
];

const PREDEFINED_YT_QUERIES = [
  {
    title: 'Türkçe Mizah',
    subs: ['komik shorts', 'mizah shorts', 'fıkralar shorts', 'komik kedi köpek', 'türkçe komik montaj']
  },
  {
    title: 'Global Mizah',
    subs: ['funny memes shorts', 'laugh you lose', 'cat shorts funny', 'fail compilations', 'gaming compilation']
  }
];

const getBackendUrl = () => {
  // 1. Check if a custom API URL is provided via Vite build env
  if (import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL;
  }

  // 2. Auto-detect based on window location
  const { hostname, port, protocol } = window.location;
  if (hostname === 'localhost' || hostname === '127.0.0.1') {
    if (port === '5173') {
      return 'http://127.0.0.1:8000';
    }
    return `${protocol}//${hostname}:${port}`;
  }

  // 3. Fallback to current domain (works for monolithic deploy on VPS/Render)
  return window.location.origin;
};

const API_BASE_URL = getBackendUrl();

function App() {
  // Sourcing States
  const [platform, setPlatform] = useState('reddit');
  const [subreddit, setSubreddit] = useState('memes');
  const [ytQuery, setYtQuery] = useState('funny memes shorts');
  const [customUrl, setCustomUrl] = useState('');
  const [limit, setLimit] = useState(10);
  const [posts, setPosts] = useState([]);
  const [loadingPosts, setLoadingPosts] = useState(false);
  const [selectedPost, setSelectedPost] = useState(null);

  // Customization States
  const [script, setScript] = useState('');
  const [generatingScript, setGeneratingScript] = useState(false);
  const [voices, setVoices] = useState([]);
  const [selectedVoice, setSelectedVoice] = useState('tr-TR-AhmetNeural');
  const [ttsRate, setTtsRate] = useState('+20%');
  const [musicList, setMusicList] = useState([]);
  const [selectedMusic, setSelectedMusic] = useState('');
  const [bgVolume, setBgVolume] = useState(0.15);

  // ElevenLabs States
  const [activeProvider, setActiveProvider] = useState('edge');
  const [elevenModel, setElevenModel] = useState('eleven_multilingual_v2');
  const [stability, setStability] = useState(0.5);
  const [similarityBoost, setSimilarityBoost] = useState(0.75);
  const [elevenSpeed, setElevenSpeed] = useState(1.1);

  const handleProviderChange = (provider) => {
    setActiveProvider(provider);
    const filtered = voices.filter(v => v.provider === provider);
    if (filtered.length > 0) {
      setSelectedVoice(filtered[0].id);
    }
  };

  // Keep selectedVoice in sync with activeProvider and available voices
  useEffect(() => {
    if (voices.length > 0) {
      const filtered = voices.filter(v => v.provider === activeProvider);
      const isValid = filtered.some(v => v.id === selectedVoice);
      if (!isValid && filtered.length > 0) {
        setSelectedVoice(filtered[0].id);
      }
    }
  }, [activeProvider, voices, selectedVoice]);

  // Render States
  const [rendering, setRendering] = useState(false);
  const [renderStep, setRenderStep] = useState(0); // 0: Idle, 1: Download, 2: Voice, 3: Join, 4: Subtitles, 5: Done
  const [renderedVideo, setRenderedVideo] = useState(null);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState('');

  // Refs for auto-scrolling & simulation
  const progressInterval = useRef(null);
  const fetchAbortControllerRef = useRef(null);
  const scriptAbortControllerRef = useRef(null);

  // Load initial data
  useEffect(() => {
    fetchVoices();
    fetchMusic();
    fetchPosts(subreddit, limit, 'reddit');
  }, []);

  // Fetch TTS Voices
  const fetchVoices = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/voices`);
      if (!response.ok) throw new Error('Voices could not be fetched');
      const data = await response.json();
      setVoices(data);
      
      // Select the first edge voice as default
      const defaultVoice = data.find(v => v.provider === 'edge') || data[0];
      if (defaultVoice) {
        setSelectedVoice(defaultVoice.id);
        setActiveProvider(defaultVoice.provider || 'edge');
      }
    } catch (err) {
      console.error('Error fetching voices:', err);
    }
  };

  // Fetch BG Music Files
  const fetchMusic = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/music`);
      if (!response.ok) throw new Error('Music could not be fetched');
      const data = await response.json();
      setMusicList(data);
      if (data.length > 0) {
        setSelectedMusic(data[0]); // Default to first track
      }
    } catch (err) {
      console.error('Error fetching music:', err);
    }
  };

  // Fetch Posts (Reddit or YouTube)
  const fetchPosts = async (queryParam, lim, plat = platform) => {
    if (fetchAbortControllerRef.current) {
      fetchAbortControllerRef.current.abort();
    }
    const controller = new AbortController();
    fetchAbortControllerRef.current = controller;

    setLoadingPosts(true);
    setError(null);
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/posts?subreddit=${encodeURIComponent(queryParam)}&limit=${lim}&platform=${plat}`,
        { signal: controller.signal }
      );
      if (!response.ok) throw new Error('İçerikler sunucudan çekilemedi.');
      const data = await response.json();
      setPosts(data);
      
      // Auto-select the first post if available
      if (data.length > 0) {
        handleSelectPost(data[0]);
      } else {
        setSelectedPost(null);
      }
    } catch (err) {
      if (err.name === 'AbortError') return;
      setError(`İçerikler çekilemedi: ${err.message}`);
    } finally {
      if (fetchAbortControllerRef.current === controller) {
        setLoadingPosts(false);
      }
    }
  };

  // Fetch Custom Video URL info
  const fetchCustomVideo = async (url) => {
    if (!url || !url.trim()) {
      setError('Lütfen geçerli bir video linki girin.');
      return;
    }
    if (fetchAbortControllerRef.current) {
      fetchAbortControllerRef.current.abort();
    }
    const controller = new AbortController();
    fetchAbortControllerRef.current = controller;

    setLoadingPosts(true);
    setError(null);
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/post-info?url=${encodeURIComponent(url.trim())}`,
        { signal: controller.signal }
      );
      if (!response.ok) throw new Error('Video bilgileri alınamadı. Linki kontrol edin.');
      const data = await response.json();
      setPosts([data]);
      handleSelectPost(data);
    } catch (err) {
      if (err.name === 'AbortError') return;
      setError(`Link okunamadı: ${err.message}`);
    } finally {
      if (fetchAbortControllerRef.current === controller) {
        setLoadingPosts(false);
      }
    }
  };

  // Extract YouTube Embed URL
  const getYouTubeEmbedUrl = (url) => {
    if (!url) return null;
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|\&v=)([^#\&\?]*).*/;
    const match = url.match(regExp);
    if (match && match[2].length === 11) {
      return `https://www.youtube.com/embed/${match[2]}`;
    }
    if (url.includes('youtube.com/shorts/')) {
      const parts = url.split('/shorts/');
      if (parts.length > 1) {
        const id = parts[1].split(/[?#&]/)[0];
        return `https://www.youtube.com/embed/${id}`;
      }
    }
    return null;
  };

  // Handle Select Reddit Post
  const handleSelectPost = async (post) => {
    if (scriptAbortControllerRef.current) {
      scriptAbortControllerRef.current.abort();
    }
    const controller = new AbortController();
    scriptAbortControllerRef.current = controller;

    setSelectedPost(post);
    setScript('');
    setGeneratingScript(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/generate-script`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: post.id,
          title: post.title,
          url: post.url,
          is_video: post.is_video,
          fallback_url: post.fallback_url
        }),
        signal: controller.signal
      });
      if (!response.ok) throw new Error('Script generation failed');
      const data = await response.json();
      setScript(data.script);
    } catch (err) {
      if (err.name === 'AbortError') return;
      setError(`Script üretilemedi: ${err.message}`);
      setScript(post.title); // Fallback to title
    } finally {
      if (scriptAbortControllerRef.current === controller) {
        setGeneratingScript(false);
      }
    }
  };

  // Manual regenerate script
  const handleGenerateScript = async () => {
    if (!selectedPost) return;
    if (scriptAbortControllerRef.current) {
      scriptAbortControllerRef.current.abort();
    }
    const controller = new AbortController();
    scriptAbortControllerRef.current = controller;

    setGeneratingScript(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE_URL}/api/generate-script`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: selectedPost.id,
          title: selectedPost.title,
          url: selectedPost.url,
          is_video: selectedPost.is_video,
          fallback_url: selectedPost.fallback_url
        }),
        signal: controller.signal
      });
      if (!response.ok) throw new Error('Script generation failed');
      const data = await response.json();
      setScript(data.script);
    } catch (err) {
      if (err.name === 'AbortError') return;
      setError(`Script üretilemedi: ${err.message}`);
    } finally {
      if (scriptAbortControllerRef.current === controller) {
        setGeneratingScript(false);
      }
    }
  };

  // Simulate progress steps
  const startProgressSimulation = () => {
    setRenderStep(1); // Starting download
    let currentStep = 1;
    
    progressInterval.current = setInterval(() => {
      if (currentStep < 4) {
        currentStep += 1;
        setRenderStep(currentStep);
      }
    }, 4500); // Progress through steps every 4.5 seconds
  };

  // Render Video Action
  const handleRenderVideo = async () => {
    if (!selectedPost) {
      setError('Lütfen önce bir Reddit postu seçin.');
      return;
    }
    if (!script.trim()) {
      setError('Script boş bırakılamaz.');
      return;
    }

    setRendering(true);
    setRenderedVideo(null);
    setError(null);
    setSuccessMessage('');
    startProgressSimulation();

    try {
      const response = await fetch(`${API_BASE_URL}/api/render`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          post: {
            id: selectedPost.id,
            title: selectedPost.title,
            url: selectedPost.url,
            is_video: selectedPost.is_video,
            fallback_url: selectedPost.fallback_url
          },
          script: script,
          voice: selectedVoice,
          rate: activeProvider === 'edge' ? ttsRate : undefined,
          bg_music: selectedMusic || null,
          bg_music_volume: parseFloat(bgVolume),
          eleven_model: activeProvider === 'eleven' ? elevenModel : undefined,
          stability: activeProvider === 'eleven' ? parseFloat(stability) : undefined,
          similarity_boost: activeProvider === 'eleven' ? parseFloat(similarityBoost) : undefined,
          speed: activeProvider === 'eleven' ? parseFloat(elevenSpeed) : undefined
        }),
      });

      if (!response.ok) throw new Error('Render sunucu hatası döndürdü.');
      const data = await response.json();

      if (data.success) {
        setRenderStep(5); // Complete
        setRenderedVideo(data.video_url);
        setSuccessMessage('Video başarıyla üretildi!');
      } else {
        throw new Error(data.error || 'Video işlenirken bilinmeyen hata oluştu.');
      }
    } catch (err) {
      setError(`Video üretimi başarısız: ${err.message}`);
      setRenderStep(0); // Reset
    } finally {
      if (progressInterval.current) {
        clearInterval(progressInterval.current);
      }
      setRendering(false);
    }
  };

  // Helper to determine media extension and preview mode
  const isVideoUrl = (url) => {
    if (!url) return false;
    return url.includes('v.redd.it') || url.endsWith('.mp4') || url.endsWith('.webm') || selectedPost?.is_video;
  };

  return (
    <div className="app-container">
      {/* Premium Header */}
      <header className="app-header">
        <div className="logo-section">
          <div className="logo-glow"></div>
          <Flame className="logo-icon" />
          <h1>Antigravity <span className="gradient-text">Video AI</span></h1>
        </div>
      </header>

      {/* Main Workspace Layout */}
      <main className="app-workspace">
        
        {/* PANEL 1: Sourcing (Left) */}
        <section className="workspace-panel panel-left">
          <div className="panel-header">
            <h2>İçerik Kaynakları</h2>
          </div>

          {/* Platform Seçim Sekmeleri */}
          <div className="platform-tabs">
            <button
              className={`platform-tab ${platform === 'reddit' ? 'active' : ''}`}
              onClick={() => {
                setPlatform('reddit');
                setPosts([]);
                setSelectedPost(null);
              }}
              type="button"
            >
              Reddit
            </button>
            <button
              className={`platform-tab ${platform === 'youtube' ? 'active' : ''}`}
              onClick={() => {
                setPlatform('youtube');
                setPosts([]);
                setSelectedPost(null);
              }}
              type="button"
            >
              YouTube
            </button>
            <button
              className={`platform-tab ${platform === 'custom' ? 'active' : ''}`}
              onClick={() => {
                setPlatform('custom');
                setPosts([]);
                setSelectedPost(null);
              }}
              type="button"
            >
              Özel Link
            </button>
          </div>
          
          <div className="sourcing-controls">
            {platform === 'reddit' && (
              <>
                {/* Hızlı Subreddit Seçim Butonları */}
                <div className="quick-select-subreddits">
                  {PREDEFINED_CATEGORIES.map((cat) => (
                    <div key={cat.title} className="category-group">
                      <span className="quick-select-label">{cat.title}</span>
                      <div className="subreddits-pills">
                        {cat.subs.map((sub) => {
                          const isActive = subreddit.toLowerCase() === sub.toLowerCase();
                          return (
                            <button
                              key={sub}
                              className={`sub-pill ${isActive ? 'active' : ''}`}
                              onClick={() => {
                                setSubreddit(sub);
                                fetchPosts(sub, limit, 'reddit');
                              }}
                              type="button"
                            >
                              r/{sub}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Manuel Giriş ve Limit Kontrolleri */}
                <div className="sourcing-inputs-row">
                  <div className="input-group">
                    <label>Özel Subreddit</label>
                    <div className="input-wrapper">
                      <span className="prefix">r/</span>
                      <input
                        type="text"
                        value={subreddit}
                        onChange={(e) => setSubreddit(e.target.value)}
                        placeholder="memes"
                      />
                    </div>
                  </div>

                  <div className="input-group">
                    <label>Limit</label>
                    <input
                      type="number"
                      min="1"
                      max="50"
                      value={limit}
                      onChange={(e) => setLimit(parseInt(e.target.value) || 10)}
                    />
                  </div>

                  <button
                    className="btn btn-primary btn-fetch"
                    onClick={() => fetchPosts(subreddit, limit, 'reddit')}
                  >
                    {loadingPosts ? (
                      <Loader2 className="spinner" />
                    ) : (
                      <Search size={18} />
                    )}
                    <span>Getir</span>
                  </button>
                </div>
              </>
            )}

            {platform === 'youtube' && (
              <>
                {/* Hızlı YouTube Arama Butonları */}
                <div className="quick-select-subreddits">
                  {PREDEFINED_YT_QUERIES.map((cat) => (
                    <div key={cat.title} className="category-group">
                      <span className="quick-select-label">{cat.title}</span>
                      <div className="subreddits-pills">
                        {cat.subs.map((sub) => {
                          const isActive = ytQuery.toLowerCase() === sub.toLowerCase();
                          return (
                            <button
                              key={sub}
                              className={`sub-pill ${isActive ? 'active' : ''}`}
                              onClick={() => {
                                setYtQuery(sub);
                                fetchPosts(sub, limit, 'youtube');
                              }}
                              type="button"
                            >
                              {sub}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Manuel Giriş ve Limit Kontrolleri */}
                <div className="sourcing-inputs-row">
                  <div className="input-group">
                    <label>YouTube Arama</label>
                    <input
                      type="text"
                      value={ytQuery}
                      onChange={(e) => setYtQuery(e.target.value)}
                      placeholder="funny memes shorts"
                    />
                  </div>

                  <div className="input-group">
                    <label>Limit</label>
                    <input
                      type="number"
                      min="1"
                      max="50"
                      value={limit}
                      onChange={(e) => setLimit(parseInt(e.target.value) || 10)}
                    />
                  </div>

                  <button
                    className="btn btn-primary btn-fetch"
                    onClick={() => fetchPosts(ytQuery, limit, 'youtube')}
                  >
                    {loadingPosts ? (
                      <Loader2 className="spinner" />
                    ) : (
                      <Search size={18} />
                    )}
                    <span>Ara</span>
                  </button>
                </div>
              </>
            )}

            {platform === 'custom' && (
              <div className="sourcing-inputs-row full-width-row">
                <div className="input-group">
                  <label>Video / İçerik Linki</label>
                  <input
                    type="text"
                    value={customUrl}
                    onChange={(e) => setCustomUrl(e.target.value)}
                    placeholder="YouTube, TikTok, Twitter, Reddit vb. video linki yapıştırın..."
                  />
                </div>

                <button
                  className="btn btn-primary btn-fetch"
                  onClick={() => fetchCustomVideo(customUrl)}
                >
                  {loadingPosts ? (
                    <Loader2 className="spinner" />
                  ) : (
                    <Search size={18} />
                  )}
                  <span>Getir</span>
                </button>
              </div>
            )}
          </div>

          <div className="posts-container">
            {loadingPosts ? (
              <div className="loading-state">
                <Loader2 className="spinner large-spinner" />
                <p>İçerikler yükleniyor...</p>
              </div>
            ) : posts.length === 0 ? (
              <div className="empty-state">
                <AlertCircle size={24} className="text-secondary" />
                <p>Hiç içerik bulunamadı.</p>
              </div>
            ) : (
              <div className="posts-list">
                {posts.map((post) => {
                  const isSelected = selectedPost?.id === post.id;
                  let platformBadge = 'Reddit';
                  if (post.id.startsWith('yt_')) platformBadge = 'YouTube';
                  if (post.id.startsWith('custom_')) platformBadge = 'Özel Link';
                  
                  return (
                    <div
                      key={post.id}
                      className={`post-card ${isSelected ? 'selected' : ''}`}
                      onClick={() => handleSelectPost(post)}
                    >
                      <div className="post-header-info">
                        <span className="post-badge">
                          {platformBadge}
                        </span>
                        <span className="post-badge media-type">
                          {post.is_video ? 'Video' : 'Görsel'}
                        </span>
                      </div>
                      <h3 className="post-title">{post.title}</h3>
                      <div className="post-footer">
                        <span className="post-score">
                          {post.id.startsWith('custom_') ? 'Benzersiz Medya' : `Skor: ${post.score.toLocaleString()}`}
                        </span>
                        <ChevronRight size={16} className="card-arrow" />
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </section>

        {/* PANEL 2: Script and Audio Customization (Center) */}
        <section className="workspace-panel panel-center">
          <div className="panel-header">
            <h2>İçerik & Ses Özelleştirme</h2>
          </div>

          <div className="preview-container">
            <h3 className="section-title">Medya Önizleme</h3>
            {selectedPost ? (
              <div className="media-preview-box">
                {getYouTubeEmbedUrl(selectedPost.url) ? (
                  <iframe
                    src={getYouTubeEmbedUrl(selectedPost.url)}
                    className="media-preview-element"
                    style={{ border: 'none', aspectRatio: '16/9', width: '100%', minHeight: '300px' }}
                    allowFullScreen
                    title={selectedPost.title}
                  />
                ) : isVideoUrl(selectedPost.url) ? (
                  <video
                    src={selectedPost.fallback_url || selectedPost.url}
                    controls
                    className="media-preview-element"
                  />
                ) : (
                  <img
                    src={selectedPost.url}
                    alt={selectedPost.title}
                    className="media-preview-element"
                    onError={(e) => {
                      e.target.onerror = null;
                      e.target.src = 'https://placehold.co/600x400/10121b/ffffff?text=Önizleme+Mevcut+Değil';
                    }}
                  />
                )}
                <div className="media-overlay-info">
                  <p>{selectedPost.title}</p>
                </div>
              </div>
            ) : (
              <div className="media-placeholder">
                <Play size={40} className="glow-icon" />
                <p>Önizlemek ve düzenlemek için soldan bir içerik seçin</p>
              </div>
            )}
          </div>

          <div className="script-container">
            <div className="script-header">
              <h3 className="section-title">Seslendirme Metni (Gemini AI)</h3>
              <button
                className="btn btn-secondary btn-small"
                onClick={handleGenerateScript}
                disabled={generatingScript || !selectedPost}
              >
                {generatingScript ? (
                  <Loader2 className="spinner" />
                ) : (
                  <RefreshCw size={14} />
                )}
                <span>Yeniden Üret</span>
              </button>
            </div>
            
            <div className="textarea-wrapper">
              {generatingScript && (
                <div className="textarea-overlay">
                  <Sparkles className="sparkle-loader" />
                  <p>Yapay Zeka Metin Yazıyor...</p>
                </div>
              )}
              <textarea
                value={script}
                onChange={(e) => setScript(e.target.value)}
                placeholder="Reddit postu seçildiğinde seslendirme metni buraya otomatik olarak gelecek..."
                disabled={generatingScript || !selectedPost}
              />
            </div>
          </div>

          <div className="audio-controls">
            <h3 className="section-title">Ses Ayarları</h3>
            
            <div className="provider-tabs">
              <button
                type="button"
                className={`provider-tab ${activeProvider === 'edge' ? 'active' : ''}`}
                onClick={() => handleProviderChange('edge')}
                disabled={rendering}
              >
                Edge-TTS (Ücretsiz)
              </button>
              <button
                type="button"
                className={`provider-tab ${activeProvider === 'eleven' ? 'active' : ''}`}
                onClick={() => handleProviderChange('eleven')}
                disabled={rendering}
              >
                ElevenLabs (Premium)
              </button>
            </div>

            <div className="audio-grid">
              <div className="input-group">
                <label>TTS Ses Seçimi</label>
                <select
                  value={selectedVoice}
                  onChange={(e) => setSelectedVoice(e.target.value)}
                  disabled={rendering}
                >
                  {voices.filter(v => v.provider === activeProvider).map((voice) => (
                    <option key={voice.id} value={voice.id}>
                      {voice.name}
                    </option>
                  ))}
                </select>
              </div>

              {activeProvider === 'edge' ? (
                <div className="input-group">
                  <label>Konuşma Hızı</label>
                  <select
                    value={ttsRate}
                    onChange={(e) => setTtsRate(e.target.value)}
                    disabled={rendering}
                  >
                    <option value="+0%">Normal (1.0x)</option>
                    <option value="+10%">Hafif Hızlı (1.1x)</option>
                    <option value="+20%">Hızlı (1.2x) - Önerilen</option>
                    <option value="+30%">Çok Hızlı (1.3x)</option>
                    <option value="+40%">Süper Hızlı (1.4x)</option>
                  </select>
                </div>
              ) : (
                <div className="input-group">
                  <label>ElevenLabs Model</label>
                  <select
                    value={elevenModel}
                    onChange={(e) => setElevenModel(e.target.value)}
                    disabled={rendering}
                  >
                    <option value="eleven_multilingual_v2">Multilingual v2</option>
                    <option value="eleven_turbo_v2_5">Turbo v2.5</option>
                    <option value="eleven_flash_v2_5">Flash v2.5 (En Hızlı)</option>
                  </select>
                </div>
              )}

              {activeProvider === 'eleven' && (
                <div className="elevenlabs-settings">
                  <div className="elevenlabs-slider-group">
                    <div className="slider-label">
                      <label>Kararlılık</label>
                      <span>{Math.round(stability * 100)}%</span>
                    </div>
                    <div className="slider-wrapper">
                      <input
                        type="range"
                        min="0"
                        max="1"
                        step="0.05"
                        value={stability}
                        onChange={(e) => setStability(parseFloat(e.target.value))}
                        disabled={rendering}
                      />
                    </div>
                  </div>

                  <div className="elevenlabs-slider-group">
                    <div className="slider-label">
                      <label>Netlik/Benzerlik</label>
                      <span>{Math.round(similarityBoost * 100)}%</span>
                    </div>
                    <div className="slider-wrapper">
                      <input
                        type="range"
                        min="0"
                        max="1"
                        step="0.05"
                        value={similarityBoost}
                        onChange={(e) => setSimilarityBoost(parseFloat(e.target.value))}
                        disabled={rendering}
                      />
                    </div>
                  </div>

                  <div className="elevenlabs-slider-group full-width">
                    <div className="slider-label">
                      <label>Konuşma Hızı</label>
                      <span>{elevenSpeed}x</span>
                    </div>
                    <div className="slider-wrapper">
                      <input
                        type="range"
                        min="0.7"
                        max="1.2"
                        step="0.05"
                        value={elevenSpeed}
                        onChange={(e) => setElevenSpeed(parseFloat(e.target.value))}
                        disabled={rendering}
                      />
                    </div>
                  </div>
                </div>
              )}

              <div className="input-group">
                <label>Arka Plan Müzik</label>
                <select
                  value={selectedMusic}
                  onChange={(e) => setSelectedMusic(e.target.value)}
                  disabled={rendering}
                >
                  <option value="">Müzik Yok</option>
                  {musicList.map((music) => (
                    <option key={music} value={music}>
                      {music}
                    </option>
                  ))}
                </select>
              </div>

              <div className="volume-slider-group">
                <div className="volume-label">
                  <label>Müzik Ses Seviyesi</label>
                  <span>{Math.round(bgVolume * 100)}%</span>
                </div>
                <div className="volume-slider-wrapper">
                  {bgVolume === 0 ? <VolumeX size={18} /> : <Volume2 size={18} />}
                  <input
                    type="range"
                    min="0"
                    max="0.5"
                    step="0.01"
                    value={bgVolume}
                    onChange={(e) => setBgVolume(parseFloat(e.target.value))}
                    disabled={!selectedMusic || rendering}
                  />
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* PANEL 3: Render & Output (Right) */}
        <section className="workspace-panel panel-right">
          <div className="panel-header">
            <h2>Video Oluştur & Çıktı</h2>
          </div>

          {error && (
            <div className="error-alert">
              <AlertCircle size={20} className="error-icon" />
              <div className="error-content">
                <strong>Hata oluştu</strong>
                <p>{error}</p>
              </div>
            </div>
          )}

          {successMessage && (
            <div className="success-alert">
              <CheckCircle size={20} className="success-icon" />
              <div className="success-content">
                <strong>Başarılı</strong>
                <p>{successMessage}</p>
              </div>
            </div>
          )}

          <div className="render-action-area">
            <button
              className={`btn btn-render ${rendering ? 'rendering' : ''}`}
              onClick={handleRenderVideo}
              disabled={rendering || !selectedPost}
            >
              {rendering ? (
                <>
                  <Loader2 className="spinner" />
                  <span>Video Hazırlanıyor...</span>
                </>
              ) : (
                <>
                  <Video size={20} />
                  <span>Videoyu Üret</span>
                </>
              )}
            </button>
          </div>

          {/* Dynamic Progress Step Indicator */}
          {(rendering || renderStep > 0) && (
            <div className="render-progress-card">
              <h3 className="section-title">İşlem Aşamaları</h3>
              <div className="progress-timeline">
                
                {/* Step 1: Reddit Download */}
                <div className={`timeline-item ${renderStep >= 1 ? (renderStep > 1 ? 'completed' : 'active') : ''}`}>
                  <div className="timeline-dot">
                    {renderStep > 1 ? <CheckCircle size={16} /> : 1}
                  </div>
                  <div className="timeline-content">
                    <h4>Kaynaktan İndiriliyor...</h4>
                    <p>Medya dosyaları yerel depolamaya çekiliyor.</p>
                  </div>
                </div>

                {/* Step 2: TTS Generation */}
                <div className={`timeline-item ${renderStep >= 2 ? (renderStep > 2 ? 'completed' : 'active') : ''}`}>
                  <div className="timeline-dot">
                    {renderStep > 2 ? <CheckCircle size={16} /> : 2}
                  </div>
                  <div className="timeline-content">
                    <h4>Seslendiriliyor...</h4>
                    <p>
                      {activeProvider === 'eleven'
                        ? 'ElevenLabs ile premium gerçekçi ses kaydı oluşturuluyor.'
                        : 'Edge-TTS ile yapay zeka ses kaydı oluşturuluyor.'}
                    </p>
                  </div>
                </div>

                {/* Step 3: Video Assembly */}
                <div className={`timeline-item ${renderStep >= 3 ? (renderStep > 3 ? 'completed' : 'active') : ''}`}>
                  <div className="timeline-dot">
                    {renderStep > 3 ? <CheckCircle size={16} /> : 3}
                  </div>
                  <div className="timeline-content">
                    <h4>Video Birleştiriliyor...</h4>
                    <p>FFmpeg ile ses ve medya kanalları birleştiriliyor.</p>
                  </div>
                </div>

                {/* Step 4: Subtitles Burning */}
                <div className={`timeline-item ${renderStep >= 4 ? (renderStep > 4 ? 'completed' : 'active') : ''}`}>
                  <div className="timeline-dot">
                    {renderStep > 4 ? <CheckCircle size={16} /> : 4}
                  </div>
                  <div className="timeline-content">
                    <h4>Altyazı Yakılıyor...</h4>
                    <p>Dynamic ASS altyazıları videoya entegre ediliyor.</p>
                  </div>
                </div>

              </div>
            </div>
          )}

          {/* 9:16 Portrait Video Player Output */}
          <div className="player-container">
            <h3 className="section-title">Sonuç Video (9:16 TikTok / Shorts)</h3>
            {renderedVideo ? (
              <div className="shorts-phone-mockup">
                <div className="phone-earpiece"></div>
                <div className="phone-screen">
                  <video
                    src={renderedVideo}
                    controls
                    autoPlay
                    loop
                    className="shorts-video-element"
                  />
                </div>
                <div className="phone-home-bar"></div>
              </div>
            ) : (
              <div className="player-placeholder">
                <div className="shorts-placeholder-box">
                  <Video size={48} className="glow-icon" />
                  <p>Üretilen video burada 9:16 formatında görüntülenecek.</p>
                </div>
              </div>
            )}

            {renderedVideo && (
              <div className="player-actions">
                <a
                  href={renderedVideo}
                  download={`video_${selectedPost?.id || 'render'}.mp4`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn btn-primary btn-download"
                >
                  <Download size={18} />
                  <span>Videoyu İndir</span>
                </a>
                <a
                  href={renderedVideo}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn btn-secondary"
                >
                  <ExternalLink size={16} />
                  <span>Yeni Sekmede Aç</span>
                </a>
              </div>
            )}
          </div>
        </section>

      </main>
    </div>
  );
}

export default App;
