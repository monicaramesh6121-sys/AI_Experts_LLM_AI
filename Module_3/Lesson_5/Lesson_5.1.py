# Gesture-Based Scrolling Control
#pip install pyautogui


# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13 / 3.14 and NEW MediaPipe (0.10.31 or later), which has no "mp.solutions".
# ⚠️    Install once in the VS Code terminal:  pip install mediapipe pycaw screen-brightness-control
# ⚠️ 2. Volume control (pycaw) works on WINDOWS only. Brightness works best on laptop screens;
# ⚠️    many external monitors ignore it. If either can't work, the program keeps running without it.
# ⚠️ 3. First run downloads the hand model "hand_landmarker.task" (about 8 MB). Internet needed once.
# ⚠️ 4. Uses the external camera if plugged in, else the laptop camera. Run locally, NOT in Google Colab.
# ⚠️ 5. RIGHT hand pinch = volume (blue bar, left side) | LEFT hand pinch = brightness (green bar, right side)
# ⚠️    If your hands come out swapped, change VOLUME_HAND below. Press q or ESC to quit.
# ⚠️ 6. PART A = the core from class. PART B = the three new features (help text, distance, Low/Medium/High).

# Import os first, and hide TensorFlow's harmless info messages before MediaPipe loads
import os; os.environ["TF_CPP_MIN_LOG_LEVEL"] = os.environ["GLOG_minloglevel"] = "2"
# Import OpenCV, NumPy, zipfile (to check the model file) and the file downloader
import cv2, numpy as np, zipfile
from urllib.request import urlretrieve
# Import MediaPipe and its new hand-tracking tools
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

# Which hand controls volume ("Right" or "Left"); the other hand controls brightness
VOLUME_HAND = "Right"
# Pinch distance in pixels: 30 = fingers together (0%), 250 = wide apart (100%)
NEAR, FAR = 30, 250
# Hand model file (kept next to this program) and its download link
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"

# Volume control: works on Windows only; if it fails, volume is just switched off
try:
    # Import pycaw and get the speakers' volume control
    from pycaw.pycaw import AudioUtilities; volume = AudioUtilities.GetSpeakers().EndpointVolume
except Exception as e:
    # Explain why, and carry on without volume
    volume = None; print("Volume control off:", e)
# Brightness control: if the screen doesn't allow it, brightness is switched off
try:
    # Import the library and check we can read the brightness
    import screen_brightness_control as sbc; sbc.get_brightness()
except Exception as e:
    # Explain why, and carry on without brightness
    sbc = None; print("Brightness control off:", e)

# Delete the model if it's broken (a good one is a zip file), then download it if missing
if os.path.exists(MODEL) and not zipfile.is_zipfile(MODEL): os.remove(MODEL)
if not os.path.exists(MODEL): print("Downloading hand model..."); urlretrieve(URL, MODEL + ".part"); os.replace(MODEL + ".part", MODEL)
# Hand tracker: video mode, up to 2 hands, 70% confidence
tracker = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO,
    num_hands=2, min_hand_detection_confidence=0.7, min_tracking_confidence=0.7))

