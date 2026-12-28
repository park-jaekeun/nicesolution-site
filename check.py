"""dist/를 점검한다. 문제가 있으면 목록을 보여 주고 실패로 끝난다."""
import collections, glob, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist'); os.chdir(D)
bad = []; titles = collections.Counter(); descs = collections.Counter()
pages = [f for f in sorted(glob.glob('*.html')) if f != '404.html' and not re.fullmatch(r'(google[0-9a-f]{16}|naver[0-9a-f]{32})\.html', f)]
text = {f: open(f, encoding='utf-8').read() for f in pages}
for f, s in text.items():
    titles[re.search('<title>(.*?)</title>', s).group(1)] += 1
    descs[re.search('name="description" content="(.*?)"', s).group(1)] += 1
    if len(re.findall('<h1[ >]', s)) != 1: bad.append(f'{f}: 큰 제목(h1)이 하나가 아님')
    levels = [int(x) for x in re.findall(r'<h([1-6])[ >]', s)]
    if any(b - a > 1 for a, b in zip(levels, levels[1:])): bad.append(f'{f}: 제목 단계를 건너뜀')
    if [i for i in re.findall('<img[^>]*>', s) if 'alt="' not in i]: bad.append(f'{f}: 대체텍스트 없는 그림')
    if '최종 수정' not in s: bad.append(f'{f}: 최종 수정일 없음')
    depth = 0
    for m in re.finditer(r'<(/?)a[\s>]', s):
        depth += -1 if m.group(1) else 1
        if depth > 1: bad.append(f'{f}: 링크 안에 링크'); break
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S): json.loads(j)
    for u in set(re.findall(r'(?:href|src)="([^"]+)"', s)):
        if re.match(r'(https?:|tel:|mailto:|data:)', u): continue
        p, _, h = u.partition('#'); t = 'index.html' if p in ('./', '/') else (p or f)
        if not os.path.exists(t) and os.path.exists(t + '.html'): t += '.html'
        if not os.path.exists(t): bad.append(f'{f}: 없는 파일 {u}')
        elif h and t in text and f'id="{h}"' not in text[t]: bad.append(f'{f}: 없는 위치 {u}')
if os.path.exists('_redirects'):
    seen = set()
    for l in open('_redirects', encoding='utf-8').read().splitlines():
        old, new, code = l.split(); p, _, h = new.partition('#'); t = (p.strip('/') or 'index') + '.html'
        if old in seen: bad.append(f'_redirects: 겹치는 주소 {old}')
        seen.add(old)
        if t not in text: bad.append(f'_redirects: 없는 페이지 {new}')
        elif h and f'id="{h}"' not in text[t]: bad.append(f'_redirects: 없는 위치 {new}')
        if code != '301': bad.append(f'_redirects: 301이 아님 {l}')
bad += [f'중복된 제목 또는 설명: {k}' for k, v in (titles + descs).items() if v > 1]
print(f'{len(pages)}페이지 점검,', '문제 없음' if not bad else f'문제 {len(bad)}건')
print(*bad, sep='\n')
sys.exit(1 if bad else 0)
