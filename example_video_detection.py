
from vehicle_detection import VehicleDetector

detector = VehicleDetector(confidence=0.5)

results = detector.detect_video('SampleVideo.mp4', 'output_video.mp4', display=False , box_colors=(20,200,10))

print(f"\nProcessed {len(results)} frames")
for frame_data in results:
    if frame_data['detections']:
        print(f"Frame {frame_data['frame']}: {len(frame_data['detections'])} vehicles detected")
