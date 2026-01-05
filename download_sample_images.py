"""
Download sample vehicle images for testing
"""

import urllib.request
import os

# Sample vehicle image URLs (publicly available images)
sample_urls = [
    {
        'url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Golde_Winkel_Nordstand.jpg/1280px-Golde_Winkel_Nordstand.jpg',
        'filename': 'sample_car_1.jpg'
    },
    {
        'url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Cat03.jpg/1280px-Cat03.jpg',
        'filename': 'sample_car_2.jpg'
    }
]

print("Downloading sample vehicle images...\n")

for item in sample_urls:
    try:
        url = item['url']
        filename = item['filename']
        
        print(f"Downloading: {filename}")
        urllib.request.urlretrieve(url, filename)
        
        if os.path.exists(filename):
            size_mb = os.path.getsize(filename) / (1024 * 1024)
            print(f"  ✓ Saved: {filename} ({size_mb:.2f} MB)\n")
    except Exception as e:
        print(f"  ✗ Error: {str(e)}\n")

print("\nUsage in your script:")
print("  detector.detect_image('sample_car_1.jpg', 'output.jpg')")
print("  detector.detect_image('sample_car_2.jpg', 'output.jpg')")
