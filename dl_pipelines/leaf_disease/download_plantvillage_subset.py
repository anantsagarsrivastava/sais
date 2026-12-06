"""
Download a curated 10-class subset (60 images/class = 600 images) of genuine PlantVillage
color leaf images from `spMohanty/PlantVillage-Dataset` using a blobless git tree
listing + raw.githubusercontent.com (avoids api.github.com rate limits).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess
import httpx

ROOT_DIR = Path(__file__).resolve().parents[2]
DEST_DIR = ROOT_DIR / "datasets" / "raw" / "plantvillage"
TREE_CLONE_DIR = ROOT_DIR / "datasets" / "raw" / "_plantvillage_tree"

TARGET_CLASSES = [
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Bacterial_spot",
    "Tomato___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___healthy",
]

MAX_IMAGES_PER_CLASS = 60
REPO_URL = "https://github.com/spMohanty/PlantVillage-Dataset.git"
RAW_BASE = "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/color"


def _ensure_tree_index() -> None:
    if not TREE_CLONE_DIR.exists():
        TREE_CLONE_DIR.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "git",
                "clone",
                "--filter=blob:none",
                "--no-checkout",
                "--depth",
                "1",
                REPO_URL,
                str(TREE_CLONE_DIR),
            ],
            check=True,
        )


def _list_class_files(cls_name: str, limit: int) -> list[str]:
    out = subprocess.check_output(
        ["git", "-C", str(TREE_CLONE_DIR), "ls-tree", "--name-only", f"HEAD:raw/color/{cls_name}"],
        text=True,
    )
    files = [
        line.strip()
        for line in out.splitlines()
        if line.strip().lower().endswith((".jpg", ".jpeg", ".png"))
    ]
    return sorted(files)[:limit]


def _download_file(client: httpx.Client, url: str, target_path: Path) -> bool:
    if target_path.exists() and target_path.stat().st_size > 1000:
        return True
    try:
        resp = client.get(url, timeout=20.0)
        resp.raise_for_status()
        target_path.write_bytes(resp.content)
        return True
    except Exception:
        return False


def download_subset(max_per_class: int = MAX_IMAGES_PER_CLASS) -> dict[str, int]:
    _ensure_tree_index()
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}

    with httpx.Client(headers={"User-Agent": "Mozilla/5.0"}, timeout=20.0) as client:
        for cls_name in TARGET_CLASSES:
            cls_dir = DEST_DIR / cls_name
            cls_dir.mkdir(parents=True, exist_ok=True)

            existing = list(cls_dir.glob("*.jpg")) + list(cls_dir.glob("*.JPG"))
            if len(existing) >= max_per_class:
                counts[cls_name] = len(existing)
                print(f"[SKIP] {cls_name}: {len(existing)} cached")
                continue

            filenames = _list_class_files(cls_name, max_per_class)
            downloaded = 0
            with ThreadPoolExecutor(max_workers=10) as pool:
                futures = [
                    pool.submit(
                        _download_file,
                        client,
                        f"{RAW_BASE}/{cls_name}/{fname}",
                        cls_dir / fname,
                    )
                    for fname in filenames
                ]
                for fut in as_completed(futures):
                    if fut.result():
                        downloaded += 1

            counts[cls_name] = downloaded
            print(f"[OK] {cls_name}: {downloaded} images")

    return counts


if __name__ == "__main__":
    summary = download_subset()
    print("Total PlantVillage images downloaded:", sum(summary.values()))
