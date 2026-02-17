from ultralytics import YOLO

MODEL_PATH = "yolo26n.pt"
model = YOLO(MODEL_PATH)
print(model.names)