import cv2
import os
from ultralytics import YOLO

# ---- konfiguracja ----
MODEL_PATH = "yolo26n.pt"
#MODEL_PATH = "./runs/detect/train4/weights/best.pt"
# IMAGES_DIR = "/Users/tomaskuc/tmp/archive/2025-12-18"
IMAGES_DIR = "/Users/tomaskuc/tmp/licenceTrainingData/manualValidation"
CONF_THRESHOLD = 0.25
WINDOW_NAME = "YOLO manual verification"

SUPPORTED_EXT = (".jpg", ".jpeg", ".png", ".bmp")

KEY_PREV = ord("a")
KEY_NEXT = ord("s")
KEY_ESC = 27

def main():
    model = YOLO(MODEL_PATH)

    image_files = sorted(
        f for f in os.listdir(IMAGES_DIR)
        if f.lower().endswith(SUPPORTED_EXT)
    )

    if not image_files:
        raise RuntimeError("Brak obrazów w katalogu")

    idx = 0
    total = len(image_files)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

    while True:
        image_path = os.path.join(IMAGES_DIR, image_files[idx])
        image = cv2.imread(image_path)

        if image is None:
            print(f"Pominięto: {image_path}")
            idx = min(idx + 1, total - 1)
            continue

        # Inferencja
        result = model(image, conf=CONF_THRESHOLD)[0]

        # Rysowanie ramek
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            cls_name = model.names[cls_id]

            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"{cls_name} {conf:.2f}"
            cv2.putText(
                image,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        # UI overlay
        ui = f"[{idx + 1}/{total}]  A: prev | S: next | ESC/Q: quit"
        cv2.putText(
            image,
            ui,
            (10, image.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.imshow(WINDOW_NAME, image)

        key = cv2.waitKey(0) & 0xFF

        if key == KEY_ESC or key == ord("q"):
            break
        elif key == KEY_NEXT:
            idx = min(idx + 1, total - 1)
        elif key == KEY_PREV:
            idx = max(idx - 1, 0)

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
