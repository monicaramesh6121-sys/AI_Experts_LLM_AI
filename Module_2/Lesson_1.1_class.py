#pip install opencv-python
import cv2
import os

# Find the image in the same folder as this .py file
folder = os.path.dirname(os.path.abspath(__file__))

image = cv2.imread(os.path.join(folder, 'example.jpg'))

# Stop with a clear message if the image wasn't found
if image is None:
    print("Image not found! Put example.jpg in the same folder as this file.")
    exit()

# Show the image and its size
print("Image size (height, width, colours):", image.shape)
cv2.imshow('My Image', image)
cv2.waitKey(0)            # Wait until a key is pressed
cv2.destroyAllWindows()   # Close the window
