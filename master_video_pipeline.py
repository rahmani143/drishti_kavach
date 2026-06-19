# import cv2
# import os

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons

# # Import your face check function (adjusted to take frames)
# from face_recognition.app import run_security_check_on_frame

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)
    
#     # If your face recognition requires initializing weights or a database, do it here:
#     # face_database = initialize_face_database()

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # Get video properties for output writing
#     frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     fps = int(cap.get(cv2.CAP_PROP_FPS))

#     # Setup Video Writer to save results
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

#     # Setup display windows
#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Integrated System', 800, 600)

#     print("\nStarting video processing. Press 'q' to exit early.")
    
#     frame_count = 0
#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("Finished processing all frames or video ended.")
#             break

#         frame_count += 1
#         print(f"Processing Frame: {frame_count}", end="\r")

#         # --- Pipeline Step A: Run Weapon Detection ---
#         # This function updates the frame with red bounding boxes internally
#         frame, weapon_data = detect_weapons(frame, weapon_detector)

#         # --- Pipeline Step B: Run Face Recognition & Risk Assessment ---
#         # Pass the current frame directly into your adapted security pipeline
#         face_detections = run_security_check_on_frame(frame)
        
#         # Draw face detection results on the same frame
#         for face in face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             name = face["name"]
#             risk = face["risk"]
            
#             # Choose border color based on risk assessment
#             color = (0, 0, 255) if "High" in str(risk) else (0, 255, 0)
            
#             # Draw green/red bounding boxes for faces
#             cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
#             cv2.putText(frame, f"{name} ({risk})", 
#                         (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 
#                         0.7, color, 2)

#         # Write the fully annotated frame (faces + weapons) to the output file
#         out.write(frame)

#         # Display the combined results in real time
#         cv2.imshow('Drishti Kavach Integrated System', frame)
        
#         # Break loop if user presses 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing interrupted by user.")
#             break

#     # Clean up resources
#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"\nProcessing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     # Paths configuration
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\try.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)







# edit 2:
# with speeds











# import cv2
# import os

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons

# # Import your face check function (adjusted to take frames)
# from face_recognition.app import run_security_check_on_frame

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # Get video properties for output writing
#     frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     fps = int(cap.get(cv2.CAP_PROP_FPS))

#     # Setup Video Writer to save results
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

#     # Setup display windows
#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Integrated System', 800, 600)

#     print("\nStarting video processing. Press 'q' to exit early.")
    
#     frame_count = 0

#     # Caches to store the latest data
#     last_weapon_data = []
#     last_face_detections = []

#     target_width = 960
#     target_height = 540
#     fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_count += 1
        
#         # Smooth out the processing spike by staggering the AI models
#         if frame_count % 4 == 1:
#             # Frame 1, 5, 9... Run ONLY Weapon Detection
#             frame, last_weapon_data = detect_weapons(frame, weapon_detector)
#         elif frame_count % 4 == 3:
#             # Frame 3, 7, 11... Run ONLY Face Recognition
#             last_face_detections = run_security_check_on_frame(frame)
#         else:
#             # Frames 2, 4, 6, 8, 10... Skip all AI inference entirely!
#             # Draw cached weapon boxes manually on skipped frames
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Always draw face boxes (either fresh or cached) on every frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{face['name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#         # Clean up resources
#         cap.release()
#         out.release()
#         cv2.destroyAllWindows()
#         print(f"\nProcessing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\video_input\test\test2.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)







# import cv2
# import os
# import sys

# # Ensure Python can see subfolders relative to this file
# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons

# # Import your face check function (adjusted to take frames)
# from face_recognition.app import run_security_check_on_frame

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # Setup targeted downscaled dimensions for faster performance
#     target_width = 960
#     target_height = 540
#     fps = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) # Fallback default check if PROP_FPS fails
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     if video_fps > 0:
#         fps = video_fps

#     # Setup Video Writer to match our downscaled target resolution
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))

#     # Setup display windows
#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Integrated System', 800, 600)

#     print("\nStarting video processing. Press 'q' to exit early.")
    
#     frame_count = 0

#     # Caches to store the latest detection data on skipped frames
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("\nFinished processing all frames or video ended.")
#             break

#         frame_count += 1
#         print(f"Processing Frame: {frame_count}", end="\r")

#         # FIX 1: Downscale the frame matrix immediately to match the VideoWriter
#         frame = cv2.resize(frame, (target_width, target_height))
        
