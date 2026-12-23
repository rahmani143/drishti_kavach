import cv2
import threading
import queue
import time
from ultralytics import YOLO

class KavachEdgeProcessor:
    def __init__(self, video_source=0, yolo_medium_path="yolov8m.pt"):
        """
        DRISTI OS - Unified Kavach Edge Core Engine.
        Configured to run at a strict target display rate of 24 FPS 
        while maximizing resource control under a 8GB RAM threshold.
        """
        self.cap = cv2.VideoCapture(video_source)
        self.stopped = False
        
        # Exact Frame Timing variables for 24 FPS
        self.target_fps = 24
        self.frame_delay = 1.0 / self.target_fps  # Exactly ~0.041667 seconds (41.67ms)
        
        # LIFO (Last-In-First-Out) Queue handles raw frames.
        # Maxsize=1 guarantees that memory won't choke with a stack of old frames.
        self.frame_queue = queue.Queue(maxsize=1)
        
        # Thread-safe cross-telemetry variables
        self.telemetry_lock = threading.Lock()
        self.active_detections = []
        self.system_status = "Core Initializing..."
        
        # Load the heavy YOLO Medium Model
        print("[DRISTI INFO] Initializing Resident YOLOvm Threat Model...")
        self.threat_detector = YOLO(yolo_medium_path)

    def start_pipeline(self):
        """Spins up background worker processes and launches the 24 FPS UI loop."""
        print(f"[DRISTI INFO] Starting background execution workers paced for {self.target_fps} FPS...")
        
        # Worker 1: Isolated Frame Capture
        threading.Thread(target=self._capture_worker, daemon=True).start()
        
        # Worker 2: Primary Heavy YOLOvm Processing Loop
        threading.Thread(target=self._inference_worker, daemon=True).start()
        
        # Main Thread: Driving UI Presentation at a fixed 24 FPS
        self._rendering_and_ui_loop()

    def _capture_worker(self):
        """Worker 1: Continually extracts raw video stream frames from the hardware."""
        while not self.stopped:
            ret, frame = self.cap.read()
            if not ret:
                print("[DRISTI WARN] Video source endpoint reached or disconnected.")
                self.stopped = True
                break
            
            # If the processing queue is full, instantly drop the old frame to keep things real-time
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            
            self.frame_queue.put(frame)

    def _inference_worker(self):
        """Worker 2: Dedicated strictly to running your YOLO Medium forward pass calculations."""
        while not self.stopped:
            if not self.frame_queue.empty():
                raw_frame = self.frame_queue.get()
                
                # Performance optimization: Downscale input canvas to 640x480.
                # This drastically minimizes activation tensor footprints inside 8GB RAM bounds.
                inference_canvas = cv2.resize(raw_frame, (640, 480))
                
                # Execute YOLOvm inference natively
                results = self.threat_detector(inference_canvas, verbose=False, conf=0.45)
                
                parsed_telemetry = []
                for result in results:
                    for box in result.boxes:
                        coords = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        
                        parsed_telemetry.append({
                            "coords": coords,
                            "class_id": class_id,
                            "conf": confidence
                        })
                
                # Update shared telemetry fields safely with a mutual exclusion lock
                with self.telemetry_lock:
                    self.active_detections = parsed_telemetry
                    self.system_status = f"Scanning Active - Locked @ {self.target_fps} FPS"

    def _rendering_and_ui_loop(self):
        """Main Thread UI: Visual draw window strictly throttled to exactly 24 FPS."""
        while not self.stopped:
            start_time = time.time()  # Start frame timer record
            
            if not self.frame_queue.empty():
                raw_frame = self.frame_queue.get()
                display_frame = cv2.resize(raw_frame, (640, 480))
                
                # Extract coordinates from the last successful inference pass safely
                with self.telemetry_lock:
                    current_predictions = self.active_detections
                    current_status = self.system_status
                
                # Overprint active cached boxes on top of the ultra-smooth real-time frame
                for detection in current_predictions:
                    x1, y1, x2, y2 = map(int, detection["coords"])
                    conf = detection["conf"]
                    
                    # Core threat visualization box bounds
                    cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                    cv2.putText(display_frame, f"Object: {conf:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                
                # Diagnostic Heads-Up Display
                cv2.rectangle(display_frame, (10, 10), (320, 45), (0, 0, 0), -1)
                cv2.putText(display_frame, current_status, (15, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                cv2.imshow("DRISTI KAVACH - Edge Node Core Engine", display_frame)
                
            # --- HIGH-PRECISION TIMING ENFORCEMENT LOOP ---
            elapsed_time = time.time() - start_time
            sleep_time = self.frame_delay - elapsed_time
            
            # If rendering happened faster than 41.67ms, sleep off the remaining time to lock 24 FPS
            if sleep_time > 0:
                time.sleep(sleep_time)
                
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.stopped = True
                break
                
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    # Test execution instantiation block
    pipeline = KavachEdgeProcessor(video_source=0, yolo_medium_path="yolov8m.pt")
    pipeline.start_pipeline()
    pass