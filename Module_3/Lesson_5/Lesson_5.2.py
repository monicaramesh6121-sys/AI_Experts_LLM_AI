# Gesture-Controlled Scrolling System Using Hand Gestures

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13 / 3.14 and NEW MediaPipe (0.10.31 or later), which has no "mp.solutions".
# ⚠️    Install once in the VS Code terminal:  pip install mediapipe pyautogui opencv-python
# ⚠️ 2. This REALLY scrolls whatever window is active. Open a long web page or document first,
# ⚠️    then click on it so it's the active window. Safety: move the mouse into a screen corner to stop pyautogui.
# ⚠️ 3. Mac: allow your terminal / VS Code under System Settings > Privacy & Security > Accessibility.
# ⚠️ 4. First run downloads the hand model "hand_landmarker.task" (about 8 MB). Internet needed once.
# ⚠️ 5. Uses the external camera if plugged in, else the laptop camera. Run locally, NOT in Google Colab.
# ⚠️ 6. Open palm (5 fingers) = scroll UP | Fist (0 fingers) = scroll DOWN | Press q to quit.

# Import os first, and hide TensorFlow's harmless info messages before MediaPipe loads
import os; os.environ["TF_CPP_MIN_LOG_LEVEL"] = os.environ["GLOG_minloglevel"] = "2"
# Import OpenCV, time, math (distances), zipfile (to check the model), pyautogui (scrolling) and the downloader
import cv2, time, math, zipfile, pyautogui
from urllib.request import urlretrieve
# Import MediaPipe and its new hand-tracking tools
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

# How far one scroll moves, and the seconds to wait between scrolls
SCROLL_SPEED, SCROLL_DELAY = 300, 1
# Hand model file (kept next to this program) and its download link
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"


def count_fingers(hand):
    # Index, middle, ring, pinky: raised if the tip (8, 12, 16, 20) is higher than its middle joint (6, 10, 14, 18)
    up = sum(hand[tip].y < hand[tip - 2].y for tip in (8, 12, 16, 20))
    # Thumb: raised if its tip (4) is farther from the index knuckle (5) than its middle joint (3) is
    up += math.dist((hand[4].x, hand[4].y), (hand[5].x, hand[5].y)) > math.dist((hand[3].x, hand[3].y), (hand[5].x, hand[5].y))
    # Send back how many fingers are up (0 to 5)
    return up


# Delete the model if it's broken (a good one is a zip file), then download it if missing
if os.path.exists(MODEL) and not zipfile.is_zipfile(MODEL): os.remove(MODEL)
if not os.path.exists(MODEL): print("Downloading hand model..."); urlretrieve(URL, MODEL + ".part"); os.replace(MODEL + ".part", MODEL)
# Hand tracker: video mode, 1 hand, 70% confidence
tracker = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO,
    num_hands=1, min_hand_detection_confidence=0.7, min_tracking_confidence=0.7))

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

# Print the controls, and set the time of the last scroll, the last frame and the last video timestamp
print("Open palm = scroll up | Fist = scroll down | q = quit")
last_scroll, prev_time, last_ts = 0, time.time(), 0

# Repeat for every video frame
while True:
    # Read a frame, stop if the camera fails, and mirror it like a selfie
    ok, img = cap.read()
    if not ok: break
    img = cv2.flip(img, 1)
    # Video mode needs a timestamp in milliseconds that always goes up
    last_ts = max(int(time.monotonic() * 1000), last_ts + 1)
    # Find the hand (MediaPipe needs RGB)
    res = tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), last_ts)
    # Defaults when no hand is seen
    gesture, side, fingers = "none", "-", 0

    # If a hand was found
    if res.hand_landmarks:
        # The hand's 21 points, and its label: we mirror the picture, so MediaPipe's Left/Right is the wrong way round - swap it
        hand, side = res.hand_landmarks[0], {"Left": "Right", "Right": "Left"}[res.handedness[0][0].category_name]
        # Draw the hand's dots and lines
        vision.drawing_utils.draw_landmarks(img, hand, vision.HandLandmarksConnections.HAND_CONNECTIONS)
        # Count raised fingers: 5 = open palm (scroll up), 0 = fist (scroll down), anything else = none
        fingers = count_fingers(hand)
        gesture = {5: "scroll up", 0: "scroll down"}.get(fingers, "none")
        # Scroll only for a real gesture, and only if SCROLL_DELAY seconds have passed since the last scroll
        if gesture != "none" and time.time() - last_scroll > SCROLL_DELAY:
            # Positive = up, negative = down
            pyautogui.scroll(SCROLL_SPEED if gesture == "scroll up" else -SCROLL_SPEED)
            # Remember when we scrolled
            last_scroll = time.time()

    # Frames per second = 1 / time since the last frame
    now = time.time(); fps, prev_time = 1 / max(now - prev_time, 1e-6), now
    # Write FPS, hand, finger count and gesture at the top, then show the frame
    cv2.putText(img, f"FPS: {int(fps)} | Hand: {side} | Fingers: {fingers} | {gesture.upper()}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
    cv2.imshow("Gesture Scroll (q = quit)", img)
    # Press q in the window to quit
    if cv2.waitKey(1) & 0xFF == ord("q"): break

# Free the camera, close the window and close the tracker
cap.release(); cv2.destroyAllWindows(); tracker.close()
