"""
main.py
Entry point – reads webcam, detects gestures, controls Spotify.

Run:
    python main.py
"""

import cv2
import time
from collections import deque

from config import GESTURE_HOLD_FRAMES, CAMERA_INDEX
from gesture_detector import GestureDetector
from spotify_controller import SpotifyController

# ── Gesture → Spotify action mapping ─────────────────────────────────────
GESTURE_ACTIONS = {
    "fist":        "toggle_play_pause",
    "open_palm":   "toggle_play_pause",
    "thumbs_up":   "volume_up",
    "thumbs_down": "volume_down",
    "point_right": "next_track",
    "point_left":  "previous_track",
}

# Friendly labels for on-screen display
GESTURE_LABELS = {
    "fist":        "✊  Play / Pause",
    "open_palm":   "✋  Play / Pause",
    "thumbs_up":   "👍  Volume Up",
    "thumbs_down": "👎  Volume Down",
    "point_right": "👉  Next Track",
    "point_left":  "👈  Prev Track",
    "unknown":     "...",
    "none":        "",
}

# Cooldown in seconds between repeated triggers of the same gesture
COOLDOWN = 1.5


def draw_hud(frame, gesture: str, track_info: dict, last_action: str):
    """Overlay gesture name, track info, and last action on the frame."""
    h, w = frame.shape[:2]

    # Semi-transparent top bar
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 70), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

    # Track info
    status = "▶" if track_info["is_playing"] else "⏸"
    track_str = f"{status}  {track_info['track']}  —  {track_info['artist']}"
    cv2.putText(frame, track_str, (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    vol_str = f"Vol: {track_info['volume']}%"
    cv2.putText(frame, vol_str, (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)

    # Semi-transparent bottom bar
    overlay2 = frame.copy()
    cv2.rectangle(overlay2, (0, h - 70), (w, h), (0, 0, 0), -1)
    cv2.addWeighted(overlay2, 0.5, frame, 0.5, 0, frame)

    # Current gesture
    label = GESTURE_LABELS.get(gesture, gesture)
    cv2.putText(frame, f"Gesture: {label}", (10, h - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 180), 2, cv2.LINE_AA)

    # Last triggered action
    if last_action:
        cv2.putText(frame, f"Action: {last_action}", (10, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 220, 0), 1, cv2.LINE_AA)


def main():
    print("Connecting to Spotify…")
    spotify = SpotifyController()
    print("Spotify connected ✓")

    detector = GestureDetector()
    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        print(f"ERROR: cannot open camera index {CAMERA_INDEX}")
        return

    # Rolling buffer to require GESTURE_HOLD_FRAMES consecutive identical frames
    gesture_buffer: deque = deque(maxlen=GESTURE_HOLD_FRAMES)
    last_triggered_gesture = ""
    last_trigger_time = 0.0
    last_action_label = ""

    # Refresh track info every N frames to reduce API calls
    track_info = spotify.get_current_track_info()
    frame_count = 0
    INFO_REFRESH_FRAMES = 30

    print("\nPress  Q  to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)  # mirror for natural interaction
        frame, gesture = detector.process_frame(frame)

        gesture_buffer.append(gesture)

        # Trigger only when the buffer is full and all entries agree
        if len(gesture_buffer) == GESTURE_HOLD_FRAMES:
            stable_gesture = gesture_buffer[0]
            if all(g == stable_gesture for g in gesture_buffer):
                if stable_gesture in GESTURE_ACTIONS:
                    now = time.time()
                    # Prevent re-triggering same gesture within cooldown window
                    if not (stable_gesture == last_triggered_gesture
                            and now - last_trigger_time < COOLDOWN):
                        action_name = GESTURE_ACTIONS[stable_gesture]
                        action_fn = getattr(spotify, action_name)
                        action_fn()

                        last_triggered_gesture = stable_gesture
                        last_trigger_time      = now
                        last_action_label      = GESTURE_LABELS[stable_gesture]

                        # Immediately refresh track info after an action
                        track_info = spotify.get_current_track_info()
                        gesture_buffer.clear()

        # Periodically refresh track info
        frame_count += 1
        if frame_count % INFO_REFRESH_FRAMES == 0:
            track_info = spotify.get_current_track_info()

        draw_hud(frame, gesture, track_info, last_action_label)
        cv2.imshow("Spotify Gesture Controller", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    detector.release()
    cv2.destroyAllWindows()
    print("Exited.")


if __name__ == "__main__":
    main()
