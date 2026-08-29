# ─────────────────────────────────────────────
#  Spotify Gesture Controller – Configuration
# ─────────────────────────────────────────────
# 1. Go to https://developer.spotify.com/dashboard
# 2. Create an app → copy Client ID and Client Secret
# 3. Add  http://localhost:8888/callback  as a Redirect URI in the app settings

SPOTIFY_CLIENT_ID     = "YOUR_CLIENT_ID"
SPOTIFY_CLIENT_SECRET = "YOUR_CLIENT_SECRET"
SPOTIFY_REDIRECT_URI  = "http://localhost:8888/callback"

# Spotipy scope – what permissions we need
SPOTIFY_SCOPE = (
    "user-modify-playback-state "
    "user-read-playback-state "
    "user-read-currently-playing"
)

# ── Gesture detection tuning ──────────────────
# How many consecutive frames a gesture must be
# held before it triggers (reduces false positives)
GESTURE_HOLD_FRAMES = 8

# Minimum confidence for hand detection (0–1)
DETECTION_CONFIDENCE  = 0.75
TRACKING_CONFIDENCE   = 0.75

# Volume step per thumbs-up / thumbs-down (0–100)
VOLUME_STEP = 10

# Webcam index (0 = default camera)
CAMERA_INDEX = 0
