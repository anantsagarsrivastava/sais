from __future__ import annotations

import io
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError
import torch
import torch.nn as nn
from torchvision import models

from app.core.config import ROOT_DIR
from app.dl.disease_kb import (
    LOW_CONFIDENCE_THRESHOLD,
    get_disease_advisory,
)

ARTIFACT_DIR = ROOT_DIR / "trained_models" / "leaf_disease"
MODEL_PATH = ARTIFACT_DIR / "leaf_disease_mobilenetv3.pt"
REPORT_PATH = ARTIFACT_DIR / "model_report.json"

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


class DiseaseModelNotFoundError(RuntimeError):
    """Raised when the trained PyTorch leaf disease checkpoint is missing."""


class InvalidLeafImageError(ValueError):
    """Raised when uploaded file is not a valid supported image."""


@lru_cache(maxsize=1)
def _load_checkpoint() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise DiseaseModelNotFoundError(
            "Trained PyTorch leaf disease model not found. "
            "Run `python dl_pipelines/leaf_disease/train.py` first."
        )
    checkpoint = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
    num_classes = len(checkpoint["class_names"])

    model = models.mobilenet_v3_small(weights=None)
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()

    return {
        "model": model,
        "class_names": checkpoint["class_names"],
        "image_size": int(checkpoint.get("image_size", 224)),
        "model_version": checkpoint.get("model_version", "plantvillage_mobilenetv3_small_v1"),
    }


@lru_cache(maxsize=1)
def get_model_report() -> dict[str, Any]:
    if not REPORT_PATH.exists():
        raise DiseaseModelNotFoundError(
            "Leaf disease evaluation report not found. "
            "Run `python dl_pipelines/leaf_disease/train.py` first."
        )
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def validate_and_preprocess_image(raw_bytes: bytes, image_size: int = 224) -> tuple[torch.Tensor, str]:
    """
    Validate image format via Pillow and preprocess (resize + RGB + ImageNet normalization)
    via OpenCV + NumPy into a (1, 3, H, W) float32 PyTorch tensor.
    """
    if not raw_bytes:
        raise InvalidLeafImageError("Uploaded image file is empty.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as pil_img:
            fmt = (pil_img.format or "").upper()
            if fmt not in ALLOWED_IMAGE_FORMATS:
                raise InvalidLeafImageError(
                    f"Unsupported image format '{fmt}'. Upload a JPG, PNG, or WEBP leaf image."
                )
            pil_img.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidLeafImageError("Invalid or corrupted image file.") from exc

    # Decode with OpenCV for resizing & BGR -> RGB conversion
    np_buf = np.frombuffer(raw_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(np_buf, cv2.IMREAD_COLOR)
    if bgr is None:
        raise InvalidLeafImageError("OpenCV could not decode image bytes.")

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (image_size, image_size), interpolation=cv2.INTER_AREA)
    normalized = (resized.astype(np.float32) / 255.0 - IMAGENET_MEAN) / IMAGENET_STD
    chw = np.transpose(normalized, (2, 0, 1))
    tensor = torch.from_numpy(chw).unsqueeze(0)
    ext = "jpg" if fmt == "JPEG" else fmt.lower()
    return tensor, ext


def predict_leaf_disease(raw_bytes: bytes) -> dict[str, Any]:
    """Run PyTorch leaf classification and attach disease knowledge-base advisory."""
    bundle = _load_checkpoint()
    tensor, ext = validate_and_preprocess_image(raw_bytes, bundle["image_size"])

    model: nn.Module = bundle["model"]
    class_names: list[str] = bundle["class_names"]

    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1)[0].cpu().numpy()

    ranked_indices = np.argsort(probs)[::-1]
    top_idx = int(ranked_indices[0])
    predicted_label = str(class_names[top_idx])
    confidence = float(probs[top_idx])
    low_confidence_warning = confidence < LOW_CONFIDENCE_THRESHOLD

    top_predictions = [
        {
            "label": str(class_names[int(idx)]),
            "display_name": get_disease_advisory(str(class_names[int(idx)]))["display_name"],
            "confidence": round(float(probs[int(idx)]), 4),
        }
        for idx in ranked_indices[:4]
    ]

    advisory = get_disease_advisory(predicted_label)

    return {
        "predicted_label": predicted_label,
        "confidence": round(confidence, 4),
        "low_confidence_warning": low_confidence_warning,
        "top_predictions": top_predictions,
        "advisory": advisory,
        "model_version": bundle["model_version"],
        "file_ext": ext,
    }
