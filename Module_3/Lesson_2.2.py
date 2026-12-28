# Enhancing Your Image Processing with Color Filters and Edge Detection

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13. Works with OpenCV 4 AND OpenCV 5. Install once in the VS Code terminal:
# ⚠️    pip install opencv-python
# ⚠️ 2. Uses the external camera if plugged in, else the laptop camera. No camera? It uses sample.jpg.
# ⚠️ 3. Run on your own computer, NOT Google Colab (Colab has no webcam or pop-up windows).
# ⚠️ 4. Click on the video window first, then press the keys (they are also shown on screen):
# ⚠️    Colour: o=Original r=Red g=Green b=Blue k=Gray e=Sepia
# ⚠️    Edges:  x=Sobel X  y=Sobel Y  s=Sobel  l=Laplacian  c=Canny  (+ / - change Canny thresholds)
# ⚠️    Other:  SPACE=side-by-side view  p=save picture  q=quit

# Import OpenCV, NumPy (number grids), os (files) and time (picture names)
import cv2, numpy as np, os, time

# Which key picks which filter
FILTERS = {"o": "ORIGINAL", "r": "RED", "g": "GREEN", "b": "BLUE", "k": "GRAY", "e": "SEPIA",
           "x": "SOBEL X", "y": "SOBEL Y", "s": "SOBEL", "l": "LAPLACIAN", "c": "CANNY"}
# Colour mix for sepia (old photo look), written for BGR order
SEPIA = np.array([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])


def apply_filter(img, name, low):
    # Grayscale copy: edge detection only needs brightness, not colour
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Colour tint: keep one channel (0 = blue, 1 = green, 2 = red), set the rest to 0
    if name in ("RED", "GREEN", "BLUE"):
        # Start with an all-black picture the same size
        out = np.zeros_like(img)
        # Copy across only the chosen channel
        ch = {"BLUE": 0, "GREEN": 1, "RED": 2}[name]; out[:, :, ch] = img[:, :, ch]; return out
    # Sepia: mix the three channels with fixed amounts (OpenCV keeps results within 0-255)
    if name == "SEPIA": return cv2.transform(img, SEPIA)
    # Gray: just the brightness
    if name == "GRAY": edges = gray
    # Sobel X: brightness changes left-to-right, so it finds VERTICAL edges
    elif name == "SOBEL X": edges = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3))
    # Sobel Y: brightness changes top-to-bottom, so it finds HORIZONTAL edges
    elif name == "SOBEL Y": edges = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3))
    # Sobel: both directions mixed half and half
    elif name == "SOBEL": edges = cv2.addWeighted(apply_filter(img, "SOBEL X", low)[:, :, 0], 0.5, apply_filter(img, "SOBEL Y", low)[:, :, 0], 0.5, 0)
    # Laplacian: edges in all directions at once (blur first, because it is very sensitive to noise)
    elif name == "LAPLACIAN": edges = cv2.convertScaleAbs(cv2.Laplacian(cv2.GaussianBlur(gray, (3, 3), 0), cv2.CV_64F))
    # Canny: thin, clean edges; weak threshold = low, strong threshold = low x 2
    elif name == "CANNY": edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), low, low * 2)
    # ORIGINAL: no change
    else: return img
    # Edge results have 1 channel: turn them back into 3 so they can be shown and joined with colour pictures
    return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)


def open_camera():
    # Try external cameras (1, 2) first, then the laptop camera (0)
    for n in [1, 2, 0]:
        # Open camera n (CAP_DSHOW works best for USB cameras on Windows)
        cap = cv2.VideoCapture(n, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
        # Keep it if it gives a picture (USB cameras may need a few tries to wake up)
        if any(cap.read()[0] for _ in range(10)): print("Using camera", n); return cap
        # Otherwise free it and try the next one
        cap.release()
    # No camera: we will use the sample photo instead
    print("No camera found - using sample.jpg"); return None


# Open a camera (or None), and load the sample photo as a backup
cap, sample = open_camera(), cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample.jpg"))
# Stop if there is neither a camera nor the sample photo
if cap is None and sample is None: raise SystemExit("No camera and no sample.jpg found.")
# Starting filter, Canny low threshold, and side-by-side view off
current, low, side_by_side = "ORIGINAL", 100, False

# Repeat for every frame
while True:
    # Take a camera frame, or a fresh copy of the sample photo
    ok, frame = cap.read() if cap else (True, sample.copy())
    if not ok: break
    # Mirror camera frames like a selfie
    if cap: frame = cv2.flip(frame, 1)
    # Apply the current filter
    out = apply_filter(frame, current, low)
    # Side-by-side view: original on the left, filtered on the right
    if side_by_side: out = np.hstack([frame, out])
    # Label: filter name, plus the thresholds when Canny is on
    label = current + (f"  (thresholds {low} / {low * 2})" if current == "CANNY" else "")
    # Write the label at the top in yellow, and the key help at the bottom in white
    cv2.putText(out, label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    cv2.putText(out, "o r g b k e | x y s l c | +/- SPACE p q", (10, out.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    # Show the result
    cv2.imshow("Filter Studio", out)

    # Wait 1 ms for a key and turn it into a letter
    key = chr(cv2.waitKey(1) & 0xFF)
    # q quits
    if key == "q": break
    # A filter key switches filter
    elif key in FILTERS: current = FILTERS[key]
    # + (or =, same key without Shift) raises the Canny thresholds, - lowers them (kept between 10 and 250)
    elif key in "+=": low = min(low + 10, 250)
    elif key == "-": low = max(low - 10, 10)
    # SPACE switches side-by-side view on or off
    elif key == " ": side_by_side = not side_by_side
    # p saves the current picture with the filter name and time
    elif key == "p": name = f"{current.replace(' ', '_').lower()}_{int(time.time())}.png"; cv2.imwrite(name, out); print("Saved", name)

# Free the camera (if there was one) and close the window
if cap: cap.release()
cv2.destroyAllWindows()
