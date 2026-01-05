"""Run vehicle detection on a video file and save annotated output.

Usage examples:
python3 run_video_detection.py --input SampleVideo.mp4 --output output.mp4
python3 run_video_detection.py -i input.mp4 -o out.mp4 --confidence 0.4 --display
"""

import argparse
from vehicle_detection import VehicleDetector


def parse_args():
    p = argparse.ArgumentParser(description="Detect vehicles in a video and save annotated output")
    p.add_argument('-i', '--input', required=True, help='Path to input video file')
    p.add_argument('-o', '--output', required=True, help='Path to output video file')
    p.add_argument('-c', '--confidence', type=float, default=0.5, help='Detection confidence threshold')
    p.add_argument('--display', action='store_true', help='Show video while processing')
    p.add_argument('--box-colors', nargs=3, type=int, default=[20,200,10], help='Box color as three ints R G B')
    p.add_argument('--play-output', action='store_true', help='Play the output video file after processing')
    return p.parse_args()


def main(args):
    detector = VehicleDetector(confidence=args.confidence)

    print(f"Running detection on: {args.input}")
    print(f"Saving annotated video to: {args.output}")

    # Attempt to use a high-level detect_video API if provided by the detector
    try:
        results = detector.detect_video(args.input, args.output, display=args.display, box_colors=tuple(args.box_colors))
        print(f"Processed {len(results)} frames")
    except Exception as e:
        # Fall back if detect_video isn't available or fails
        print("High-level video API failed or not available. Falling back to frame-by-frame processing.")
        try:
            import cv2
            cap = cv2.VideoCapture(args.input)
            if not cap.isOpened():
                raise RuntimeError(f"Cannot open input video: {args.input}")

            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(args.output, fourcc, fps, (width, height))

            frame_idx = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                # detector.detect_image input expects filename or image; try passing frame if supported
                try:
                    detections, annotated = detector.detect_image(frame, None, box_colors=tuple(args.box_colors))
                except Exception:
                    # If detect_image requires filenames, temporarily save frame
                    import tempfile
                    import os
                    tmpf = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
                    cv2.imwrite(tmpf.name, frame)
                    detections, annotated = detector.detect_image(tmpf.name, None, box_colors=tuple(args.box_colors))
                    tmpf.close()
                    os.unlink(tmpf.name)

                if annotated is None:
                    # If detector returned frame in-place, use original frame
                    annotated = frame

                out.write(annotated)

                if args.display:
                    cv2.imshow('Vehicle Detection', annotated)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break

                frame_idx += 1
                if frame_idx % 50 == 0:
                    print(f"Processed {frame_idx} frames...")

            cap.release()
            out.release()
            if args.display:
                cv2.destroyAllWindows()
            print(f"Finished. Processed {frame_idx} frames.")
        except Exception as e2:
            print(f"Fallback processing failed: {e2}")
            raise


def _play_video(path: str):
    """Attempt to play a video file using OpenCV; fall back to mpv/vlc if available."""
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video for playback: {path}")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            cv2.imshow('Playback', frame)
            if cv2.waitKey(int(1000 / max(1, cap.get(cv2.CAP_PROP_FPS) or 25))) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()
        return
    except Exception:
        # Try external players
        import shutil, subprocess
        for cmd in ('mpv', 'vlc'):
            if shutil.which(cmd):
                try:
                    subprocess.run([cmd, path])
                    return
                except Exception:
                    continue
        raise RuntimeError('No available player found (OpenCV display failed, and mpv/vlc not installed)')


if __name__ == '__main__':
    args = parse_args()
    main(args)
    if getattr(args, 'play_output', False):
        try:
            print(f"Playing output: {args.output}")
            _play_video(args.output)
        except Exception as e:
            print(f"Playback failed: {e}")
