# 🎵 Spotify Gesture Controller

Control Spotify with hand gestures via your webcam — no touching required.

---

## Gestures

| Gesture | Action |
|---|---|
| ✊ Fist | Play / Pause |
| ✋ Open Palm | Play / Pause |
| 👍 Thumbs Up | Volume Up |
| 👎 Thumbs Down | Volume Down |
| 👉 Point Right | Next Track |
| 👈 Point Left | Previous Track |

---

## Setup

### 1 — Clone / download the project

```bash
git clone <https://github.com/KhushiOjha2007/practice2.0.git>
cd spotify-gesture-control
```

### 2 — Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### 4 — Create a Spotify Developer App

1. Go to <https://developer.spotify.com/dashboard>
2. Click **Create App**
3. Set the **Redirect URI** to `http://localhost:8888/callback`
4. Copy your **Client ID** and **Client Secret**

### 5 — Add credentials to `config.py`

```python
SPOTIFY_CLIENT_ID     = "your_client_id_here"
SPOTIFY_CLIENT_SECRET = "your_client_secret_here"
SPOTIFY_REDIRECT_URI  = "http://localhost:8888/callback"
```

### 6 — Run

```bash
python main.py
```

The first run opens a browser to authorise your Spotify account.
A `.cache` file is saved so you only authenticate once.

Press **Q** to quit.

---

## How it works

```
Webcam → OpenCV frame → MediaPipe hand landmarks
       → Gesture classifier → Spotipy API call → Spotify
```

- **MediaPipe** detects 21 hand landmarks per frame.
- The classifier checks which fingers are extended and the thumb direction.
- A gesture must be held for `GESTURE_HOLD_FRAMES` consecutive frames before
  triggering (default 8 ≈ 0.27 s at 30 fps) to avoid false positives.
- A cooldown of 1.5 s prevents the same gesture from firing repeatedly.

---

## Configuration (`config.py`)

| Key | Default | Description |
|---|---|---|
| `GESTURE_HOLD_FRAMES` | 8 | Frames a gesture must be stable before triggering |
| `DETECTION_CONFIDENCE` | 0.75 | MediaPipe detection threshold |
| `TRACKING_CONFIDENCE` | 0.75 | MediaPipe tracking threshold |
| `VOLUME_STEP` | 10 | Volume change per gesture (%) |
| `CAMERA_INDEX` | 0 | Webcam index |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "No active device" error | Open Spotify and start playing something first |
| Poor gesture detection | Improve lighting; keep hand against plain background |
| Camera not opening | Change `CAMERA_INDEX` in `config.py` to `1` or `2` |
| Auth loop | Delete `.cache` file and re-authenticate |
