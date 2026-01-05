"""
Interactive Vehicle Detection Tool
Allows you to detect vehicles in any image file
"""

import os
from vehicle_detection import VehicleDetector
from pathlib import Path

def main():
    print("=" * 70)
    print("INTERACTIVE VEHICLE DETECTION TOOL")
    print("=" * 70)
    
    # Initialize detector
    print("\nInitializing detector...")
    detector = VehicleDetector(confidence=0.5)
    
    # Create output directory
    output_dir = "detection_results"
    os.makedirs(output_dir, exist_ok=True)
    
    while True:
        print("\n" + "=" * 70)
        print("OPTIONS:")
        print("=" * 70)
        print("1. Detect vehicles in an image")
        print("2. List available images in current directory")
        print("3. Change confidence threshold")
        print("4. Exit")
        print("-" * 70)
        
        choice = input("Select an option (1-4): ").strip()
        
        if choice == '1':
            # Get image path from user
            image_path = input("\nEnter image file path (or press Enter for 'test_image.jpg'): ").strip()
            
            if not image_path:
                image_path = 'test_image.jpg'
            
            # Check if file exists
            if not os.path.exists(image_path):
                print(f"✗ Error: File not found: {image_path}")
                print(f"  Current directory: {os.getcwd()}")
                continue
            
            # Run detection
            print(f"\nProcessing: {image_path}")
            print("Please wait...")
            
            try:
                output_path = os.path.join(output_dir, f"detected_{os.path.basename(image_path)}")
                detections, img = detector.detect_image(image_path, output_path)
                
                print(f"\n✓ Detection complete!")
                print(f"  Output saved: {output_path}")
                print(f"  Vehicles found: {len(detections)}")
                
                if detections:
                    print(f"\n  Detections:")
                    for i, det in enumerate(detections, 1):
                        print(f"    {i}. {det['class']}: {det['confidence']:.2f} confidence")
                else:
                    print("  No vehicles detected in this image.")
                    print("  Try adjusting the confidence threshold or using a different image.")
            
            except Exception as e:
                print(f"✗ Error during detection: {str(e)}")
        
        elif choice == '2':
            # List available images
            print("\nAvailable image files:")
            print("-" * 70)
            
            image_extensions = ('.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG')
            image_files = [f for f in os.listdir('.') if f.endswith(image_extensions)]
            
            if image_files:
                for i, img_file in enumerate(image_files, 1):
                    size_kb = os.path.getsize(img_file) / 1024
                    print(f"  {i}. {img_file} ({size_kb:.1f} KB)")
            else:
                print("  No image files found in current directory.")
            
            print(f"\n  Current directory: {os.getcwd()}")
        
        elif choice == '3':
            # Change confidence threshold
            try:
                new_conf = float(input("\nEnter new confidence threshold (0.0-1.0): "))
                if 0 <= new_conf <= 1:
                    detector.confidence = new_conf
                    print(f"✓ Confidence threshold updated: {new_conf}")
                else:
                    print("✗ Value must be between 0.0 and 1.0")
            except ValueError:
                print("✗ Invalid input. Please enter a number between 0.0 and 1.0")
        
        elif choice == '4':
            print("\n✓ Exiting... Goodbye!")
            break
        
        else:
            print("✗ Invalid option. Please select 1-4.")

if __name__ == '__main__':
    main()
