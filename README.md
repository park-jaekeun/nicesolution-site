# 나이스솔루션 홈페이지

정적 HTML 홈페이지의 원본과 생성 프로그램입니다. 시험 주소: https://park-jaekeun.github.io/nicesolution-site/

## 폴더

| 위치 | 내용 |
|---|---|
| `source/pages/` | 페이지 원본. 글과 그림 배치를 여기서 고칩니다. |
| `source/images/`, `source/files/` | 그림, 내려받기 자료 |
| `source/dates.json` | 페이지별 최종 수정일. 내용이 바뀐 페이지만 자동으로 바뀝니다. |
| `build.py` | 원본으로 홈페이지를 만드는 프로그램. 메뉴, 제목, 설명, 구조화 데이터, llms.txt를 함께 만듭니다. |
| `check.py` | 링크, 제목, 대체텍스트, 구조화 데이터를 점검하는 프로그램 |
| `deploy.sh` | 만들기, 점검, 게시를 한 번에 하는 프로그램 |
| `cloudflare.sh` | Cloudflare Pages가 실행하는 만들기 명령 |
| `source/redirects.txt` | 기존 홈페이지 주소를 새 페이지로 연결하는 목록 |

`main`은 원본, `gh-pages`는 게시된 결과입니다. `gh-pages`는 직접 고치지 않습니다.

## 고치고 게시하기

1. `source/pages/`에서 해당 페이지를 고칩니다. 비개발자는 Claude에게 "이 저장소에서 ○○ 페이지의 문구를 바꿔 줘"라고 요청하면 됩니다.
2. `python3 build.py`로 만들고 `dist/`에서 확인합니다. (Python 3, Pillow 필요: `pip install pillow`)
3. `bash deploy.sh "바꾼 내용"`으로 점검하고 게시합니다. 1~2분 뒤 시험 주소에 반영됩니다.

## 이전 버전으로 되돌리기

1. `git log --oneline`에서 되돌릴 시점을 찾습니다.
2. `git checkout <시점> -- source build.py`를 실행하고 `bash deploy.sh "되돌림"`으로 다시 게시합니다.

## 정식 도메인으로 바꿀 때

`BASE=https://nicesolution.net NOINDEX=0 python3 build.py`로 만들면 대표 주소(canonical), 사이트맵, 검색 허용, 탐색 경로 정보가 들어갑니다. 문의 양식 주소는 `FORM_URL`로 바꿀 수 있습니다.

## Cloudflare

- 연결할 저장소의 브랜치: `main`, 만들기 명령(Build command): `bash cloudflare.sh`, 게시 명령(Deploy command): `npx wrangler deploy`
- 게시할 폴더(`dist`)와 이름은 `wrangler.jsonc`에 있습니다.
- Cloudflare는 주소 끝의 `.html`을 떼고 보여 주므로, 이 명령은 링크와 대표 주소도 `.html` 없이 만듭니다.
- 정식 주소(https://nicesolution.net)와 검색 허용 상태로 만듭니다. `workers.dev` 주소는 `_headers`에서 검색을 막습니다.
- `main`에 올리면 자동으로 다시 게시됩니다.

## 소식 더하기

`source/news.json` 맨 위에 항목을 넣고 `python3 build.py`를 실행한다. 소식 목록, 상세 페이지, 첫 화면의 최근 소식 3건이 함께 바뀐다. `News.dc.html`의 목록과 `News-*.dc.html`은 `news.py`가 만들므로 직접 고치지 않는다. 형식은 `news.py` 맨 위 설명을 본다.
