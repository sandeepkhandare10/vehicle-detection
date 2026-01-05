"""
Count vehicles in video detection results
"""

from vehicle_detection import VehicleDetector
import cv2

print("Running detection and counting vehicles per frame...\n")

detector = VehicleDetector(confidence=0.5)
results = detector.detect_video('SampleVideo.mp4', 'output_full_count.mp4', display=False)

print("\n" + "=" * 70)
print("VEHICLE COUNT SUMMARY")
print("=" * 70)

total_vehicles = 0
frame_counts = []

for frame_data in results:
    frame_num = frame_data['frame']
    detections = frame_data['detections']
    vehicle_count = len(detections)
    total_vehicles += vehicle_count
    frame_counts.append(vehicle_count)
    
    if frame_num % 100 == 0 or vehicle_count == 0:
        print(f"Frame {frame_num}: {vehicle_count} vehicles")

print(f"\n{'=' * 70}")
print(f"Total frames: {len(results)}")
print(f"Total vehicles detected: {total_vehicles}")
if frame_counts:
    print(f"Average vehicles per frame: {total_vehicles / len(results):.1f}")
    print(f"Max vehicles in a frame: {max(frame_counts)}")
    print(f"Min vehicles in a frame: {min(frame_counts)}")
print(f"{'=' * 70}")

# Verify output video
cap = cv2.VideoCapture('output_full_count.mp4')
frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"\nOutput video frames: {frames}")
cap.release()
