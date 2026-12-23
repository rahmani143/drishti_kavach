# import cv2
# import torch
# import time
# from PIL import Image
# from transformers import AutoProcessor, AutoModelForPreTraining

# class HighSpeedCrimeAnalyzer:
#     def __init__(self, model_path="./model_weights/SmolVLM-500M-Instruct"):
#         self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
#         # Load local assets safely from your disk cache
#         self.processor = AutoProcessor.from_pretrained(model_path, local_files_only=True)
#         self.model = AutoModelForPreTraining.from_pretrained(
#             model_path, 
#             local_files_only=True,
#             dtype=torch.float32 
#         ).to(self.device)

#     def generate_crime_incident_report(self, bgr_frame):
#         """Forces a clean, structured schema output instantly on CPU."""
#         rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
#         pil_image = Image.fromarray(rgb_frame)

#         # Prompt structures to enforce maximum density with zero wordy filler text
#         structured_prompt = (
#             "Analyze this security camera frame. Output your response exactly inside this template layout:\n"
#             "CRIME SUMMARY: <What criminal act or suspicious behavior is happening>\n"
#             "SUSPECT DESCRIPTION: <Apparel, hats, color of clothes, masks, physical build>"
#         )

#         messages = [
#             {
#                 "role": "user",
#                 "content": [
#                     {"type": "image"},
#                     {"type": "text", "text": structured_prompt}
#                 ]
#             }
#         ]
        
#         prompt = self.processor.apply_chat_template(messages, add_generation_prompt=True)
#         inputs = self.processor(text=prompt, images=[pil_image], return_tensors="pt").to(self.device)

#         with torch.no_grad():
#             generated_ids = self.model.generate(
#                 **inputs, 
#                 max_new_tokens=80,  # Strict cap keeps CPU inference fast
#                 do_sample=False     # Greedy search prevents hallucination loops
#             )
        
#         generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)
#         return generated_text[0].split("Assistant:")[-1].strip()


# def execute_diagnostic_test(video_path="security_feed.mp4"):
#     # Initialize our offline engine
#     vlm_analyzer = HighSpeedCrimeAnalyzer()
    
#     cap = cv2.VideoCapture(video_path)
#     frame_count = 0
    
#     print("\n" + "="*60)
#     print("LAUNCHING DRISHTI KAVACH LIVE TEST MATRIX")
#     print("="*60)
#     print("Controls: Press 'q' on the video window to abort the test early.\n")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             print("[INFO] Video stream ended or file path invalid.")
#             break

#         frame_count += 1
        
#         # Keep resolution at 480p to conserve memory footprint bounds
#         frame_resized = cv2.resize(frame, (640, 480))

#         # ---------------------------------------------------------
#         # SIMULATING THE DETECTION TRIGGER (Frame 192 - 210 area)
#         # ---------------------------------------------------------
#         # Your previous logs showed the suspect at the counter near frame 192.
#         # We catch frame 192 to run our instant VLM intercept test.
#         if frame_count == 192:
#             print(f"\n[!!! SIMULATED EVENT TRIGGER HITTED AT FRAME {frame_count} !!!]")
            
#             # Draw a bright red alert overlay block on the video screen
#             display_frame = frame_resized.copy()
#             cv2.rectangle(display_frame, (10, 10), (630, 470), (0, 0, 255), 4)
#             cv2.putText(display_frame, "ANALYZING CRIME SCENE...", (30, 50), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
            
#             # Show the visual lock frame immediately so you can see it working
#             cv2.imshow("Drishti Kavach Test Window", display_frame)
#             cv2.waitKey(500)  # Hold frame visually for 500ms
            
#             # Fire the inference processing engine
#             start_time = time.time()
#             incident_report = vlm_analyzer.generate_crime_incident_report(frame_resized)
#             execution_duration = time.time() - start_time
            
#             # Print high-density intelligence data directly to terminal window
#             print("\n" + "🚨 " + "🗣️ " + " SYSTEM ALERT SUMMARY RECEIVER " + "="*30)
#             print(f"Processing Speed Metrics: Data processed on CPU in {execution_duration:.2f} seconds.")
#             print("-" * 65)
#             print(incident_report)
#             print("="*65 + "\n")
            
#             # Stall the execution loop for 5 seconds so you can read the summary text
#             # before the video playback resumes
#             print("[PAUSE] Freezing stream for 5 seconds to analyze terminal alerts...")
#             time.sleep(5.0)

#         # Standard video output monitor pass-through
#         cv2.putText(frame_resized, f"FRAME: {frame_count}", (20, 450), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
#         cv2.imshow("Drishti Kavach Test Window", frame_resized)

#         # Break out smoothly if the operator presses 'q'
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()
#     print("Test Matrix Complete.")

# if __name__ == "__main__":
#     execute_diagnostic_test()


import cv2
import torch
import os
from PIL import Image
from transformers import AutoProcessor, AutoModelForPreTraining

class HighSpeedCrimeAnalyzer:
    def __init__(self, model_path="./model_weights/SmolVLM-500M-Instruct"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Guard against incorrect relative pathing
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Weights folder missing at: {os.path.abspath(model_path)}")
            
        self.processor = AutoProcessor.from_pretrained(model_path, local_files_only=True)
        self.model = AutoModelForPreTraining.from_pretrained(
            model_path, 
            local_files_only=True,
            dtype=torch.float32 
        ).to(self.device)

    def generate_crime_incident_report(self, bgr_frame):
        """Processes the frame matrix and returns sentences describing the actions."""
        rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_frame)

        # Prompt modified to demand clean, continuous narrative sentences
        prompt_instruction = (
            "Describe the actions, criminal behavior, or safety anomalies visible in this surveillance frame. "
            "Write your response in clear, direct sentences. Identify what the person is doing and describe their appearance."
        )

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": prompt_instruction}
                ]
            }
        ]
        
        prompt = self.processor.apply_chat_template(messages, add_generation_prompt=True)
        inputs = self.processor(text=prompt, images=[pil_image], return_tensors="pt").to(self.device)

        with torch.no_grad():
            generated_ids = self.model.generate(
                **inputs, 
                max_new_tokens=80,  
                do_sample=False     
            )
        
        generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)
        return generated_text[0].split("Assistant:")[-1].strip()

if __name__ == "__main__":
    # Validate target video clip presence before starting the engine
    video_file = r"C:\Users\bss10\Desktop\drishti\drishti_2.O\test\Robbery143_x264.mp4"
    if not os.path.exists(video_file):
        print(f"[ERROR] Cannot find video file: {os.path.abspath(video_file)}")
        exit(1)

    analyzer = HighSpeedCrimeAnalyzer()
    cap = cv2.VideoCapture(video_file)
    frame_count = 0

    print("\n" + "="*60)
    print("RUNNING TACTICAL VIDEO ANALYSIS LOOP")
    print("="*60)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        frame_resized = cv2.resize(frame, (640, 480))

        # Check a frame every 3 seconds (assuming 30fps video) to keep processing snappy
        if frame_count % 90 == 0:
            print(f"\n[ANALYZING VIDEO TIMELINE - FRAME {frame_count}]")
            
            # Fire model on the live frame matrix
            description = analyzer.generate_crime_incident_report(frame_resized)
            
            print(f"REPORT: {description}")
            print("-" * 60)

        # Show presentation window
        cv2.imshow("Drishti Live Node Monitor", frame_resized)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("\nAnalysis Complete.")