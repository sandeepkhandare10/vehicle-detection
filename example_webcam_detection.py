"""
Example: Real-time Webcam Detection with YOLO Vehicle Detector
This script demonstrates how to detect vehicles in real-time from your webcam.
Press 'q' to quit.
"""

from vehicle_detection import VehicleDetector

# Initialize the detector
detector = VehicleDetector(confidence=0.5)

# Start real-time detection from webcam
print("Starting webcam detection...")
print("Press 'q' to quit\n")
detector.detect_webcam()
