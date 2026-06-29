import cv2
import cvzone
import pickle
import numpy as np
import os

class CameraProcessor:
    def __init__(self, camera_id, video_path, details_path):
        self.camera_id = camera_id
        self.video_path = video_path
        self.details_path = details_path
        
        # Load position list
        if os.path.exists(details_path):
            with open(details_path, 'rb') as f:
                self.position_list = pickle.load(f)
        else:
            self.position_list = []
            
        # Stats cache
        self.current_total = len(self.position_list)
        self.current_available = len(self.position_list)
        self.current_occupied = 0
        
        # Initialize stats by reading the first frame
        self.initialize_stats()
        
        self.cap = None

    def initialize_stats(self):
        """Read a single frame to initialize the stats cache."""
        cap = cv2.VideoCapture(self.video_path)
        success, img = cap.read()
        cap.release()
        if success:
            self.check_spaces(img, dry_run=True)

    def get_latest_stats(self):
        """Returns cached stats instantly without doing any file I/O."""
        return self.current_total, self.current_occupied, self.current_available

    def check_spaces(self, img, dry_run=False):
        """Processes the frame and calculates available/occupied spaces."""
        # Preprocessing
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img_blur = cv2.GaussianBlur(img_gray, (3, 3), 1)
        img_threshold = cv2.adaptiveThreshold(
            img_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 16
        )
        img_median = cv2.medianBlur(img_threshold, 5)
        kernel = np.ones((3, 3), np.uint8)
        img_dilate = cv2.dilate(img_median, kernel, iterations=1)
        
        available = 0
        occupied = 0
        available_list = []
        
        for ele, pos in enumerate(self.position_list):
            x1, y1 = pos[0], pos[1]
            x2, y2 = pos[2], pos[3]
            
            # Crop the slot
            img_crop = img_dilate[y1:y2, x1:x2]
            count = cv2.countNonZero(img_crop)
            
            # Camera-specific thresholds
            is_available = False
            if self.camera_id == 3:
                if y2 - y1 == 22 and count < 70:
                    is_available = True
                elif y2 - y1 == 32 and count < 78:
                    is_available = True
            else:
                if count < 920:
                    is_available = True
            
            if is_available:
                available += 1
                available_list.append(ele)
                if not dry_run:
                    cv2.rectangle(img, (x1, y1), (x2, y2), (46, 204, 113), 2) # Modern green
            else:
                occupied += 1
                if not dry_run:
                    cv2.rectangle(img, (x1, y1), (x2, y2), (231, 76, 60), 2) # Modern red
            
            if not dry_run:
                # Slot ID label
                cvzone.putTextRect(img, f"ID {ele}", (x1 + 6, y2 - 6), scale=0.6, thickness=1, colorR=(52, 73, 94), offset=2)
                
        if not dry_run:
            # Stats overlay on the video
            y_offset = 210 if self.camera_id == 2 else 710
            cvzone.putTextRect(img, "Available Spaces:", (20, y_offset), scale=0.8, thickness=1, colorR=(44, 62, 80), offset=4)
            dis = 0
            for i in available_list[:12]: # Limit display list to prevent overflow
                cvzone.putTextRect(img, f"P{i}", (155 + dis, y_offset), scale=0.8, thickness=1, colorR=(46, 204, 113), offset=4)
                dis += 45
            if len(available_list) > 12:
                cvzone.putTextRect(img, "...", (155 + dis, y_offset), scale=0.8, thickness=1, colorR=(44, 62, 80), offset=4)
                
        # Update cache
        self.current_total = len(self.position_list)
        self.current_available = available
        self.current_occupied = occupied
        
        return available, occupied, available_list

    def gen_frames(self):
        """Generates MJPEG frames for Flask streaming."""
        # Open capture when streaming starts
        self.cap = cv2.VideoCapture(self.video_path)
            
        while True:
            success, img = self.cap.read()
            if not success:
                # Loop video
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
                
            available, occupied, _ = self.check_spaces(img)
            
            # Encode frame to JPEG
            ret, buffer = cv2.imencode('.jpg', img)
            if not ret:
                continue
                
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            
    def release(self):
        if self.cap and self.cap.isOpened():
            self.cap.release()
            self.cap = None
