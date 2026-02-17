import cv2
import time
from ultralytics import YOLO

import threading
import queue

MODEL_PATH = "yolo26n.pt"
# RTSP_URL = "rtsp://admin:admin@192.168.88.133:554/live/0/MAIN"
RTSP_URL = "rtsp://admin:kamerka@192.168.88.131:554/channel1"
POST_RECORD_SECONDS = 5.0
PREVIEW = True

model = YOLO(MODEL_PATH)


frame_queue = queue.Queue(maxsize=1)

def open_capture():
    cap = cv2.VideoCapture(RTSP_URL)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()

def rtsp_reader(cap):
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
        if frame_queue.full():
            frame_queue.get_nowait()

        frame_queue.put(frame)

threading.Thread(target=rtsp_reader, args=(cap,), daemon=True).start()

writer = None
recording = False
last_detection_time = 0

def start_writer(frame):
    global writer
    h, w, _ = frame.shape
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    filename = time.strftime("event_%Y%m%d_%H%M%S.mp4")
    writer = cv2.VideoWriter(filename, fourcc, 20, (w, h))
    print(f"▶ START nagrywania: {filename}")

def stop_writer():
    global writer
    if writer:
        writer.release()
        writer = None
        print("■ STOP nagrywania")

fps_counter = 0
fps_start = time.time()
fps = 0

while True:
    frame = frame_queue.get()

    results = model.predict(frame,
                            classes = [15])
    if PREVIEW:
        annotated_frame = results[0].plot(boxes=True, masks=False)

        fps_counter += 1
        elapsed = time.time() - fps_start
        if elapsed >= 1.0:
            fps = fps_counter / elapsed
            print(f"YOLO FPS ≈ {fps:.2f}")
            fps_counter = 0
            fps_start = time.time()
        text = f'FPS: {fps:.1f}'

        font = cv2.FONT_HERSHEY_SIMPLEX
        text_x = annotated_frame.shape[1]  - 120 # 10 pixels from the right
        text_y = 20 # 10 pixels from the top

        cv2.putText(annotated_frame, 
                    text, 
                    (text_x, text_y), 
                    font, 
                    0.5, 
                    (255, 255, 255), 
                    2)

        cv2.imshow("RTSP + YOLO car detection", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    detected = False
    for r in results:
        if len(r.boxes) > 0:
            detected = True
            break
    now = time.time()
    recorded_frame = frame # annotated_frame
    # --- LOGIKA NAGRYWANIA ---
    if detected:
        last_detection_time = now
        if not recording:
            # start_writer(frame)
            start_writer(recorded_frame)
            recording = True

    if recording:
        # writer.write(frame)
        writer.write(recorded_frame)

        # sprawdź, czy minęło 5s od ostatniej detekcji
        if now - last_detection_time > POST_RECORD_SECONDS:
            stop_writer()
            recording = False
    
    

cap.release()
cv2.destroyAllWindows()
