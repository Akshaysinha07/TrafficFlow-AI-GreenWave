from ultralytics import YOLO
import cv2
import os

model = YOLO("yolov8n.pt")
video_path = os.path.join("..", "data", "traffic.mp4")
cap = cv2.VideoCapture(video_path)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break
        
    results = model(frame, classes=[2, 5, 7])
    annotated_frame = results[0].plot()
    
    cv2.imshow("Live Traffic AI", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()