"""
Download Vehicle Detection Dataset from Kaggle
This script downloads the vehicle detection image dataset from Kaggle.
"""

import kagglehub
import os

# Download latest version of the dataset
print("Downloading vehicle detection dataset from Kaggle...")
path = kagglehub.dataset_download("pkdarabi/vehicle-detection-image-dataset")

print(f"\n✓ Dataset downloaded successfully!")
print(f"Path to dataset files: {path}")

# List the contents
if os.path.exists(path):
    print(f"\nDataset contents:")
    for item in os.listdir(path):
        item_path = os.path.join(path, item)
        if os.path.isdir(item_path):
            print(f"  📁 {item}/")
        else:
            print(f"  📄 {item}")