# Try external cameras (1, 2) first, then the laptop camera (0)
for n in [1, 2, 0]:
    # Open camera n (CAP_DSHOW works best for USB cameras on Windows)
    cap = cv2.VideoCapture(n, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
    # Keep it if it gives a picture (USB cameras may need a few tries to wake up)
    if any(cap.read()[0] for _ in range(10)): print("Using camera", n); break
    # Otherwise free it and try the next one
    cap.release()
# No camera worked
else: raise SystemExit("Error: no camera found.")

# Last percentages sent (so we only change settings when the value really changes) and last timestamp
last, last_ts = {"VOLUME": -1, "BRIGHTNESS": -1}, 0

# Repeat for every video frame
while True:
    # Read a frame, stop if the camera fails, mirror it like a selfie, and get its size
    ok, img = cap.read()
    if not ok: break
    img = cv2.flip(img, 1); h, w = img.shape[:2]
    # Video mode needs a timestamp in milliseconds that always goes up
    last_ts = max(int(cv2.getTickCount() / cv2.getTickFrequency() * 1000), last_ts + 1)
    # Find hands (MediaPipe needs RGB)
    res = tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), last_ts)

    # Go through each hand found, together with its "Left"/"Right" label
    for hand, side in zip(res.hand_landmarks, res.handedness):
        # Draw the hand's dots and lines
        vision.drawing_utils.draw_landmarks(img, hand, vision.HandLandmarksConnections.HAND_CONNECTIONS)
        # Pixel positions of the thumb tip (landmark 4) and index tip (landmark 8)
        tp, ip = (int(hand[4].x * w), int(hand[4].y * h)), (int(hand[8].x * w), int(hand[8].y * h))
        # Mark both fingertips and join them with a line
        cv2.circle(img, tp, 10, (255, 0, 0), -1); cv2.circle(img, ip, 10, (255, 0, 0), -1); cv2.line(img, tp, ip, (0, 255, 0), 3)
        # PART A - Pinch distance -> percentage (0-100) and bar height (400 = empty, 150 = full)
        dist = np.hypot(ip[0] - tp[0], ip[1] - tp[1])
        pct, bar = int(np.interp(dist, [NEAR, FAR], [0, 100])), int(np.interp(dist, [NEAR, FAR], [400, 150]))
        # PART B (2) - Write this hand's pinch distance in pixels next to the middle of the green line
        mid = ((tp[0] + ip[0]) // 2 + 15, (tp[1] + ip[1]) // 2)
        cv2.putText(img, f"{int(dist)} px", mid, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        # PART B (3) - Turn the percentage into a word: under 34 = Low, under 67 = Medium, else High
        level = "Low" if pct < 34 else "Medium" if pct < 67 else "High"
        # Real hand: we mirror the picture, so MediaPipe's Left/Right is the wrong way round - swap it
        real = {"Left": "Right", "Right": "Left"}[side[0].category_name]
        # This hand controls volume or brightness, with its own colour and screen side
        what = "VOLUME" if real == VOLUME_HAND else "BRIGHTNESS"
        colour, x = ((255, 0, 0), 50) if what == "VOLUME" else ((0, 255, 0), w - 85)

        # Only change the setting if it moved by 2% or more (setting it every frame makes it lag)
        if abs(pct - last[what]) >= 2:
            # Set the volume (0.0 to 1.0) or the brightness (0 to 100)
            try: volume.SetMasterVolumeLevelScalar(pct / 100, None) if what == "VOLUME" else sbc.set_brightness(pct)
            # Switched off, or the system refused: ignore and keep going
            except Exception: pass
            # Remember the value we just set
            last[what] = pct

        # PART A - Draw the bar outline, the filled part, the percentage and the label
        cv2.rectangle(img, (x, 150), (x + 35, 400), colour, 2); cv2.rectangle(img, (x, bar), (x + 35, 400), colour, -1)
        cv2.putText(img, f"{pct}%", (x - 10, 440), cv2.FONT_HERSHEY_SIMPLEX, 1, colour, 3)
        cv2.putText(img, what, (x - 10 if what == "VOLUME" else x - 85, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
        # PART B (3) - Write the Low / Medium / High word just under the percentage
        cv2.putText(img, level, (x - 10, 465), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)

    # PART B (1) - Help text along the top of the window, on a dark strip so it's easy to read
    cv2.rectangle(img, (0, 0), (w, 30), (40, 40, 40), -1)
    cv2.putText(img, f"{VOLUME_HAND} hand = volume | other hand = brightness | pinch to change | q = quit", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    # Show the frame; q or ESC quits
    cv2.imshow("Hand Gesture Control (q = quit)", img)
    if cv2.waitKey(1) & 0xFF in (27, ord("q")): break

# Free the camera, close windows and close the tracker
cap.release(); cv2.destroyAllWindows(); tracker.close()
