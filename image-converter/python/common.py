"""Common utilities for image conversion and resizing."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

SUPPORTED_EXTENSIONS: frozenset[str] = frozenset(
    {".png", ".jpg", ".jpeg", ".jfif", ".webp", ".bmp", ".tiff", ".tif", ".gif"}
)


@dataclass(frozen=True)
class ProcessSummary:
    """Summary of a batch image processing run."""

    processed: int = 0
    skipped: int = 0
    failed: int = 0


def ensure_directories(
    input_dir: Path = INPUT_DIR, output_dir: Path = OUTPUT_DIR
) -> None:
    """Ensure input and output directories exist."""
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)


def get_input_images(
    input_dir: Path = INPUT_DIR,
    extensions: Iterable[str] = SUPPORTED_EXTENSIONS,
) -> list[Path]:
    """Return sorted list of supported image files in input_dir."""
    if not input_dir.exists():
        return []
    allowed = {ext.lower() for ext in extensions}
    files = [
        p
        for p in input_dir.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in allowed
    ]
    return sorted(files, key=lambda p: p.name.lower())


def open_image_normalized(path: Path) -> Image.Image:
    """Open an image and apply EXIF orientation transposition."""
    with Image.open(path) as img:
        transposed = ImageOps.exif_transpose(img)
        return transposed.copy()


def resize_by_width(
    img: Image.Image, target_width: int, allow_upscale: bool = False
) -> Image.Image | None:
    """Resize an image to target_width while preserving aspect ratio.

    Returns None if target_width > original width and allow_upscale is False.
    """
    if target_width <= 0:
        raise ValueError(f"target_width must be positive, got {target_width}")

    orig_w, orig_h = img.size
    if not allow_upscale and target_width > orig_w:
        return None
    if target_width == orig_w:
        return img.copy()

    ratio = target_width / orig_w
    target_height = max(1, round(orig_h * ratio))
    return img.resize((target_width, target_height), Image.Resampling.LANCZOS)


def prepare_for_format(img: Image.Image, target_ext: str) -> Image.Image:
    """Convert image color mode if required by the target format."""
    ext = target_ext.lower()
    if ext in {".jpg", ".jpeg", ".jfif", ".bmp"}:
        if img.mode in ("RGBA", "LA") or (
            img.mode == "P" and "transparency" in img.info
        ):
            rgba = img.convert("RGBA")
            background = Image.new("RGB", rgba.size, (255, 255, 255))
            background.paste(rgba, mask=rgba.split()[3])
            return background
        if img.mode != "RGB":
            return img.convert("RGB")
        return img

    if img.mode == "P" and "transparency" in img.info:
        return img.convert("RGBA")
    return img


def normalize_output_extension(ext: str) -> str:
    """Normalize format extensions (e.g. .jfif -> .jpg)."""
    lowered = ext.lower()
    if not lowered.startswith("."):
        lowered = f".{lowered}"
    if lowered == ".jfif":
        return ".jpg"
    return lowered


def save_image(
    img: Image.Image,
    output_path: Path,
    quality: int = 85,
    lossless: bool = False,
) -> Path:
    """Save image to output_path with format-appropriate options."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ext = output_path.suffix.lower()
    prepared = prepare_for_format(img, ext)

    save_kwargs: dict[str, object] = {}
    if ext == ".png":
        save_kwargs["optimize"] = True
    elif ext == ".webp":
        save_kwargs["quality"] = quality
        save_kwargs["lossless"] = lossless
        save_kwargs["method"] = 6
    elif ext in {".jpg", ".jpeg"}:
        save_kwargs["quality"] = quality
        save_kwargs["optimize"] = True

    prepared.save(output_path, **save_kwargs)
    return output_path


def batch_convert_format(
    target_ext: str,
    quality: int = 85,
    lossless: bool = False,
    input_dir: Path = INPUT_DIR,
    output_dir: Path = OUTPUT_DIR,
) -> ProcessSummary:
    """Convert all supported images in input_dir to target_ext in output_dir."""
    ensure_directories(input_dir, output_dir)
    images = get_input_images(input_dir)
    if not images:
        print(f"No supported images found in: {input_dir}")
        return ProcessSummary()

    norm_ext = normalize_output_extension(target_ext)
    processed = 0
    skipped = 0
    failed = 0

    for path in images:
        out_path = output_dir / f"{path.stem}{norm_ext}"
        try:
            img = open_image_normalized(path)
            save_image(img, out_path, quality=quality, lossless=lossless)
            print(f"[OK] {path.name} -> {out_path.name}")
            processed += 1
        except Exception as exc:
            print(f"[FAIL] {path.name}: {exc}")
            failed += 1

    return ProcessSummary(processed=processed, skipped=skipped, failed=failed)

