#Interactive Color Filters on Static Image
# pip install opencv-python
# pip install numpy
# pip install matplotlib
import cv2

image = cv2.imread('example.jpg')
print("Keys: r = red, g = green, b = blue, i = more red, d = less blue, o = original, q = quit")

result = image.copy()
while True:
    cv2.imshow('Colour Filters', result)
    key = chr(cv2.waitKey(0) & 0xFF)     # Wait for a key press
    result = image.copy()                 # Start again from the original

    if key == 'r':   result[:, :, 0:2] = 0                                # Remove blue & green
    elif key == 'g': result[:, :, [0, 2]] = 0                             # Remove blue & red
    elif key == 'b': result[:, :, 1:3] = 0                                # Remove green & red
    elif key == 'i': result[:, :, 2] = cv2.add(result[:, :, 2], 50)      # More red
    elif key == 'd': result[:, :, 0] = cv2.subtract(result[:, :, 0], 50)  # Less blue
    elif key == 'q': break

cv2.destroyAllWindows()