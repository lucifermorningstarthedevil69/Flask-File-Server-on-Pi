
# Automating the equipment to check damage to conductor by using Raspberry Pi , Camera Module and IR Reflective sensors

Materials Required:
1. Raspberry Pi 4 B (1GB ram)
2. 5MP Raspberry Pi Camera Module with camera flex cable
3. 20x4 LCD I2C Display
4. IR Reflective Sensor (TCRT 5000) x 2 unit
5. Tactile Push Button x 2 unit
6. Micro SD card (32 GB)
7. Breadboard
8. Buzzer Active
9. Jumper Wires ( Male to Male, Male to Female , Female to Female)
10. 5V 3A USB Type C DC Adapter
11. Micro HDMI to HDMI cable

Setting Up the Http File Server using Flask
Here i have just tested with a sample video file to check if flask is Displaying the video files
## Source Code
```
 import os
from flask import Flask, send_from_directory

app = Flask(__name__)

VIDEO_DIR = 'video'

@app.route('/')
def index():
    # Corrected the link to point to the new video listing page
    return 'pi is running! <a href="/videos">Videos</a>'

@app.route('/videos')
def list_videos():
    """Lists all available videos."""
    videos = [f for f in os.listdir(VIDEO_DIR) if f.lower().endswith(('.mp4', '.webm', '.ogg', '.mov'))]
    
    # Create a simple HTML list of links to the videos
    list_items = ""
    for video_file in videos:
        list_items += f'<li><a href="/video/{video_file}">{video_file}</a></li>'
        
    return f"<h1>Available Videos:</h1><ul>{list_items}</ul>"

@app.route('/video/<path:filename>')
def serve_video(filename):
    """Serves a video file from the video directory."""
    return send_from_directory(VIDEO_DIR, filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
```
## How to run test.py
```
python -m flask --app test run -p 8080
```
### or by using virtual environment
```
source .venv/bin/activate && flask --app test run -p 8080
```
![test.py](testcode.png)
![d](d.png)
![d1](d1.png)
![d2](d2.png)
![d3](d3.png)



