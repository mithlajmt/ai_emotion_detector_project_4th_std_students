# Emotion Recognition Application

A real-time webcam-based emotion recognition desktop application built with Python, OpenCV, and DeepFace. This project is designed to be easily extendable, robust, and student-friendly.

## Features
- **Real-Time Webcam Feed**: Captures live video.
- **Emotion Detection**: Predicts dominant emotions (happy, sad, angry, surprise, neutral) using DeepFace.
- **Color-Coded UI**: Displays bounding boxes and labels colored by the predicted emotion.
- **Robust Performance**: Uses a background thread to prevent the webcam feed from freezing during AI analysis.

## Project Structure
- `app/main.py`: The entry point that opens the webcam and runs the main display loop.
- `app/detector.py`: Contains the `EmotionDetector` class running DeepFace in a background thread.
- `app/ui.py`: Handles drawing bounding boxes, text, and FPS on the video feed.
- `app/utils.py`: Provides color mapping for different emotions.
- `docs/explanation.md`: A student-friendly explanation of how this all works.

## Setup Instructions

We recommend using a virtual environment to keep dependencies isolated so they don't mess with your global Python installation.

1. **Install Python 3.10+**: Make sure Python is installed on your system.
2. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   ```
3. **Activate the Virtual Environment**:
   - **Windows**: `.\venv\Scripts\activate`
   - **Mac/Linux**: `source venv/bin/activate`
4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: DeepFace will download its pre-trained model weights (VGG-Face, etc.) upon first execution. This may take a few minutes depending on your internet connection.*

## How to Run
Ensure your virtual environment is activated first, then execute the application from the project root:
```bash
python -m app.main
```

Press `q` on your keyboard while the video window is active to quit the application.

## How It Works (For Students)

This project combines traditional computer vision with modern Deep Learning to achieve smooth, real-time emotion detection. Here is the step-by-step breakdown:

1. **Fast Face Detection**: 
   Every time the webcam captures a new frame, the app uses a classic algorithm called a **Haar Cascade** to quickly find any faces. It looks for simple geometric contrast patterns (like the eyes being darker than the nose bridge) to draw a bounding box instantly.

2. **Smart Cropping**: 
   Once we know exactly where the face is, we "crop" it out of the background. We add a tiny bit of extra margin to make sure the face is perfectly framed. This prevents the AI from accidentally evaluating the wall or background room!

3. **Emotion Recognition (The AI Part)**:
   We pass the cropped face into **DeepFace**, a powerful deep learning model trained on thousands of emotional faces. Because DeepFace is highly advanced and slightly slower, we execute it in a separate **Background Thread**. This means the main video loop never pauses to wait for the AI, keeping the webcam feed silky smooth at high FPS!
   We also instruct DeepFace to skip searching for the face again (`detector_backend='skip'`) since we already cropped it, making the process blazing fast!
