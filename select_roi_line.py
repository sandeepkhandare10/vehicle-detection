"""Interactive ROI line selector.

Click two points on the displayed first frame to define a line. Keys:
 - Left click: set point (first click = start, second click = end)
 - r: reset points
 - s or Enter: print/save coordinates and exit
 - q or ESC: exit without saving

Example:
 python3 select_roi_line.py -i SampleVideo.mp4

Output prints `x1,y1,x2,y2` to stdout so you can copy it into `--line`.
"""

import argparse
import cv2
import sys

pts = []


def click(event, x, y, flags, param):
    global pts
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(pts) >= 2:
            pts = []
        pts.append((x, y))


def parse_args():
    p = argparse.ArgumentParser(description='Select ROI line by clicking two points on first frame')
    p.add_argument('-i', '--input', required=True, help='Input video file or image')
    return p.parse_args()


def main():
    global pts
    args = parse_args()

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        # try to read as image
        img = cv2.imread(args.input)
        if img is None:
            print('Cannot open video or image:', args.input, file=sys.stderr)
            sys.exit(1)
    else:
        ret, img = cap.read()
        cap.release()
        if not ret:
            print('Failed to read first frame from video', file=sys.stderr)
            sys.exit(1)

    display = img.copy()
    cv2.namedWindow('Select ROI Line')
    cv2.setMouseCallback('Select ROI Line', click)

    print('Instructions: Left-click two points to set line. Press s or Enter to save, r to reset, q or ESC to quit.')

    while True:
        display = img.copy()
        if len(pts) >= 1:
            cv2.circle(display, pts[0], 5, (0, 255, 0), -1)
        if len(pts) == 2:
            cv2.circle(display, pts[1], 5, (0, 255, 0), -1)
            cv2.line(display, pts[0], pts[1], (0, 0, 255), 2)
            cv2.putText(display, f'{pts[0][0]},{pts[0][1]}', (pts[0][0]+5, pts[0][1]+15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255),1)
            cv2.putText(display, f'{pts[1][0]},{pts[1][1]}', (pts[1][0]+5, pts[1][1]+15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255),1)

        cv2.imshow('Select ROI Line', display)
        key = cv2.waitKey(10) & 0xFF
        if key == ord('r'):
            pts = []
        elif key == ord('s') or key == 13:
            if len(pts) == 2:
                x1, y1 = pts[0]
                x2, y2 = pts[1]
                coord = f"{x1},{y1},{x2},{y2}"
                print(coord)
                # Also write to file for convenience
                try:
                    with open('roi_line.txt', 'w') as f:
                        f.write(coord)
                except Exception:
                    pass
                break
            else:
                print('Need two points to save')
        elif key == ord('q') or key == 27:
            print('Cancelled')
            break

    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
