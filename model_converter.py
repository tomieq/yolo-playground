from ultralytics import YOLO

model = YOLO("yolo12n.pt")

# model.export(format="onnx", imgsz=640) # not working on mac, error
model.export(format="ncnn", imgsz=640)