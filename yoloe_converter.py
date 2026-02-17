from ultralytics import YOLOE

model = YOLOE("yoloe-11s-seg.pt")

names = ["car", "tiger"]
model.set_classes(names, model.get_text_pe(names))

model.export(format="ncnn", imgsz=640)
# model.export(format="onnx", imgsz=640)
