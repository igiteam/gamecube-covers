#!/usr/bin/env python3
"""
gamecube_games_dolphin Games Grid Generator
Creates an Xemu-style grid website from your gamecube_games_dolphin games JSON
Shows title as text overlay when image fails to load
"""

import json
import os

# Configuration
JSON_FILE = "gamecubegames.json"
OUTPUT_HTML = "index.html"
PLACEHOLDER_IMAGE = "https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-cover-default.png"
RAW_BASE_URL = "https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/covers"
RAW_ASSETS_BASE = "https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/main"


def load_games_data():
    """Load games from JSON file and remove duplicates by TITLE"""
    if not os.path.exists(JSON_FILE):
        print(f"❌ Error: {JSON_FILE} not found!")
        print("Please run the cover downloader first to generate the JSON file.")
        return None

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    # Remove duplicates by TITLE (keep first occurrence)
    seen_titles = set()
    unique_games = []
    for game in games:
        title = str(game.get("title", "")).lower().strip()
        if title and title not in seen_titles:
            seen_titles.add(title)
            unique_games.append(game)

    if len(unique_games) < len(games):
        print(f"✅ Removed {len(games) - len(unique_games)} duplicates by title")

    print(f"✅ Loaded {len(unique_games)} unique games from {JSON_FILE}")
    return unique_games


