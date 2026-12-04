# Image Converter (Python)

`input/` 폴더의 이미지를 읽어 `width` 기준으로 리사이징하거나 다른 포맷(`PNG`, `WebP`)으로 일괄 변환한 뒤 `output/` 폴더에 저장하는 유틸리티입니다.

## 요구사항

- Python 3.10 이상
- 의존성: `Pillow>=10.0.0` (`run.bat` 또는 `run.sh` 최초 실행 시 `.venv` 생성 및 자동 설치)

## 파일 구성

```text
image-converter/python/
├── input/                 # 변환할 원본 이미지 넣는 폴더
├── output/                # 변환된 이미지가 저장되는 폴더
├── run.bat                # Windows 진입점 (PowerShell / CMD / 더블클릭)
├── run.sh                 # Linux / macOS 진입점
├── main.py                # 대화형 CLI 메뉴
├── resize_images.py       # width 기준 비율 유지 리사이징
├── to_png.py              # PNG 일괄 변환
├── to_webp.py             # WebP 일괄 변환
├── common.py              # 공통 입출력 및 이미지 처리 유틸리티
└── requirements.txt
```

## 빠른 시작 (대화형 메뉴)

1. 변환할 이미지를 `input/` 폴더에 넣습니다.
2. OS에 맞는 진입점을 실행합니다:
   - **Windows (PowerShell / CMD / 더블클릭)**:
     ```powershell
     .\run.bat
     ```
   - **Linux / macOS**:
     ```bash
     chmod +x run.sh
     ./run.sh
     ```
3. 메뉴에서 원하는 작업과 옵션(프리셋, 출력 포맷, 품질 등)을 선택합니다.

## 개별 스크립트 직접 실행 (CLI)

가상환경(`.venv`) 활성화 후 각 스크립트를 직접 실행할 수도 있습니다.

### 1. 사이즈별 변환 (`resize_images.py`)

```bash
# 기본 아이콘 프리셋 (512, 256, 192, 128, 72)으로 원본 포맷 유지 리사이징
python resize_images.py

# 원하는 width와 출력 포맷(png/webp/jpg) 지정
python resize_images.py --widths 1920 1280 800 400 --format webp --quality 85

# 원본보다 큰 사이즈로 확대(업스케일) 허용
python resize_images.py --widths 512 256 --allow-upscale
```

| 옵션 | 기본값 | 설명 |
| :--- | :--- | :--- |
| `--widths` | `512 256 192 128 72` | 목표 가로 폭(px) 목록 |
| `--format` | 원본 유지 | 출력 포맷 강제 지정 (`png`, `webp`, `jpg`) |
| `--allow-upscale` | 비활성화 | 원본 가로보다 큰 타겟 사이즈도 확대 변환 허용 |
| `--quality` | `85` | 손실 포맷(`jpg`, `webp`) 저장 품질 (`1`-`100`) |

### 2. PNG 일괄 변환 (`to_png.py`)

```bash
python to_png.py
```

- 지원 입력 포맷: `.png`, `.jpg`, `.jpeg`, `.jfif`, `.webp`, `.bmp`, `.tiff`, `.tif`, `.gif`

### 3. WebP 일괄 변환 (`to_webp.py`)

```bash
# 기본 품질(85)로 변환
python to_webp.py

# 품질 지정 또는 무손실(lossless) 변환
python to_webp.py --quality 90
python to_webp.py --lossless
```

| 옵션 | 기본값 | 설명 |
| :--- | :--- | :--- |
| `--quality` | `85` | WebP 압축 품질 (`1`-`100`) |
| `--lossless` | 비활성화 | 무손실 WebP 압축 사용 |

## 동작 규칙 및 참고사항

- **비율 유지 & 파일명 규칙**: 지정한 `width` 기준으로 원본 비율을 유지해 리사이징하며, 파일명은 `{원본명}_{결과width}x{결과height}.{확장자}` 형태로 저장됩니다. (예: 정사각형 → `img_512x512.png`, 2:1 이미지 → `banner_512x256.jpg`)
- **업스케일 방지**: 기본적으로 원본 가로 길이보다 큰 타겟 사이즈는 화질 저하를 막기 위해 건너뜁니다.
- **EXIF 회전 보정**: 스마트폰 사진 등의 EXIF 회전 정보를 자동으로 반영해 이미지가 돌아가는 현상을 방지합니다.
- **투명 배경 처리**: 투명 채널이 있는 이미지를 `.jpg`로 저장할 때는 흰색 배경으로 합성해 변환합니다.
