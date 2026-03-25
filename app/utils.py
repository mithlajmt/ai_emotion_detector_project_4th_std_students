# Color coding mapping for emotions
# Format: BGR (Blue, Green, Red) which OpenCV uses by default.
EMOTION_COLORS = {
    'happy': (0, 255, 0),       # Green
    'sad': (255, 0, 0),         # Blue
    'angry': (0, 0, 255),       # Red
    'neutral': (255, 255, 255), # White
    'surprise': (0, 255, 255),  # Yellow
    'fear': (128, 0, 128),      # Purple
    'disgust': (0, 128, 0)      # Dark Green
}

def get_color_for_emotion(emotion: str) -> tuple:
    """
    Returns a BGR color tuple for a given emotion string.
    Defaults to White if the emotion is not found.
    """
    if not emotion:
        return (255, 255, 255)
    return EMOTION_COLORS.get(emotion.lower(), (255, 255, 255))