def generate_html(games):
    """Generate the grid website HTML"""

    games.sort(key=lambda x: str(x.get("title", "")).lower())

    total_games = len(games)
    safe_placeholder = PLACEHOLDER_IMAGE.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#1a1a1a">
  <meta name="description" content="Browse and search {total_games} GameCube game covers with instant filtering, zoom, and saved scroll position.">
  <title>Gamecube Games Collection - {total_games} Games</title>

  <link rel="icon" href="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png" type="image/png">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png" sizes="180x180">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png" sizes="192x192">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png" sizes="512x512">
  <meta itemprop="name" content="Gamecube Games Collection">
  <meta property="og:title" content="Gamecube Games Collection - {total_games} Games">
  <meta property="og:description" content="Browse and search {total_games} GameCube game covers with instant filtering, zoom, and saved scroll position.">
  <meta property="og:image" content="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png">
  <meta property="og:url" content="">
  <meta property="og:type" content="website">
  <meta name="twitter:title" content="Gamecube Games Collection - {total_games} Games">
  <meta name="twitter:card" content="summary_large_image">

  <style>
    :root {{
      --zoom: 1;
      color-scheme: dark;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html {{
      scrollbar-width: thin;
      scrollbar-color: #1a1a1a #000000;
    }}

    html, body {{
      width: 100%;
      min-height: 100vh;
      min-height: 100dvh;
      background-color: #1a1a1a;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      margin: 0;
      padding: 0 0 calc(64px + env(safe-area-inset-bottom, 0px)) 0;
      overflow-x: hidden;
    }}

    ::-webkit-scrollbar {{
      width: 10px;
      height: 10px;
    }}

    ::-webkit-scrollbar-track {{
      background: #000000;
    }}

    ::-webkit-scrollbar-thumb {{
      background: #1a1a1a;
      border-radius: 6px;
      border: 1px solid #000000;
    }}

    ::-webkit-scrollbar-thumb:hover {{
      background: #2b2b2b;
    }}

    /* Separate top bar with 4px top/bottom and 10px left/right margins */
    #saved-search-container {{
      position: sticky;
      top: 4px;
      z-index: 1000;
      background-color: #1a1a1a;
      margin: 4px 10px;
      padding: 0;
      width: auto;
    }}

    #saved-search-input {{
      padding: 10px;
      width: 100%;
      min-width: 0;
      border: 1px solid #555;
      border-radius: 4px;
      background: #444;
      color: white;
      flex: 1;
      font-size: 16px;
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}

    .icon {{
      width: 34px;
      height: 34px;
      border-radius: 4px;
      object-fit: cover;
      flex-shrink: 0;
    }}

    #saved-search-input::placeholder {{
      color: #aaa;
    }}

    #saved-results-count {{
      color: white;
      font-size: 14px;
      text-align: center;
      margin-top: 5px;
    }}

    /* Separate grid container below top bar */
    #results {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(calc(200px * var(--zoom)), 1fr));
      gap: calc(10px * var(--zoom));
      max-width: 1400px;
      margin: 4px auto 0;
      padding: 0 14px;
      background-color: #1a1a1a;
      position: relative;
      z-index: 1;
    }}

    .title-card-link {{
      display: block;
      text-decoration: none;
      color: inherit;
      min-width: 0;
    }}

    .title-card {{
      background: #2a2a2a;
      border-radius: 8px;
      overflow: hidden;
      transition: transform 0.2s;
    }}

    .title-card:hover {{
      transform: scale(1.04);
      z-index: 10;
    }}

    .title-card-container {{
      width: 100%;
      position: relative;
    }}

    .title-card-image-container {{
      width: 100%;
      aspect-ratio: 3/4;
      overflow: hidden;
      position: relative;
      background-color: #1a1a1a;
    }}

    .title-card-image-container img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
      transition: opacity 0.25s;
    }}

    /* Style for when image fails to load */
    .title-card-image-container img.error {{
      opacity: 0.25;
    }}

    .title-card-image-container .fallback-title {{
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #2a2a2a 0%, #1a1a1a 100%);
      color: #ddd;
      font-size: clamp(11px, calc(13px * var(--zoom)), 17px);
      font-weight: 500;
      word-break: break-word;
      border: 1px solid #333;
    }}

    .fill-color-Playable {{
      background-color: #42991b !important;
      color: white !important;
      font-weight: 700 !important;
    }}

    .card-body {{
      flex: 1 1 auto;
      min-height: 1px;
      padding: calc(0.45rem * var(--zoom)) calc(0.75rem * var(--zoom)) !important;
    }}

    .text-center {{
      text-align: center !important;
    }}

    .py-1 {{
      padding-top: 0.25rem !important;
      padding-bottom: 0.25rem !important;
    }}

    .my-0 {{
      margin-top: 0 !important;
      margin-bottom: 0 !important;
    }}

    small {{
      font-size: clamp(10px, calc(12px * var(--zoom)), 15px);
    }}

    a {{
      text-decoration: none;
      color: inherit;
    }}

    .hidden-game,
    .title-card-link.hidden-game {{
      display: none !important;
    }}

    .highlight-saved {{
      border: 3px solid #42991b;
      box-shadow: 0 0 15px #42991b;
    }}

    /* Fixed Bottom Bar: Zoom on left, Go to Top on right (no extra searchbar) */
    .bottom-bar {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      width: 100%;
      min-height: calc(46px + env(safe-area-inset-bottom, 0px));
      padding: 6px 14px calc(6px + env(safe-area-inset-bottom, 0px)) 14px;
      z-index: 10001;
      background: rgba(20, 20, 20, 0.95);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-top: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.6);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .bottom-zoom {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}

    .zoom-icon {{
      color: #bbb;
      font-size: 12px;
      user-select: none;
      flex-shrink: 0;
    }}

    #zoom-slider {{
      width: 120px;
      min-width: 0;
      height: 4px;
      cursor: pointer;
      accent-color: #42991b;
    }}

    #zoom-value {{
      color: #e6e6e6;
      font-size: 12px;
      font-weight: 600;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      min-width: 40px;
      flex-shrink: 0;
    }}

    #scroll-top {{
      background: #42991b;
      color: #ffffff;
      border: none;
      border-radius: 6px;
      height: 30px;
      padding: 0 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
      transition: background-color 0.2s, transform 0.15s;
    }}

    #scroll-top:hover {{
      background: #357a15;
      transform: translateY(-1px);
    }}

    #scroll-top:active {{
      transform: scale(0.96);
    }}

    @media (max-width: 560px) {{
      #results {{
        padding: 0 8px;
      }}
      #zoom-slider {{
        width: 84px;
      }}
      #zoom-value {{
        font-size: 11px;
        min-width: 34px;
      }}
      #scroll-top {{
        padding: 0 10px;
        font-size: 12px;
      }}
    }}
  </style>
