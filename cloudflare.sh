#!/usr/bin/env bash
# Cloudflare Pages가 실행하는 만들기 명령. 결과 폴더는 dist.
# 정식 주소(nicesolution.net)용으로 만든다. workers.dev 주소는 _headers가 검색을 막는다.
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import PIL" 2>/dev/null || python3 -m pip install -q -r requirements.txt
export BASE="${BASE:-https://nicesolution.net}" NOINDEX="${NOINDEX:-0}"
CLEAN=1 python3 build.py
python3 check.py
