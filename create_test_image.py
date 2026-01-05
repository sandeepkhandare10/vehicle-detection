"""
Create a test image for vehicle detection
"""

import cv2
import numpy as np

# Create a simple test image with colored squares
width, height = 800, 600
image = np.ones((height, width, 3), dtype=np.uint8) * 255

# Add some colored rectangles to simulate vehicles
cv2.rectangle(image, (50, 100), (200, 250), (0, 0, 255), -1)  # Blue rectangle
cv2.rectangle(image, (250, 150), (450, 300), (0, 255, 0), -1)  # Green rectangle
cv2.rectangle(image, (500, 80), (700, 280), (255, 0, 0), -1)   # Red rectangle

# Add text
cv2.putText(image, 'Test Image for Vehicle Detection', (150, 50), 
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
cv2.putText(image, 'Colored rectangles simulate vehicles', (180, 350), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)

# Save the test image
cv2.imwrite('test_image.jpg', image)
print("✓ Test image created: test_image.jpg")
print(f"  Resolution: {width}x{height}")
print("  Contains colored rectangles for testing")
