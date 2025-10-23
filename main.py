"""
Flask Media Server (single-file)

What this does:
- Serves a beautiful single-page web UI that lists video files and test log files found in ./media/videos and ./media/logs
- Plays videos in a modal player and allows downloading files
- Filters and previews log files (with basic syntax highlighting) and video thumbnails

How to run:
1. Place your video files under ./media/videos and your logs under ./media/logs (create folders if missing).
2. Install dependencies:
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install flask
3. Run:
   python flask_media_server.py
4. Open http://127.0.0.1:5000 in your browser

Notes:
- This is a development server. For production, put it behind nginx/Apache to get reliable range requests and static file handling.
- The app aims to be self-contained in one file for easy testing.
"""
from flask import Flask, render_template_string, send_from_directory, safe_join, abort, request, jsonify
import os
from pathlib import Path
import mimetypes

BASE = Path(__file__).parent
VIDEO_DIR = BASE / 'media' / 'videos'
LOG_DIR = BASE / 'media' / 'logs'

# ensure directories exist
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_VIDEO_EXTS = {'.mp4', '.webm', '.ogg', '.mov', '.mkv'}
ALLOWED_LOG_EXTS = {'.log', '.txt', '.json', '.csv'}

app = Flask(__name__)

INDEX_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Media & Test Logs — Lab Server</title>
  <style>
    :root{--bg:#0f1724;--card:#0b1220;--accent:#7c3aed;--muted:#9aa4b2;--glass: rgba(255,255,255,0.03)}
    html,body{height:100%;margin:0;font-family:Inter,system-ui,Segoe UI,Roboto,'Helvetica Neue',Arial}
    body{background:linear-gradient(180deg,#071422 0%, #071a2b 60%);color:#e6eef6;padding:24px}
    header{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}
    h1{margin:0;font-size:1.4rem;letter-spacing:-0.5px}
    .search{display:flex;gap:8px;align-items:center}
    input.searchbox{padding:10px 12px;border-radius:10px;border:0;background:var(--glass);color:inherit;width:320px}
    main{display:grid;grid-template-columns:1fr 420px;gap:20px}
    .panel{background:linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));padding:14px;border-radius:12px;box-shadow:0 6px 18px rgba(2,6,23,0.6)}
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}

    .card{background:linear-gradient(180deg, rgba(255,255,255,0.01), rgba(255,255,255,0.005));padding:10px;border-radius:10px;display:flex;flex-direction:column;gap:8px}
    .thumbnail{height:120px;border-radius:8px;background:#071730;display:flex;align-items:center;justify-content:center;overflow:hidden}
    video.thumb{width:100%;height:100%;object-fit:cover}
    .meta{display:flex;justify-content:space-between;align-items:center;font-size:0.85rem;color:var(--muted)}
    button.btn{background:linear-gradient(90deg,var(--accent),#4f46e5);border:0;padding:8px 10px;border-radius:8px;color:white;cursor:pointer}
    .muted{color:var(--muted);font-size:0.9rem}
    .logs-list{display:flex;flex-direction:column;gap:8px}
    .log-item{padding:10px;border-radius:8px;background:rgba(255,255,255,0.02);cursor:pointer}
    pre.logview{white-space:pre-wrap;max-height:420px;overflow:auto;padding:12px;border-radius:8px;background:#041022;color:#dbeafe}

    /* modal */
    .modal{position:fixed;inset:0;display:none;align-items:center;justify-content:center;background:linear-gradient(180deg, rgba(2,6,23,0.6), rgba(2,6,23,0.85));z-index:40}
    .modal.open{display:flex}
    .player{width:min(90%,1100px);background:var(--card);padding:12px;border-radius:12px}
    .player video{width:100%;height:auto;border-radius:8px;background:black}
    .controls{display:flex;justify-content:space-between;align-items:center;margin-top:8px}

    @media (max-width:900px){main{grid-template-columns:1fr}input.searchbox{width:180px}}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Lab Media Server</h1>
      <div class="muted">Host: <strong>{{ host }}</strong> · Videos: {{ videos|length }} · Logs: {{ logs|length }}</div>
    </div>
    <div class="search">
      <input class="searchbox" id="q" placeholder="Search videos or logs..." oninput="filterAll()">
      <button class="btn" onclick="refresh()">Refresh</button>
    </div>
  </header>

  <main>
    <section class="panel">
      <h2 style="margin-top:0">Videos</h2>
      <div class="grid" id="videos">
        {% for v in videos %}
        <div class="card" data-name="{{ v.name|lower }}">
          <div class="thumbnail" onclick="openPlayer('{{ v.url }}','{{ v.name }}')">
            <video class="thumb" src="{{ v.url }}" muted preload="metadata"></video>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <div>
              <div style="font-weight:600">{{ v.name }}</div>
              <div class="muted">{{ v.size }} · {{ v.mtime }}</div>
            </div>
            <div style="display:flex;flex-direction:column;gap:8px">
              <a class="btn" href="/download/video/{{ v.filename }}" download>Download</a>
            </div>
          </div>
        </div>
        {% else %}
        <div class="muted">No videos found in ./media/videos — drop some files and hit Refresh.</div>
        {% endfor %}
      </div>
    </section>

    <aside class="panel">
      <h3 style="margin-top:0">Test Logs</h3>
      <div class="logs-list" id="logs">
        {% for l in logs %}
        <div class="log-item" data-name="{{ l.name|lower }}" onclick="loadLog('{{ l.filename }}')">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div style="font-weight:600">{{ l.name }}</div>
            <div class="muted">{{ l.size }} · {{ l.mtime }}</div>
          </div>
        </div>
        {% else %}
        <div class="muted">No logs found in ./media/logs</div>
        {% endfor %}
      </div>

      <h4 style="margin-top:14px">Preview</h4>
      <pre id="logview" class="logview">Select a log to preview its contents here.</pre>
    </aside>
  </main>

  <div id="modal" class="modal" onclick="closeModal(event)">
    <div class="player" onclick="event.stopPropagation()">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <strong id="player-title"></strong>
        <div><a id="download-link" class="btn" href="#" download>Download</a></div>
      </div>
      <video id="player" controls playsinline></video>
      <div class="controls">
        <div class="muted">Use space to pause/play. Click outside to close.</div>
        <div><button class="btn" onclick="closeModal()">Close</button></div>
      </div>
    </div>
  </div>

  <script>
    const modal = document.getElementById('modal');
    const player = document.getElementById('player');
    const titleEl = document.getElementById('player-title');
    const downloadLink = document.getElementById('download-link');

    function openPlayer(url, name){
      titleEl.textContent = name;
      player.src = url;
      downloadLink.href = url;
      modal.classList.add('open');
      player.play().catch(()=>{});
    }
    function closeModal(e){
      if(e && e.target !== modal) return;
      player.pause(); player.src = '';
      modal.classList.remove('open');
    }
    document.addEventListener('keydown', e => { if(e.code==='Space'){ e.preventDefault(); if(player.paused) player.play(); else player.pause(); } });

    async function loadLog(filename){
      const res = await fetch('/log/'+encodeURIComponent(filename));
      if(!res.ok){ document.getElementById('logview').textContent = 'Failed to load log'; return }
      const txt = await res.text();
      document.getElementById('logview').textContent = txt;
    }

    function filterAll(){
      const q = document.getElementById('q').value.trim().toLowerCase();
      document.querySelectorAll('[data-name]').forEach(el => {
        const name = el.getAttribute('data-name');
        el.style.display = (!q || name.includes(q)) ? '' : 'none';
      });
    }

    function refresh(){ location.reload(); }
  </script>
</body>
</html>
"""

from datetime import datetime

def human_size(n):
    # human readable bytes
    for unit in ['B','KB','MB','GB','TB']:
        if n < 1024.0:
            return f"{n:3.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}PB"


def list_files(directory: Path, exts):
    items = []
    for p in sorted(directory.iterdir(), key=lambda x: x.name.lower()):
        if p.is_file() and p.suffix.lower() in exts:
            stat = p.stat()
            items.append({
                'name': p.stem,
                'filename': p.name,
                'url': f"/media/{'videos' if directory==VIDEO_DIR else 'logs'}/{p.name}",
                'size': human_size(stat.st_size),
                'mtime': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M'),
            })
    return items

@app.route('/')
def index():
    videos = list_files(VIDEO_DIR, ALLOWED_VIDEO_EXTS)
    logs = list_files(LOG_DIR, ALLOWED_LOG_EXTS)
    host = request.host
    return render_template_string(INDEX_HTML, videos=videos, logs=logs, host=host)

# Serve files directly from media folders
@app.route('/media/videos/<path:filename>')
def media_video(filename):
    safe_path = safe_join(str(VIDEO_DIR), filename)
    if not safe_path:
        abort(404)
    return send_from_directory(str(VIDEO_DIR), filename)

@app.route('/media/logs/<path:filename>')
def media_log(filename):
    safe_path = safe_join(str(LOG_DIR), filename)
    if not safe_path:
        abort(404)
    return send_from_directory(str(LOG_DIR), filename)

# Download helpers
@app.route('/download/video/<path:filename>')
def download_video(filename):
    return send_from_directory(str(VIDEO_DIR), filename, as_attachment=True)

@app.route('/download/log/<path:filename>')
def download_log(filename):
    return send_from_directory(str(LOG_DIR), filename, as_attachment=True)

# Return log content (text)
@app.route('/log/<path:filename>')
def get_log(filename):
    filepath = LOG_DIR / filename
    if not filepath.exists() or not filepath.is_file():
        return ('Not found', 404)
    # safety: only small logs served in preview (avoid huge memory usage)
    max_preview = 2 * 1024 * 1024  # 2 MB
    if filepath.stat().st_size > max_preview:
        return ('Log too large to preview (>{} bytes)'.format(max_preview), 400)
    return send_from_directory(str(LOG_DIR), filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
