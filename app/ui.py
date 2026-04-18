import cv2
import time
import numpy as np

def draw_bounding_box(frame, x, y, w, h, color):
    """
    Draws a futuristic, sci-fi style bounding box with corner brackets and a faint inner glow.
    """
    thickness = 2
    length = max(15, int(w * 0.15))
    
    # 1. Holographic inner tint
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + w, y + h), color, cv2.FILLED)
    cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
    
    # 2. Corner Brackets
    # Top Left
    cv2.line(frame, (x, y), (x + length, y), color, thickness)
    cv2.line(frame, (x, y), (x, y + length), color, thickness)
    # Top Right
    cv2.line(frame, (x + w, y), (x + w - length, y), color, thickness)
    cv2.line(frame, (x + w, y), (x + w, y + length), color, thickness)
    # Bottom Left
    cv2.line(frame, (x, y + h), (x + length, y + h), color, thickness)
    cv2.line(frame, (x, y + h), (x, y + h - length), color, thickness)
    # Bottom Right
    cv2.line(frame, (x + w, y + h), (x + w - length, y + h), color, thickness)
    cv2.line(frame, (x + w, y + h), (x + w, y + h - length), color, thickness)

    # 3. Micro-crosshairs in center (Wow factor)
    cx, cy = x + w//2, y + h//2
    chr_len = 5
    cv2.line(frame, (cx - chr_len, cy), (cx + chr_len, cy), (255, 255, 255), 1)
    cv2.line(frame, (cx, cy - chr_len), (cx, cy + chr_len), (255, 255, 255), 1)


def draw_text(frame, text, x, y, color):
    """
    Draws a sleek, translucent floating data pane above the bounding box.
    """
    font = cv2.FONT_HERSHEY_DUPLEX
    font_scale = 0.55
    thickness = 1
    
    # Calculate text dimensions
    (t_w, t_h), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    pad_x, pad_y = 12, 10
    pane_x1 = x
    pane_y1 = y - t_h - (pad_y * 2) - 10
    
    # Shift below face if it goes off top of screen
    is_shifted = False
    if pane_y1 < 45: # Account for top header
        pane_y1 = y + 50 # Place roughly inside bounds if it goes too high
        is_shifted = True
        
    pane_x2 = pane_x1 + t_w + (pad_x * 2)
    pane_y2 = pane_y1 + t_h + (pad_y * 2)
    
    # 1. Translucent Panel
    overlay = frame.copy()
    cv2.rectangle(overlay, (pane_x1, pane_y1), (pane_x2, pane_y2), (10, 10, 10), cv2.FILLED)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
    
    # 2. Accent Ribbon
    cv2.line(frame, (pane_x1, pane_y1), (pane_x1, pane_y2), color, 3)
    
    # 3. Connection Line (linking pane to bounding box corner)
    if is_shifted:
        cv2.line(frame, (pane_x1, pane_y1), (pane_x1, y + 45), color, 1)
    else:
        cv2.line(frame, (pane_x1, pane_y2), (pane_x1, y), color, 1)

    # 4. Text (Clean White Text)
    text_y = pane_y2 - pad_y + (baseline // 2) - 2
    cv2.putText(frame, text.upper(), (pane_x1 + pad_x, text_y), font, font_scale, (245, 245, 245), thickness, cv2.LINE_AA)


def draw_expo_dashboard(frame, fps):
    """
    Draws a permanent, beautiful UI HUD over the entire screen border.
    Replaces old simple text lines.
    """
    frame_h, frame_w = frame.shape[:2]
    
    # Top & Bottom Bar Overlays
    overlay = frame.copy()
    
    # Top Header
    header_h = 45
    cv2.rectangle(overlay, (0, 0), (frame_w, header_h), (12, 12, 18), cv2.FILLED)
    
    # Bottom Footer
    footer_h = 35
    cv2.rectangle(overlay, (0, frame_h - footer_h), (frame_w, frame_h), (12, 12, 18), cv2.FILLED)
    
    cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
    
    # Header Accent Decal Line
    cv2.line(frame, (0, header_h), (frame_w, header_h), (0, 120, 255), 2)
    
    font = cv2.FONT_HERSHEY_DUPLEX
    
    # Main Title
    cv2.putText(frame, "LIVE: REAL-TIME EMOTION RECOGNITION AI", (20, 30), font, 0.65, (255, 255, 255), 1, cv2.LINE_AA)
    
    # System Status / FPS (Top Right)
    fps_color = (0, 255, 0) if fps >= 15 else ((0, 165, 255) if fps >= 8 else (0, 0, 255))
    fps_text = f"SYS_FPS: {fps:02d} | ENGINE: DEEPFACE CNN"
    (fps_w, fps_h), _ = cv2.getTextSize(fps_text, font, 0.5, 1)
    
    text_x = frame_w - fps_w - 20
    cv2.putText(frame, fps_text, (text_x, 28), font, 0.5, fps_color, 1, cv2.LINE_AA)
    
    # Blinking Recording Red Dot for Wow Factor
    if int(time.time() * 2) % 2 == 0:
        cv2.circle(frame, (text_x - 20, 24), 6, (0, 0, 255), cv2.FILLED)
    
    # Footer Info
    footer_text = "EXPO DEMO MODE | PROCESSING PIPELINE ACTIVE | PRESS 'Q' TO TERMINATE SECURE FEED"
    (foot_w, foot_h), _ = cv2.getTextSize(footer_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
    cv2.putText(frame, footer_text, (frame_w // 2 - foot_w // 2, frame_h - (footer_h // 2) + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (160, 160, 160), 1, cv2.LINE_AA)
