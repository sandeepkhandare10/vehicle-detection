"""
Advanced Vehicle Detection Analysis
Analyzes detection results and generates statistics
"""

import os
import json
import kagglehub
from vehicle_detection import VehicleDetector
from pathlib import Path
from collections import defaultdict

# Download dataset
print("Accessing vehicle detection dataset...")
dataset_path = kagglehub.dataset_download("pkdarabi/vehicle-detection-image-dataset")

# Initialize detector
print("Initializing YOLO detector...\n")
detector = VehicleDetector(model_name='yolov8n.pt', confidence=0.5)

# Create output directory
output_dir = os.path.join(os.getcwd(), "detection_analysis")
os.makedirs(output_dir, exist_ok=True)

# Statistics
stats = {
    'total_images': 0,
    'images_with_vehicles': 0,
    'total_vehicles': 0,
    'vehicles_by_class': defaultdict(int),
    'confidence_scores': [],
    'results': []
}

# Find all images
image_extensions = ('.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG')
image_files = []

for root, dirs, files in os.walk(dataset_path):
    for file in files:
        if file.endswith(image_extensions):
            image_files.append(os.path.join(root, file))

print(f"Found {len(image_files)} images in dataset\n")

# Process images
print("=" * 70)
print("ANALYZING IMAGES")
print("=" * 70)

for i, image_path in enumerate(image_files[:20], 1):  # Analyze first 20 images
    try:
        filename = os.path.basename(image_path)
        output_path = os.path.join(output_dir, f"analyzed_{filename}")
        
        # Run detection
        detections, img = detector.detect_image(image_path, output_path)
        
        stats['total_images'] += 1
        
        if detections:
            stats['images_with_vehicles'] += 1
            stats['total_vehicles'] += len(detections)
        
        # Collect statistics
        for det in detections:
            class_name = det['class']
            stats['vehicles_by_class'][class_name] += 1
            stats['confidence_scores'].append(det['confidence'])
        
        # Store result
        stats['results'].append({
            'filename': filename,
            'vehicle_count': len(detections),
            'detections': detections
        })
        
        # Print progress
        if i % 5 == 0:
            print(f"Progress: {i}/{len(image_files[:20])} images processed")
    
    except Exception as e:
        print(f"Error processing {filename}: {str(e)}")

# Generate report
print("\n" + "=" * 70)
print("DETECTION ANALYSIS REPORT")
print("=" * 70)
print(f"Total Images Analyzed: {stats['total_images']}")
print(f"Images with Vehicles: {stats['images_with_vehicles']}")
print(f"Total Vehicles Detected: {stats['total_vehicles']}")
print(f"Average Vehicles per Image: {stats['total_vehicles']/stats['total_images']:.2f}" if stats['total_images'] > 0 else "N/A")

print(f"\nVehicles by Class:")
for class_name, count in sorted(stats['vehicles_by_class'].items()):
    percentage = (count / stats['total_vehicles'] * 100) if stats['total_vehicles'] > 0 else 0
    print(f"  • {class_name}: {count} ({percentage:.1f}%)")

if stats['confidence_scores']:
    avg_confidence = sum(stats['confidence_scores']) / len(stats['confidence_scores'])
    min_confidence = min(stats['confidence_scores'])
    max_confidence = max(stats['confidence_scores'])
    print(f"\nConfidence Scores:")
    print(f"  • Average: {avg_confidence:.3f}")
    print(f"  • Min: {min_confidence:.3f}")
    print(f"  • Max: {max_confidence:.3f}")

# Save report
report_path = os.path.join(output_dir, "analysis_report.json")
with open(report_path, 'w') as f:
    # Convert defaultdict and sets to regular dicts for JSON
    report_data = {
        'total_images': stats['total_images'],
        'images_with_vehicles': stats['images_with_vehicles'],
        'total_vehicles': stats['total_vehicles'],
        'vehicles_by_class': dict(stats['vehicles_by_class']),
        'confidence_scores': stats['confidence_scores'],
        'results': stats['results']
    }
    json.dump(report_data, f, indent=2)

print(f"\nAnalysis report saved: {report_path}")
print(f"Analyzed images saved: {output_dir}")
print("=" * 70)
