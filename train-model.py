from ultralytics import YOLO

def train():
    # wybierz model bazowy (lekki, dobry na mały dataset)
    model = YOLO("yolo12n.pt")  # możesz też użyć yolo8n.pt

    model.train(
        data="/Users/tomaskuc/tmp/licenceTrainingData/dataset/data.yaml",  # ścieżka do data.yaml
        epochs=100,                # przy 100 obrazach to rozsądne minimum
        imgsz=640,
        batch=8,                   # zmniejsz jeśli brakuje RAM/VRAM
        workers=4,
        device="cpu",              # lub "0" jeśli masz GPU
        patience=20,               # early stopping
        pretrained=True,
        optimizer="AdamW",
        lr0=0.001,
        verbose=True
    )

if __name__ == "__main__":
    train()
