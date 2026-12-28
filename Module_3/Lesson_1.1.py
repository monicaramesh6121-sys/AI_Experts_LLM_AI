#Real-Time Face Tracking and Counting People

# To make the code 
#pip uninstall -y opencv-python opencv-python-headless opencv-contrib-python opencv-contrib-python-headless
#pip install "opencv-contrib-python<5"

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. Works with Python 3.13 and OpenCV 4. OpenCV 5 REMOVED the Haar face detector, which causes
# ⚠️    "cv2 has no attribute CascadeClassifier". Install the right version once in the VS Code terminal:
# ⚠️    pip uninstall -y opencv-python opencv-python-headless opencv-contrib-python opencv-contrib-python-headless
# ⚠️    pip install "opencv-contrib-python<5"
# ⚠️ 2. That same OpenCV 4 also works with MediaPipe, so one install covers all the OpenCV lessons.
# ⚠️ 3. Uses the external camera if plugged in, otherwise the laptop camera. Close Zoom/Teams first.
# ⚠️ 4. Run on your own computer, NOT Google Colab (Colab has no webcam or windows). Press q to quit.

# Import OpenCV and os (to check if this is Windows)
import cv2, os

# Load OpenCV's built-in, pre-trained face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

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
    # Read one frame; stop if the camera fails
    ok, frame = cap.read()
    if not ok: break
    # Face detection works on grayscale (light/dark patterns), so convert the frame
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Find faces: returns one (x, y, width, height) box per face
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    # Draw a blue box around each face (colours are BGR, so (255, 0, 0) = blue)
    for (x, y, w, h) in faces: cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
    # Write the number of faces (= people) in the top-left corner
    cv2.putText(frame, f"People Count: {len(faces)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    # Show the frame in a window
    cv2.imshow("Face Tracking and Counting (q = quit)", frame)
    # Check for a key every 1 ms; q quits
    if cv2.waitKey(1) & 0xFF == ord("q"): break

# Free the camera and close the window
cap.release(); cv2.destroyAllWindows()
