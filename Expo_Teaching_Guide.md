# 🧠 AI Emotion Recognition: Expo Teaching Guide

***For the Students:*** *Use this guide to understand how our project works so you can explain it to the visitors at the Expo!*

---

## 🚀 The 1-Minute Pitch (What to tell visitors)
*"Welcome! This is our AI Emotion Recognition Engine. It uses a webcam as its eyes and an Artificial Intelligence brain to read your face in real-time. It can track multiple people at once, lock onto your face, and guess whether you are happy, sad, angry, surprised, or neutral!"*

---

## 🛠️ How it Works (The 3 Main Steps)

To make this work, our code actually uses **two different AI models** working together as a team!

### 1. The Eyes: `OpenCV`
* **What it is:** OpenCV is a famous vision library for computers. 
* **What it does:** It connects to the webcam and grabs the video frame by frame (like taking 30 pictures every single second). It is also what we use to draw the futuristic Sci-Fi borders and text on the screen!

### 2. Finding the Face: `YuNet`
* **What it is:** YuNet is our **first AI model**. It is built right into OpenCV.
* **What it does:** It is extremely fast at finding where a face is located on the screen. Even if you turn your head slightly, or if there are 3 people in the background, YuNet searches the entire picture and draws those cool corner brackets around every face.

### 3. Reading the Mind: `DeepFace`
* **What it is:** DeepFace is our **second, deeper AI model**. It uses complex math called a **CNN (Convolutional Neural Network)**.
* **What it does:** Once YuNet finds the crop of your face, we send that tiny picture of *just* your face to DeepFace. DeepFace has studied millions of pictures of humans expressing emotions. It looks at the shape of your eyes, your mouth, and your eyebrows to guess your emotion!

---

## ⭐ Why Our App is Special (Advanced Stuff)

If a visitor asks: *"Why doesn't the video lag when the AI is thinking?"*
You can explain our secret weapon: **Multi-Threading!**

* **The Problem:** DeepFace is very smart, but thinking takes time. If we made the camera wait for DeepFace to finish guessing, the video would freeze and look broken (laggy).
* **Our Solution:** We split our code into two "Threads" (like having two workers):
  1. **Worker 1 (The UI):** Constantly updates the camera and draws the boxes super fast so the video looks smooth.
  2. **Worker 2 (The AI Background Worker):** Quietly takes the latest picture, takes its time guessing the emotion, and then hands the answer back to Worker 1 to print on the screen!
* **The Centroid Tracker:** Because we track multiple people, we use a math trick called a *Centroid Tracker*. It remembers exactly where your face was in the last frame, so the AI knows which emotion label belongs to which person walking around!

---

## 📚 Your Cheat Sheet (Cool words to use)

* **FPS (Frames Per Second):** How many pictures the camera is taking every second. The higher the number, the smoother the video!
* **Bounding Box:** The sci-fi brackets we draw around the visitor's face area.
* **Neural Network:** A computer program designed to act like a human brain. Our emotion AI uses this to "learn" what a smile looks like.
* **Algorithm:** A set of instructions. We wrote algorithms to track faces and draw holographic panels on the screen.
