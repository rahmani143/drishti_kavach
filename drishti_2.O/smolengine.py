import os
# CHANGE: Imported AutoModelForPreTraining instead of the deprecated AutoModelForVision2Seq
from transformers import AutoProcessor, AutoModelForPreTraining

# Define a local folder path within your repository structure
LOCAL_MODEL_DIR = "./model_weights/SmolVLM-500M-Instruct"

print("Downloading weights for offline use...")
# Pulling assets safely into the active environment's temporary system cache first
processor = AutoProcessor.from_pretrained("HuggingFaceTB/SmolVLM-500M-Instruct")

# CHANGE: Using the modern unified multi-modal model factory class
model = AutoModelForPreTraining.from_pretrained("HuggingFaceTB/SmolVLM-500M-Instruct")

print(f"Downloading complete. Exporting assets permanently to disk storage...")
# Ensure the destination directories exist before saving
os.makedirs(LOCAL_MODEL_DIR, exist_ok=True)

# Save configuration maps and weights directly to your project subfolder
processor.save_pretrained(LOCAL_MODEL_DIR)
model.save_pretrained(LOCAL_MODEL_DIR)

print("=" * 70)
print(f"Success! Model files saved to: {os.path.abspath(LOCAL_MODEL_DIR)}")
print("Drishti Kavach can now utilize this vision engine completely offline.")
print("=" * 70)