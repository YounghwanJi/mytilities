"""Resize images by target width while preserving aspect ratio."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from common import (
    INPUT_DIR,
    OUTPUT_DIR,
    ProcessSummary,
    ensure_directories,
    get_input_images,
    normalize_output_extension,
    open_image_normalized,
    resize_by_width,
    save_image,
)

ICON_PRESET_WIDTHS: list[int] = [512, 256, 192, 128, 72]
WEB_PRESET_WIDTHS: list[int] = [1920, 1280, 800, 400]


def resize_images(
    widths: Sequence[int],
    output_format: str | None = None,
    allow_upscale: bool = False,
    quality: int = 85,
    input_dir: Path = INPUT_DIR,
    output_dir: Path = OUTPUT_DIR,
) -> ProcessSummary:
    """Resize all supported images in input_dir for each width in widths."""
    ensure_directories(input_dir, output_dir)
    images = get_input_images(input_dir)
    if not images:
        print(f"No supported images found in: {input_dir}")
        return ProcessSummary()

    processed = 0
    skipped = 0
    failed = 0

    for path in images:
        try:
            img = open_image_normalized(path)
        except Exception as exc:
            print(f"[FAIL] {path.name}: {exc}")
            failed += 1
            continue

        out_ext = (
            normalize_output_extension(output_format)
            if output_format
            else normalize_output_extension(path.suffix)
        )

        for width in widths:
            try:
                resized = resize_by_width(img, width, allow_upscale=allow_upscale)
                if resized is None:
                    print(
                        f"[SKIP] {path.name} -> {width}w "
                        f"(원본 가로 {img.size[0]}px 보다 커서 건너뜀)"
                    )
                    skipped += 1
                    continue

                res_w, res_h = resized.size
                out_name = f"{path.stem}_{res_w}x{res_h}{out_ext}"
                save_image(resized, output_dir / out_name, quality=quality)
                print(f"[OK] {path.name} -> {out_name}")
                processed += 1
            except Exception as exc:
                print(f"[FAIL] {path.name} ({width}w): {exc}")
                failed += 1

    return ProcessSummary(processed=processed, skipped=skipped, failed=failed)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for resize_images."""
    parser = argparse.ArgumentParser(
        description="Resize images in input/ by width (preserving aspect ratio) to output/."
    )
    parser.add_argument(
        "--widths",
        nargs="+",
        type=int,
        default=ICON_PRESET_WIDTHS,
        help=f"Target widths in pixels (default: {ICON_PRESET_WIDTHS})",
    )
    parser.add_argument(
        "--format",
        choices=["png", "webp", "jpg"],
        default=None,
        help="Optional output format (default: keep original format)",
    )
    parser.add_argument(
        "--allow-upscale",
        action="store_true",
        help="Allow enlarging images smaller than target width",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="Quality for lossy formats like jpg/webp (default: 85)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    args = parse_args(argv)
    summary = resize_images(
        widths=args.widths,
        output_format=args.format,
        allow_upscale=args.allow_upscale,
        quality=args.quality,
    )
    print(
        f"\n완료: 성공 {summary.processed}건, 건너뜀 {summary.skipped}건, 실패 {summary.failed}건"
    )
    return 1 if summary.failed > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
