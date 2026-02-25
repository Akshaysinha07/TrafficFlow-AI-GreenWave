from fastapi import FastAPI
from ultralytics import YOLO
import cv2
import os

app = FastAPI(title="TrafficFlow Vision API", version="1.0")
model = YOLO("yolov8n.pt") 

# Point to the video file in the data folder
video_path = os.path.join("..", "data", "traffic.mp4")
cap = cv2.VideoCapture(video_path)

@app.get("/")
def home():
    return {"message": "Vision API is running. Go to /docs to test it."}

@app.get("/get_traffic_count")
def get_traffic_count():
    global cap
    success, frame = cap.read()
    
    if not success:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        success, frame = cap.read()
        
    results = model(frame, classes=[2, 5, 7], verbose=False)
    vehicle_count = len(results[0].boxes)
    
    status = "High Congestion" if vehicle_count > 15 else "Moderate" if vehicle_count > 7 else "Clear"
        
    return {
        "intersection": "Main_Street_Cam",
        "timestamp": "Live",
        "vehicle_count": vehicle_count,
        "status": status
    }