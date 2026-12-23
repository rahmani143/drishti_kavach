import os
import asyncio
import json
import cv2
import numpy as np
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import uvicorn

SOCKET_PATH = "/tmp/drishti.sock" if os.name != "nt" else os.path.join(os.environ.get("TEMP", "C:\\Temp"), "drishti.sock")
app = FastAPI()

# THREAT LEVEL CONFIG (MUST MATCH C++ CODE)
THREAT_COLORS = {
    0: (0, 255, 0),    # Low: Green
    1: (0, 255, 255),  # Medium: Yellow
    2: (0, 165, 255),  # High: Orange
    3: (0, 0, 255)     # Critical: Red
}
THREAT_LABELS = {0: "LOW", 1: "MED", 2: "HIGH", 3: "CRIT"}

latest_detections = []
frame_lock = asyncio.Lock()

async def ipc_listener():
    """Listen for detection metadata from C++ engine"""
    global latest_detections
    
    # Clean up old socket
    if os.path.exists(SOCKET_PATH):
        try:
            os.remove(SOCKET_PATH)
        except Exception:
            pass
    
    # Create Unix socket server
    try:
        server = await asyncio.start_unix_server(
            lambda r, w: handle_client(r, w), 
            path=SOCKET_PATH
        )
        print(f"[Python] Listening on IPC socket: {SOCKET_PATH}")
        async with server:
            await server.serve_forever()
    except Exception as e:
        print(f"[Python] IPC Server Startup Error: {e}")

async def handle_client(reader, writer):
    """Process incoming detection metadata"""
    global latest_detections
    print("[Python] C++ Client Connected!")
    while True:
        try:
            data = await reader.readline()
            if not data:
                break
            payload = json.loads(data.decode().strip())
            
            # Store detections for next frame
            async with frame_lock:
                latest_detections = payload.get("detections", [])
        except Exception as e:
            print(f"[Python] IPC Error: {e}")
            break
    print("[Python] C++ Client Disconnected.")

def generate_frames():
    """Generate JPEG stream with SMART visualization"""
    global latest_detections
    
    # USE WEBCAM (MUST MATCH C++ ENGINE SOURCE)
    cap = cv2.VideoCapture(0)  # 0 = default webcam
    if not cap.isOpened():
        print("[Python] ERROR: Could not open webcam")
        return
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        
        # ONLY DRAW DETECTIONS ON KEY FRAMES (MATCHES C++ STAGGERING)
        if frame_count % 5 == 1:
            detections = []
            async with frame_lock:
                detections = latest_detections.copy()
            
            # SMART VISUALIZATION LOGIC
            for det in detections:
                x, y, w, h = map(int, [det["x"], det["y"], det["w"], det["h"]])
                class_id = det["class_id"]
                conf = det["confidence"]
                threat = det["threat_level"]
                
                # 1. THREAT-LEVEL COLOR CODING
                color = THREAT_COLORS.get(threat, (255, 255, 255))
                thickness = 2 + threat
                
                # 2. DRAW BOX
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, thickness)
                
                # 3. CONFIDENCE BAR (inside box)
                bar_width = int(w * conf)
                cv2.rectangle(frame, 
                    (x, y-5), 
                    (x + bar_width, y-2), 
                    color, 
                    -1  # Filled
                )
                
                # 4. THREAT LABEL (only for MED+ threats)
                if threat >= 1:
                    label = f"{THREAT_LABELS[threat]} {conf:.0%}"
                    (text_w, text_h), _ = cv2.getTextSize(
                        label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                    )
                    cv2.rectangle(frame, 
                        (x, y - text_h - 8), 
                        (x + text_w + 4, y - 2), 
                        color, 
                        -1
                    )
                    cv2.putText(frame, 
                        label, 
                        (x+2, y-4), 
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        0.5, 
                        (0,0,0), 
                        1, 
                        cv2.LINE_AA
                    )
                
                # 5. PULSE EFFECT (for High/Critical threats)
                if threat >= 2 and frame_count % 10 < 5:
                    overlay = frame.copy()
                    cv2.rectangle(overlay, (x-2, y-2), (x+w+2, y+h+2), color, -1)
                    cv2.addWeighted(overlay, 0.2, frame, 0.8, 0, frame)
        
        # Encode to JPEG for streaming
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        # Exit on 'q' key
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()

@app.get("/video_feed")
def video_feed():
    """Endpoint for live visualization stream"""
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@app.get("/")
def dashboard():
    """Simple HTML dashboard"""
    return """
    <html>
        <head><title>Drishti Kavach - Laptop Test</title></head>
        <body style="background:#111; color:#eee; text-align:center; font-family:sans-serif;">
            <h1>Drishti Kavach Threat Monitor (Laptop Test)</h1>
            <img src="/video_feed" style="max-width:90%; border:2px solid #555;">
            <div style="margin-top:10px; font-size:16px;">
                <span style="color:#0f0;">■</span> Low &nbsp;|
                <span style="color:#ff0;">■</span> Medium &nbsp;|
                <span style="color:#f80;">■</span> High &nbsp;|
                <span style="color:#f00;">■</span> Critical
            </div>
        </body>
    </html>
    """

if __name__ == "__main__":
    # Start IPC listener in background
    loop = asyncio.get_event_loop()
    loop.create_task(ipc_listener())
    
    # Run FastAPI server
    uvicorn.run(app, host="0.0.0.0", port=8000)
