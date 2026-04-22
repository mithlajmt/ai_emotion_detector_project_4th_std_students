# 💻 How to Run This on Any Laptop (Without Breaking Things!)

Moving an AI project from one computer to another can sometimes cause "Version Issues" or weird errors. This guide will show you exactly how to set up the project perfectly on **any new laptop** in just a few minutes.

## The Golden Rule: Use a Virtual Environment! 🛡️
A "Virtual Environment" is like a clean, empty room for your AI project. It ensures that the computer's other programs don't mess up your Emotion AI versions. **Always create one on a new computer.**

---

## 🛠️ Step-by-Step Setup Guide

### Step 1: Install Python
Make sure the new laptop has **Python installed**. 
* **Pro Tip:** Python **3.10 or 3.11** is best for AI. (Sometimes the absolute newest Python 3.12+ causes library conflicts with DeepFace).
* Make sure to check the box **"Add Python to PATH"** when installing on Windows!

### Step 2: Copy the Project over
Drop the entire `ai_emotion_recognition` project folder onto the new laptop's Desktop (using a USB drive or downloading it from GitHub). 
**Note:** Do NOT copy the `venv` folder if one already exists. The `venv` is tied to the specific laptop and shouldn't be moved.

### Step 3: Open the Terminal in the Folder
Open Command Prompt (CMD), PowerShell, or VS Code Terminal, and ensure you are inside the `ai_emotion_recognition` folder:
```bash
cd Desktop\ai_emotion_recognition
```

### Step 4: Create the Clean Room (Virtual Environment)
Run this exact command to create your new virtual environment folder (it will appear as a folder named `venv`):
```bash
python -m venv venv
```

### Step 5: Turn On the Clean Room
Activate the virtual environment. 
**On Windows:**
```bash
venv\Scripts\activate
```
**On Mac/Linux:**
```bash
source venv/bin/activate
```
*(You should now see `(venv)` at the beginning of your terminal line!)*

### Step 6: Install the Exact Ingredients
Now, tell the system to read your `requirements.txt` file and install the exact correct packages:
```bash
pip install -r requirements.txt
```
This will safely install `opencv-python`, `deepface`, and `tf-keras` inside your clean room without disturbing everything else on the PC.

---

## 🚀 Step 7: How to Run It!
Once everything is installed, simply run the application:
```bash
python -m app.main
```

---

## ⚠️ The One Thing You MUST Know Before the Expo:
**The First Run Requires Internet! 🌐**
Even though this AI runs completely offline, **DeepFace needs to download its brain (model weights)** the very first time you run it on a new computer. 

* The background download is about **~300MB**.
* **CRITICAL:** Do a "test run" while connected to fast Wi-Fi at home or the hotel *before* taking the laptop to the Expo floor. 
* Once the first run is successful, it will save the brain locally to the laptop (`C:\Users\Username\.deepface`), and you will never need internet again!
