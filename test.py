import os
import psutil
import socket
import time
from flask import Flask, jsonify, send_from_directory, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from datetime import datetime
import pytz

app = Flask(__name__, template_folder='templates', static_folder='static')

UPLOADS_DIR = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOADS_DIR

if not os.path.exists(UPLOADS_DIR):
    os.makedirs(UPLOADS_DIR)

# --- State for Network Speed Calculation ---
last_net_io = {
    'counters': psutil.net_io_counters(),
    'timestamp': time.time()
}

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    if ext in {'png', 'jpg', 'jpeg', 'gif'}:
        return 'image'
    elif ext in {'mp4', 'webm', 'ogg', 'mov'}:
        return 'video'
    elif ext in {'txt', 'md'}:
        return 'text'
    return 'other'

@app.context_processor
def inject_static_system_stats():
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip_address = s.getsockname()[0]
        s.close()
    except Exception:
        ip_address = "N/A"
        
    return dict(
        cpu_cores=f"{psutil.cpu_count(logical=False)} Physical, {psutil.cpu_count(logical=True)} Logical",
        total_ram=ram.total,
        used_ram=ram.used,
        total_disk=disk.total,
        used_disk=disk.used,
        system_name=socket.gethostname(),
        ip_address=ip_address
    )

@app.route('/')
def index():
    date_folders = [d for d in os.listdir(UPLOADS_DIR) if os.path.isdir(os.path.join(UPLOADS_DIR, d))]
    return render_template('index.html', date_folders=sorted(date_folders, reverse=True))

@app.route('/files/<date>')
def list_hour_folders(date):
    date_folder_path = os.path.join(UPLOADS_DIR, date)
    if not os.path.exists(date_folder_path):
        return "Date folder not found", 404
    hour_folders = [h for h in os.listdir(date_folder_path) if os.path.isdir(os.path.join(date_folder_path, h))]
    return render_template('hours.html', date=date, hour_folders=sorted(hour_folders, reverse=True))

@app.route('/files/<date>/<hour>')
def list_files_by_date_and_hour(date, hour):
    hour_folder_path = os.path.join(UPLOADS_DIR, date, hour)
    if not os.path.exists(hour_folder_path):
        return "Hour folder not found", 404
    files = os.listdir(hour_folder_path)
    file_details = [{'name': f, 'type': get_file_type(f)} for f in files]
    return render_template('files.html', files=file_details, date=date, hour=hour)

@app.route('/view/<date>/<hour>/<filename>')
def serve_file(date, hour, filename):
    return send_from_directory(os.path.join(UPLOADS_DIR, date, hour), filename)

@app.route('/delete/<date>/<hour>/<filename>', methods=['POST'])
def delete_file(date, hour, filename):
    file_path = os.path.join(UPLOADS_DIR, date, hour, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return redirect(url_for('list_files_by_date_and_hour', date=date, hour=hour))

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))
    if file:
        filename = secure_filename(file.filename)
        ist = pytz.timezone('Asia/Kolkata')
        now_ist = datetime.now(ist)
        date_folder = now_ist.strftime('%Y-%m-%d')
        hour_folder = now_ist.strftime('%H')
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], date_folder, hour_folder)
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
        file.save(os.path.join(upload_path, filename))
        return redirect(url_for('list_files_by_date_and_hour', date=date_folder, hour=hour_folder))

@app.route('/api/live-stats')
def live_stats():
    global last_net_io
    
    current_time = time.time()
    current_counters = psutil.net_io_counters()
    
    time_diff = current_time - last_net_io['timestamp']
    
    if time_diff == 0: # Avoid division by zero on the first call
        net_sent_speed = 0
        net_recv_speed = 0
    else:
        net_sent_speed = (current_counters.bytes_sent - last_net_io['counters'].bytes_sent) / time_diff
        net_recv_speed = (current_counters.bytes_recv - last_net_io['counters'].bytes_recv) / time_diff

    # Update state for next call
    last_net_io['counters'] = current_counters
    last_net_io['timestamp'] = current_time

    return jsonify({
        'cpu_usage': psutil.cpu_percent(interval=None),
        'ram_percent': psutil.virtual_memory().percent,
        'net_sent_speed': net_sent_speed,
        'net_recv_speed': net_recv_speed
    })

@app.route('/api/storage-breakdown')
def storage_breakdown():
    breakdown = {
        'image': {'count': 0, 'size': 0},
        'video': {'count': 0, 'size': 0},
        'text': {'count': 0, 'size': 0},
        'other': {'count': 0, 'size': 0}
    }
    total_size = 0
    for root, _, files in os.walk(UPLOADS_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                file_size = os.path.getsize(file_path)
                file_type = get_file_type(file)
                if file_type in breakdown:
                    breakdown[file_type]['count'] += 1
                    breakdown[file_type]['size'] += file_size
                else:
                    breakdown['other']['count'] += 1
                    breakdown['other']['size'] += file_size
                total_size += file_size
            except OSError:
                continue
    return jsonify({'breakdown': breakdown, 'total_size': total_size})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
