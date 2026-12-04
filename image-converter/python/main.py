"""Interactive CLI entry point for image-converter utilities."""

from __future__ import annotations

import re

from common import INPUT_DIR, OUTPUT_DIR, ProcessSummary, ensure_directories, get_input_images
from resize_images import ICON_PRESET_WIDTHS, WEB_PRESET_WIDTHS, resize_images
from to_png import convert_to_png
from to_webp import convert_to_webp


def _print_summary(summary: ProcessSummary) -> None:
    print(
        f"\n완료: 성공 {summary.processed}건, "
        f"건너뜀 {summary.skipped}건, 실패 {summary.failed}건"
    )
    print(f"출력 폴더: {OUTPUT_DIR}")


def _prompt_widths() -> list[int] | None:
    print("\n[사이즈 프리셋 선택]")
    print(f"  1) 아이콘 프리셋 {ICON_PRESET_WIDTHS}")
    print(f"  2) 웹 프리셋     {WEB_PRESET_WIDTHS}")
    print("  3) 직접 입력     (예: 512, 256 또는 512 256)")
    print("  0) 뒤로 가기")
    choice = input("선택 [1]: ").strip() or "1"

    if choice == "0":
        return None
    if choice == "1":
        return list(ICON_PRESET_WIDTHS)
    if choice == "2":
        return list(WEB_PRESET_WIDTHS)
    if choice == "3":
        raw = input("가로 폭(px) 입력: ").strip()
        tokens = [t for t in re.split(r"[\s,]+", raw) if t]
        try:
            widths = [int(t) for t in tokens]
        except ValueError:
            print("유효한 숫자를 입력해 주세요.")
            return None
        if not widths or any(w <= 0 for w in widths):
            print("1 이상의 양수를 입력해 주세요.")
            return None
        return widths

    print("잘못된 선택입니다.")
    return None


def _prompt_output_format() -> str | None:
    print("\n[출력 포맷 선택]")
    print("  1) 원본 포맷 유지 (기본)")
    print("  2) PNG")
    print("  3) WebP")
    print("  4) JPG")
    choice = input("선택 [1]: ").strip() or "1"
    mapping = {"1": None, "2": "png", "3": "webp", "4": "jpg"}
    if choice not in mapping:
        print("잘못된 선택입니다. 원본 포맷을 유지합니다.")
        return None
    return mapping[choice]


def _prompt_yes_no(message: str, default: bool = False) -> bool:
    suffix = "[Y/n]" if default else "[y/N]"
    raw = input(f"{message} {suffix}: ").strip().lower()
    if not raw:
        return default
    return raw in {"y", "yes"}


def _handle_resize() -> None:
    widths = _prompt_widths()
    if not widths:
        return
    output_format = _prompt_output_format()
    allow_upscale = _prompt_yes_no("원본보다 큰 사이즈로 확대(업스케일)를 허용할까요?", default=False)
    print("\n리사이징을 시작합니다...")
    summary = resize_images(
        widths=widths,
        output_format=output_format,
        allow_upscale=allow_upscale,
    )
    _print_summary(summary)


def _handle_to_png() -> None:
    print("\nPNG 변환을 시작합니다...")
    summary = convert_to_png()
    _print_summary(summary)


def _handle_to_webp() -> None:
    lossless = _prompt_yes_no("무손실(Lossless) WebP로 저장할까요?", default=False)
    quality = 85
    if not lossless:
        raw_q = input("WebP 품질 입력 (1-100, 기본 85): ").strip()
        if raw_q:
            try:
                parsed = int(raw_q)
                if 1 <= parsed <= 100:
                    quality = parsed
                else:
                    print("범위를 벗어나 기본값 85를 사용합니다.")
            except ValueError:
                print("유효하지 않은 입력이라 기본값 85를 사용합니다.")
    print("\nWebP 변환을 시작합니다...")
    summary = convert_to_webp(quality=quality, lossless=lossless)
    _print_summary(summary)


def main() -> int:
    """Run the interactive image-converter menu."""
    ensure_directories()

    while True:
        input_count = len(get_input_images(INPUT_DIR))
        print("\n========================================")
        print("  Image Converter CLI")
        print(f"  입력 폴더: {INPUT_DIR} ({input_count}개 파일)")
        print(f"  출력 폴더: {OUTPUT_DIR}")
        print("========================================")
        print("  1) 사이즈별 변환 (Width 기준 비율 유지)")
        print("  2) PNG 일괄 변환 (jfif, jpg, webp 등 -> .png)")
        print("  3) WebP 일괄 변환 (-> .webp)")
        print("  0) 종료")

        try:
            choice = input("\n메뉴를 선택하세요: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n종료합니다.")
            return 0
        if choice == "1":
            _handle_resize()
        elif choice == "2":
            _handle_to_png()
        elif choice == "3":
            _handle_to_webp()
        elif choice == "0":
            print("종료합니다.")
            return 0
        else:
            print("올바른 번호를 입력해 주세요.")


if __name__ == "__main__":
    raise SystemExit(main())
