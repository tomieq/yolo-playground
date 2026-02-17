import cv2
import time
from ultralytics import YOLO

# RTSP_URL = "rtsp://admin:admin@10.122.67.245:554/1/h264major"
RTSP_URL = "rtsp://admin:admin@192.168.88.122:554/1/h264major"

# Załaduj model
model = YOLO("yolo26n.pt")

def open_capture():
    cap = cv2.VideoCapture(RTSP_URL)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()

while True:
    if not cap.isOpened():
        print("Reconnect (kamera offline)...")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    ret, frame = cap.read()
    if not ret:
        print("Brak klatki – reconnect")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    # --- YOLO inference ---
    results = model(frame, conf=0.4, verbose=False, imgsz=640)

    for r in results:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]

            # if label != "car":
                # continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"{label} {conf:.2f}",
                (x1, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2,
            )

    cv2.imshow("RTSP + YOLO car detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
