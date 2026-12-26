# ASCII Eyes

An OpenCV effect that turns video frames into coloured ASCII particles. The
particles gather into the eyes, hold briefly, then scatter.

## Install

```bash
python -m pip install -r requirements.txt
```

## Run

Place a video beside the script and run:

```bash
python ascii_eyes.py 27448.mp4
```

Press `q` to quit the live window.

To save the 10-second 15 FPS loop:

```bash
python ascii_eyes.py 27448.mp4 --save out.mp4
```

The default rotation and crop values can be adjusted at the top of
`ascii_eyes.py`.
