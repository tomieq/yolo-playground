import cv2
import time

rtsp_url = "rtsp://admin:admin@10.122.67.245:554/1/h264major"

def open_capture():
    cap = cv2.VideoCapture(rtsp_url)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap

cap = open_capture()

while True:
    if not cap.isOpened():
        print("No connection, trying to reconnect")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    ret, frame = cap.read()

    if not ret:
        print("Lost frame – reconnect...")
        cap.release()
        time.sleep(2)
        cap = open_capture()
        continue

    cv2.imshow("RTSP", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
