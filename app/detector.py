import cv2
from deepface import DeepFace
import threading
import time
import collections

class EmotionDetector:
    """
    Handles face detection synchronously (fast) and emotion detection 
    asynchronously (slower) so the webcam feed does not freeze.
    """
    def __init__(self):
        self._current_frame = None
        self._latest_result = None
        self._running = True
        self._lock = threading.Lock()
        
        # Keep track of recent emotions to prevent rapid flickering
        self._emotion_history = collections.deque(maxlen=7)
        
        # Start a background thread to process frames using DeepFace
        self._thread = threading.Thread(target=self._process_loop, daemon=True)
        self._thread.start()

        # Load OpenCV's standard Haar Cascade for fast, real-time bounding boxes
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)

    def set_frame(self, frame):
        """Pass the latest webcam frame to the detector thread."""
        with self._lock:
            # We no longer drastically shrink the frame to 320x240, 
            # ensuring DeepFace has enough detail to accurately analyze emotions.
            self._current_frame = frame.copy()
            
    def get_faces(self, frame):
        """
        Get fast face bounding boxes using Haar Cascades.
        Returns a list of tuples: (x, y, w, h)
        """
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # detectMultiScale parameters: image, scaleFactor, minNeighbors
        faces = self.face_cascade.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return faces

    def get_latest_emotion(self):
        """Get the most recently detected emotion string."""
        with self._lock:
            return self._latest_result

    def stop(self):
        """Stop the background processing thread gracefully."""
        self._running = False
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)
        
    def _process_loop(self):
        """Background loop to run heavy DeepFace analysis without lagging the webcam feed."""
        while self._running:
            frame_to_process = None
            with self._lock:
                if self._current_frame is not None:
                    # Make a copy so we don't hold the lock during DeepFace analysis
                    frame_to_process = self._current_frame.copy()
                
            if frame_to_process is not None:
                # 1. Use fast Haar cascades to find the face bounding box first
                faces = self.get_faces(frame_to_process)
                
                if len(faces) > 0:
                    x, y, w, h = faces[0]
                    
                    # Expand bounding box slightly for the emotion model (adding 10% padding)
                    padding_y = int(h * 0.1)
                    padding_x = int(w * 0.1)
                    y1 = max(0, y - padding_y)
                    y2 = min(frame_to_process.shape[0], y + h + padding_y)
                    x1 = max(0, x - padding_x)
                    x2 = min(frame_to_process.shape[1], x + w + padding_x)
                    
                    face_crop = frame_to_process[y1:y2, x1:x2]
                    
                    try:
                        # 2. Use 'skip' backend since we are passing a pre-cropped face
                        result = DeepFace.analyze(
                            img_path=face_crop, 
                            actions=['emotion'],
                            detector_backend='skip',
                            enforce_detection=False,
                            silent=True
                        )
                        
                        # DeepFace can return a list if multiple faces are found
                        if isinstance(result, list) and len(result) > 0:
                            face_data = result[0]
                        else:
                            face_data = result
                            
                        # Check if DeepFace confidently found a face
                        # If empty array or missing keys, default to neutral
                        if isinstance(face_data, dict) and 'dominant_emotion' in face_data:
                            dominant_emotion = face_data.get('dominant_emotion', 'neutral')
                            
                            # Add to history and find the most common recent emotion
                            self._emotion_history.append(dominant_emotion)
                            most_common_emotion = collections.Counter(self._emotion_history).most_common(1)[0][0]
                            
                            with self._lock:
                                self._latest_result = most_common_emotion
                    except Exception as e:
                        # If DeepFace fails, print it so we can debug
                        print(f"DeepFace Exception: {str(e)}")
                        pass
            
            # Small sleep to prevent maxing out CPU needlessly and let other threads run
            time.sleep(0.05)
