"""Minimal vehicle_detection compatibility wrapper.

Provides `VehicleDetector` with `detect_image` and `detect_video` used by examples.
Relies on `ultralytics` and `opencv-python`.
"""

from typing import Tuple, List, Dict, Optional
import os

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None

try:
    import cv2
    import numpy as np
except Exception:
    cv2 = None
    np = None


class VehicleDetector:
    def __init__(self, model_name: str = 'yolov8n.pt', confidence: float = 0.5):
        if YOLO is None:
            raise ImportError("Package 'ultralytics' is required. Install with: pip install ultralytics")
        if cv2 is None:
            raise ImportError("Package 'opencv-python' is required. Install with: pip install opencv-python")

        self.confidence = float(confidence)
        # Load model (this will download weights if they are not present)
        self.model = YOLO(model_name)
        # model.model.names may not exist in older/newer versions; fall back
        try:
            self.names = self.model.model.names
        except Exception:
            # default to numeric class ids
            self.names = {}

    def _results_to_detections(self, res) -> List[Dict]:
        detections = []
        boxes = getattr(res, 'boxes', None)
        if boxes is None:
            return detections

        # boxes.xyxy, boxes.conf, boxes.cls are typically torch tensors
        xyxy = getattr(boxes, 'xyxy', None)
        confs = getattr(boxes, 'conf', None)
        cls = getattr(boxes, 'cls', None)

        if xyxy is None:
            return detections

        try:
            xyxy = xyxy.cpu().numpy()
        except Exception:
            xyxy = np.array(xyxy)
        try:
            confs = confs.cpu().numpy()
        except Exception:
            confs = np.array(confs)
        try:
            cls = cls.cpu().numpy()
        except Exception:
            cls = np.array(cls)

        for bbox, conf, c in zip(xyxy, confs, cls):
            cls_id = int(c)
            detections.append({
                'bbox': [float(x) for x in bbox.tolist()],
                'confidence': float(conf),
                'class': self.names.get(cls_id, str(cls_id))
            })

        return detections

    def detect_image(self, input_image, output: Optional[str] = None, box_colors: Tuple[int, int, int] = (20, 200, 10)) -> Tuple[List[Dict], Optional[object]]:
        """Detect vehicles in an image.

        input_image: path to image file or numpy BGR array
        output: path to save annotated image (optional)
        Returns: (detections, annotated_image)
        - detections: list of dicts {bbox, confidence, class}
        - annotated_image: BGR numpy array (if available)
        """
        if isinstance(input_image, str):
            if not os.path.exists(input_image):
                raise FileNotFoundError(f"Image not found: {input_image}")
            img_bgr = cv2.imread(input_image)
            if img_bgr is None:
                raise RuntimeError(f"Failed to read image: {input_image}")
        else:
            img_bgr = input_image

        # Convert to RGB because ultralytics expects RGB
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

        # Run prediction
        results = self.model.predict(source=img_rgb, conf=self.confidence, verbose=False)
        if not results:
            return [], img_bgr
        res = results[0]

        # Get annotated image (RGB) and convert back to BGR
        try:
            annotated_rgb = res.plot()
            annotated_bgr = cv2.cvtColor(annotated_rgb, cv2.COLOR_RGB2BGR)
        except Exception:
            # If plot() not available, fall back to original
            annotated_bgr = img_bgr

        detections = self._results_to_detections(res)

        if output:
            cv2.imwrite(output, annotated_bgr)

        return detections, annotated_bgr

    def detect_video(self, input_path: str, output_path: str, display: bool = False, box_colors: Tuple[int, int, int] = (20, 200, 10)) -> List[Dict]:
        """Process video frame-by-frame and save annotated output.

        Returns a list with one entry per frame: {'frame': int, 'detections': [...]}
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Video not found: {input_path}")

        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {input_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        frame_idx = 0
        results_list = []
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            try:
                detections, annotated = self.detect_image(frame, None, box_colors=box_colors)
            except Exception:
                # If the detector fails on array input, write original frame
                detections = []
                annotated = frame

            out.write(annotated)

            if display:
                cv2.imshow('Vehicle Detection', annotated)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            results_list.append({'frame': frame_idx, 'detections': detections})
            frame_idx += 1
            if frame_idx % 100 == 0:
                print(f"Processed {frame_idx} frames...")

        cap.release()
        out.release()
        if display:
            cv2.destroyAllWindows()

        return results_list
