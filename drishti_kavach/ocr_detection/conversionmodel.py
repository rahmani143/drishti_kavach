from pathlib import Path

from ultralytics import YOLO

# 1. Load your custom PyTorch model
model = YOLO(Path(__file__).resolve().parent / "yolov8n.pt") # Change to yolov8m.pt for your plate model

# 2. Export the model to ONNX format
# We use dynamic=True so it can handle different image resolutions if needed
model.export(format="onnx", dynamic=True)