"""Windows and Linux building blocks (also usable on macOS): OpenCV camera, MediaPipe hands, RapidOCR text."""
import os
import subprocess
import sys
import time

NAME = "computer"

# MediaPipe's 21 hand landmarks, in the joint names gesture.py uses
MP_JOINTS = {0: "wrist", 2: "thumb_mp", 3: "thumb_ip", 4: "thumb_tip", 5: "index_mcp", 6: "index_pip", 8: "index_tip",
             9: "middle_mcp", 10: "middle_pip", 12: "middle_tip", 13: "ring_mcp", 14: "ring_pip", 16: "ring_tip",
             17: "little_mcp", 18: "little_pip", 20: "little_tip"}


def open_path(p):
    p = str(p)
    if sys.platform.startswith("win"):
        os.startfile(p)                                  # noqa: S606 (a local file the user asked for)
    elif sys.platform == "darwin":
        subprocess.run(["open", p])
    else:
        subprocess.run(["xdg-open", p])


def open_camera(want=lambda: True, send=lambda m: None, backend=None):
    import cv2
    api = backend if backend is not None else (cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY)
    for attempt in range(20):
        if not want():
            return None
        cap = cv2.VideoCapture(0, api)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            ok, frame = cap.read()
            if ok and frame is not None:
                return cap
        cap.release()
        if attempt == 0:
            send({"type": "hand", "status": "no_camera"})
        time.sleep(1.5)
    return None


def hand_model_path():
    """MediaPipe Tasks model file for hand landmarks (needed by mediapipe >= 0.10.30 / 1.x, which dropped the
    old mp.solutions API). Installed under the Jarvis models dir; can be overridden with JARVIS_HAND_MODEL."""
    from pathlib import Path
    cands = []
    env = os.environ.get("JARVIS_HAND_MODEL")
    if env:
        cands.append(Path(env))
    try:
        from .. import paths
        cands += [paths.MODELS / "hand_landmarker.task", paths.APP / "models" / "hand_landmarker.task"]
    except Exception:
        pass
    cands.append(Path(__file__).resolve().parents[2] / "models" / "hand_landmarker.task")
    for p in cands:
        try:
            if p.exists() and p.stat().st_size > 100_000:
                return p
        except OSError:
            pass
    return None


class MediaPipeHands:
    """Hand landmarks through MediaPipe: legacy mp.solutions.hands on 0.10.x, Tasks HandLandmarker on 1.x."""

    def __init__(self):
        import mediapipe as mp
        self.mp = mp
        self._legacy = None
        self._landmarker = None
        solutions = getattr(mp, "solutions", None)
        if solutions is not None and hasattr(solutions, "hands"):
            self._legacy = solutions.hands.Hands(static_image_mode=False, max_num_hands=2, model_complexity=0,
                                                 min_detection_confidence=0.5, min_tracking_confidence=0.4)
            return
        model = hand_model_path()
        if model is None:
            raise RuntimeError("MediaPipe hand model hand_landmarker.task not found (expected in "
                               "C:\\Users\\<name>\\AppData\\Local\\Jarvis\\models)")
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision
        opts = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(model)),
            running_mode=vision.RunningMode.IMAGE, num_hands=2,
            min_hand_detection_confidence=0.5, min_hand_presence_confidence=0.5, min_tracking_confidence=0.4)
        self._landmarker = vision.HandLandmarker.create_from_options(opts)

    def detect(self, frame):
        import cv2
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        out = []
        if self._legacy is not None:
            res = self._legacy.process(rgb)
            for lm in (res.multi_hand_landmarks or [])[:2]:
                # MediaPipe: origin top-left of the camera image. HUD: mirrored, origin top-left.
                out.append({name: (1.0 - lm.landmark[i].x, lm.landmark[i].y) for i, name in MP_JOINTS.items()})
            return out
        import numpy as np
        img = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
        res = self._landmarker.detect(img)
        for lm in (res.hand_landmarks or [])[:2]:
            out.append({name: (1.0 - lm[i].x, lm[i].y) for i, name in MP_JOINTS.items()})
        return out


def hand_detector():
    return MediaPipeHands()


_ocr = None


def ocr(path):
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    import cv2
    img = cv2.imread(str(path))
    if img is None:
        raise RuntimeError(f"cannot read image {path}")
    H, W = img.shape[:2]
    result, _ = _ocr(img)
    boxes = []
    for quad, text, _score in result or []:
        xs, ys = [p[0] for p in quad], [p[1] for p in quad]
        boxes.append({"t": str(text).strip(), "x": min(xs) / W, "y": min(ys) / H,
                      "w": (max(xs) - min(xs)) / W, "h": (max(ys) - min(ys)) / H})
    return boxes


def autostart(on=True):
    """Linux: an XDG autostart entry."""
    from pathlib import Path
    f = Path.home() / ".config" / "autostart" / "jarvis.desktop"
    if not on:
        f.unlink(missing_ok=True)
        return {"ok": True, "on": False}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"[Desktop Entry]\nType=Application\nName=Jarvis\nExec={sys.executable} -m app.window\n", encoding="utf-8")
    return {"ok": True, "on": True}
