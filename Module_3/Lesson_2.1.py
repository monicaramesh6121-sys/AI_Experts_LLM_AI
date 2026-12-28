# Real-Time Color Filters and Edge Detection

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13 + OpenCV 4. Install once in the VS Code terminal (keep the quotes):
# ⚠️    pip install "opencv-contrib-python<5"
# ⚠️ 2. Uses the external camera if plugged in, otherwise the laptop camera. Close Zoom/Teams first.
# ⚠️ 3. Run on your own computer, NOT Google Colab (Colab has no webcam or pop-up windows).
# ⚠️ 4. Click on the video window first, then press the keys:
# ⚠️    o = Original | r = Red | g = Green | b = Blue | s = Sobel | c = Canny | t = Cartoon | q = Quit

# Import OpenCV and os (to check if this is Windows)
import cv2, os

# Which key picks which filter
KEYS = {"o": "ORIGINAL", "r": "RED", "g": "GREEN", "b": "BLUE", "s": "SOBEL", "c": "CANNY", "t": "CARTOON"}


def apply_filter(img, name):
    # Grayscale copy, used by the edge and cartoon filters
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Colour tints: keep one BGR channel (0 = blue, 1 = green, 2 = red) and set the other two to 0
    if name in ("RED", "GREEN", "BLUE"):
        # Copy the frame so the original isn't changed
        tinted = img.copy()
        # Find which channel to keep
        keep = {"BLUE": 0, "GREEN": 1, "RED": 2}[name]
        # Set every other channel to 0
        for ch in range(3):
            if ch != keep: tinted[:, :, ch] = 0
        # Send back the tinted frame
        return tinted
    # Sobel: edges going left-right (x) and up-down (y), combined into one picture
    if name == "SOBEL":
        # convertScaleAbs turns negative edge values positive and fits them into 0-255
        sx, sy = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)), cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3))
        # Mix the two halves equally, then turn back into 3 channels for showing
        return cv2.cvtColor(cv2.addWeighted(sx, 0.5, sy, 0.5, 0), cv2.COLOR_GRAY2BGR)
    # Canny: thin, clean white edges (100 and 200 are the weak / strong edge thresholds)
    if name == "CANNY": return cv2.cvtColor(cv2.Canny(gray, 100, 200), cv2.COLOR_GRAY2BGR)
    # Cartoon: dark outlines from a blurred grayscale copy...
    if name == "CARTOON":
        # Black-and-white outline mask
        edges = cv2.adaptiveThreshold(cv2.medianBlur(gray, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
        # ...plus smooth, flat colours, kept only where the mask is white
        color = cv2.bilateralFilter(img, 9, 300, 300); return cv2.bitwise_and(color, color, mask=edges)
    # ORIGINAL (or anything else): no change
    return img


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

# Start with no filter, and print the controls
current = "ORIGINAL"; print("Keys: o=Original r=Red g=Green b=Blue s=Sobel c=Canny t=Cartoon q=Quit")

# Repeat for every video frame
while True:
    # Read a frame; stop if the camera fails
    ok, frame = cap.read()
    if not ok: break
    # Apply the current filter
    out = apply_filter(frame, current)
    # Write the filter name in the top-left corner, then show the frame
    cv2.putText(out, current, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2); cv2.imshow("Filter Camera", out)
    # Check for a key press (1 ms) and turn it into a letter
    key = chr(cv2.waitKey(1) & 0xFF)
    # q quits; any filter key switches filter
    if key == "q": break
    if key in KEYS: current = KEYS[key]

# Free the camera and close the window
cap.release(); cv2.destroyAllWindows()
