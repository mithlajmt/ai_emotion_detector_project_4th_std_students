import cv2
import time
from app.detector import EmotionDetector
from app.ui import draw_bounding_box, draw_text, draw_fps, draw_info
from app.utils import get_color_for_emotion

def run():
    print("Starting Emotion Recognition App...")
    
    # Open the default webcam (index 0)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open the webcam.")
        return

    # Initialize the Emotion Detector (which starts the background AI thread)
    detector = EmotionDetector()
    
    # Variables for FPS calculation
    prev_time = time.time()
    
    print("Webcam started successfully! Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame from webcam.")
            break
            
        # Optional: Mirror the frame so it feels like looking in a mirror
        frame = cv2.flip(frame, 1)
        
        # Calculate FPS
        current_time = time.time()
        fps = int(1 / (max(current_time - prev_time, 0.001))) # prevent div by zero
        prev_time = current_time
        
        # 1. Send the latest frame to DeepFace background thread for AI analysis
        detector.set_frame(frame)
        
        # 2. Detect face bounding boxes synchronously (fast Haar Cascades)
        faces = detector.get_faces(frame)
        
        # 3. Get the latest asynchronously calculated emotion result
        emotion = detector.get_latest_emotion() or "neutral"
        color = get_color_for_emotion(emotion)
        
        # Draw bounding boxes and text for every detected face
        for (x, y, w, h) in faces:
            draw_bounding_box(frame, x, y, w, h, color)
            draw_text(frame, emotion.capitalize(), x, y, color)
            
        # Draw UI overlays
        draw_fps(frame, fps)
        draw_info(frame, "Press 'q' to Quit | DeepFace AI running in background")
        
        # Display the resulting video frame
        cv2.imshow("Live Emotion Recognition Expo", frame)
        
        # Wait for 1 millisecond, and check if the user pressed 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    # Clean up gracefully
    print("Shutting down...")
    detector.stop()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run()
