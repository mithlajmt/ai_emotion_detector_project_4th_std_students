import cv2

def draw_bounding_box(frame, x, y, w, h, color):
    """
    Draws a rectangular bounding box around a detected face.
    """
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

def draw_text(frame, text, x, y, color):
    """
    Draws big visible text on the image above the bounding box.
    """
    # Draw a slight text background for better visibility
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    thickness = 2
    
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Background rectangle
    cv2.rectangle(frame, (x, y - text_height - 15), (x + text_width, y), color, cv2.FILLED)
    
    # Text in black for contrast against the colored background
    cv2.putText(frame, text, (x, y - 5), font, font_scale, (0, 0, 0), thickness, cv2.LINE_AA)

def draw_fps(frame, fps):
    """
    Draws an FPS counter on the top left of the screen.
    """
    cv2.putText(frame, f"FPS: {fps:02d}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

def draw_info(frame, text):
    """
    Draws general info text at the bottom.
    """
    h, w, _ = frame.shape
    cv2.putText(frame, text, (10, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
