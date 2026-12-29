# Building a Gesture-Controlled Photo App with Real-Time Filters

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13 + new MediaPipe (0.10.31+). Install once:  pip install mediapipe opencv-python
# ⚠️ 2. First run downloads the hand model (about 8 MB) into this folder. Let it finish!
# ⚠️ 3. Uses the external camera if plugged in, else the laptop camera. Close Zoom/Teams first.
# ⚠️ 4. Pinch thumb + index = take photo | thumb + middle / ring / pinky = change filter.
# ⚠️ 5. Press q to quit. After a photo, press any key on the photo window to continue.

# Import os and hide TensorFlow's harmless info messages (must happen before MediaPipe loads)
import os; os.environ["TF_CPP_MIN_LOG_LEVEL"] = os.environ["GLOG_minloglevel"] = "2"
# Import OpenCV, time, zipfile (to check the model file) and NumPy
import cv2, time, zipfile, numpy as np
# Import MediaPipe and its new hand-tracking tools
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
# Import the tool that downloads files
from urllib.request import urlretrieve

# Model file (kept next to this program) and its download link
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
# Fingertip numbers in MediaPipe's 21-point hand
TIPS = {"thumb": 4, "index": 8, "middle": 12, "ring": 16, "pinky": 20}
# Each finger switches between two filters
FINGERS = {"middle": ["SEPIA", "NEGATIVE"], "ring": ["BLUR", "GLITCH"], "pinky": ["EDGE", "CARTOON"]}
# Colour mix for the sepia filter, written in BGR order to match OpenCV images
SEPIA = np.array([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])


def open_camera():
    # Try external cameras (1, 2) first, then the laptop camera (0)
    for n in [1, 2, 0]:
        # Open camera n (CAP_DSHOW works best for USB cameras on Windows)
        cap = cv2.VideoCapture(n, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
        # Use it if it gives a picture (USB cameras may need a few tries to wake up)
        if any(cap.read()[0] for _ in range(10)): print("Using camera", n); return cap
        # Otherwise free it and try the next one
        cap.release()
    # No camera worked
    raise SystemExit("No camera found. Check the cable and close other camera apps.")


def load_tracker():
    # Delete the model file if it's broken (a good one is a zip file)
    if os.path.exists(MODEL) and not zipfile.is_zipfile(MODEL): os.remove(MODEL)
    # Download it if missing (to a temp name first, so a stopped download can't leave a broken file)
    if not os.path.exists(MODEL): print("Downloading hand model..."); urlretrieve(URL, MODEL + ".part"); os.replace(MODEL + ".part", MODEL)
    # Create the hand tracker: video mode, 1 hand, 70% confidence
    return vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO,
        num_hands=1, min_hand_detection_confidence=0.7, min_tracking_confidence=0.7))


def apply_filter(img, name):
    # Grayscale copy, used by the EDGE and CARTOON filters
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Sepia: warm, old-photo colours
    if name == "SEPIA": return np.clip(cv2.transform(img, SEPIA), 0, 255).astype(np.uint8)
    # Negative: flip every colour
    if name == "NEGATIVE": return 255 - img
    # Blur: soft, out-of-focus look
    if name == "BLUR": return cv2.GaussianBlur(img, (15, 15), 0)
    # Glitch: slide the blue channel left and the red channel right
    if name == "GLITCH": return cv2.merge([np.roll(img[:, :, 0], -10, 1), img[:, :, 1], np.roll(img[:, :, 2], 20, 1)])
    # Edge: white outlines, turned back into 3 colour channels so it can be shown and saved
    if name == "EDGE": return cv2.cvtColor(cv2.Canny(gray, 80, 160), cv2.COLOR_GRAY2BGR)
    # Cartoon: black outlines made from the blurred grayscale copy
    if name == "CARTOON":
        # Black-and-white outline mask
        outlines = cv2.adaptiveThreshold(cv2.medianBlur(gray, 7), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 2)
        # Smooth the colours, then keep them only where the outline mask is white
        smooth = cv2.bilateralFilter(img, 9, 75, 75); return cv2.bitwise_and(smooth, smooth, mask=outlines)
    # ORIGINAL (or any other name): no change
    return img


def near(a, b, gap):
    # True if two points are within "gap" pixels of each other
    return abs(a[0] - b[0]) < gap and abs(a[1] - b[1]) < gap


# Open the camera and load the hand tracker
cap, tracker = open_camera(), load_tracker()
# Start with no filter ("ORIGINAL"), and which filter each finger gives next (0 = first, 1 = second)
current, choice = "ORIGINAL", {f: 0 for f in FINGERS}
# Times of the last filter change, last photo and last frame; and "is the pinch still held?"
last_switch = last_photo = last_ts = 0; pinch_held = False

# Repeat for every video frame
while True:
    # Read a frame; stop if the camera fails
    ok, frame = cap.read()
    if not ok: break
    # Mirror like a selfie, and get the frame size
    frame = cv2.flip(frame, 1); h, w = frame.shape[:2]
    # Video mode needs a timestamp (milliseconds) that always goes up
    last_ts = max(int(time.monotonic() * 1000), last_ts + 1)
    # Find the hand (MediaPipe needs RGB)
    hands = tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)), last_ts).hand_landmarks
    # Current time, and no photo yet
    now, take_photo = time.time(), False

    # Only check gestures if a hand was found
    if hands:
        # Draw the hand's dots and lines
        vision.drawing_utils.draw_landmarks(frame, hands[0], vision.HandLandmarksConnections.HAND_CONNECTIONS)
        # Pixel position of each fingertip
        tip = {name: (int(hands[0][i].x * w), int(hands[0][i].y * h)) for name, i in TIPS.items()}
        # Pinch = thumb tip touching index tip
        pinch = near(tip["thumb"], tip["index"], 20)
        # A NEW pinch, at least 1.2 s after the last photo: take a photo
        if pinch and not pinch_held and now - last_photo > 1.2: take_photo, last_photo = True, now
        # Remember the pinch, so holding it doesn't take more photos
        pinch_held = pinch
        # Not pinching: which finger is the thumb touching? (None if none)
        finger = None if pinch else next((f for f in FINGERS if near(tip["thumb"], tip[f], 30)), None)
        # Touching a finger, at least 0.6 s after the last change: switch filter
        if finger and now - last_switch > 0.6:
            # Pick that finger's next filter, and swap its choice for next time
            current = FINGERS[finger][choice[finger]]; choice[finger] = 1 - choice[finger]
            # Remember when we switched
            last_switch = now; print("Filter:", current)

    # Apply the filter
    output = apply_filter(frame, current)
    # Show the live video with the filter name written on a copy
    cv2.imshow("Gesture Photo App (q = quit)", cv2.putText(output.copy(), current, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2))

    # Photo: save it, show it, and wait for a key
    if take_photo:
        # Save with the time in the name so photos don't overwrite each other
        name = f"picture_{int(now)}.jpg"; cv2.imwrite(name, output); print("Saved:", name)
        # Show the photo and wait for any key; q here quits the app
        cv2.imshow("Photo (press any key)", output); key = cv2.waitKey(0) & 0xFF
        # Close the photo window, and quit if q was pressed
        cv2.destroyWindow("Photo (press any key)")
        if key == ord("q"): break
    # Press q in the live window to quit
    if cv2.waitKey(1) & 0xFF == ord("q"): break

# Free the camera, close windows and close the tracker
cap.release(); cv2.destroyAllWindows(); tracker.close()
