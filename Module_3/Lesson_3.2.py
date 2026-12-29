# Implementing Gesture Control with OpenCV

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13. Works with OpenCV 4 AND OpenCV 5. Install once:  pip install opencv-python
# ⚠️ 2. Run on your own computer, NOT Google Colab (Colab has no webcam or pop-up windows).
# ⚠️ 3. The hand is found by SKIN COLOUR: use good light and a plain, non-skin-coloured background.
# ⚠️    Keep your face out of view, or keep your hand closer to the camera than your face.
# ⚠️ 4. CALIBRATE FIRST: hold your palm inside the yellow box and press k.
# ⚠️ 5. Gestures: 1 finger = draw | 2 fingers = move the ball | 3 fingers = change colour | open hand or fist = stop
# ⚠️    Keys: k = calibrate | c = clear drawing | q = quit (click on the video window first)

# Import OpenCV, NumPy (number grids), math (angles), os (Windows check) and time (colour-change delay)
import cv2, numpy as np, math, os, time

# Starting skin range in HSV (Hue, Saturation, Value) - replaced when you calibrate with k
lower, upper = np.array([0, 20, 70]), np.array([20, 255, 255])
# Calibration box (x, y, width, height), smallest hand size in pixels, and the mask-cleaning square
BOX, MIN_AREA, KERNEL = (40, 120, 80, 80), 3000, np.ones((5, 5), np.uint8)
# Drawing colours in BGR (blue, green, red, yellow)
COLOURS = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 255, 255)]


def count_gaps(hand):
    # Convex hull = the outline you'd get by stretching a rubber band around the hand
    hull = cv2.convexHull(hand, returnPoints=False)
    # Defects = the dips between the hull and the hand, such as the gaps between fingers
    try: defects = cv2.convexityDefects(hand, hull)
    # Very rough outlines can make OpenCV give an error: treat that as "no gaps"
    except cv2.error: return 0
    # No dips at all
    if defects is None: return 0
    # Count only deep, narrow dips (real finger gaps)
    gaps = 0
    # reshape(-1, 4) gives one row of 4 numbers per dip (OpenCV 4 and 5 shape the result differently)
    for start, end, far, depth in defects.reshape(-1, 4):
        # The two fingertips either side of the gap, and the bottom of the gap
        a, b, c = hand[start][0], hand[end][0], hand[far][0]
        # Side lengths of the triangle tip - gap - tip
        ab, ac, bc = math.dist(a, b), math.dist(a, c), math.dist(b, c)
        # Angle at the bottom of the gap (cosine rule); fingers make an angle under 90 degrees
        angle = math.degrees(math.acos(max(-1, min(1, (ac**2 + bc**2 - ab**2) / (2 * ac * bc + 1e-6)))))
        # depth is stored x256, so 20*256 means "at least 20 pixels deep"
        if angle < 90 and depth > 20 * 256: gaps += 1
    # Send back the number of finger gaps
    return gaps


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

# Drawing layer (made on the first frame), last fingertip, ball position, colour number, last colour change
canvas, last_tip, ball, colour, last_change = None, None, (320, 240), 0, 0

# Repeat for every video frame
while True:
    # Read a frame, stop if the camera fails, and mirror it like a selfie
    ok, frame = cap.read()
    if not ok: break
    frame = cv2.flip(frame, 1)
    # Make the empty (black) drawing layer the same size as the frame, once
    if canvas is None: canvas = np.zeros_like(frame)

    # STEP 1 - Colour filter: white where the colour is skin, black elsewhere
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, lower, upper)
    # Clean the mask: remove small specks, fill small holes, smooth the edges
    mask = cv2.medianBlur(cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL), cv2.MORPH_CLOSE, KERNEL), 5)

    # STEP 2 - Contours: outlines of the white areas; the biggest one should be the hand
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hand = max(contours, key=cv2.contourArea) if contours else None
    # Default when no hand is seen
    gesture, tip = "NO HAND", None

    # Only continue if the biggest outline is big enough to be a hand
    if hand is not None and cv2.contourArea(hand) > MIN_AREA:
        # STEP 3 - Fingertip: the highest point of the hand outline (smallest y)
        tip = tuple(int(v) for v in hand[hand[:, :, 1].argmin()][0])
        # STEP 4 - Count fingers from the gaps between them
        gaps = count_gaps(hand)
        # Solidity = hand area / rubber-band area: a fist is nearly solid, one raised finger is not
        solidity = cv2.contourArea(hand) / max(cv2.contourArea(cv2.convexHull(hand)), 1)
        # STEP 5 - Turn the finger count into a gesture name
        gesture = {0: "DRAW" if solidity < 0.85 else "STOP (fist)", 1: "MOVE BALL", 2: "CHANGE COLOUR"}.get(gaps, "STOP (open hand)")
        # Draw the hand outline in white and the fingertip as a coloured dot
        cv2.drawContours(frame, [hand], -1, (255, 255, 255), 2); cv2.circle(frame, tip, 8, COLOURS[colour], -1)

    # STEP 6 - Actions
    # Draw: join the last fingertip position to this one with a line on the drawing layer
    if gesture == "DRAW" and last_tip: cv2.line(canvas, last_tip, tip, COLOURS[colour], 6)
    # Move: the ball jumps to the fingertip
    if gesture == "MOVE BALL": ball = tip
    # Change colour: next colour, at most once per second so it doesn't flicker through them all
    if gesture == "CHANGE COLOUR" and time.time() - last_change > 1: colour, last_change = (colour + 1) % len(COLOURS), time.time()
    # Remember the fingertip only while drawing (so lines don't jump when you start again)
    last_tip = tip if gesture == "DRAW" else None

    # Put the drawing on top of the video: wherever the layer isn't black, use the layer's colour
    frame[canvas.any(axis=2)] = canvas[canvas.any(axis=2)]
    # Draw the ball, the calibration box, and the gesture name
    cv2.circle(frame, ball, 30, (0, 140, 255), -1)
    x, y, w, h = BOX; cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
    cv2.putText(frame, gesture, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, COLOURS[colour], 2)
    cv2.putText(frame, "k = calibrate (palm in box) | c = clear | q = quit", (10, frame.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    # Show the video (left) and the skin mask (right) side by side
    cv2.imshow("Air Draw (left: camera, right: skin mask)", np.hstack([frame, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)]))

    # Check for a key every 1 ms
    key = cv2.waitKey(1) & 0xFF
    # q quits, c clears the drawing
    if key == ord("q"): break
    if key == ord("c"): canvas[:] = 0
    # k calibrates: measure the average skin colour inside the box and allow a range around it
    if key == ord("k"):
        # Average and spread of H, S and V inside the box
        mean, std = cv2.meanStdDev(hsv[y:y + h, x:x + w])
        # New range = average +/- 2.5 x spread (at least +/- 10), kept inside HSV's limits
        spread = np.maximum(2.5 * std.flatten(), 10)
        lower, upper = np.clip(mean.flatten() - spread, 0, 255), np.clip(mean.flatten() + spread, 0, [179, 255, 255])
        # Show the new range in the terminal
        print("Calibrated skin range:", lower.astype(int), "to", upper.astype(int))

# Free the camera and close the window
cap.release(); cv2.destroyAllWindows()