#         # Smooth out processing spikes by staggering the AI models
#         if frame_count % 4 == 1:
#             # Frame 1, 5, 9... Run ONLY Weapon Detection
#             frame, last_weapon_data = detect_weapons(frame, weapon_detector)
#         elif frame_count % 4 == 3:
#             # Frame 3, 7, 11... Run ONLY Face Recognition
#             last_face_detections = run_security_check_on_frame(frame)
#         else:
#             # Frames 2, 4, 6, 8, 10... Skip all AI inference entirely!
#             # Draw cached weapon boxes manually on skipped frames to preserve continuity
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Always draw face boxes (either fresh or cached) on every frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{face['name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         # Save frame to disk and push to preview layout window
#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)
        
#         # Break loop gracefully if user hits 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing interrupted by user.")
#             break

#     # FIX 3: Safe cleanup calls placed completely outside the processing loop block
#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\video_input\test\test2.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)

















# edit 3:

# abnormally big













# import cv2
# import os
# import sys

# # Ensure Python can see subfolders relative to this file
# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons

# # Import your face check function (adjusted to take frames)
# from face_recognition.app import run_security_check_on_frame

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # --- DYNAMIC RESOLUTION DETECTOR ---
#     # Read properties directly from the source video metadata
#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     print(f"[INFO] Video detected with native resolution: {native_width}x{native_height} at {fps} FPS")

#     # Setup Video Writer to match the exact source resolution aspect ratio
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     # Setup dynamic display windows
#     # cv2.WINDOW_AUTOSIZE forces the window to snap to the exact dimensions of the frame matrix
#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_AUTOSIZE)

#     print("\nStarting video processing. Press 'q' to exit early.")
    
#     frame_count = 0

#     # Caches to store the latest detection data on skipped frames
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("\nFinished processing all frames or video ended.")
#             break

#         frame_count += 1
#         print(f"Processing Frame: {frame_count}", end="\r")
        
#         # Smooth out processing spikes by staggering the AI models
#         if frame_count % 4 == 1:
#             # Frame 1, 5, 9... Run ONLY Weapon Detection
#             frame, last_weapon_data = detect_weapons(frame, weapon_detector)
#         elif frame_count % 4 == 3:
#             # Frame 3, 7, 11... Run ONLY Face Recognition
#             last_face_detections = run_security_check_on_frame(frame)
#         else:
#             # Frames 2, 4, 6, 8, 10... Skip all AI inference entirely!
#             # Draw cached weapon boxes manually on skipped frames to preserve continuity
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Always draw face boxes (either fresh or cached) on every frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{face['name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         # Save frame to disk and push to preview layout window natively
#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)
        
#         # Break loop gracefully if user hits 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing interrupted by user.")
#             break

#     # Safe cleanup calls placed completely outside the processing loop block
#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\video_input\test\test2.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)















# edit 4:












# import cv2
# import os
# import sys

# # Ensure Python can see subfolders relative to this file
# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons

# # Import your face check function (adjusted to take frames)
# from face_recognition.app import run_security_check_on_frame

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # Read properties directly from the source video metadata
#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     print(f"[INFO] Video native resolution: {native_width}x{native_height}")

#     # Setup Video Writer to match the exact source resolution aspect ratio
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     # --- DYNAMIC SCREEN-FIT MATHEMATICS ---
#     # Define the maximum safe dimensions your monitor window can occupy.
#     # Adjust these numbers if your monitor resolution is smaller or larger.
#     MAX_SCREEN_WIDTH = 1280
#     MAX_SCREEN_HEIGHT = 720

#     # Calculate the aspect ratio of the video (width / height)
#     aspect_ratio = native_width / native_height

#     # Default window sizes match the video
#     display_width = native_width
#     display_height = native_height

#     # If the video is too tall for your screen bounds, scale by height
#     if display_height > MAX_SCREEN_HEIGHT:
#         display_height = MAX_SCREEN_HEIGHT
#         display_width = int(display_height * aspect_ratio)

#     # If the video is still too wide for your screen bounds, scale by width instead
#     if display_width > MAX_SCREEN_WIDTH:
#         display_width = MAX_SCREEN_WIDTH
#         display_height = int(display_width / aspect_ratio)

#     print(f"[INFO] Adjusting window frame scale bounds to fit screen: {display_width}x{display_height}")

#     # Setup the display windows
#     # WINDOW_NORMAL allows the frame dimensions to scale away from 100% native resolution size
#     # Find this section in your script:
#     # cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     # cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     # AND REPLACE IT WITH THIS:
#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
    
#     # Force the window manager to preserve the video's aspect ratio when maximized
#     cv2.setWindowProperty('Drishti Kavach Integrated System', cv2.WND_PROP_ASPECT_RATIO, cv2.WINDOW_KEEPRATIO)
    
#     # Set the initial safe size that fits your screen
#     cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     print("\nStarting video processing. Press 'q' to exit early.")
    
#     frame_count = 0

#     # Caches to store the latest detection data on skipped frames
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("\nFinished processing all frames or video ended.")
#             break

#         frame_count += 1
#         print(f"Processing Frame: {frame_count}", end="\r")
        
#         # Smooth out processing spikes by staggering the AI models
#         # Smooth out processing spikes by staggering the AI models
#         if frame_count % 4 == 1:
#             # Create a clean copy so weapon box modifications do not distort the base image array
#             clean_frame_copy = frame.copy()
#             # Pass the copy to the weapon detector instead of the raw original frame
#             _, last_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
            
#         elif frame_count % 4 == 3:
#             # Frame 3 now receives a completely clean, un-annotated video matrix
#             last_face_detections = run_security_check_on_frame(frame)
#         else:
#             # Intermediate frames: Skip AI inference entirely.
#             # Draw cached weapon boxes manually on skipped frames to preserve continuity
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Always draw face boxes (either fresh or cached) on every frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{face['name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         # Save frame to disk at original full resolution quality
#         out.write(frame)
        
#         # Push to the scaled preview layout window (OpenCV handles the compression automatically)
#         cv2.imshow('Drishti Kavach Integrated System', frame)
        
#         # Break loop gracefully if user hits 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing interrupted by user.")
#             break

#     # Safe cleanup calls placed completely outside the processing loop block
#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\videoplayback.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)










# edit 5:












# import cv2
# import os
# import sys
# import pandas as pd

# # Ensure Python can see subfolders relative to this file
# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# # Import weapon detection modules
# from weapon_detection.main import initialize_weapon_model, detect_weapons
# # Import your face check function
# from face_recognition.app import run_security_check_on_frame

# # Path to your synthetic crime database CSV
# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     """Loads the CSV database into memory for fast lookup."""
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         # Convert identity_name to index for direct O(1) dictionary lookup
#         return df.set_index("identity_name").to_dict(orient="index")
#     else:
#         print(f"[WARNING] Crime database CSV not found at {CSV_DB_PATH}. Alerting will be disabled.")
#         return {}

# def check_and_alert_identity(name, crime_db, alerted_identities):
#     """Checks the database for the matched identity and prints a structured alert."""
#     if not crime_db or name == "Unknown":
#         return

#     # If we have already triggered an alert for this person in this video run, skip log spam
#     if name in alerted_identities:
#         return

#     if name in crime_db:
#         profile = crime_db[name]
#         has_warrant = int(profile.get("has_active_warrant", 0))
#         prior_arrests = int(profile.get("prior_arrests", 0))
#         is_dangerous = int(profile.get("is_dangerous", 0))
#         months_since = profile.get("months_since_last_incident", "Unknown")

#         print("\n" + "="*60)
#         print(f"🚨 [MATCH DETECTED] Identity: {name}")
#         print(f"   - Prior Arrests: {prior_arrests}")
#         print(f"   - Months Since Last Incident: {months_since}")
#         print(f"   - Dangerous Flag: {'YES' if is_dangerous == 1 else 'NO'}")
#         print("-" * 60)
        
#         if has_warrant == 1:
#             print(f"🚨 [!!! ARREST REQUIRED !!!] {name} has an ACTIVE WARRANT. Detain immediately.")
#         else:
#             print(f"ℹ️ [MONITOR ONLY] {name} is recognized but has no active warrants.")
#         print("="*60 + "\n")
        
#         # Add to set so it only logs once
#         alerted_identities.add(name)

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing all models...")
    
#     # Load crime tracking data
#     crime_db = load_crime_database()
#     alerted_identities = set()  # Tracks who we already printed alerts for

#     # Initialize weapon model
#     weapon_detector = initialize_weapon_model(weapon_model_path)

#     # Open the input video file
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Could not open video file {video_path}")
#         return

#     # Read properties directly from the source video metadata
#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     print(f"[INFO] Video native resolution: {native_width}x{native_height}")

#     # Setup Video Writer to match the exact source resolution aspect ratio
#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     # --- DYNAMIC SCREEN-FIT MATHEMATICS ---
#     MAX_SCREEN_WIDTH = 1280
#     MAX_SCREEN_HEIGHT = 720
#     aspect_ratio = native_width / native_height

#     display_width = native_width
#     display_height = native_height

#     if display_height > MAX_SCREEN_HEIGHT:
#         display_height = MAX_SCREEN_HEIGHT
#         display_width = int(display_height * aspect_ratio)

#     if display_width > MAX_SCREEN_WIDTH:
#         display_width = MAX_SCREEN_WIDTH
#         display_height = int(display_width / aspect_ratio)

#     print(f"[INFO] Adjusting window frame scale bounds to fit screen: {display_width}x{display_height}")

#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.setWindowProperty('Drishti Kavach Integrated System', cv2.WND_PROP_ASPECT_RATIO, cv2.WINDOW_KEEPRATIO)
#     cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     print("\nStarting video processing. Press 'q' to exit early.\n")
    
#     frame_count = 0
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("\nFinished processing all frames or video ended.")
#             break

#         frame_count += 1
        
#         # Smooth out processing spikes by staggering the AI models
#         if frame_count % 4 == 1:
#             clean_frame_copy = frame.copy()
#             _, last_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
            
#         elif frame_count % 4 == 3:
#             last_face_detections = run_security_check_on_frame(frame)
            
#             # Check face match names against database immediately when updated
#             for face in last_face_detections:
#                 check_and_alert_identity(face.get("name"), crime_db, alerted_identities)
#         else:
#             # Intermediate frames: Draw cached weapon boxes manually
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Always draw face boxes (either fresh or cached) on every frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             name = face["name"]
            
#             # Dynamic coloring: Red if they have an active warrant in our system
#             is_wanted = crime_db.get(name, {}).get("has_active_warrant", 0) == 1
#             box_color = (0, 0, 255) if is_wanted else (0, 255, 0)
#             label = f"{name} [WANTED]" if is_wanted else name

#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         # Save frame to disk at original full resolution quality
#         out.write(frame)
        
#         # Push to display layout
#         cv2.imshow('Drishti Kavach Integrated System', frame)
        
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing interrupted by user.")
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Output saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\videoplayback.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"

#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)











# import cv2
# import os
# import sys
# import pandas as pd

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# # Path to your synthetic crime database CSV
# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     """Loads the CSV database into memory for rapid dictionary lookup."""
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     print(f"[WARNING] Crime database CSV file not found at {CSV_DB_PATH}.")
#     return {}

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     """Evaluates detections against the CSV profile and runs a single alert block if required."""
#     for face in face_data:
#         name = face.get("matched_name")
        
#         # Only run alerts if a known name is confirmed and has not been logged yet
#         if name and name in crime_db and name not in alerted_identities:
#             profile = crime_db[name]
#             warrant = int(profile.get("has_active_warrant", 0))
#             arrests = int(profile.get("prior_arrests", 0))
#             weapons = int(profile.get("weapon_charges_count", 0))
#             months = profile.get("months_since_last_incident", 0)
#             dangerous = int(profile.get("is_dangerous", 0))

#             print("\n" + "="*60)
#             print(f"[MATCH CONFIRMED] Identity Located: {name}")
#             print(f"Criminal History Profile:")
#             print(f"  - Prior Arrests Count: {arrests}")
#             print(f"  - Weapon Charges Count: {weapons}")
#             print(f"  - Months Since Last Incident: {months}")
#             print(f"  - Classified Dangerous: {'YES' if dangerous == 1 else 'NO'}")
#             print("-" * 60)
            
#             if warrant == 1:
#                 print(f"[ARREST MANDATORY] Subject {name} has an ACTIVE WARRANT. Take immediate custody.")
#             else:
#                 print(f"[MONITOR STATUS] Subject {name} identified. Clear of active warrants.")
#             print("="*60 + "\n")
            
#             # Lock out further prints for this person during this execution run
#             alerted_identities.add(name)

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing components...")
#     crime_db = load_crime_database()
#     alerted_identities = set()

#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Unable to open video source {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     MAX_SCREEN_WIDTH = 1280
#     MAX_SCREEN_HEIGHT = 720
#     aspect_ratio = native_width / native_height
#     display_width, display_height = native_width, native_height

#     if display_height > MAX_SCREEN_HEIGHT:
#         display_height = MAX_SCREEN_HEIGHT
#         display_width = int(display_height * aspect_ratio)
#     if display_width > MAX_SCREEN_WIDTH:
#         display_width = MAX_SCREEN_WIDTH
#         display_height = int(display_width / aspect_ratio)

#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.setWindowProperty('Drishti Kavach Integrated System', cv2.WND_PROP_ASPECT_RATIO, cv2.WINDOW_KEEPRATIO)
#     cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     print("\nProcessing streaming input. Press 'q' to terminate.\n")
#     frame_count = 0
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_count += 1

#         if frame_count % 4 == 1:
#             clean_frame_copy = frame.copy()
#             _, last_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#         elif frame_count % 4 == 3:
#             last_face_detections = run_security_check_on_frame(frame)
#             # Evaluate against CSV data and report if matched
#             process_security_alerts(last_face_detections, crime_db, alerted_identities)
#         else:
#             for weapon in last_weapon_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Draw box parameters onto frame
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             matched_name = face["matched_name"]
#             similarity = face["similarity"]
#             best_match = face["best_match_name"]

#             if matched_name:
#                 is_wanted = crime_db.get(matched_name, {}).get("has_active_warrant", 0) == 1
#                 box_color = (0, 0, 255) if is_wanted else (0, 255, 0)
#                 label = f"{matched_name} [WANTED]" if is_wanted else f"{matched_name} ({similarity:.2f})"
#             else:
#                 box_color = (0, 255, 255)
#                 label = f"Unknown (Closest: {best_match} {similarity:.2f})"

#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing manually stopped.")
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Video file saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\videoplayback.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)









# edit :











# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound


# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# # Path to your synthetic crime database CSV
# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     """Loads the CSV database into memory for rapid dictionary lookup."""
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     print(f"[WARNING] Crime database CSV file not found at {CSV_DB_PATH}.")
#     return {}

# def trigger_audio_alarm():
#     """Plays a sharp, three-beep hardware audio alarm in a separate background thread."""
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)  # Frequency: 2500Hz, Duration: 150ms
#     threading.Thread(target=beep_sequence, daemon=True).start()

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     """Evaluates detections against the CSV profile and runs a single alert block if required."""
#     for face in face_data:
#         matched_name = face.get("matched_name")
#         best_match = face.get("best_match_name")
#         similarity = face.get("similarity", 0.0)
#         face_detected = face.get("face_detected", False)
        
#         # --- NEW CODE FOR UNKNOWN/LOW CONFIDENCE DETECTION AUDIO ---
#         # If a real face is detected but cannot be verified with high confidence,
#         # trigger the audio alarm immediately without checking the CSV database.
#         if matched_name is None and face_detected:
#             # Create a unique identifier string to prevent repeating the audio loop for the same clip block
#             unknown_id = f"unknown_closest_{best_match}"
#             if unknown_id not in alerted_identities:
#                 print(f"[SECURITY ALERT] Unknown person detected. Closest match: {best_match}")
#                 trigger_audio_alarm()
#                 alerted_identities.add(unknown_id)
#             continue
#         # -----------------------------------------------------------

#         # If confidence is high, check standard database rules
#         if matched_name is None:
#             target_name = best_match
#             is_unverified = True
#         else:
#             target_name = matched_name
#             is_unverified = False

#         if not target_name:
#             continue

#         # Trigger alert if the target name exists in the database and hasn't alerted yet
#         if target_name in crime_db and target_name not in alerted_identities:
#             profile = crime_db[target_name]
#             warrant = int(profile.get("has_active_warrant", 0))
#             arrests = int(profile.get("prior_arrests", 0))
#             weapons = int(profile.get("weapon_charges_count", 0))
#             dangerous = int(profile.get("is_dangerous", 0))

#             # Only sound the alarm for an unverified match if they are flagged as dangerous or have a warrant
#             if is_unverified and warrant == 0 and dangerous == 0:
#                 print(f"[INFO] Low confidence match for {target_name} ({similarity:.2f}). No critical threat factors. Skipping alarm.")
#                 continue

#             print("\n" + "="*60)
#             if is_unverified:
#                 print(f"[CRITICAL ALERT] Unverified Match suspect identified as: {target_name} (Confidence: {similarity:.2f})")
#             else:
#                 print(f"[MATCH CONFIRMED] Identity Located: {target_name}")
                
#             print(f"Criminal History Profile for {target_name}:")
#             print(f"  - Prior Arrests Count: {arrests}")
#             print(f"  - Weapon Charges Count: {weapons}")
#             print(f"  - Classified Dangerous: {'YES' if dangerous == 1 else 'NO'}")
#             print("-" * 60)
            
#             if warrant == 1:
#                 print(f"[ARREST MANDATORY] Subject {target_name} has an ACTIVE WARRANT. Take immediate custody.")
            
#             print("="*60 + "\n")
            
#             # Sound the physical hardware alarm
#             trigger_audio_alarm()
            
#             # Prevent repetitive spamming for this profile
#             alerted_identities.add(target_name)

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path):
#     print("Initializing components...")
#     crime_db = load_crime_database()
#     alerted_identities = set()

#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Unable to open video source {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     MAX_SCREEN_WIDTH = 1280
#     MAX_SCREEN_HEIGHT = 720
#     aspect_ratio = native_width / native_height
#     display_width, display_height = native_width, native_height

#     if display_height > MAX_SCREEN_HEIGHT:
#         display_height = MAX_SCREEN_HEIGHT
#         display_width = int(display_height * aspect_ratio)
#     if display_width > MAX_SCREEN_WIDTH:
#         display_width = MAX_SCREEN_WIDTH
#         display_height = int(display_width / aspect_ratio)

#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.setWindowProperty('Drishti Kavach Integrated System', cv2.WND_PROP_ASPECT_RATIO, cv2.WINDOW_KEEPRATIO)
#     cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     print("\nProcessing streaming input. Press 'q' to terminate.\n")
#     frame_count = 0
#     last_weapon_data = []
#     last_face_detections = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_count += 1

#         # 1. Run model inferences on alternating frames to preserve processing speed
#         if frame_count % 4 == 1:
#             clean_frame_copy = frame.copy()
#             _, last_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#         elif frame_count % 4 == 3:
#             last_face_detections = run_security_check_on_frame(frame)
#             process_security_alerts(last_face_detections, crime_db, alerted_identities)

#         # 2. Draw weapons on EVERY frame using the cached coordinates
#         for weapon in last_weapon_data:
#             bbox = weapon.get("bbox")
#             if bbox:
#                 x1, y1, x2, y2 = bbox
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                 cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # 3. Draw faces on EVERY frame using the cached coordinates
#         for face in last_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             clean_name = face.get("matched_name") # Read exact key from app.py
#             similarity = face.get("similarity", 0.0)
#             best_match = face.get("best_match_name", "Unknown")

#             if clean_name is not None:
#                 # Name verified in dataset above threshold limits
#                 is_wanted = crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1
#                 box_color = (0, 0, 255) if is_wanted else (0, 255, 0) # Red for warrants, Green for verified
#                 label = f"{clean_name} [WANTED]" if is_wanted else f"{clean_name} ({similarity:.2f})"
#             else:
#                 # Low confidence or completely unknown
#                 box_color = (0, 255, 255) # Yellow box for unverified/unknown
#                 label = f"Unknown (Closest: {best_match})"

#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing manually stopped.")
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Video file saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\video_input\test\test2.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL)








# edit: very slow




# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound
# import easyocr
# from ultralytics import YOLO

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# # Path to your synthetic crime database CSV
# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     """Loads the CSV database into memory for rapid dictionary lookup."""
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     print(f"[WARNING] Crime database CSV file not found at {CSV_DB_PATH}.")
#     return {}

# def trigger_audio_alarm():
#     """Plays a sharp, three-beep hardware audio alarm in a separate background thread."""
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)  # Frequency: 2500Hz, Duration: 150ms
#     threading.Thread(target=beep_sequence, daemon=True).start()

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     """Evaluates detections against the CSV profile and runs a single alert block if required."""
#     for face in face_data:
#         matched_name = face.get("matched_name")
#         best_match = face.get("best_match_name")
#         similarity = face.get("similarity", 0.0)
#         face_detected = face.get("face_detected", False)
        
#         if matched_name is None and face_detected:
#             unknown_id = f"unknown_closest_{best_match}"
#             if unknown_id not in alerted_identities:
#                 print(f"[SECURITY ALERT] Unknown person detected. Closest match: {best_match}")
#                 trigger_audio_alarm()
#                 alerted_identities.add(unknown_id)
#             continue

#         if matched_name is None:
#             target_name = best_match
#             is_unverified = True
#         else:
#             target_name = matched_name
#             is_unverified = False

#         if not target_name:
#             continue

#         if target_name in crime_db and target_name not in alerted_identities:
#             profile = crime_db[target_name]
#             warrant = int(profile.get("has_active_warrant", 0))
#             arrests = int(profile.get("prior_arrests", 0))
#             weapons = int(profile.get("weapon_charges_count", 0))
#             dangerous = int(profile.get("is_dangerous", 0))

#             if is_unverified and warrant == 0 and dangerous == 0:
#                 print(f"[INFO] Low confidence match for {target_name} ({similarity:.2f}). No critical threat factors. Skipping alarm.")
#                 continue

#             print("\n" + "="*60)
#             if is_unverified:
#                 print(f"[CRITICAL ALERT] Unverified Match suspect identified as: {target_name} (Confidence: {similarity:.2f})")
#             else:
#                 print(f"[MATCH CONFIRMED] Identity Located: {target_name}")
                
#             print(f"Criminal History Profile for {target_name}:")
#             print(f"  - Prior Arrests Count: {arrests}")
#             print(f"  - Weapon Charges Count: {weapons}")
#             print(f"  - Classified Dangerous: {'YES' if dangerous == 1 else 'NO'}")
#             print("-" * 60)
            
#             if warrant == 1:
#                 print(f"[ARREST MANDATORY] Subject {target_name} has an ACTIVE WARRANT. Take immediate custody.")
            
#             print("="*60 + "\n")
#             trigger_audio_alarm()
#             alerted_identities.add(target_name)

# def initialize_anpr_models(yolo_model_path):
#     """Initializes both the YOLOv8 detector and the EasyOCR reader."""
#     print("Loading YOLOv8 License Plate Model...")
#     plate_detector = YOLO(yolo_model_path)
    
#     print("Loading EasyOCR Reader...")
#     ocr_reader = easyocr.Reader(['en'], gpu=False) 
    
#     return plate_detector, ocr_reader

# def read_license_plate_frame(frame, plate_detector, ocr_reader):
#     """Detects license plates in a video frame and extracts text with internal sorting."""
#     # Using your specific conf=0.01 setting from edit 3
#     results = plate_detector(frame, conf=0.01)[0]
#     detected_plates = []

#     for box in results.boxes:
#         x1, y1, x2, y2 = map(int, box.xyxy[0])
#         confidence = float(box.conf[0])
        
#         plate_crop = frame[y1:y2, x1:x2]
#         if plate_crop.size == 0:
#             continue
            
#         gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#         ocr_results = ocr_reader.readtext(gray_plate)
        
#         plate_text = ""
#         text_confidence = 0.0
        
#         if ocr_results:
#             ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
#             plate_text = "".join([result[1].replace(" ", "").upper() for result in ocr_results])
            
#             total_confidence = sum([result[2] for result in ocr_results])
#             text_confidence = total_confidence / len(ocr_results)
            
#         # Exclusion rule from edit 3
#         if text_confidence == 0.0:
#             continue
            
#         detected_plates.append({
#             "bbox": (x1, y1, x2, y2),
#             "detection_confidence": confidence,
#             "plate_text": plate_text,
#             "ocr_confidence": text_confidence
#         })
#     return detected_plates

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
#     print("Initializing components...")
#     crime_db = load_crime_database()
#     alerted_identities = set()

#     # Initialize all 3 base models
#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     plate_detector, ocr_reader = initialize_anpr_models(anpr_model_path)
    
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Unable to open video source {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#     out = cv2.VideoWriter(output_path, fourcc, fps, (native_width, native_height))

#     MAX_SCREEN_WIDTH = 1280
#     MAX_SCREEN_HEIGHT = 720
#     aspect_ratio = native_width / native_height
#     display_width, display_height = native_width, native_height

#     if display_height > MAX_SCREEN_HEIGHT:
#         display_height = MAX_SCREEN_HEIGHT
#         display_width = int(display_height * aspect_ratio)
#     if display_width > MAX_SCREEN_WIDTH:
#         display_width = MAX_SCREEN_WIDTH
#         display_height = int(display_width / aspect_ratio)

#     cv2.namedWindow('Drishti Kavach Integrated System', cv2.WINDOW_NORMAL)
#     cv2.setWindowProperty('Drishti Kavach Integrated System', cv2.WND_PROP_ASPECT_RATIO, cv2.WINDOW_KEEPRATIO)
#     cv2.resizeWindow('Drishti Kavach Integrated System', display_width, display_height)

#     print("\nProcessing streaming input. Press 'q' to terminate.\n")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break

#         clean_frame_copy = frame.copy()

#         # 1. Sequential Inference Execution on every single frame
#         _, current_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#         current_plate_data = read_license_plate_frame(clean_frame_copy, plate_detector, ocr_reader)
#         current_face_detections = run_security_check_on_frame(frame)
        
#         process_security_alerts(current_face_detections, crime_db, alerted_identities)

#         # 2. Render Weapon Detections
#         for weapon in current_weapon_data:
#             bbox = weapon.get("bbox")
#             if bbox:
#                 x1, y1, x2, y2 = bbox
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                 cv2.putText(frame, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # 3. Render Face Recognition
#         for face in current_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             clean_name = face.get("matched_name")
#             similarity = face.get("similarity", 0.0)
#             best_match = face.get("best_match_name", "Unknown")

#             if clean_name is not None:
#                 is_wanted = crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1
#                 box_color = (0, 0, 255) if is_wanted else (0, 255, 0)
#                 label = f"{clean_name} [WANTED]" if is_wanted else f"{clean_name} ({similarity:.2f})"
#             else:
#                 box_color = (0, 255, 255)
#                 label = f"Unknown (Closest: {best_match})"

#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         # 4. Render ANPR Plate Detections from your provided script
#         for plate in current_plate_data:
#             x1, y1, x2, y2 = plate["bbox"]
#             plate_text = plate["plate_text"]
#             ocr_conf = plate["ocr_confidence"]
            
#             # Draw standard green bounding boxes for plates as defined in your source snippets
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{plate_text} ({ocr_conf:.2f})", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Integrated System', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             print("\nProcessing manually stopped.")
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print(f"Processing complete. Video file saved to: {output_path}")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\video_input\test\test2.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     ANPR_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\ocr_detection\ocr_all_models\best (13).pt"
    
#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)











# edit : cpu 100% usage












# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound
# import easyocr
# from multiprocessing import Pool, cpu_count, Queue, Manager
# import queue

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     return {}

# def trigger_audio_alarm():
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)
#     threading.Thread(target=beep_sequence, daemon=True).start()

# # Global variables initialized inside each worker process
# worker_weapon_detector = None
# worker_plate_detector = None
# worker_ocr_reader = None

# def init_worker_models(weapon_model_path, anpr_model_path):
#     """Initializes models once per CPU worker process."""
#     global worker_weapon_detector, worker_plate_detector, worker_ocr_reader
#     from ultralytics import YOLO
#     import easyocr
    
#     # Disable internal OpenMP/OpenCV multithreading to avoid core contention
#     os.environ["OMP_NUM_THREADS"] = "1"
#     os.environ["MKL_NUM_THREADS"] = "1"
    
#     worker_weapon_detector = initialize_weapon_model(weapon_model_path)
#     worker_plate_detector = YOLO(anpr_model_path)
#     worker_ocr_reader = easyocr.Reader(['en'], gpu=False)

# def process_single_frame(args):
#     """Worker task that runs all 3 models on a single frame."""
#     frame_idx, frame = args
#     global worker_weapon_detector, worker_plate_detector, worker_ocr_reader
    
#     clean_frame_copy = frame.copy()
    
#     # 1. Run Weapon Detection
#     _, weapon_data = detect_weapons(clean_frame_copy, worker_weapon_detector)
    
#     # 2. Run ANPR
#     results = worker_plate_detector(clean_frame_copy, conf=0.01, verbose=False)[0]
#     plate_data = []
#     for box in results.boxes:
#         x1, y1, x2, y2 = map(int, box.xyxy[0])
#         plate_crop = frame[y1:y2, x1:x2]
#         if plate_crop.size == 0:
#             continue
#         gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#         ocr_results = worker_ocr_reader.readtext(gray_plate)
        
#         if ocr_results:
#             ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
#             plate_text = "".join([result[1].replace(" ", "").upper() for result in ocr_results])
#             text_confidence = sum([result[2] for result in ocr_results]) / len(ocr_results)
#             if text_confidence > 0.0:
#                 plate_data.append({"bbox": (x1, y1, x2, y2), "plate_text": plate_text, "ocr_confidence": text_confidence})
                
#     # 3. Run Face Detection
#     face_detections = run_security_check_on_frame(frame)
    
#     return frame_idx, weapon_data, plate_data, face_detections

# def run_combined_video_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
#     crime_db = load_crime_database()
#     alerted_identities = set()

#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"Error: Unable to open video source {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = fps if fps > 0 else 30

#     out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (native_width, native_height))

#     # Determine optimal worker count (Leave 1 core free for system/rendering)
#     num_workers = max(1, cpu_count() - 1)
#     print(f"[INFO] Spawning {num_workers} parallel CPU worker processes...")
    
#     pool = Pool(processes=num_workers, initializer=init_worker_models, initargs=(weapon_model_path, anpr_model_path))

#     # Read frames sequentially into memory chunks to avoid overwhelming RAM
#     def frame_generator():
#         f_idx = 0
#         while cap.isOpened():
#             ret, frame = cap.read()
#             if not ret:
#                 break
#             yield f_idx, frame
#             f_idx += 1

#     # map_async preserves sequence processing while keeping workers completely saturated
#     print("[INFO] Processing started. Utilizing all CPU cores...")
#     results_iterator = pool.imap(process_single_frame, frame_generator(), chunksize=2)

#     frame_buffer = {}
#     expected_frame = 0

#     # Re-open capture just to read clean frames for final drawing/writing
#     cap_render = cv2.VideoCapture(video_path)

#     for res in results_iterator:
#         f_idx, w_data, p_data, f_data = res
#         frame_buffer[f_idx] = (w_data, p_data, f_data)
        
#         # Write out frames as they become available in numerical sequence order
#         while expected_frame in frame_buffer:
#             ret_r, frame_to_draw = cap_render.read()
#             if not ret_r:
#                 break
                
#             w_data, p_data, f_data = frame_buffer.pop(expected_frame)
            
#             # Security Alert evaluation
#             for face in f_data:
#                 matched_name = face.get("matched_name")
#                 face_detected = face.get("face_detected", False)
#                 if matched_name is None and face_detected:
#                     if f"unknown_{face.get('best_match_name')}" not in alerted_identities:
#                         trigger_audio_alarm()
#                         alerted_identities.add(f"unknown_{face.get('best_match_name')}")
#                 elif matched_name in crime_db and matched_name not in alerted_identities:
#                     trigger_audio_alarm()
#                     alerted_identities.add(matched_name)

#             # Draw Weapons
#             for weapon in w_data:
#                 bbox = weapon.get("bbox")
#                 if bbox:
#                     x1, y1, x2, y2 = bbox
#                     cv2.rectangle(frame_to_draw, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                     cv2.putText(frame_to_draw, f"{weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#             # Draw Faces
#             for face in f_data:
#                 x1, y1, x2, y2 = face["bbox"]
#                 clean_name = face.get("matched_name")
#                 box_color = (0, 0, 255) if clean_name and crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1 else (0, 255, 0)
#                 if clean_name is None: box_color = (0, 255, 255)
#                 label = clean_name if clean_name else f"Unknown ({face.get('best_match_name', 'Unknown')})"
#                 cv2.rectangle(frame_to_draw, (x1, y1), (x2, y2), box_color, 2)
#                 cv2.putText(frame_to_draw, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#             # Draw Plates
#             for plate in p_data:
#                 x1, y1, x2, y2 = plate["bbox"]
#                 cv2.rectangle(frame_to_draw, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.putText(frame_to_draw, f"{plate['plate_text']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#             out.write(frame_to_draw)
#             expected_frame += 1

#     pool.close()
#     pool.join()
#     cap.release()
#     cap_render.release()
#     out.release()
#     print(f"Processing complete. Video saved to: {output_path}")

# if __name__ == "__main__":
#     # Windows protection layer required for multiprocessing
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\gun_car_merge.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     ANPR_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\ocr_detection\ocr_all_models\best (13).pt"
    
#     run_combined_video_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)














# edit : gpu sepcifc needed










# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound
# import easyocr
# import time
# from ultralytics import YOLO

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     return {}

# def trigger_audio_alarm():
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)
#     threading.Thread(target=beep_sequence, daemon=True).start()

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     for face in face_data:
#         matched_name = face.get("matched_name")
#         face_detected = face.get("face_detected", False)
        
#         if matched_name is None and face_detected:
#             unknown_id = f"unknown_{face.get('best_match_name', 'stranger')}"
#             if unknown_id not in alerted_identities:
#                 trigger_audio_alarm()
#                 alerted_identities.add(unknown_id)
#         elif matched_name in crime_db and matched_name not in alerted_identities:
#             trigger_audio_alarm()
#             alerted_identities.add(matched_name)

# class CCTVVideoStream:
#     """Handles non-blocking, continuous live frame reading in a background thread."""
#     def __init__(self, src):
#         self.stream = cv2.VideoCapture(src)
#         self.ret, self.frame = self.stream.read()
#         self.started = False
#         self.read_lock = threading.Lock()

#     def start(self):
#         if self.started:
#             return self
#         self.started = True
#         self.thread = threading.Thread(target=self.update, args=(), daemon=True)
#         self.thread.start()
#         return self

#     def update(self):
#         while self.started:
#             ret, frame = self.stream.read()
#             if not ret:
#                 self.started = False
#                 break
#             with self.read_lock:
#                 self.ret = ret
#                 self.frame = frame

#     def read(self):
#         with self.read_lock:
#             return self.ret, self.frame.copy() if self.frame is not None else None

#     def stop(self):
#         self.started = False
#         if self.stream.isOpened():
#             self.stream.release()

# def run_live_tracking_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
#     crime_db = load_crime_database()
#     alerted_identities = set()

#     print("[INFO] Initializing Core Models...")
#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     plate_detector = YOLO(anpr_model_path)
#     ocr_reader = easyocr.Reader(['en'], gpu=False) 

#     vs = CCTVVideoStream(video_path).start()
#     time.sleep(1.0)

#     _, sample_frame = vs.read()
#     if sample_frame is None:
#         print("Error: Could not access video stream data.")
#         vs.stop()
#         return
        
#     native_height, native_width = sample_frame.shape[:2]
#     out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), 30, (native_width, native_height))

#     MAX_WIDTH, MAX_HEIGHT = 1280, 720
#     aspect = native_width / native_height
#     dw, dh = native_width, native_height
#     if dh > MAX_HEIGHT:
#         dh = MAX_HEIGHT
#         dw = int(dh * aspect)
#     if dw > MAX_WIDTH:
#         dw = MAX_WIDTH
#         dh = int(dw / aspect)

#     cv2.namedWindow('Drishti Kavach Live Surveillance Tracker', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Live Surveillance Tracker', dw, dh)

#     print("\n[SYSTEM ACTIVE] Live tracking window open. Press 'q' to terminate stream.")

#     # Frame skipping and caching setups for CPU acceleration
#     frame_count = 0
#     INFERENCE_INTERVAL = 3  # Run heavy model tasks every 3 frames
    
#     cached_weapon_data = []
#     cached_face_detections = []
#     cached_plate_data = []

#     while vs.started:
#         ret, frame = vs.read()
#         if not ret or frame is None:
#             break

#         frame_count += 1
#         clean_frame_copy = frame.copy()

#         # 1. Run model pipeline calculations on intervals to keep video tracking fluent
#         if frame_count % INFERENCE_INTERVAL == 0:
#             _, cached_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#             cached_face_detections = run_security_check_on_frame(frame)
#             process_security_alerts(cached_face_detections, crime_db, alerted_identities)

#             # ANPR plate localized updates
#             plate_results = plate_detector(clean_frame_copy, conf=0.01, verbose=False)[0]
#             cached_plate_data = []
            
#             for box in plate_results.boxes:
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 plate_crop = clean_frame_copy[y1:y2, x1:x2]
                
#                 if plate_crop.size > 0:
#                     gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#                     ocr_results = ocr_reader.readtext(gray_plate)
                    
#                     if ocr_results:
#                         ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
#                         plate_text = "".join([r[1].replace(" ", "").upper() for r in ocr_results])
#                         cached_plate_data.append(((x1, y1, x2, y2), plate_text))

#         # 2. Render Weapon Trackers on every frame from active cache
#         for weapon in cached_weapon_data:
#             bbox = weapon.get("bbox")
#             if bbox:
#                 x1, y1, x2, y2 = bbox
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                 cv2.putText(frame, f"CRITICAL: {weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # 3. Render Face Trackers on every frame from active cache
#         for face in cached_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             clean_name = face.get("matched_name")
#             box_color = (0, 0, 255) if clean_name and crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1 else (0, 255, 0)
#             if clean_name is None: 
#                 box_color = (0, 255, 255)
#             label = clean_name if clean_name else f"Unknown ({face.get('best_match_name', 'Target')})"
#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         # 4. Render Vehicle Plate Trackers on every frame from active cache
#         for bbox_coords, plate_text in cached_plate_data:
#             x1, y1, x2, y2 = bbox_coords
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"VEHICLE PLATE: {plate_text}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Live Surveillance Tracker', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     vs.stop()
#     out.release()
#     cv2.destroyAllWindows()
#     print("[INFO] Live tracking closed down successfully.")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\gun_car_merge.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     ANPR_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\ocr_detection\ocr_all_models\best (13).pt"
    
#     run_live_tracking_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)












# # edit:













# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound
# import easyocr
# import time
# from ultralytics import YOLO

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     return {}

# def trigger_audio_alarm():
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)
#     threading.Thread(target=beep_sequence, daemon=True).start()

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     for face in face_data:
#         matched_name = face.get("matched_name")
#         face_detected = face.get("face_detected", False)
        
#         if matched_name is None and face_detected:
#             unknown_id = f"unknown_{face.get('best_match_name', 'stranger')}"
#             if unknown_id not in alerted_identities:
#                 trigger_audio_alarm()
#                 alerted_identities.add(unknown_id)
#         elif matched_name in crime_db and matched_name not in alerted_identities:
#             trigger_audio_alarm()
#             alerted_identities.add(matched_name)

# def run_live_tracking_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
#     if not os.path.exists(video_path):
#         print(f"[ERROR] Video file path not found: {video_path}")
#         return

#     crime_db = load_crime_database()
#     alerted_identities = set()

#     print("[INFO] Initializing Core Models...")
#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     plate_detector = YOLO(anpr_model_path)
#     ocr_reader = easyocr.Reader(['en'], gpu=False) 

#     # CHANGED: Standard blocking video reader for full processing visibility
#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"[ERROR] Unable to open video file: {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (native_width, native_height))

#     MAX_WIDTH, MAX_HEIGHT = 1280, 720
#     aspect = native_width / native_height
#     dw, dh = native_width, native_height
#     if dh > MAX_HEIGHT:
#         dh = MAX_HEIGHT
#         dw = int(dh * aspect)
#     if dw > MAX_WIDTH:
#         dw = MAX_WIDTH
#         dh = int(dw / aspect)

#     cv2.namedWindow('Drishti Kavach Live Surveillance Tracker', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Live Surveillance Tracker', dw, dh)

#     print("\n[SYSTEM ACTIVE] Live tracking window open. Press 'q' to terminate stream.")

#     frame_count = 0
#     INFERENCE_INTERVAL = 3  # Models run every 3 frames to boost performance
    
#     cached_weapon_data = []
#     cached_face_detections = []
#     cached_plate_data = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret or frame is None:
#             break

#         frame_count += 1
#         clean_frame_copy = frame.copy()

#         # Update inferences at specified intervals
#         if frame_count % INFERENCE_INTERVAL == 1:
#             _, cached_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#             cached_face_detections = run_security_check_on_frame(frame)
#             process_security_alerts(cached_face_detections, crime_db, alerted_identities)

#             plate_results = plate_detector(clean_frame_copy, conf=0.01, verbose=False)[0]
#             cached_plate_data = []
            
#             for box in plate_results.boxes:
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 plate_crop = clean_frame_copy[y1:y2, x1:x2]
                
#                 if plate_crop.size > 0:
#                     gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#                     ocr_results = ocr_reader.readtext(gray_plate)
                    
#                     if ocr_results:
#                         ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
#                         plate_text = "".join([r[1].replace(" ", "").upper() for r in ocr_results])
#                         cached_plate_data.append(((x1, y1, x2, y2), plate_text))

#         # Render tracking outputs using active cached coordinates
#         for weapon in cached_weapon_data:
#             bbox = weapon.get("bbox")
#             if bbox:
#                 x1, y1, x2, y2 = bbox
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                 cv2.putText(frame, f"CRITICAL: {weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         for face in cached_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             clean_name = face.get("matched_name")
#             box_color = (0, 0, 255) if clean_name and crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1 else (0, 255, 0)
#             if clean_name is None: 
#                 box_color = (0, 255, 255)
#             label = clean_name if clean_name else f"Unknown ({face.get('best_match_name', 'Target')})"
#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         for bbox_coords, plate_text in cached_plate_data:
#             x1, y1, x2, y2 = bbox_coords
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"VEHICLE PLATE: {plate_text}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Live Surveillance Tracker', frame)

#         # Use waitKey(1) to refresh the GUI window without adding latency
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print("[INFO] Live tracking closed down successfully.")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\gun_car_merge.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     ANPR_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\ocr_detection\ocr_all_models\best (13).pt"
    
#     run_live_tracking_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)




# edit :












# import cv2
# import os
# import sys
# import pandas as pd
# import threading
# import winsound
# import easyocr
# import time
# from ultralytics import YOLO

# PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# if PROJECT_ROOT not in sys.path:
#     sys.path.insert(0, PROJECT_ROOT)

# from weapon_detection.main import initialize_weapon_model, detect_weapons
# from face_recognition.app import run_security_check_on_frame

# CSV_DB_PATH = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\face_recognition\crime_database.csv"

# def load_crime_database():
#     if os.path.exists(CSV_DB_PATH):
#         print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
#         df = pd.read_csv(CSV_DB_PATH)
#         return df.set_index("identity_name").to_dict(orient="index")
#     return {}

# def trigger_audio_alarm():
#     def beep_sequence():
#         for _ in range(3):
#             winsound.Beep(2500, 150)
#     threading.Thread(target=beep_sequence, daemon=True).start()

# def process_security_alerts(face_data, crime_db, alerted_identities):
#     for face in face_data:
#         matched_name = face.get("matched_name")
#         face_detected = face.get("face_detected", False)
        
#         if matched_name is None and face_detected:
#             unknown_id = f"unknown_{face.get('best_match_name', 'stranger')}"
#             if unknown_id not in alerted_identities:
#                 trigger_audio_alarm()
#                 alerted_identities.add(unknown_id)
#         elif matched_name in crime_db and matched_name not in alerted_identities:
#             trigger_audio_alarm()
#             alerted_identities.add(matched_name)

# def run_live_tracking_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
#     if not os.path.exists(video_path):
#         print(f"[ERROR] Video file not found on disk at: {video_path}")
#         return

#     crime_db = load_crime_database()
#     alerted_identities = set()

#     print("[INFO] Initializing Core Models...")
#     weapon_detector = initialize_weapon_model(weapon_model_path)
#     plate_detector = YOLO(anpr_model_path)
#     ocr_reader = easyocr.Reader(['en'], gpu=False) 

#     cap = cv2.VideoCapture(video_path)
#     if not cap.isOpened():
#         print(f"[ERROR] OpenCV cannot decode or open the video file: {video_path}")
#         return

#     native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     video_fps = int(cap.get(cv2.CAP_PROP_FPS))
#     fps = video_fps if video_fps > 0 else 30

#     out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (native_width, native_height))

#     MAX_WIDTH, MAX_HEIGHT = 1280, 720
#     aspect = native_width / native_height
#     dw, dh = native_width, native_height
#     if dh > MAX_HEIGHT:
#         dh = MAX_HEIGHT
#         dw = int(dh * aspect)
#     if dw > MAX_WIDTH:
#         dw = MAX_WIDTH
#         dh = int(dw / aspect)

#     cv2.namedWindow('Drishti Kavach Live Surveillance Tracker', cv2.WINDOW_NORMAL)
#     cv2.resizeWindow('Drishti Kavach Live Surveillance Tracker', dw, dh)

#     print("\n[SYSTEM ACTIVE] Live tracking window open. Press 'q' to terminate stream.")

#     frame_count = 0
#     # Set to 6 to process 1 frame, then skip the next 5 frames
#     INFERENCE_INTERVAL = 6  
    
#     cached_weapon_data = []
#     cached_face_detections = []
#     cached_plate_data = []

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret or frame is None:
#             break

#         frame_count += 1
#         clean_frame_copy = frame.copy()

#         # Run heavy inferences only when frame_count is 1, 7, 13, 19, etc.
#         if frame_count % INFERENCE_INTERVAL == 1:
#             _, cached_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
#             cached_face_detections = run_security_check_on_frame(frame)
#             process_security_alerts(cached_face_detections, crime_db, alerted_identities)

#             plate_results = plate_detector(clean_frame_copy, conf=0.01, verbose=False)[0]
#             cached_plate_data = []
            
#             for box in plate_results.boxes:
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 plate_crop = clean_frame_copy[y1:y2, x1:x2]
                
#                 if plate_crop.size > 0:
#                     gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
#                     ocr_results = ocr_reader.readtext(gray_plate)
                    
#                     if ocr_results:
#                         ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
#                         plate_text = "".join([r[1].replace(" ", "").upper() for r in ocr_results])
#                         cached_plate_data.append(((x1, y1, x2, y2), plate_text))

#         # Render weapons using active cached coordinates
#         for weapon in cached_weapon_data:
#             bbox = weapon.get("bbox")
#             if bbox:
#                 x1, y1, x2, y2 = bbox
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
#                 cv2.putText(frame, f"CRITICAL: {weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#         # Render faces using active cached coordinates
#         for face in cached_face_detections:
#             x1, y1, x2, y2 = face["bbox"]
#             clean_name = face.get("matched_name")
#             box_color = (0, 0, 255) if clean_name and crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1 else (0, 255, 0)
#             if clean_name is None: 
#                 box_color = (0, 255, 255)
#             label = clean_name if clean_name else f"Unknown ({face.get('best_match_name', 'Target')})"
#             cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
#             cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

#         # Render plates using active cached coordinates
#         for bbox_coords, plate_text in cached_plate_data:
#             x1, y1, x2, y2 = bbox_coords
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"VEHICLE PLATE: {plate_text}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         out.write(frame)
#         cv2.imshow('Drishti Kavach Live Surveillance Tracker', frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     out.release()
#     cv2.destroyAllWindows()
#     print("[INFO] Live tracking closed down successfully.")

# if __name__ == "__main__":
#     VIDEO_INPUT = r"C:\Users\bss10\Downloads\gun_car_merge.mp4"
#     VIDEO_OUTPUT = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\processed_video.mp4"
#     WEAPON_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\weapon_detection\best.pt"
#     ANPR_MODEL = r"C:\Users\bss10\Desktop\drishti\drishti_kavach\ocr_detection\ocr_all_models\best (13).pt"
    
#     run_live_tracking_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)













# edit









import cv2
import os
import sys
import pandas as pd
import threading
import winsound
import easyocr
import time
from ultralytics import YOLO

# Dynamic Pathing (Fixes Hardcoded Path Crash)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from weapon_detection.main import initialize_weapon_model, detect_weapons
from face_recognition.app import run_security_check_on_frame

CSV_DB_PATH = os.path.join(PROJECT_ROOT, "face_recognition", "crime_database.csv")

def load_crime_database():
    """Loads and sanitizes the CSV database."""
    if os.path.exists(CSV_DB_PATH):
        print(f"[INFO] Loading crime database records from {CSV_DB_PATH}...")
        df = pd.read_csv(CSV_DB_PATH)
        
        # Strip invisible whitespaces to prevent failed lookups
        df['identity_name'] = df['identity_name'].astype(str).str.strip()
        return df.set_index("identity_name").to_dict(orient="index")
    print(f"[WARNING] Database not found at {CSV_DB_PATH}")
    return {}

# Audio Alarm Cooldown System (Fixes Audio Thread Spamming)
ALARM_STATE = {"last_trigger_time": 0.0}
ALARM_COOLDOWN_SECONDS = 4.0 

def trigger_audio_alarm():
    """Fires the alarm only if the cooldown period has passed."""
    current_time = time.time()
    if current_time - ALARM_STATE["last_trigger_time"] >= ALARM_COOLDOWN_SECONDS:
        ALARM_STATE["last_trigger_time"] = current_time
        def beep_sequence():
            for _ in range(3):
                winsound.Beep(2500, 150)
        threading.Thread(target=beep_sequence, daemon=True).start()

def process_security_alerts(face_data, crime_db, alerted_identities):
    for face in face_data:
        matched_name = face.get("matched_name")
        face_detected = face.get("face_detected", False)
        
        if matched_name is None and face_detected:
            unknown_id = f"unknown_{face.get('best_match_name', 'stranger')}"
            if unknown_id not in alerted_identities:
                print(f"[ALERT] Unknown subject detected. Closest match: {face.get('best_match_name')}")
                trigger_audio_alarm()
                alerted_identities.add(unknown_id)
        elif matched_name in crime_db and matched_name not in alerted_identities:
            print(f"[ALERT] Database match found: {matched_name}")
            trigger_audio_alarm()
            alerted_identities.add(matched_name)

def run_live_tracking_pipeline(video_path, output_path, weapon_model_path, anpr_model_path):
    if not os.path.exists(video_path):
        print(f"[ERROR] Video file not found on disk at: {video_path}")
        return

    crime_db = load_crime_database()
    alerted_identities = set()

    print("[INFO] Initializing Core Models...")
    weapon_detector = initialize_weapon_model(weapon_model_path)
    plate_detector = YOLO(anpr_model_path)
    ocr_reader = easyocr.Reader(['en'], gpu=False) 

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[ERROR] OpenCV cannot decode or open the video file: {video_path}")
        return

    native_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    native_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    video_fps = int(cap.get(cv2.CAP_PROP_FPS))
    fps = video_fps if video_fps > 0 else 30

    out = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (native_width, native_height))

    MAX_WIDTH, MAX_HEIGHT = 1280, 720
    aspect = native_width / native_height
    dw, dh = native_width, native_height
    if dh > MAX_HEIGHT:
        dh = MAX_HEIGHT
        dw = int(dh * aspect)
    if dw > MAX_WIDTH:
        dw = MAX_WIDTH
        dh = int(dw / aspect)

    cv2.namedWindow('Drishti Kavach Live Surveillance Tracker', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Drishti Kavach Live Surveillance Tracker', dw, dh)

    print("\n[SYSTEM ACTIVE] Live tracking window open. Press 'q' to terminate stream.")

    frame_count = 0
    INFERENCE_INTERVAL = 6  
    
    cached_weapon_data = []
    cached_face_detections = []
    cached_plate_data = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret or frame is None:
            break

        frame_count += 1
        clean_frame_copy = frame.copy()

        if frame_count % INFERENCE_INTERVAL == 1:
            # 1. Weapon Detection
            _, cached_weapon_data = detect_weapons(clean_frame_copy, weapon_detector)
            
            # Weapon Alarm Logic (Fixes Missing Trigger)
            if len(cached_weapon_data) > 0:
                trigger_audio_alarm()

            # 2. Face Recognition
            cached_face_detections = run_security_check_on_frame(frame)
            process_security_alerts(cached_face_detections, crime_db, alerted_identities)

            # 3. ANPR Processing (Fixes CPU Thrashing with 0.25 confidence threshold)
            plate_results = plate_detector(clean_frame_copy, conf=0.25, verbose=False)[0]
            cached_plate_data = []
            
            for box in plate_results.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                plate_crop = clean_frame_copy[y1:y2, x1:x2]
                
                if plate_crop.size > 0:
                    gray_plate = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
                    ocr_results = ocr_reader.readtext(gray_plate)
                    
                    if ocr_results:
                        ocr_results.sort(key=lambda x: (round(x[0][0][1] / 15) * 15, x[0][0][0]))
                        plate_text = "".join([r[1].replace(" ", "").upper() for r in ocr_results])
                        cached_plate_data.append(((x1, y1, x2, y2), plate_text))

        # Render Overlays
        for weapon in cached_weapon_data:
            bbox = weapon.get("bbox")
            if bbox:
                x1, y1, x2, y2 = bbox
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                cv2.putText(frame, f"CRITICAL: {weapon['class_name']}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        for face in cached_face_detections:
            x1, y1, x2, y2 = face["bbox"]
            clean_name = face.get("matched_name")
            box_color = (0, 0, 255) if clean_name and crime_db.get(clean_name, {}).get("has_active_warrant", 0) == 1 else (0, 255, 0)
            if clean_name is None: 
                box_color = (0, 255, 255)
            label = clean_name if clean_name else f"Unknown ({face.get('best_match_name', 'Target')})"
            cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

        for bbox_coords, plate_text in cached_plate_data:
            x1, y1, x2, y2 = bbox_coords
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"VEHICLE PLATE: {plate_text}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        out.write(frame)
        cv2.imshow('Drishti Kavach Live Surveillance Tracker', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    out.release()
    cv2.destroyAllWindows()
    print("[INFO] Live tracking closed down successfully.")

if __name__ == "__main__":
    # Dynamic Configuration Block
    VIDEO_INPUT = os.path.join(PROJECT_ROOT, "video_input", "test", "gun_car_merge.mp4")
    VIDEO_OUTPUT = os.path.join(PROJECT_ROOT, "processed_video.mp4")
    WEAPON_MODEL = os.path.join(PROJECT_ROOT, "weapon_detection", "best.pt")
    ANPR_MODEL = os.path.join(PROJECT_ROOT, "ocr_detection", "ocr_all_models", "best (13).pt")
    
    # Optional override if you still want to use absolute paths while testing:
    VIDEO_INPUT = r"C:\Users\bss10\Downloads\gun_car_merge.mp4"
    
    run_live_tracking_pipeline(VIDEO_INPUT, VIDEO_OUTPUT, WEAPON_MODEL, ANPR_MODEL)