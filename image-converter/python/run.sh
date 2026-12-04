#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

VENV_DIR=".venv"
VENV_PYTHON="$VENV_DIR/bin/python"

if [[ ! -x "$VENV_PYTHON" ]]; then
    if command -v python3 >/dev/null 2>&1; then
        PYTHON_BIN="python3"
    elif command -v python >/dev/null 2>&1; then
        PYTHON_BIN="python"
    else
        echo "[Error] python3 또는 python을 찾을 수 없습니다." >&2
        exit 1
    fi

    echo "[Setup] Python 가상환경(.venv)을 생성합니다..."
    "$PYTHON_BIN" -m venv "$VENV_DIR"
    echo "[Setup] 의존성 패키지를 설치합니다..."
    "$VENV_PYTHON" -m pip install --upgrade pip >/dev/null
    "$VENV_PYTHON" -m pip install -r requirements.txt
fi

exec "$VENV_PYTHON" main.py
