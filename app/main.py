import cv2
import time
from app.detector import EmotionDetector, CentroidTracker
from app.ui import draw_bounding_box, draw_text, draw_expo_dashboard
from app.utils import get_color_for_emotion

def run():
    print("Starting Emotion Recognition App...")
    
    cap = cv2.VideoCapture(0)
    
    # Request HD 16:9 resolution from the webcam for true fullscreen
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    if not cap.isOpened():
        print("Error: Could not open the webcam.")
        return

    # Initialize the Emotion Detector (starts AI thread)
    detector = EmotionDetector()
    tracker = CentroidTracker(max_disappeared=5)
    
    prev_time = time.time()
    
    print("Webcam started successfully! Press 'q' to quit.")
    
    # Initialize the window in true borderless fullscreen
    cv2.namedWindow("Live Emotion Recognition Expo", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("Live Emotion Recognition Expo", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame from webcam.")
            break
            
        frame = cv2.flip(frame, 1)
        
        current_time = time.time()
        fps = int(1 / (max(current_time - prev_time, 0.001)))
        prev_time = current_time
        
        # 1. Detect face bounding boxes (Fast YuNet!)
        faces = detector.get_faces(frame)
        
        # 2. Update tracking
        rect_to_id = tracker.update(faces)
        
        # 3. Create mapping of id to rect for DeepFace thread
        mapped_faces = {obj_id: rect for rect, obj_id in rect_to_id.items()}
        
        # 4. Pass the mapped faces & frame to DeepFace AI thread
        detector.set_frame(frame, mapped_faces)
        
        # 5. Get latest asynchronous results {obj_id: "emotion"}
        emotions_map = detector.get_latest_emotions()
        
        # Draw for every detected face
        for rect in faces:
            x, y, w, h = rect
            obj_id = rect_to_id.get(rect, None)
            
            emotion = "neutral"
            if obj_id is not None and obj_id in emotions_map:
                emotion = emotions_map[obj_id]
                
            color = get_color_for_emotion(emotion)
            
            draw_bounding_box(frame, x, y, w, h, color)
            # Add simple ID tag for demo wow-factor/tracking transparency
            label = f"ID:{obj_id} {emotion.capitalize()}" if obj_id is not None else emotion.capitalize()
            draw_text(frame, label, x, y, color)
            
        draw_expo_dashboard(frame, fps)
        
        cv2.imshow("Live Emotion Recognition Expo", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    print("Shutting down...")
    detector.stop()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run()
