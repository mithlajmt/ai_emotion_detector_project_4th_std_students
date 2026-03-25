import cv2
import time
import numpy as np
from deepface import DeepFace

def test():
    # Create a dummy image (e.g. random noise or blank)
    # But DeepFace 'opencv' might fail to find a face and just evaluate the whole image
    # Let's create a dummy face-like image or just let it fail and fallback
    dummy_img = np.ones((480, 640, 3), dtype=np.uint8) * 128
    cv2.rectangle(dummy_img, (200, 150), (440, 390), (200, 200, 200), -1)

    print("Testing opencv backend...")
    t0 = time.time()
    try:
        res = DeepFace.analyze(dummy_img, actions=['emotion'], detector_backend='opencv', enforce_detection=False, silent=True)
        print("Opencv time:", time.time() - t0, res[0]['dominant_emotion'] if isinstance(res, list) else res['dominant_emotion'])
    except Exception as e:
        print("Opencv failed:", e)

    print("Testing skip backend...")
    t0 = time.time()
    try:
        res = DeepFace.analyze(dummy_img, actions=['emotion'], detector_backend='skip', enforce_detection=False, silent=True)
        print("Skip time:", time.time() - t0, res[0]['dominant_emotion'] if isinstance(res, list) else res['dominant_emotion'])
    except Exception as e:
        print("Skip failed:", e)

if __name__ == "__main__":
    test()
