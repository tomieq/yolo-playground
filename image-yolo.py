import cv2
from ultralytics import YOLO

# ---- konfiguracja ----
MODEL_PATH = "./runs/detect/train3/weights/best.pt"
IMAGE_PATH = "/Users/tomaskuc/tmp/archive/2025-12-18/09-51-31.jpg"
# IMAGE_PATH = "/Users/tomaskuc/tmp/lic3.png"
CONF_THRESHOLD = 0.25
WINDOW_NAME = "YOLO detection"

def main():
    # Załaduj model
    model = YOLO(MODEL_PATH)

    # Wczytaj obraz
    image = cv2.imread(IMAGE_PATH)
    if image is None:
        raise FileNotFoundError(f"Nie można wczytać obrazu: {IMAGE_PATH}")

    # Inferencja
    results = model(image, conf=CONF_THRESHOLD)

    # Pobierz wynik dla pierwszego obrazu
    result = results[0]

    # Iteracja po wykryciach
    for box in result.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        confidence = float(box.conf[0])
        class_id = int(box.cls[0])
        class_name = model.names[class_id]

        # Rysuj ramkę
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # Opis
        label = f"{class_name} {confidence:.2f}"
        cv2.putText(
            image,
            label,
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    # Wyświetlenie UI
    cv2.imshow(WINDOW_NAME, image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
