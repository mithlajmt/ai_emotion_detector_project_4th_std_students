import cv2
from deepface import DeepFace
import threading
import time
import collections
import numpy as np

class CentroidTracker:
    def __init__(self, max_disappeared=5):
        self.next_object_id = 0
        self.objects = collections.OrderedDict()
        self.disappeared = collections.OrderedDict()
        self.max_disappeared = max_disappeared

    def register(self, centroid):
        self.objects[self.next_object_id] = centroid
        self.disappeared[self.next_object_id] = 0
        self.next_object_id += 1
        return self.next_object_id - 1

    def deregister(self, object_id):
        del self.objects[object_id]
        del self.disappeared[object_id]

    def update(self, rects):
        if len(rects) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return {}

        input_centroids = np.zeros((len(rects), 2), dtype="int")
        for (i, (startX, startY, w, h)) in enumerate(rects):
            cX = int(startX + w / 2.0)
            cY = int(startY + h / 2.0)
            input_centroids[i] = (cX, cY)

        if len(self.objects) == 0:
            for i in range(0, len(input_centroids)):
                self.register(input_centroids[i])
        else:
            object_ids = list(self.objects.keys())
            object_centroids = list(self.objects.values())

            D = np.linalg.norm(np.array(object_centroids)[:, np.newaxis] - input_centroids, axis=2)
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]

            used_rows = set()
            used_cols = set()

            for (row, col) in zip(rows, cols):
                if row in used_rows or col in used_cols:
                    continue
                if D[row, col] > 100:
                    continue

                object_id = object_ids[row]
                self.objects[object_id] = input_centroids[col]
                self.disappeared[object_id] = 0

                used_rows.add(row)
                used_cols.add(col)

            unused_rows = set(range(0, D.shape[0])).difference(used_rows)
            unused_cols = set(range(0, D.shape[1])).difference(used_cols)

            if D.shape[0] >= D.shape[1]:
                for row in unused_rows:
                    object_id = object_ids[row]
                    self.disappeared[object_id] += 1
                    if self.disappeared[object_id] > self.max_disappeared:
                        self.deregister(object_id)
            else:
                for col in unused_cols:
                    self.register(input_centroids[col])

        # Return mapping of rect to object_id
        rect_to_id = {}
        for (i, (startX, startY, w, h)) in enumerate(rects):
            cX = int(startX + w / 2.0)
            cY = int(startY + h / 2.0)
            
            min_dist = float('inf')
            best_id = None
            for obj_id, centroid in self.objects.items():
                dist = np.linalg.norm(np.array(centroid) - np.array((cX, cY)))
                if dist < min_dist and dist < 100: 
                    min_dist = dist
                    best_id = obj_id
            if best_id is not None:
                rect_to_id[(startX, startY, w, h)] = best_id
                
        return rect_to_id

class EmotionDetector:
    def __init__(self):
        self._current_frame = None
        self._current_faces_mapped = {}
        self._new_frame_available = False
        
        self._latest_emotions = {}
        
        self._running = True
        self._lock = threading.Lock()
        
        self._emotion_histories = {}
        
        self._thread = threading.Thread(target=self._process_loop, daemon=True)
        self._thread.start()

        self.detector_model = cv2.FaceDetectorYN.create(
            "app/face_detection_yunet_2023mar.onnx",
            "", (640, 480), score_threshold=0.7
        )

    def get_faces(self, frame):
        h, w = frame.shape[:2]
        self.detector_model.setInputSize((w, h))
        _, faces = self.detector_model.detect(frame)
        
        boxes = []
        if faces is not None:
            for f in faces:
                boxes.append((int(f[0]), int(f[1]), int(f[2]), int(f[3])))
        return boxes

    def set_frame(self, frame, mapped_faces):
        with self._lock:
            self._current_frame = frame.copy()
            self._current_faces_mapped = mapped_faces.copy()
            self._new_frame_available = True

    def get_latest_emotions(self):
        with self._lock:
            return self._latest_emotions.copy()

    def stop(self):
        self._running = False
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)
            
    def preprocess_face(self, face_crop):
        if face_crop is None or face_crop.size == 0:
            return face_crop
        try:
            lab = cv2.cvtColor(face_crop, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge((l, a, b))
            return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        except Exception:
            return face_crop

    def _get_smoothed_emotion(self, obj_id):
        history = self._emotion_histories.get(obj_id, [])
        if not history:
            return "neutral"
        
        weights = [1.5 ** i for i in range(len(history))]
        emotion_scores = {}
        
        for i, emotion in enumerate(history):
            emotion_scores[emotion] = emotion_scores.get(emotion, 0) + weights[i]
            
        return max(emotion_scores, key=emotion_scores.get)

    def _process_loop(self):
        ANALYSIS_INTERVAL = 0.15 
        last_analysis_time = 0

        while self._running:
            now = time.time()
            if now - last_analysis_time < ANALYSIS_INTERVAL:
                time.sleep(0.01)
                continue

            frame_to_process = None
            faces_to_process = {}
            
            with self._lock:
                if self._current_frame is not None and self._new_frame_available:
                    frame_to_process = self._current_frame.copy()
                    faces_to_process = self._current_faces_mapped.copy()
                    self._new_frame_available = False
                    
            if frame_to_process is not None:
                last_analysis_time = time.time()
                
                active_ids = set(faces_to_process.keys())
                
                for obj_id, rect in faces_to_process.items():
                    x, y, w, h = rect
                    
                    padding_y = int(h * 0.1)
                    padding_x = int(w * 0.1)
                    y1 = max(0, y - padding_y)
                    y2 = min(frame_to_process.shape[0], y + h + padding_y)
                    x1 = max(0, x - padding_x)
                    x2 = min(frame_to_process.shape[1], x + w + padding_x)
                    
                    face_crop = frame_to_process[y1:y2, x1:x2]
                    face_crop = self.preprocess_face(face_crop)
                    
                    try:
                        result = DeepFace.analyze(
                            img_path=face_crop, 
                            actions=['emotion'],
                            detector_backend='skip',
                            enforce_detection=False,
                            silent=True
                        )
                        
                        if isinstance(result, list) and len(result) > 0:
                            face_data = result[0]
                        else:
                            face_data = result
                            
                        if isinstance(face_data, dict) and 'dominant_emotion' in face_data:
                            dominant = face_data.get('dominant_emotion', 'neutral')
                            emotions_dict = face_data.get('emotion', {})
                            confidence = emotions_dict.get(dominant, 0)
                            
                            if confidence > 45:
                                if obj_id not in self._emotion_histories:
                                    self._emotion_histories[obj_id] = collections.deque(maxlen=10)
                                self._emotion_histories[obj_id].append(dominant)
                                
                    except Exception as e:
                        pass
                
                new_latest = {}
                for obj_id in active_ids:
                    new_latest[obj_id] = self._get_smoothed_emotion(obj_id)
                
                with self._lock:
                    for k, v in new_latest.items():
                        self._latest_emotions[k] = v
            else:
                time.sleep(0.01)
