"""ASCII eyes: particles gather into the eyes, hold, then scatter.

pip install opencv-python numpy
python ascii_eyes.py 27448.mp4            # live window (q to quit)
python ascii_eyes.py 27448.mp4 --save out.mp4
"""
import sys
import cv2
import numpy as np

VIDEO = sys.argv[1] if len(sys.argv) > 1 else "27448.mp4"
SAVE = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else None

ROTATE = cv2.ROTATE_90_COUNTERCLOCKWISE  # None if your video is upright
CROP = (385, 420, 1070, 640)              # x1, y1, x2, y2 after rotating; None = whole frame
CHARS = " .:-=+*#%@"
CW, CH, COLS = 8, 10, 140
FPS, SECONDS = 15, 10

cap = cv2.VideoCapture(VIDEO)
clahe = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8))
rng = np.random.default_rng(1)
start = None
out = None

for i in range(FPS * SECONDS):
    ok, frame = cap.read()
    if not ok:                            # loop the video
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ok, frame = cap.read()
        if not ok:
            sys.exit(f"Can't read {VIDEO}")
    if ROTATE is not None:
        frame = cv2.rotate(frame, ROTATE)
    if CROP:
        x1, y1, x2, y2 = CROP
        frame = frame[y1:y2, x1:x2]

    h, w = frame.shape[:2]
    rows = max(1, int(COLS * h / w * CW / CH))
    gray = clahe.apply(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    small = cv2.resize(gray, (COLS, rows), interpolation=cv2.INTER_AREA) / 255.0
    small = small ** 0.9                  # below 1 = brighter

    hsv = cv2.cvtColor(
        cv2.resize(frame, (COLS, rows), interpolation=cv2.INTER_AREA),
        cv2.COLOR_BGR2HSV,
    ).astype(float)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.8, 0, 255)          # richer colour
    hsv[..., 2] = np.clip(hsv[..., 2] * (0.9 + 0.35 * small), 0, 255)
    colors = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    W, H = COLS * CW, rows * CH
    ys, xs = np.mgrid[0:rows, 0:COLS]
    target = np.stack([xs * CW, ys * CH + CH], axis=-1).astype(float)
    if start is None:
        start = rng.random((rows, COLS, 2)) * (W, H)

    t = i / (FPS * SECONDS)
    p = np.clip(min(1, t / 0.25, (1 - t) / 0.2), 0, 1)
    p = p * p * (3 - 2 * p)               # smooth easing
    pos = start + (target - start) * p

    # soft colour behind the letters so the eyes stay recognisable
    canvas = (cv2.resize(colors, (W, H), interpolation=cv2.INTER_CUBIC) * (0.65 * p)).astype(np.uint8)
    for r in range(rows):
        for c in range(COLS):
            v = small[r, c]
            ch = CHARS[1 + int(v * (len(CHARS) - 2))]
            if ch != " ":
                color = np.minimum(colors[r, c] * 1.35 + 35, 255).tolist()
                cv2.putText(
                    canvas,
                    ch,
                    (int(pos[r, c, 0]), int(pos[r, c, 1])),
                    cv2.FONT_HERSHEY_PLAIN,
                    0.7,
                    color,
                    1,
                    cv2.LINE_AA,
                )

    if SAVE:
        if out is None:
            out = cv2.VideoWriter(SAVE, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
        out.write(canvas)
    else:
        cv2.imshow("ASCII eyes", canvas)
        if cv2.waitKey(1000 // FPS) & 0xFF == ord("q"):
            break

if out is not None:
    out.release()
cv2.destroyAllWindows()
