#Edge detection & Filtering with openCV
import cv2

image = cv2.imread('example.jpg')
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)    # Black-and-white copy

print("1. Sobel edges\n2. Canny edges\n3. Laplacian edges\n4. Gaussian blur\n5. Median blur\n6. Exit")

while True:
    choice = input("Enter your choice (1-6): ")

    if choice == '1':
        sx = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 1, 0))   # Left-right edges
        sy = cv2.convertScaleAbs(cv2.Sobel(gray, cv2.CV_64F, 0, 1))   # Up-down edges
        result = sx | sy                                              # Combine both
    elif choice == '2':
        result = cv2.Canny(gray, 100, 200)                            # Clean, thin edges
    elif choice == '3':
        result = cv2.convertScaleAbs(cv2.Laplacian(gray, cv2.CV_64F)) # All-direction edges
    elif choice == '4':
        result = cv2.GaussianBlur(image, (15, 15), 0)                 # Soft blur
    elif choice == '5':
        result = cv2.medianBlur(image, 15)                            # Removes specks/noise
    elif choice == '6':
        break
    else:
        print("Please type a number from 1 to 6.")
        continue

    cv2.imshow('Result', result)      # Show the result
    cv2.waitKey(0)                    # Press any key to close it
    cv2.destroyAllWindows()