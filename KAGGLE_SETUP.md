# Kaggle Dataset Setup Guide

## Prerequisites

Before downloading the vehicle detection dataset from Kaggle, you need to set up authentication.

### Step 1: Create Kaggle Account
1. Go to https://www.kaggle.com
2. Create an account or log in

### Step 2: Get API Credentials
1. Go to **Settings** → **API** (https://www.kaggle.com/account/settings/api)
2. Click **"Create New API Token"**
3. This downloads a `kaggle.json` file

### Step 3: Place credentials file
Place the `kaggle.json` file in:
- **Windows**: `C:\Users\<YourUsername>\.kaggle\kaggle.json`
- **Linux/Mac**: `~/.kaggle/kaggle.json`

### Step 4: Set permissions (Windows)
In PowerShell (as Administrator):
```powershell
icacls "C:\Users\PC1\.kaggle\kaggle.json" /grant:r "%USERNAME%:F"
```

### Step 5: Download the dataset
Run the download script:
```powershell
C:/Users/PC1/AppData/Local/Programs/Python/Python314/python.exe download_dataset.py
```

## Dataset Information

**Dataset**: Vehicle Detection Image Dataset  
**Source**: https://www.kaggle.com/datasets/pkdarabi/vehicle-detection-image-dataset  
**Contents**: Images of vehicles for training YOLO models

## Using the Downloaded Dataset

Once downloaded, you can use it with the detector:

```python
from vehicle_detection import VehicleDetector
import os

detector = VehicleDetector(confidence=0.5)

# Get dataset path (modify based on your extraction)
dataset_path = "path/to/dataset"

# Process all images
for image_file in os.listdir(dataset_path):
    if image_file.endswith(('.jpg', '.png', '.jpeg')):
        image_path = os.path.join(dataset_path, image_file)
        detections, img = detector.detect_image(image_path, f"output_{image_file}")
        print(f"{image_file}: {len(detections)} vehicles found")
```

## Troubleshooting

- **Authentication Error**: Verify `kaggle.json` is in the correct location
- **Permission Denied**: Run the permission command above
- **Dataset Not Found**: Check the dataset name is correct
