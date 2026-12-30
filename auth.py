"""Local face-access gate for J.A.R.V.I.S.

This is a convenience access check, not high-assurance biometric security.
LBPH is vulnerable to photo/video replay; use a liveness-capable system and
a second factor before exposing sensitive actions.
"""
from __future__ import annotations

import logging
import os
import time
from pathlib import Path

import cv2

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

log = logging.getLogger("jarvis.auth")
BASE_DIR = Path(__file__).resolve().parent


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be an integer")


def verify_face_access() -> bool:
    """Return True only when the configured enrolled label matches repeatedly."""
    model_path = BASE_DIR / os.getenv(
        "JARVIS_FACE_MODEL", "Face-Recognition/trainer/trainer.yml"
    )
    cascade_path = BASE_DIR / os.getenv(
        "JARVIS_FACE_CASCADE", "Face-Recognition/haarcascade_frontalface_default.xml"
    )
    allowed_id = _env_int("JARVIS_ALLOWED_FACE_ID", 2)
    max_distance = float(os.getenv("JARVIS_FACE_MAX_DISTANCE", "70"))
    timeout_seconds = _env_int("JARVIS_AUTH_TIMEOUT_SECONDS", 60)
    required_hits = _env_int("JARVIS_AUTH_REQUIRED_MATCHES", 3)
    camera_index = _env_int("JARVIS_CAMERA_INDEX", 0)

    if not model_path.is_file():
        log.error("Face model not found: %s", model_path)
        print(f"Authentication setup error: model not found: {model_path}")
        return False
    if not cascade_path.is_file():
        log.error("Face cascade not found: %s", cascade_path)
        print(f"Authentication setup error: cascade not found: {cascade_path}")
        return False
    if max_distance <= 0 or timeout_seconds <= 0 or required_hits < 1:
        raise ValueError("Face distance, timeout, and required matches must be positive")

    if not hasattr(cv2, "face"):
        print("Authentication error: install opencv-contrib-python, not opencv-python.")
        return False

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(model_path))
    cascade = cv2.CascadeClassifier(str(cascade_path))
    if cascade.empty():
        print("Authentication error: could not load the face detector.")
        return False

    # CAP_DSHOW is Windows-specific; use the default backend elsewhere.
    camera = (
        cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
        if os.name == "nt"
        else cv2.VideoCapture(camera_index)
    )
    if not camera.isOpened():
        camera.release()
        print("Authentication error: camera could not be opened.")
        return False

    hits = 0
    deadline = time.monotonic() + timeout_seconds
    print("J.A.R.V.I.S face check: look at the camera. Press Q to cancel.")
    try:
        while time.monotonic() < deadline:
            ok, frame = camera.read()
            if not ok or frame is None:
                hits = 0
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = cascade.detectMultiScale(
                gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80)
            )

            # Fail closed when there are zero or multiple faces.
            if len(faces) != 1:
                hits = 0
            else:
                x, y, w, h = faces[0]
                predicted_id, distance = recognizer.predict(gray[y:y + h, x:x + w])
                matched = predicted_id == allowed_id and distance <= max_distance
                hits = hits + 1 if matched else 0
                status = "MATCH" if matched else "NOT RECOGNIZED"
                cv2.putText(
                    frame, f"{status} ({distance:.1f})", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 180, 0) if matched else (0, 0, 255), 2
                )

            cv2.imshow("J.A.R.V.I.S Authentication", frame)
            if hits >= required_hits:
                log.info("Face authentication succeeded for configured label %s", allowed_id)
                print("Face check passed.")
                return True
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                log.warning("Face authentication cancelled")
                return False

        log.warning("Face authentication timed out")
        print("Authentication failed or timed out.")
        return False
    finally:
        camera.release()
        cv2.destroyAllWindows()