</head>

<body>
  <div id="saved-search-container">
    <div class="search-row">
      <img src="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-icon.png" class="icon" alt="Gamecube logo">
      <input type="text" id="saved-search-input" placeholder="Search {total_games} games... (Press '/' to focus)">
      <a href="https://dolphin-emu.org/" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-controller.png" class="icon" alt="Gamecube">
      </a>
      <a href="https://igiteam.github.io/gamecubemagazines" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/gamecube-covers/refs/heads/master/gamecube-magazine.png" class="icon" alt="Gamecube Magazine">
      </a>
    </div>
    <div id="saved-results-count"></div>
  </div>

  <div class="row" id="results">
"""

    for game in games:
        title = str(game.get("title", "")).replace('"', "&quot;")
        raw_cover = str(game.get("cover_url") or "").strip()
        raw_3d = str(game.get("3d_cover_url") or "").strip()

        if raw_cover and raw_cover != PLACEHOLDER_IMAGE:
            cover_url = raw_cover.replace('"', "&quot;")
            has_real_cover = True
        elif raw_3d and raw_3d != PLACEHOLDER_IMAGE:
            cover_url = raw_3d.replace('"', "&quot;")
            has_real_cover = True
        else:
            cover_url = safe_placeholder
            has_real_cover = False

        # If no real cover, show title overlay immediately
        title_display = "flex" if not has_real_cover else "none"

        html += f"""
        <div class="col px-1 mb-4 title-card" data-title-name="{title}" data-title-status="Play">
          <a target="_blank" rel="noopener noreferrer" href="https://github.com/igiteam/gamecube-covers">
            <div class="mx-auto title-card-container">
              <div class="title-card-image-container">
                <img
                  src="{cover_url}"
                  loading="lazy"
                  decoding="async"
                  title="{title}"
                  alt="{title}"
                  data-fallback-src="{safe_placeholder}"
                  onerror="
                    if (!this.dataset.fallbackApplied) {{
                      this.dataset.fallbackApplied = '1';
                      this.classList.add('error');
                      if (this.dataset.fallbackSrc && this.src !== this.dataset.fallbackSrc) {{
                        this.src = this.dataset.fallbackSrc;
                      }}
                      const fb = this.parentNode.querySelector('.fallback-title');
                      if (fb) fb.style.display = 'flex';
                    }} else {{
                      this.classList.add('error');
                      const fb = this.parentNode.querySelector('.fallback-title');
                      if (fb) fb.style.display = 'flex';
                    }}
                  ">
                <div class="fallback-title" style="display: {title_display};">{title}</div>
              </div>
              <div class="fill-color-Playable card-body text-center py-1 my-0"><small><strong>Play</strong></small></div>
            </div>
          </a>
        </div>"""

    html += f"""
  </div>

  <div class="bottom-bar">
    <div class="bottom-zoom">
      <span class="zoom-icon" title="Smaller covers">▫</span>
      <input type="range" id="zoom-slider" min="50" max="160" value="100" step="5" title="Card Zoom">
      <span class="zoom-icon" title="Larger covers">◻</span>
      <span id="zoom-value">100%</span>
    </div>
    <button id="scroll-top" type="button" title="Go to top">↑ Top</button>
  </div>

  <script>
    const resultsContainer = document.getElementById('results');
    const searchInput = document.getElementById('saved-search-input');
    const resultsCount = document.getElementById('saved-results-count');
    const zoomSlider = document.getElementById('zoom-slider');
    const zoomValueEl = document.getElementById('zoom-value');
    const scrollTopBtn = document.getElementById('scroll-top');

    const ZOOM_STORAGE_KEY = 'gamecubegames-grid-zoom';
    const SCROLL_STORAGE_KEY = 'gamecubegames-scroll-y';

    let currentZoom = 100;
    let isRestoringScroll = false;
    let scrollSaveTimer = null;

    function loadSavedZoom() {{
      try {{
        const saved = localStorage.getItem(ZOOM_STORAGE_KEY);
        if (saved && !isNaN(saved)) {{
          currentZoom = Math.min(160, Math.max(50, parseInt(saved, 10)));
        }}
      }} catch (err) {{}}
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
    }}

    function applyZoom(newZoom) {{
      currentZoom = Math.min(160, Math.max(50, parseInt(newZoom, 10) || 100));
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      try {{
        localStorage.setItem(ZOOM_STORAGE_KEY, String(currentZoom));
      }} catch (err) {{}}
    }}

    function saveScrollPosition() {{
      if (isRestoringScroll) return;
      const activeSearch = String(searchInput?.value || '').trim();
      if (activeSearch) return;
      try {{
        const y = Math.max(0, Math.round(window.scrollY || window.pageYOffset || 0));
        localStorage.setItem(SCROLL_STORAGE_KEY, String(y));
      }} catch (err) {{}}
    }}

    function clearSavedScrollPosition() {{
      try {{
        localStorage.removeItem(SCROLL_STORAGE_KEY);
      }} catch (err) {{}}
    }}

    function restoreSavedScrollPosition() {{
      const params = new URLSearchParams(window.location.search);
      if (params.get('search') && params.get('search').trim() !== '') return;
      let savedY = 0;
      try {{
        const raw = localStorage.getItem(SCROLL_STORAGE_KEY);
        if (raw && !isNaN(raw)) {{
          savedY = Math.max(0, parseInt(raw, 10));
        }}
      }} catch (err) {{}}
      if (savedY <= 20) return;

      isRestoringScroll = true;
      requestAnimationFrame(() => {{
        window.scrollTo(0, savedY);
        requestAnimationFrame(() => {{
          window.scrollTo(0, savedY);
          isRestoringScroll = false;
        }});
      }});
    }}

    // Convert title cards to links
    function wrapCardsWithLinks() {{
      document.querySelectorAll('.title-card').forEach(card => {{
        if (card.parentElement?.classList.contains('title-card-link')) return;

        const serial = card.getAttribute('data-serial');
        const title = card.getAttribute('data-title-name');
        const status = card.getAttribute('data-title-status');

        const existingInnerLink = card.querySelector('a');
        if (existingInnerLink) {{
          while (existingInnerLink.firstChild) {{
            card.insertBefore(existingInnerLink.firstChild, existingInnerLink);
          }}
          existingInnerLink.remove();
        }}

        let url_path = '';
        if (title) {{
          url_path = title
            .toLowerCase()
            .replace(/[^\\w\\s-]/g, '')
            .replace(/\\s+/g, '-')
            .replace(/-+/g, '-')
            .replace(/^-|-$/g, '');
        }} else if (serial) {{
          url_path = serial;
        }}

        if (url_path) {{
          const urlParams = new URLSearchParams(window.location.search);
          const targetUrl = urlParams.get('url');
          const link = document.createElement('a');

          if (targetUrl) {{
            link.href = targetUrl.replace(/\\/$/, '') + '/gamecube/' + url_path;
          }} else {{
            link.href = 'https://meyt.macosxjs.com/search/' + url_path + ' gamecube';
          }}

          link.className = 'title-card-link';
          link.rel = 'noopener noreferrer';
          link.target = '_blank';

          if (title) link.setAttribute('data-title-name', title);
          if (serial) link.setAttribute('data-serial', serial);
          if (status) link.setAttribute('data-title-status', status);

          card.parentNode.insertBefore(link, card);
          link.appendChild(card);

          const badge = card.querySelector('.fill-color-Playable, .status-badge');
          if (badge && status) {{
            badge.classList.add('status-' + status.toLowerCase());
          }}
        }}
      }});
    }}

    wrapCardsWithLinks();

    // Save original alphabetical order of wrapped card links
    const originalLinks = Array.from(
      resultsContainer.querySelectorAll(':scope > .title-card-link')
    );

    // Keep ?search= synced with the input bar in real time
    function syncSearchParamToUrl(rawValue) {{
      try {{
        const url = new URL(window.location.href);
        const trimmed = rawValue.trim();
        if (trimmed) {{
          url.searchParams.set('search', trimmed);
        }} else {{
          url.searchParams.delete('search');
        }}
        window.history.replaceState(null, '', url.toString());
      }} catch (err) {{
        // Ignore history restrictions if opened in restricted context
      }}
    }}

    // Apply search filter, move matches to top, and optionally update URL query string
    function applySearchFilter(rawValue, updateUrl = true) {{
      const searchTerm = rawValue.toLowerCase().trim();

      if (updateUrl) {{
        syncSearchParamToUrl(rawValue);
      }}

      const matchingLinks = [];
      const remainingLinks = [];

      originalLinks.forEach(link => {{
        const card = link.querySelector('.title-card');
        const title = (
          link.getAttribute('data-title-name') ||
          card?.getAttribute('data-title-name') ||
          ''
        ).toLowerCase();

        if (searchTerm && title.includes(searchTerm)) {{
          matchingLinks.push(link);
        }} else {{
          remainingLinks.push(link);
        }}
      }});

      const orderedLinks = searchTerm
        ? [...matchingLinks, ...remainingLinks]
        : originalLinks;

      orderedLinks.forEach(link => {{
        const isMatch = matchingLinks.includes(link);
        link.classList.toggle('hidden-game', !!searchTerm && !isMatch);
        resultsContainer.appendChild(link);
      }});

      resultsCount.textContent =
        searchTerm ? `Found ${{matchingLinks.length}} game${{matchingLinks.length !== 1 ? 's' : ''}}` : '';

      if (!searchTerm) {{
        restoreSavedScrollPosition();
      }}
    }}

    function applySearchFromUrl() {{
      const params = new URLSearchParams(window.location.search);
      const initialSearch = params.get('search');
      if (initialSearch && initialSearch.trim() !== '') {{
        searchInput.value = initialSearch;
        applySearchFilter(initialSearch, false);
        return true;
      }}
      return false;
    }}

    loadSavedZoom();
    if (!applySearchFromUrl()) {{
      restoreSavedScrollPosition();
    }}

    if (zoomSlider) {{
      zoomSlider.addEventListener('input', (e) => {{
        applyZoom(e.target.value);
      }});
    }}

    if (scrollTopBtn) {{
      scrollTopBtn.addEventListener('click', () => {{
        clearSavedScrollPosition();
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }});
    }}

    window.addEventListener('scroll', () => {{
      if (isRestoringScroll) return;
      clearTimeout(scrollSaveTimer);
      scrollSaveTimer = setTimeout(saveScrollPosition, 120);
    }}, {{ passive: true }});

    window.addEventListener('pagehide', saveScrollPosition);

    // Real-time search + URL sync
    searchInput.addEventListener('input', function (e) {{
      applySearchFilter(e.target.value, true);
    }});

    // Keyboard shortcuts: '/' focuses search, 'Escape' clears search and URL param
    document.addEventListener('keydown', function(e) {{
      if (e.key === '/' && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
      }}
      if (e.key === 'Escape' && document.activeElement === searchInput) {{
        searchInput.value = '';
        applySearchFilter('', true);
        searchInput.blur();
      }}
    }});
  </script>
</body>

</html>
"""

    return html


def main():
    print("🎮 Gamecube Games Grid Generator (Xemu Style)")
    print("=" * 50)

    games = load_games_data()
    if not games:
        return

    print("🔄 Generating grid website...")
    html_content = generate_html(games)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✅ Website generated: {OUTPUT_HTML}")
    print(f"\n📊 Statistics:")
    print(f"   - Total games: {len(games)}")
    print(f"   - With 2D covers: {sum(1 for g in games if g.get('cover_url') != PLACEHOLDER_IMAGE)}")


if __name__ == "__main__":
    main()
