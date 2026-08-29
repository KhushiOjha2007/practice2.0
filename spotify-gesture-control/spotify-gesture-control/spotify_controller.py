"""
spotify_controller.py
Thin wrapper around Spotipy that exposes simple playback controls.
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
from config import (
    SPOTIFY_CLIENT_ID,
    SPOTIFY_CLIENT_SECRET,
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPE,
    VOLUME_STEP,
)


class SpotifyController:
    def __init__(self):
        auth_manager = SpotifyOAuth(
            client_id=SPOTIFY_CLIENT_ID,
            client_secret=SPOTIFY_CLIENT_SECRET,
            redirect_uri=SPOTIFY_REDIRECT_URI,
            scope=SPOTIFY_SCOPE,
        )
        self.sp = spotipy.Spotify(auth_manager=auth_manager)
        self._volume: int = self._get_current_volume()

    # ── Internal helpers ──────────────────────────────────────────────────

    def _get_current_volume(self) -> int:
        try:
            playback = self.sp.current_playback()
            if playback and playback.get("device"):
                return playback["device"]["volume_percent"]
        except Exception:
            pass
        return 50  # sensible default

    def _safe_call(self, fn, *args, **kwargs):
        """Call a Spotipy method, silently ignore errors (e.g. no active device)."""
        try:
            fn(*args, **kwargs)
            return True
        except spotipy.exceptions.SpotifyException as exc:
            print(f"[Spotify] API error: {exc}")
            return False

    # ── Public controls ───────────────────────────────────────────────────

    def toggle_play_pause(self):
        """Play if paused, pause if playing."""
        try:
            playback = self.sp.current_playback()
            if playback and playback["is_playing"]:
                self._safe_call(self.sp.pause_playback)
                print("[Spotify] ⏸  Paused")
            else:
                self._safe_call(self.sp.start_playback)
                print("[Spotify] ▶  Playing")
        except Exception as exc:
            print(f"[Spotify] toggle error: {exc}")

    def next_track(self):
        if self._safe_call(self.sp.next_track):
            print("[Spotify] ⏭  Next track")

    def previous_track(self):
        if self._safe_call(self.sp.previous_track):
            print("[Spotify] ⏮  Previous track")

    def volume_up(self):
        self._volume = min(100, self._volume + VOLUME_STEP)
        if self._safe_call(self.sp.volume, self._volume):
            print(f"[Spotify] 🔊  Volume → {self._volume}%")

    def volume_down(self):
        self._volume = max(0, self._volume - VOLUME_STEP)
        if self._safe_call(self.sp.volume, self._volume):
            print(f"[Spotify] 🔉  Volume → {self._volume}%")

    def get_current_track_info(self) -> dict:
        """Return a dict with track name, artist, and is_playing flag."""
        try:
            playback = self.sp.current_playback()
            if playback and playback.get("item"):
                item = playback["item"]
                return {
                    "track":      item["name"],
                    "artist":     ", ".join(a["name"] for a in item["artists"]),
                    "is_playing": playback["is_playing"],
                    "volume":     playback["device"]["volume_percent"],
                }
        except Exception:
            pass
        return {"track": "—", "artist": "—", "is_playing": False, "volume": 0}
