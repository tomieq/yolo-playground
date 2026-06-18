import cv2
import time

RTSP_URL = "rtsp://admin:admin@192.168.88.133:554/live/0/MAIN"
OUTPUT_FILE = "output.mp4"


def open_capture():
    cap = cv2.VideoCapture(RTSP_URL)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()

# Get frame width and height for VideoWriter
ret, frame = cap.read()
if not ret:
    print("Failed to get frame from stream.")
    cap.release()
    exit(1)
height, width = frame.shape[:2]

# Define codec and create VideoWriter object
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(OUTPUT_FILE, fourcc, 20.0, (width, height))

start_time = time.time()

while True:
    if not cap.isOpened():
        print("Reconnect (kamera offline)...")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    ret, frame = cap.read()
    if not ret:
        print("Brak klatki 11 reconnect")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    # Write frame to file
    out.write(frame)

    height, width = frame.shape[:2]
    resolution_text = f"{width}x{height}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    font_thickness = 2
    text_size, _ = cv2.getTextSize(resolution_text, font, font_scale, font_thickness)
    text_w, text_h = text_size

    text_x = 10
    text_y = height - 10

    cv2.putText(frame, resolution_text, (text_x, text_y), font, font_scale, (0, 255, 0), font_thickness)

    cv2.imshow("CAM preview", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

    # Stop after 60 seconds
    if time.time() - start_time > 60:
        print("Finished recording after 60 seconds.")
        break

cap.release()
out.release()
cv2.destroyAllWindows()
