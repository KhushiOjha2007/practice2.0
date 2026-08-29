"""
gesture_detector.py
Uses MediaPipe Hands to detect hand landmarks and classify gestures.

Landmark indices (MediaPipe convention):
  0  WRIST
  1–4   THUMB  (CMC → TIP)
  5–8   INDEX  (MCP → TIP)
  9–12  MIDDLE (MCP → TIP)
  13–16 RING   (MCP → TIP)
  17–20 PINKY  (MCP → TIP)
"""

import cv2
import mediapipe as mp
from config import DETECTION_CONFIDENCE, TRACKING_CONFIDENCE

# ── Landmark indices ──────────────────────────
WRIST       = 0
THUMB_TIP   = 4;  THUMB_IP    = 3;  THUMB_MCP  = 2;  THUMB_CMC  = 1
INDEX_TIP   = 8;  INDEX_PIP   = 6;  INDEX_MCP  = 5
MIDDLE_TIP  = 12; MIDDLE_PIP  = 10; MIDDLE_MCP = 9
RING_TIP    = 16; RING_PIP    = 14; RING_MCP   = 13
PINKY_TIP   = 20; PINKY_PIP   = 18; PINKY_MCP  = 17


def _tip_above_pip(lm, tip, pip) -> bool:
    """Return True when the fingertip is above its PIP joint (finger extended)."""
    return lm[tip].y < lm[pip].y


def classify_gesture(hand_landmarks) -> str:
    """
    Classify a single hand into one of:
      'fist', 'open_palm', 'thumbs_up', 'thumbs_down',
      'point_right', 'point_left', 'unknown'
    """
    lm = hand_landmarks.landmark

    # Which fingers are extended?
    index_up  = _tip_above_pip(lm, INDEX_TIP,  INDEX_PIP)
    middle_up = _tip_above_pip(lm, MIDDLE_TIP, MIDDLE_PIP)
    ring_up   = _tip_above_pip(lm, RING_TIP,   RING_PIP)
    pinky_up  = _tip_above_pip(lm, PINKY_TIP,  PINKY_PIP)
    fingers_up = [index_up, middle_up, ring_up, pinky_up]

    # Thumb direction (vertical)
    thumb_up   = lm[THUMB_TIP].y < lm[THUMB_MCP].y   # tip higher than base
    thumb_down = lm[THUMB_TIP].y > lm[WRIST].y + 0.05

    # ── Gesture rules ──────────────────────────
    # Open palm: all 4 fingers extended
    if all(fingers_up):
        return "open_palm"

    # Fist: no fingers extended
    if not any(fingers_up):
        return "fist"

    # Thumbs up: no fingers up, thumb pointing upward
    if not any(fingers_up) and thumb_up:
        return "thumbs_up"

    # Thumbs down: no fingers up, thumb pointing downward
    if not any(fingers_up) and thumb_down:
        return "thumbs_down"

    # Point right / left: only index finger extended
    if index_up and not middle_up and not ring_up and not pinky_up:
        # Determine pointing direction from wrist → index tip vector
        dx = lm[INDEX_TIP].x - lm[WRIST].x
        if dx > 0.05:
            return "point_right"
        elif dx < -0.05:
            return "point_left"

    return "unknown"


class GestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw  = mp.solutions.drawing_utils
        self.hands    = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=DETECTION_CONFIDENCE,
            min_tracking_confidence=TRACKING_CONFIDENCE,
        )

    def process_frame(self, bgr_frame):
        """
        Process a BGR frame and return (annotated_frame, gesture_str).
        gesture_str is one of the labels from classify_gesture().
        """
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        gesture = "none"

        if results.multi_hand_landmarks:
            for hand_lm in results.multi_hand_landmarks:
                # Draw skeleton
                self.mp_draw.draw_landmarks(
                    bgr_frame, hand_lm, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                    self.mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2),
                )
                gesture = classify_gesture(hand_lm)

        return bgr_frame, gesture

    def release(self):
        self.hands.close()
