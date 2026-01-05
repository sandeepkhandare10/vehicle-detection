"""
Example: Image Detection with YOLO Vehicle Detector
This script demonstrates how to detect vehicles in an image.
"""

from vehicle_detection import VehicleDetector

detector = VehicleDetector(confidence=0.5)

detections, img = detector.detect_image('test_image.png', 'output.png' , box_colors=(20,200,10))

print(f"\nFound {len(detections)} vehicles in the image")
for i, det in enumerate(detections, 1):
    print(f"  {i}. {det['class']}: {det['confidence']:.2f} confidence")
