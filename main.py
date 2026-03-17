import cv2
import numpy as np
import pygame
import time
import os
import wave
import struct
import math

def create_alarm_sound(filename="alarm.wav"):
    """Generates a synthetic siren sound if it doesn't already exist."""
    if os.path.exists(filename):
        return
    print(f"Generating synthetic fire alarm '{filename}'...")
    sample_rate = 44100
    duration = 1.0 # 1 second cycle
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        # high/low alternating tones
        for i in range(int(sample_rate * duration)):
            t = float(i) / sample_rate
            freq = 900.0 if (t % 0.4) < 0.2 else 700.0
            val = math.sin(2.0 * math.pi * freq * t)
            # Add a slight harmonic to make it sound harsher
            val += 0.3 * math.sin(2.0 * math.pi * (freq * 2) * t)
            val = max(min(val / 1.3, 1.0), -1.0)
            value = int(32767.0 * val)
            wav_file.writeframesraw(struct.pack('<h', value))

create_alarm_sound("alarm.wav")

# Initialize pygame mixer for the alarm siren
pygame.mixer.init()

# NOTE: The script will auto-generate 'alarm.wav' if it's missing!
ALARM_FILE = "alarm.mp3"
alarm_loaded = False
try:
    pygame.mixer.music.load(ALARM_FILE)
    alarm_loaded = True
except pygame.error:
    print(f"Warning: {ALARM_FILE} not found. Alarm sound will not play.")
    print("Please add an 'alarm.mp3' file to the project folder.")

# Open the webcam
cap = cv2.VideoCapture(0)

# Variables for fire persistence logic
fire_detected_time = 0
fire_persistence_threshold = 1.0  # Seconds fire must be continuously detected to trigger alarm

print("Starting Fire Detection System...")
print("Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame. Exiting...")
        break

    # Flip the frame horizontally for a more natural mirror effect
    frame = cv2.flip(frame, 1)
    
    # 1. Blur the frame to reduce noise (helps with smoother masked regions)
    blurred = cv2.GaussianBlur(frame, (15, 15), 0)
    
    # 2. Convert BGR to HSV for reliable color thresholding
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
    
    # 3. Define the color range for fire
    # We will use two masks: one for the general red/orange aura, and one for the bright white/yellow core.
    # A real fire contour MUST contain some bright yellow/white core to be valid (not just a red poster).
    
    # Outer aura mask (Red/Orange)
    lower_fire_aura = np.array([0, 50, 50], dtype=np.uint8)
    upper_fire_aura = np.array([35, 255, 255], dtype=np.uint8)
    
    # Inner core mask (Bright Yellow/White) - high value & saturation, specific hue
    lower_fire_core = np.array([15, 0, 200], dtype=np.uint8)
    upper_fire_core = np.array([35, 255, 255], dtype=np.uint8)
    
    # Create masks
    mask_aura = cv2.inRange(hsv, lower_fire_aura, upper_fire_aura)
    mask_core = cv2.inRange(hsv, lower_fire_core, upper_fire_core)
    
    # Clean up the aura mask to find contiguous shapes
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    mask_aura = cv2.dilate(mask_aura, kernel, iterations=2)
    mask_aura = cv2.morphologyEx(mask_aura, cv2.MORPH_CLOSE, kernel)
    
    # 4. Find contours in the aura mask
    contours, _ = cv2.findContours(mask_aura, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    fire_present_in_frame = False
    
    for contour in contours:
        area = cv2.contourArea(contour)
        # Confidence Threshold: ignore tiny specs of light/reflections
        if area > 400:  
            # Extract the bounding box to check the core
            x, y, w, h = cv2.boundingRect(contour)
            
            # Check if there is a bright core inside this specific contour's bounding box
            roi_core = mask_core[y:y+h, x:x+w]
            core_area = cv2.countNonZero(roi_core)
            
            # A real fire should have at least SOME bright yellow/white core (e.g., 5% of the bounding box area)
            # A red poster will be 0 or very close to 0 fast.
            if core_area > (w * h * 0.02):
                fire_present_in_frame = True
                
                # Draw bounding box
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 3)
                cv2.putText(frame, "Flame Detected", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # 5. Fire Persistence and Alarm Logic
    current_time = time.time()
    
    if fire_present_in_frame:
        if fire_detected_time == 0:
            fire_detected_time = current_time  # Start tracking duration
        
        # Check if fire has persisted for the required duration to avoid false positives
        elif (current_time - fire_detected_time) >= fire_persistence_threshold:
            
            # Visual Alert: Big Text
            cv2.putText(frame, "WARNING: FIRE DETECTED!", (50, 50), 
                        cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 0, 255), 3, cv2.LINE_AA)
            
            # Visual Alert: Flashing Red Border Effect
            if int(current_time * 5) % 2 == 0:
                cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 15)
                
            # Audio Alert: Play siren if not already playing
            if alarm_loaded:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play(-1)  # loop indefinitely
    else:
        # Reset the timer when no fire is seen
        fire_detected_time = 0
        
        # Stop the alarm if the fire disappears
        if alarm_loaded and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop() # Stop immediately
            
    # Display the result
    cv2.imshow("Fire Detection System - Day 16", frame)
    # cv2.imshow("Fire Mask", mask) # (Uncomment this to debug mask output)
    
    # Break the loop on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup resources
cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()
