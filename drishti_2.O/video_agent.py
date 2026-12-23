# import cv2
# import time
# import os
# import requests
# import base64

# def get_direct_video_summary(video_path):
#     if not os.path.exists(video_path):
#         print(f"[ERROR] Video path invalid: {video_path}")
#         return

#     print("\n" + "="*60)
#     print(f"EXTRACTING KEY TIMELINE FRAMES FOR DRISHTI KAVACH")
#     print("="*60)
#     print(f"Target File: {os.path.basename(video_path)}")
    
#     # 1. Open video stream and calculate frame intervals
#     cap = cv2.VideoCapture(video_path)
#     total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
#     if total_frames <= 0:
#         print("[ERROR] Could not read video file structural boundaries.")
#         cap.release()
#         return

#     # Extract 4 frames evenly spaced across the video timeline (10%, 40%, 70%, 90%)
#     sample_indices = [
#         int(total_frames * 0.1),
#         int(total_frames * 0.4),
#         int(total_frames * 0.7),
#         int(total_frames * 0.9)
#     ]
    
#     base64_images = []
#     current_frame = 0
    
#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break
            
#         if current_frame in sample_indices:
#             # Downscale frames to 480p to keep memory usage low
#             frame_resized = cv2.resize(frame, (640, 480))
            
#             # Encode frame straight to a JPG memory buffer (no slow disk writing)
#             _, buffer = cv2.imencode('.jpg', frame_resized)
#             b64_string = base64.b64encode(buffer).decode('utf-8')
#             base64_images.append(b64_string)
            
#         current_frame += 1
#     cap.release()

#     print(f"Successfully extracted {len(base64_images)} milestone snapshots.")
#     print("Sending sequence data directly to local model engine...")

#     # 2. Define strict instructions for description sentences
#     prompt = (
#         "These images are a chronological sequence from a security camera video. "
#         "Describe the actions, criminal behavior, or safety anomalies visible across these frames. "
#         "Write your response in clear, direct sentences. Identify what the person is doing and describe their appearance."
#     )

#     # 3. Request layout targeting your active local model tag
#     url = "http://localhost:11434/api/generate"
#     payload = {
#         "model": "qwen2.5vl:3b",
#         "prompt": prompt,
#         "images": base64_images,  # Array containing your Base64 text streams
#         "stream": False,
#         "options": {
#             "temperature": 0.1,
#             "num_predict": 120  # Keeps the response concise to minimize CPU latency
#         }
#     }

#     start_time = time.time()
#     try:
#         response = requests.post(url, json=payload)
#         response_json = response.json()
        
#         execution_duration = time.time() - start_time
#         summary_text = response_json.get("response", "").strip()

#         print("\n🚨 CRIME DETECTION REPORT SUMMARY RECEIVED 🚨")
#         print(f"Total Video Analysis Execution Time: {execution_duration:.2f} seconds.")
#         print("-" * 65)
#         print(summary_text)
#         print("="*65 + "\n")

#     except Exception as e:
#         print(f"[ERROR] Connection failed: {e}")

# if __name__ == "__main__":
#     target_video = r"C:\Users\bss10\Desktop\drishti\drishti_2.O\test\Shooting039_x264.mp4"
#     get_direct_video_summary(target_video)















# edit 1:








import cv2
import time
import os
import requests
import base64
import json
import numpy as np

def get_direct_video_summary(video_path):
    if not os.path.exists(video_path):
        print(f"[ERROR] Video path invalid: {video_path}")
        return

    print("\n" + "="*60)
    print(f"EXTRACTING HIGHSPEED SURVEILLANCE MATRIX")
    print("="*60)
    print(f"Target File: {os.path.basename(video_path)}")
    
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames <= 0:
        print("[ERROR] Could not read video properties.")
        cap.release()
        return

    # Extract 4 frames evenly across the timeline
    sample_indices = [
        int(total_frames * 0.1),
        int(total_frames * 0.4),
        int(total_frames * 0.7),
        int(total_frames * 0.9)
    ]
    
    captured_frames = []
    current_frame = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        if current_frame in sample_indices:
            # Low resolution canvas keeps patch array sizes extremely small
            frame_resized = cv2.resize(frame, (320, 240))
            captured_frames.append(frame_resized)
            
        current_frame += 1
    cap.release()

    # Fallback safety if the video short-circuits
    while len(captured_frames) < 4:
        captured_frames.append(np.zeros((240, 320, 3), dtype=np.uint8))

    print("Stitching timeline checkpoints into a unified 2x2 visual canvas...")
    # Stitch the individual frame arrays horizontally and vertically
    top_row = np.hstack((captured_frames[0], captured_frames[1]))
    bottom_row = np.hstack((captured_frames[2], captured_frames[3]))
    stitched_grid = np.vstack((top_row, bottom_row))

    # Encode the single composite image directly to memory
    _, buffer = cv2.imencode('.jpg', stitched_grid)
    b64_string = base64.b64encode(buffer).decode('utf-8')

    print("Connecting to local engine port...")
    print("\n🚨 LIVE CRIME DETECTION REPORT STREAMING 🚨")
    print("-" * 65)

    # Prompt updated to tell the model it is viewing a single stitched grid matrix
    prompt = (
        "This image is a 4-panel surveillance grid showing a video sequence over time "
        "(Top-Left is start, Top-Right is early middle, Bottom-Left is late middle, Bottom-Right is end). "
        "Describe the actions, criminal behavior, or safety anomalies visible across this timeline sequence. "
        "Write your response in clear, direct sentences. Identify what the person is doing and describe their appearance."
    )

    url = "http://localhost:11434/api/generate"
    # Locate this section in your video_agent.py file and update the option bounds
    payload = {
        "model": "qwen2.5vl:3b",
        "prompt": prompt,
        "images": [b64_string],  
        "stream": True,
        "options": {
            "temperature": 0.1,
            "num_predict": 300   # EXPANDED: Gives the engine enough tokens to finish the text block
        }
    }

    start_time = time.time()
    try:
        response = requests.post(url, json=payload, stream=True)
        for line in response.iter_lines():
            if line:
                packet = json.loads(line.decode('utf-8'))
                token = packet.get("response", "")
                print(token, end="", flush=True)

        execution_duration = time.time() - start_time
        print(f"\n\nTotal Optimized Execution Time: {execution_duration:.2f} seconds.")
        print("="*65 + "\n")

    except Exception as e:
        print(f"\n[ERROR] Connection failed: {e}")

if __name__ == "__main__":
    target_video = r"C:\Users\bss10\Desktop\drishti\drishti_2.O\test\Shooting039_x264.mp4"
    get_direct_video_summary(target_video)