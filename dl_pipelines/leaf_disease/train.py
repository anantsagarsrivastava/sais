"""
Offline PyTorch Transfer-Learning Pipeline for Extra Feature: AI Leaf Disease Detection.

Trains a MobileNetV3-Small classifier on genuine PlantVillage leaf images using
stratified 80/20 train/validation split, ImageNet normalization, and data augmentation,
then saves the trained weights and authentic evaluation report.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT_DIR / "datasets" / "raw" / "plantvillage"
ARTIFACT_DIR = ROOT_DIR / "trained_models" / "leaf_disease"

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
IMAGE_SIZE = 224


class LeafImageDataset(Dataset):
    def __init__(
        self,
        samples: list[Tuple[Path, int]],
        transform: transforms.Compose,
    ) -> None:
        self.samples = samples
        self.transform = transform

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int):
        img_path, label = self.samples[idx]
        with Image.open(img_path) as img:
            rgb = img.convert("RGB")
        return self.transform(rgb), label


def build_mobilenet_v3(num_classes: int, pretrained: bool = True) -> nn.Module:
    weights = (
        models.MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
    )
    model = models.mobilenet_v3_small(weights=weights)
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    return model


def run_training(epochs: int = 6, batch_size: int = 24, lr: float = 8e-4) -> dict:
    if not DATASET_DIR.exists():
        raise FileNotFoundError(
            f"PlantVillage dataset directory not found at {DATASET_DIR}."
        )

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(42)
    np.random.seed(42)

    class_dirs = sorted([d for d in DATASET_DIR.iterdir() if d.is_dir()])
    class_names = [d.name for d in class_dirs]
    if len(class_names) < 2:
        raise RuntimeError("At least 2 disease/healthy classes are required for training.")

    all_samples: list[Tuple[Path, int]] = []
    class_counts: dict[str, int] = {}
    for idx, cls_dir in enumerate(class_dirs):
        imgs = sorted(
            [
                p
                for p in cls_dir.iterdir()
                if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")
            ]
        )
        class_counts[cls_dir.name] = len(imgs)
        for p in imgs:
            all_samples.append((p, idx))

    labels = [lbl for _, lbl in all_samples]
    train_samples, val_samples = train_test_split(
        all_samples, test_size=0.2, stratify=labels, random_state=42
    )

    train_tf = transforms.Compose(
        [
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=15),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.1),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )
    val_tf = transforms.Compose(
        [
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]
    )

    train_loader = DataLoader(
        LeafImageDataset(train_samples, train_tf), batch_size=batch_size, shuffle=True
    )
    val_loader = DataLoader(
        LeafImageDataset(val_samples, val_tf), batch_size=batch_size, shuffle=False
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_mobilenet_v3(num_classes=len(class_names), pretrained=True).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)

    best_val_acc = -1.0
    best_state = None
    history = []

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

        for x_batch, y_batch in train_loader:
            x_batch = x_batch.to(device)
            y_batch = y_batch.to(device)
            optimizer.zero_grad()
            logits = model(x_batch)
            loss = criterion(logits, y_batch)
            loss.backward()
            optimizer.step()

            running_loss += float(loss.item()) * x_batch.size(0)
            preds = logits.argmax(dim=1)
            correct_train += int((preds == y_batch).sum().item())
            total_train += int(y_batch.size(0))

        train_loss = running_loss / max(1, total_train)
        train_acc = correct_train / max(1, total_train)

        model.eval()
        val_preds = []
        val_targets = []
        with torch.no_grad():
            for x_batch, y_batch in val_loader:
                logits = model(x_batch.to(device))
                preds = logits.argmax(dim=1).cpu().numpy().tolist()
                val_preds.extend(preds)
                val_targets.extend(y_batch.numpy().tolist())

        val_acc = float(accuracy_score(val_targets, val_preds))
        history.append(
            {
                "epoch": epoch,
                "train_loss": round(train_loss, 4),
                "train_accuracy": round(train_acc, 4),
                "val_accuracy": round(val_acc, 4),
            }
        )
        print(
            f"Epoch {epoch}/{epochs} - loss: {train_loss:.4f} - "
            f"train_acc: {train_acc:.4f} - val_acc: {val_acc:.4f}"
        )

        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            best_state = {k: v.cpu() for k, v in model.state_dict().items()}

    # Final validation evaluation using best checkpoint
    assert best_state is not None
    model.load_state_dict(best_state)
    model.eval()
    final_preds = []
    final_targets = []
    with torch.no_grad():
        for x_batch, y_batch in val_loader:
            logits = model(x_batch.to(device))
            final_preds.extend(logits.argmax(dim=1).cpu().numpy().tolist())
            final_targets.extend(y_batch.numpy().tolist())

    acc = float(accuracy_score(final_targets, final_preds))
    prec = float(precision_score(final_targets, final_preds, average="macro", zero_division=0))
    rec = float(recall_score(final_targets, final_preds, average="macro", zero_division=0))
    f1 = float(f1_score(final_targets, final_preds, average="macro", zero_division=0))
    cm = confusion_matrix(final_targets, final_preds).tolist()

    model_version = "plantvillage_mobilenetv3_small_v1"
    torch.save(
        {
            "architecture": "mobilenet_v3_small",
            "model_version": model_version,
            "class_names": class_names,
            "image_size": IMAGE_SIZE,
            "state_dict": best_state,
        },
        ARTIFACT_DIR / "leaf_disease_mobilenetv3.pt",
    )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "architecture": "MobileNetV3-Small (PyTorch Transfer Learning)",
        "model_version": model_version,
        "dataset": {
            "source": "spMohanty/PlantVillage-Dataset (raw/color subset)",
            "total_images": len(all_samples),
            "train_images": len(train_samples),
            "val_images": len(val_samples),
            "num_classes": len(class_names),
            "classes": class_names,
            "class_counts": class_counts,
        },
        "metrics": {
            "val_accuracy": round(acc, 4),
            "val_precision_macro": round(prec, 4),
            "val_recall_macro": round(rec, 4),
            "val_f1_macro": round(f1, 4),
            "confusion_matrix": cm,
        },
        "epoch_history": history,
        "dataset_limitations": [
            "Trained on a 10-class curated PlantVillage subset (60 images per class, 600 images total) for rapid local CPU reproducibility.",
            "PlantVillage images are typically captured on uniform lab backgrounds; complex field lighting, overlapping leaves, or shadows can reduce real-world confidence.",
            "Trained only on Tomato (5 classes), Potato (3 classes), and Maize/Corn (2 classes); leaves from other species may trigger false matches or low-confidence warnings.",
            "Visual classification is an advisory screening aid and never a definitive diagnosis.",
        ],
    }
    (ARTIFACT_DIR / "model_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    res = run_training()
    print(
        f"Saved PyTorch MobileNetV3 model: Val Acc={res['metrics']['val_accuracy']:.4f}, "
        f"F1={res['metrics']['val_f1_macro']:.4f}"
    )
