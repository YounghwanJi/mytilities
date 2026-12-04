# mytilities

일상과 개발 작업에서 자주 사용하는 개인용 유틸리티 모음입니다.

## 유틸리티 목록

| 유틸리티 | 설명 | 문서 |
| :--- | :--- | :--- |
| `image-converter/python` | `input/` 이미지를 `width` 기준으로 리사이징하거나 `PNG` / `WebP`로 일괄 변환해 `output/`에 저장하는 Python CLI 도구 | [상세 안내](image-converter/python/README.md) |

## 디렉토리 구조

```text
mytilities/
├── .gitignore
├── README.md
└── image-converter/
    └── python/            # 이미지 리사이징 및 포맷 변환 유틸리티
```

## 로드맵

- `image-converter/python` 2차 기능 예정:
  - 멀티 사이즈 파비콘(`.ico`) 생성 (`to_ico.py`)
  - 이미지 용량 압축 및 메타데이터 제거 (`compress.py`)
