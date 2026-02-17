import cv2
import time


# RTSP_URL = "rtsp://admin:admin@192.168.88.133:554/live/0/MAIN"
# RTSP_URL = "rtsp://admin:kamerka@192.168.88.131:554/channel1"
RTSP_URL = "rtsp://admin:admin@192.168.88.122:554/main"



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


    cv2.imshow("CAM preview", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    
    

cap.release()
cv2.destroyAllWindows()
