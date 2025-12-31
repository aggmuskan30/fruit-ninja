import mediapipe as mp
import cv2
import numpy as np
from mediapipe.framework.formats import landmark_pb2
import time
import win32api
import pyautogui
import sys

# Setup
mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands
screen_w, screen_h = pyautogui.size()

# Use a video file if camera is broken: video = cv2.VideoCapture("test_hand.mp4")
video = cv2.VideoCapture(0)

with mp_hands.Hands(min_detection_confidence=0.8, min_tracking_confidence=0.5) as hands:
    while video.isOpened():
        ret, frame = video.read()
        if not ret:
            break

        image = cv2.flip(frame, 1)
        h, w, _ = image.shape
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_image)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw the skeleton
                mp_drawing.draw_landmarks(
                    image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Get Index Finger Tip (Landmark 8) and Thumb Tip (Landmark 4)
                index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]

                # Convert normalized coordinates to Screen Coordinates
                # Formula: screen_x = normalized_x * total_screen_width
                sx = int(index_tip.x * screen_w)
                sy = int(index_tip.y * screen_h)

                # Move mouse to Index Finger position
                pyautogui.moveTo(sx, sy)

                # Logic: If distance between thumb and index is small, 'Slice' (Hold Mouse)
                distance = ((index_tip.x - thumb_tip.x)**2 +
                            (index_tip.y - thumb_tip.y)**2)**0.5
                if distance < 0.05:
                    pyautogui.mouseDown()
                else:
                    pyautogui.mouseUp()

        cv2.imshow("Fruit Ninja Controller", image)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

video.release()
cv2.destroyAllWindows()

