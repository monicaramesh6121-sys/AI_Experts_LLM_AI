# Image Manipulation Challenge

# ⚠️ WARNINGS - read before running:
# ⚠️ 1. For Python 3.13. Install once in the VS Code terminal (keep the quotes):
# ⚠️    pip install "opencv-contrib-python<5" matplotlib
# ⚠️ 2. Keep sample.jpg (or your own photo) in the same folder as this file.
# ⚠️    In Google Colab: upload the photo in the Files panel on the left first.
# ⚠️ 3. Works in BOTH VS Code and Google Colab: pictures are shown with Matplotlib, not cv2.imshow.
# ⚠️ 4. OpenCV stores colours as BGR, so we convert to RGB before showing (or colours look wrong).

# Import OpenCV (image tools), NumPy (number grids) and Matplotlib (showing pictures)
import cv2, numpy as np, matplotlib.pyplot as plt

# ---------------- Settings: change these to experiment ----------------
# The photo to edit
IMAGE = "sample_1.jpg"
# Rotation angle in degrees (positive = anticlockwise, negative = clockwise)
ANGLE = 30
# Area to keep when cropping: x, y (top-left corner), width, height - in pixels
CROP = (200, 150, 230, 200)
# How much to brighten or darken (0 to 255)
BRIGHT = 70

# ---------------- STEP 1: Load the photo ----------------
# Read the photo as a grid of BGR numbers (None if the file isn't found)
img = cv2.imread(IMAGE)
# Stop with a clear message if the photo is missing
if img is None: raise SystemExit(f"Can't find {IMAGE}. Put it in the same folder as this code.")
# Print its size: shape is (height, width, colour channels)
print("Original shape (height, width, channels):", img.shape)


# ---------------- STEP 2: Rotation ----------------
def rotate(image, angle):
    # Height and width of the image
    h, w = image.shape[:2]
    # Make the rotation matrix: turn around the centre, by "angle", keeping the size (scale 1.0)
    matrix = cv2.getRotationMatrix2D((w // 2, h // 2), angle, 1.0)
    # Apply the matrix to move every pixel, keeping the same window size
    return cv2.warpAffine(image, matrix, (w, h))


# ---------------- STEP 3: Cropping ----------------
def crop(image, x, y, width, height):
    # Keep rows y to y+height and columns x to x+width (rows come FIRST)
    return image[y:y + height, x:x + width]


# ---------------- STEP 4: Brightness ----------------
def brightness(image, amount):
    # A grid the same size as the photo, filled with the amount (always positive)
    shift = np.full(image.shape, abs(amount), np.uint8)
    # Add to brighten, subtract to darken (OpenCV stops at 255 and 0, so nothing wraps around)
    return cv2.add(image, shift) if amount > 0 else cv2.subtract(image, shift)


# ---------------- STEP 5: Make all the results ----------------
# Copy of the original with a green box showing where the crop will come from
x, y, cw, ch = CROP
marked = cv2.rectangle(img.copy(), (x, y), (x + cw, y + ch), (0, 255, 0), 3)
# Each result: (title, file name to save, picture)
results = [
    ("Original (green box = crop area)", "original_marked.jpg", marked),
    (f"Rotated {ANGLE} degrees", "rotated.jpg", rotate(img, ANGLE)),
    ("Rotated 90 degrees clockwise", "rotated_90.jpg", cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)),
    ("Cropped", "cropped.jpg", crop(img, *CROP)),
    (f"Brighter (+{BRIGHT})", "brighter.jpg", brightness(img, BRIGHT)),
    (f"Darker (-{BRIGHT})", "darker.jpg", brightness(img, -BRIGHT)),
]

# ---------------- STEP 6: Save, print and show ----------------
# Make a 12 x 7 inch canvas for 6 pictures
plt.figure(figsize=(12, 7))
# Go through each result with a number (1 to 6) for its spot in the grid
for number, (title, filename, picture) in enumerate(results, 1):
    # Save the picture as its own file
    cv2.imwrite(filename, picture)
    # Print its name and size, so you can see which operations change the size
    print(f"{title:<34} shape: {picture.shape}")
    # Choose spot "number" in a 2-row, 3-column grid
    plt.subplot(2, 3, number)
    # Convert BGR to RGB and draw the picture there
    plt.imshow(cv2.cvtColor(picture, cv2.COLOR_BGR2RGB))
    # Give it a title and hide the axes
    plt.title(title); plt.axis("off")
# Fit everything neatly, save the whole grid, and show it
plt.tight_layout(); plt.savefig("all_results.png"); plt.show()
