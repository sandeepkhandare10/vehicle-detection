"""Count vehicles crossing an ROI line in a video.

Usage examples:
python3 count_in_out_video.py -i input.mp4 -o counted.mp4
python3 count_in_out_video.py -i input.mp4 -o counted.mp4 --line 0,400,1280,400 --max-distance 80

If no `--line` is provided, a horizontal line at 2/3 of the frame height is used.
"""

import argparse
import math
import os
from typing import Tuple, Dict

import cv2

from vehicle_detection import VehicleDetector


def parse_args():
    p = argparse.ArgumentParser(description="Count vehicles crossing an ROI line in a video")
    p.add_argument('-i', '--input', required=True, help='Input video file')
    p.add_argument('-o', '--output', required=True, help='Output annotated video file')
    p.add_argument('--line', help='ROI line as x1,y1,x2,y2 (pixel coords)')
    p.add_argument('--confidence', type=float, default=0.5, help='Detection confidence threshold')
    p.add_argument('--display', action='store_true', help='Show frames while processing')
    p.add_argument('--play-output', action='store_true', help='Play output video after processing')
    p.add_argument('--save-line', action='store_true', help='Save the used ROI line to roi_line.txt')
    p.add_argument('--select-roi-line', '--select_roi_line', dest='select_roi_line', action='store_true', help='Launch interactive selector to draw ROI line')
    p.add_argument('--max-distance', type=int, default=80, help='Max matching distance in px')
    p.add_argument('--debug', action='store_true', help='Print per-frame debug info to console')
    p.add_argument('--count-direction', choices=['in', 'out', 'both'], default='both',
                   help='Which direction to count: "in", "out", or "both" (default)')
    p.add_argument('--classes', type=str, default='car,truck,bus,motorcycle,motorbike,bicycle,train',
                   help='Comma-separated class names to consider as vehicles (default: common vehicle classes)')
    return p.parse_args()


def centroid_from_bbox(bbox):
    # bbox: [x1, y1, x2, y2]
    x1, y1, x2, y2 = bbox
    cx = int((x1 + x2) / 2)
    cy = int((y1 + y2) / 2)
    return (cx, cy)


