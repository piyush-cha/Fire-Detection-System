# 🔥 Fire Detection Alarm System (Day 16)

A real-time Python computer vision project that uses OpenCV to detect fire through your webcam and automatically triggers a generated siren alarm!

Built as part of the **100 Days of Build with Piyush Challenge**! 🚀

---

## 🌟 Features

- **Real-Time Detection**: Accesses the webcam and uses color masking in HSV space to find fire.
- **Smart Core Verification**: Ignores solid red objects (like posters or shirts) by checking if the red "aura" contains a bright, hot white/yellow central "core" (just like a real flame!).
- **Auto-Generated Siren**: No need to download extra MP3s. The script automatically synthesizes a harsh `alarm.wav` siren file on the fly if it doesn't exist!
- **Persistence Thresholding**: Requires the fire to be consistently visible for 1 second before sounding the alarm, preventing false positives from quick flashes of light.

---

## 🛠️ Requirements & Installation

You need Python installed on your system. 

1. **Clone or Download the Project**:
   ```bash
   git clone [<your-github-repo-url>](https://github.com/piyush-cha/Fire-Detection-System.git)
   cd "Fire-Detection-System"
   ```

2. **Install the Required Libraries**:
   The project requires OpenCV, NumPy, and Pygame (for audio).
   ```bash
   pip install opencv-python numpy pygame
   ```

---

## 🚀 How to Run

1. Open your terminal or command prompt in the project folder.
2. Run the Python script:
   ```bash
   python main.py
   ```
3. A webcam window will pop up. Hold up a real flame (like a lighter) or a bright, HD picture of a fire on your phone (make sure your screen brightness is turned all the way up!).
4. To stop the program, press the **`q`** key while focused on the video window.

---

## 🧠 How the Logic Works

1. **Blur & Convert**: The webcam frame is slightly blurred to smooth out noise, and converted from BGR to **HSV** (Hue, Saturation, Value) color format.
2. **Two-Pass Masking**:
   - **Aura Mask**: Looks for the broad red/orange/yellow spectrum (`H: 0-35`, `S: 50-255`, `V: 50-255`).
   - **Core Mask**: Looks specifically for the intense hotspot of a fire (`H: 15-35`, `S: 0-255`, `V: 200-255`).
3. **Verification**: When a red shape is found over a certain size (`Area > 400`), the script extracts the bounding box and checks the Core Mask inside that exact region. Only if intense heat/light is verified inside the red shape does the system declare it a fire.
4. **Action**: A red box is mapped over the flame. If it stays for 1 second, the Pygame siren audio loops indefinitely until the flame disappears!

---

Enjoy Day 16 of the challenge and feel free to tweak the HSV thresholds inside `main.py` if your specific lighting environment requires it!
