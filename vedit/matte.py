"""Маска человека по кадрам (MediaPipe) — для эффекта «текст за человеком» (plan["behind"]).

Видео → серое видео-маска того же размера: 255 — человек, 0 — фон. Маска сглажена по времени,
чтобы край не дрожал.
"""
import subprocess
import urllib.request

import numpy as np

from .util import WORK, log, probe

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
             "selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite")
MODEL = WORK / "models" / "selfie_multiclass_256x256.tflite"


def _model():
    if not MODEL.exists():
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        log("скачиваю модель сегментации MediaPipe…")
        urllib.request.urlretrieve(MODEL_URL, MODEL)
    return MODEL


def person_matte(src, out, smooth=0.55, feather=2):
    """src: видео; out: .mkv (gray, ffv1). smooth — доля прошлого кадра в маске (0…0.9)."""
    import cv2
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision

    info = probe(src)
    W, H, fps = info["width"], info["height"], info.get("fps") or 30
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=str(_model())),
        running_mode=vision.RunningMode.VIDEO, output_category_mask=False, output_confidence_masks=True))
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "gray", str(out)],
                          stdin=subprocess.PIPE)
    prev, n, fsz = None, 0, W * H * 3
    while True:
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz:
            break
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img)),
                                  int(n * 1000 / fps))
        bg = np.squeeze(r.confidence_masks[0].numpy_view())        # класс 0 — фон
        m = cv2.resize(1.0 - bg, (W, H), interpolation=cv2.INTER_LINEAR)
        m = np.clip((m - 0.35) / 0.3, 0, 1)                          # чёткий, но мягкий край
        if feather:
            m = cv2.GaussianBlur(m, (0, 0), feather)
        prev = m if prev is None else smooth * prev + (1 - smooth) * m
        wr.stdin.write((prev * 255).astype(np.uint8).tobytes())
        n += 1
    wr.stdin.close()
    wr.wait()
    rd.wait()
    seg.close()
    log(f"маска человека: {n} кадров → {out}")
    return out
