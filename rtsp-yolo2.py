import cv2
import time
from ultralytics import YOLO

import threading
import queue

MODEL_PATH = "yolo26n.pt"
# MODEL_PATH = "yolo12n.pt"
#MODEL_PATH = "./runs/detect/train3/weights/best.pt"
# RTSP_URL = "rtsp://admin:admin@10.122.67.245:554/1/h264major"
RTSP_URL = "rtsp://admin:kamerka@192.168.88.123:554/11"

# Załaduj model
model = YOLO(MODEL_PATH) # 20fps 173%CPU
# model = YOLO("yolo12n.onnx", task='detect')
# model = YOLO("yolo12n_ncnn_model", task='detect') # 50fps 900%CPU


frame_queue = queue.Queue(maxsize=1)

def open_capture():
    cap = cv2.VideoCapture(RTSP_URL)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()



def rtsp_reader(cap):
    # FRAME_CAPTURE = 2
    # frame_id = 0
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

        # frame_id += 1

        # if frame_id % FRAME_CAPTURE == 0:
        if frame_queue.full():
            frame_queue.get_nowait()

        frame_queue.put(frame)

threading.Thread(target=rtsp_reader, args=(cap,), daemon=True).start()

fps_counter = 0
fps_start = time.time()
fps = 0

while True:
    frame = frame_queue.get()

    results = model.predict(frame,
                            # classes = [15]
                            )
    annotated_frame = results[0].plot(boxes=True, masks=False)
    inference_time = results[0].speed["inference"]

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

cap.release()
cv2.destroyAllWindows()
