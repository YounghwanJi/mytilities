"""Convert images in input/ to WebP in output/."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from common import INPUT_DIR, OUTPUT_DIR, ProcessSummary, batch_convert_format


def convert_to_webp(
    quality: int = 85,
    lossless: bool = False,
    input_dir: Path = INPUT_DIR,
    output_dir: Path = OUTPUT_DIR,
) -> ProcessSummary:
    """Convert all supported images in input_dir to .webp in output_dir."""
    return batch_convert_format(
        ".webp",
        quality=quality,
        lossless=lossless,
        input_dir=input_dir,
        output_dir=output_dir,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Convert images in input/ to WebP in output/."
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="WebP quality 1-100 (default: 85)",
    )
    parser.add_argument(
        "--lossless",
        action="store_true",
        help="Use lossless WebP compression",
    )
    args = parser.parse_args(argv)

    summary = convert_to_webp(quality=args.quality, lossless=args.lossless)
    print(
        f"\n완료: 성공 {summary.processed}건, 건너뜀 {summary.skipped}건, 실패 {summary.failed}건"
    )
    return 1 if summary.failed > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
