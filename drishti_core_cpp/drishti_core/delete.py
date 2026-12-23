from ultralytics import YOLO

# Load your PyTorch model
model = YOLO("weapon_detection/best.pt")

# Export to ONNX with opset=17
model.export(format="onnx", opset=17)