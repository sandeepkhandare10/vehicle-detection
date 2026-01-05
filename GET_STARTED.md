# Getting Started - Test Your Detector

## What Just Happened

✓ Created test image (`test_image.jpg`)
✓ Created interactive detection tool
✓ Successfully ran vehicle detection

The test image doesn't contain real vehicles, so no detections were found - this is correct behavior!

---

## Next Steps: Use Real Vehicle Images

### Option 1: Interactive Tool (Recommended)
```powershell
C:/Users/PC1/AppData/Local/Programs/Python/Python314/python.exe interactive_detector.py
```

This allows you to:
- Select any image file to process
- See available images in the directory
- Adjust confidence threshold
- View results directly

### Option 2: Test with Dataset Images
```powershell
C:/Users/PC1/AppData/Local/Programs/Python/Python314/python.exe process_dataset.py
```

Uses images from the Kaggle dataset (already downloaded).

### Option 3: Use Your Own Image
1. Place your image in: `C:\Users\PC1\Desktop\yolo1\`
2. Edit `example_image_detection.py`
3. Change line: `detections, img = detector.detect_image('test_image.jpg', 'output.jpg')`
4. To: `detections, img = detector.detect_image('your_image.jpg', 'output.jpg')`
5. Run: 
   ```powershell
   C:/Users/PC1/AppData/Local/Programs/Python/Python314/python.exe example_image_detection.py
   ```

---

## Where to Find Images

### Option A: Use Your Own Photos
- Photos from your phone/camera
- Screenshots
- Any JPEG, PNG, or JPG image

### Option B: Dataset Images
Already downloaded from Kaggle! Located at:
```
C:\Users\PC1\.cache\kagglehub\datasets\pkdarabi\vehicle-detection-image-dataset
```

### Option C: Search Online
- Google Images (vehicle photos)
- Pexels, Unsplash (free stock photos)
- Pixabay (free images)

Save any image to `C:\Users\PC1\Desktop\yolo1\` and it will work!

---

## Example Commands

**List all images in directory:**
```powershell
Get-ChildItem -Filter "*.jpg"
```

**View an image:**
```powershell
Invoke-Item test_image.jpg
```

**Check output results:**
```powershell
Get-ChildItem detection_results\
```

---

## Troubleshooting

**No vehicles detected?**
- Lower confidence threshold (try 0.3 or 0.4)
- Use dataset images (guaranteed to have vehicles)
- Check image quality and lighting

**File not found error?**
- Ensure image is in the project directory
- Check correct filename and extension
- Use full path if image is elsewhere

**Script crashes?**
- Check image format (must be JPG, PNG, or JPEG)
- Ensure image file isn't corrupted
- Try with test_image.jpg first

---

## Available Tools

| Script | Purpose |
|--------|---------|
| `interactive_detector.py` | Interactive menu-driven detection |
| `example_image_detection.py` | Single image detection |
| `example_video_detection.py` | Video processing |
| `example_webcam_detection.py` | Live webcam detection |
| `process_dataset.py` | Batch process Kaggle dataset |
| `analyze_detections.py` | Generate detailed statistics |

---

**Ready?** Run the interactive tool:
```powershell
C:/Users/PC1/AppData/Local/Programs/Python/Python314/python.exe interactive_detector.py
```