def side_of_line(pt: Tuple[int, int], line: Tuple[int, int, int, int]) -> float:
    # Signed distance (cross product) from point to line (x1,y1)-(x2,y2)
    x, y = pt
    x1, y1, x2, y2 = line
    return (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def main():
    args = parse_args()

    if not os.path.exists(args.input):
        raise SystemExit(f"Input video not found: {args.input}")

    detector = VehicleDetector(confidence=args.confidence)

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        raise SystemExit(f"Unable to open video: {args.input}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(args.output, fourcc, fps, (width, height))

    # Determine ROI line
    # Determine ROI line: prefer explicit arg, then roi_line.txt, then default
    # If requested, launch the interactive selector to create/update roi_line.txt
    if getattr(args, 'select_roi_line', False):
        import subprocess
        print('Launching ROI selector...')
        rc = subprocess.run(["python3", "select_roi_line.py", "-i", args.input])
        if rc.returncode != 0:
            raise SystemExit('ROI selector failed or was cancelled')

    if args.line:
        parts = [int(x) for x in args.line.split(',')]
        if len(parts) != 4:
            raise SystemExit('Line must be 4 comma-separated ints: x1,y1,x2,y2')
        line = tuple(parts)
    else:
        # try to read roi_line.txt
        roi_path = 'roi_line.txt'
        if os.path.exists(roi_path):
            try:
                with open(roi_path, 'r') as f:
                    txt = f.read().strip()
                parts = [int(x) for x in txt.split(',')]
                if len(parts) == 4:
                    line = tuple(parts)
                else:
                    raise ValueError('Invalid roi_line.txt contents')
            except Exception:
                # fallback to default horizontal line at 2/3 height
                line = (0, int(height * 2 / 3), width, int(height * 2 / 3))
        else:
            # default horizontal line at 2/3 height
            line = (0, int(height * 2 / 3), width, int(height * 2 / 3))

    tracks: Dict[int, Dict] = {}
    next_id = 1
    max_dist = max(10, args.max_distance)

    in_count = 0
    out_count = 0
    frame_idx = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # detect objects in frame
            try:
                detections, annotated = detector.detect_image(frame, None)
            except Exception:
                # If detect_image fails for array, try saving temporary file
                import tempfile
                tmpf = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
                cv2.imwrite(tmpf.name, frame)
                detections, annotated = detector.detect_image(tmpf.name, None)
                tmpf.close()
                os.unlink(tmpf.name)

            # build list of centroids from detections (filter by classes)
            new_centroids = []
            bboxes = []
            allowed = set([c.strip().lower() for c in args.classes.split(',') if c.strip()])
            for det in detections:
                cls_name = det.get('class') or ''
                if cls_name is None:
                    cls_name = ''
                if cls_name.lower() not in allowed:
                    if getattr(args, 'debug', False):
                        print(f" Skipping class={cls_name}")
                    continue
                bbox = det.get('bbox')
                if not bbox:
                    continue
                # bbox could be xyxy or other; ensure first 4
                x1, y1, x2, y2 = [float(v) for v in bbox[:4]]
                c = centroid_from_bbox((x1, y1, x2, y2))
                new_centroids.append(c)
                bboxes.append((int(x1), int(y1), int(x2), int(y2)))

            if getattr(args, 'debug', False):
                print(f"Frame {frame_idx}: detected {len(new_centroids)} boxes -> centroids={new_centroids}")

            # Match new centroids to existing tracks
            unmatched_new = set(range(len(new_centroids)))
            unmatched_tracks = set(tracks.keys())

            # Prepare distance matrix
            distances = []
            for ni, nc in enumerate(new_centroids):
                row = []
                for tid in tracks:
                    row.append((euclidean(nc, tracks[tid]['centroid']), ni, tid))
                distances.extend(row)

            # Greedy match by increasing distance
            distances.sort(key=lambda x: x[0])
            for dist, ni, tid in distances:
                if dist > max_dist:
                    continue
                if ni in unmatched_new and tid in unmatched_tracks:
                    # match
                    unmatched_new.remove(ni)
                    unmatched_tracks.remove(tid)
                    tracks[tid]['centroid'] = new_centroids[ni]
                    tracks[tid]['trace'].append(new_centroids[ni])

                    # Check crossing
                    prev_side = tracks[tid].get('last_side')
                    curr_side = side_of_line(new_centroids[ni], line)
                    if getattr(args, 'debug', False):
                        print(f" Match: tid={tid} dist={dist:.1f} prev_side={prev_side} curr_side={curr_side}")
                    if prev_side is None:
                        tracks[tid]['last_side'] = curr_side
                    else:
                        if prev_side == 0:
                            tracks[tid]['last_side'] = curr_side
                        elif (prev_side < 0 and curr_side > 0) or (prev_side > 0 and curr_side < 0):
                            # Crossing occurred
                            # Define direction: negative->positive = 'in'
                            if prev_side < 0 and curr_side > 0:
                                        # crossing direction determined as 'in'
                                        if args.count_direction in ('in', 'both'):
                                            in_count += 1
                                        if getattr(args, 'debug', False):
                                            print(f"  -> Crossing IN (tid={tid})")
                            else:
                                        # crossing direction determined as 'out'
                                        if args.count_direction in ('out', 'both'):
                                            out_count += 1
                                        if getattr(args, 'debug', False):
                                            print(f"  -> Crossing OUT (tid={tid})")
                            tracks[tid]['last_side'] = curr_side

            # Create new tracks for unmatched detections
            for ni in list(unmatched_new):
                tid = next_id
                next_id += 1
                tracks[tid] = {'centroid': new_centroids[ni], 'trace': [new_centroids[ni]], 'last_side': side_of_line(new_centroids[ni], line)}

            # Optionally: remove old tracks which haven't been updated — not implemented for brevity

            # Draw annotations on frame (use annotated if provided)
            if annotated is None:
                vis = frame.copy()
            else:
                vis = annotated.copy()

        
            # draw tracks and counts
            for tid, info in tracks.items():
                c = info['centroid']
                if c is None:
                    continue
                cv2.circle(vis, (int(c[0]), int(c[1])), 4, (255, 0, 0), -1)
                cv2.putText(vis, f"ID:{tid}", (int(c[0]) - 10, int(c[1]) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

            # draw bboxes
            for bbox in bboxes:
                x1b, y1b, x2b, y2b = bbox
                cv2.rectangle(vis, (x1b, y1b), (x2b, y2b), (20, 200, 10), 2)

            # overlay counts
            # cv2.putText(vis, f"IN: {in_count}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            # cv2.putText(vis, f"OUT: {out_count}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)

            out.write(vis)

            if args.display:
                cv2.imshow('Vehicle Count', vis)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print('Interrupted by user')
                    break

            # show progress on console every 50 frames
            frame_idx += 1
            if frame_idx % 50 == 0:
                print(f"Frame {frame_idx}: IN={in_count} OUT={out_count}")

        print(f"Finished. Total frames: {frame_idx}. IN={in_count} OUT={out_count}")

    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()

    # Optionally play output
    if getattr(args, 'play_output', False):
        try:
            _play_video(args.output)
        except Exception as e:
            print(f"Playback failed: {e}")

    # Optionally save the ROI line used
    if getattr(args, 'save_line', False):
        try:
            with open('roi_line.txt', 'w') as f:
                f.write(f"{line[0]},{line[1]},{line[2]},{line[3]}")
            print('Saved ROI line to roi_line.txt')
        except Exception as e:
            print(f'Failed to save roi_line.txt: {e}')


if __name__ == '__main__':
    main()
