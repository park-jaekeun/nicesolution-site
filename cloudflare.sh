#!/usr/bin/env bash
# Cloudflare Pages가 실행하는 만들기 명령. 결과 폴더는 dist.
# 정식 도메인으로 바꿀 때는 Cloudflare 환경 변수에 BASE=https://nicesolution.net, NOINDEX=0을 넣는다.
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import PIL" 2>/dev/null || python3 -m pip install -q -r requirements.txt
CLEAN=1 python3 build.py
python3 check.py
