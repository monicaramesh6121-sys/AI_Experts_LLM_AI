# Real-Time Hand Gesture Detection

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13. Works with OpenCV 4 AND OpenCV 5. Install once:  pip install opencv-python
# ⚠️ 2. Uses the external camera if plugged in, else the laptop camera. Close Zoom/Teams first.
# ⚠️ 3. Run on your own computer, NOT Google Colab (Colab has no webcam or pop-up windows).
# ⚠️ 4. This finds the hand by SKIN COLOUR, so: use good, even light; use a plain background that
# ⚠️    is not skin-coloured (avoid wood, beige walls); your face is skin too, so keep the hand bigger/closer.
# ⚠️ 5. Skin tones differ: if the hand isn't found, adjust LOWER / UPPER below. Press q to quit.

# Import OpenCV, NumPy (number grids) and os (to check if this is Windows)
import cv2, numpy as np, os

# Skin colour range in HSV: Hue (colour) 0-20, Saturation 20-255, Value (brightness) 70-255
LOWER, UPPER = np.array([0, 20, 70], np.uint8), np.array([20, 255, 255], np.uint8)
# Ignore skin-coloured patches smaller than this many pixels (noise)
MIN_AREA = 3000
# 5x5 square used to clean small specks and holes out of the mask
KERNEL = np.ones((5, 5), np.uint8)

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

# Repeat for every video frame
while True:
    # Read a frame; stop if the camera fails
    ok, frame = cap.read()
    if not ok: break
    # Mirror like a selfie, so moving your hand right moves it right on screen
    frame = cv2.flip(frame, 1)
    # Convert to HSV: colour (hue) is kept separate from brightness, so skin is easier to pick out
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # Mask: white where the colour is inside the skin range, black everywhere else
    mask = cv2.inRange(hsv, LOWER, UPPER)
    # Clean the mask: "open" removes small white specks, "close" fills small black holes, blur smooths edges
    mask = cv2.medianBlur(cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL), cv2.MORPH_CLOSE, KERNEL), 5)
    # Keep only the skin-coloured parts of the frame
    skin = cv2.bitwise_and(frame, frame, mask=mask)
    # Find the outlines (contours) of all white areas in the mask
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # Pick the biggest outline (most likely the hand), if there are any
    hand = max(contours, key=cv2.contourArea) if contours else None

    # Only use it if it's big enough to be a hand
    if hand is not None and cv2.contourArea(hand) > MIN_AREA:
        # Smallest straight box around the hand
        x, y, w, h = cv2.boundingRect(hand)
        # Draw the hand's outline in blue and its box in green
        cv2.drawContours(frame, [hand], -1, (255, 0, 0), 2); cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        # Centre of the box, marked with a red dot and its position written beside it
        cx, cy = x + w // 2, y + h // 2
        cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1); cv2.putText(frame, f"({cx}, {cy})", (cx + 10, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # Show the tracked frame (left) and the skin-only picture (right) side by side in one window
    cv2.imshow("Hand tracker: original | skin filter (q = quit)", np.hstack([frame, skin]))
    # Check for a key every 1 ms; q quits
    if cv2.waitKey(1) & 0xFF == ord("q"): break

# Free the camera and close the window
cap.release(); cv2.destroyAllWindows()
