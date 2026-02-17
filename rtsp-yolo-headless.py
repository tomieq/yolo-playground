import cv2
import time
from ultralytics import YOLO

RTSP_URL = "rtsp://admin:admin@10.122.67.245:554/1/h264major"

model = YOLO("yolo12n.pt")

def open_capture():
    cap = cv2.VideoCapture(RTSP_URL)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()

last_log = time.time()
frame_count = 0

while True:
    if not cap.isOpened():
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    ret, frame = cap.read()
    if not ret:
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    # YOLO inference
    results = model(frame, conf=0.4, imgsz=640, verbose=False)

    # (opcjonalnie) tylko filtr – bez rysowania
    car_count = 0
    for r in results:
        for box in r.boxes:
            if model.names[int(box.cls[0])] == "car":
                car_count += 1

    frame_count += 1

    # log FPS co 5 sekund
    if time.time() - last_log >= 5:
        fps = frame_count / (time.time() - last_log)
        print(f"FPS ≈ {fps:.1f}")
        frame_count = 0
        last_log = time.time()
