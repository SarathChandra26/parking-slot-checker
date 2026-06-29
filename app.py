from flask import Flask, render_template, Response, jsonify
from camera_processor import CameraProcessor
import time
import os

app = Flask(__name__)

# Initialize camera processors
processors = {
    1: CameraProcessor(1, "cameras/camera_1.mp4", "camera_details/carparkdetails1"),
    2: CameraProcessor(2, "cameras/camera_2.mp4", "camera_details/carparkdetails2"),
    3: CameraProcessor(3, "cameras/camera_3.mp4", "camera_details/carparkdetails3")
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed/<int:camera_id>')
def video_feed(camera_id):
    processor = processors.get(camera_id)
    if processor:
        return Response(processor.gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
    return "Camera not found", 404

@app.route('/api/stats')
def api_stats():
    stats = {}
    total_all = 0
    occupied_all = 0
    available_all = 0
    
    for cam_id, processor in processors.items():
        total, occupied, available = processor.get_latest_stats()
        stats[str(cam_id)] = {
            "total": total,
            "occupied": occupied,
            "available": available
        }
        total_all += total
        occupied_all += occupied
        available_all += available
        
    stats["summary"] = {
        "total": total_all,
        "occupied": occupied_all,
        "available": available_all,
        "rate": round((occupied_all / total_all * 100), 1) if total_all > 0 else 0
    }
    return jsonify(stats)

if __name__ == '__main__':
    # Run server
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

