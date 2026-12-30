# J.A.R.V.I.S AUTH 2.0 — setup

## What changed
- Startup now fails closed if the model, cascade, camera, or OpenCV contrib face module is unavailable.
- Access requires BOTH the enrolled numeric label and an LBPH distance at or below a configurable threshold, across multiple consecutive frames.
- Camera resources are released on success, failure, timeout, or cancellation.
- Email credentials are read from environment variables instead of source-code placeholders.
- No face images are uploaded or saved by this authentication module.

## Setup (Windows)
1. Create/activate the same Python environment you use for J.A.R.V.I.S.
2. Install the project's requirements. If OpenCV face APIs are missing, install `opencv-contrib-python` (and remove conflicting `opencv-python` packages).
3. Copy `.env.example` to `.env` in the project root.
4. Set `JARVIS_ALLOWED_FACE_ID` to the numeric ID you used when generating your face samples. The old startup code used ID 2, but confirm it matches your trainer data.
5. Run `python jarvis.py`.

## Calibrate the LBPH distance
The default `JARVIS_FACE_MAX_DISTANCE=70` is only a starting point, not a universal secure threshold. Test several genuine sessions in your real lighting/camera conditions and test non-enrolled people. Choose a threshold that accepts your genuine samples while rejecting impostors. OpenCV's LBPH prediction returns a label and a distance-like confidence value; it is not a probability percentage.

## Email setup
Set `JARVIS_EMAIL_ADDRESS` and `JARVIS_EMAIL_APP_PASSWORD` in `.env` to a Gmail address and a Google App Password. Do not commit `.env`. The assistant's existing email recipient placeholder also needs replacing with the recipient you actually intend to use.

## Important security limitations
- This is a local convenience gate, not production-grade authentication. LBPH can be fooled by a photograph or screen replay; this version does NOT implement liveness detection.
- Anyone with access to your Windows account and project files may be able to read local configuration. Use a dedicated OS secret store for stronger protection.
- Face authentication only gates startup. It does not create signed access tokens, user sessions, role permissions, or per-command authorization.
- Do not use it to protect financial, payment, or other high-impact actions without a stronger second factor and a liveness-capable biometric system.
- The threshold must be calibrated; a low false-accept rate is not guaranteed.

## Configuration
| Variable | Default | Purpose |
|---|---:|---|
| `JARVIS_ALLOWED_FACE_ID` | `2` | Only this enrolled label is accepted |
| `JARVIS_FACE_MAX_DISTANCE` | `70` | Maximum LBPH distance |
| `JARVIS_AUTH_TIMEOUT_SECONDS` | `60` | Camera check timeout |
| `JARVIS_AUTH_REQUIRED_MATCHES` | `3` | Consecutive successful frames |
| `JARVIS_CAMERA_INDEX` | `0` | Webcam index |

