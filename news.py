"""source/news.json 하나로 소식 목록, 상세 페이지, 첫 화면의 최근 소식 3건을 만든다.
소식을 더할 때는 news.json 맨 위에 항목을 넣고 python3 build.py를 실행한다. 이 파일이 만든 아래 부분은 직접 고치지 않는다.
- source/pages/News.dc.html의 목록, source/pages/News-*.dc.html 전체, source/pages/Main.dc.html의 소식 카드
항목: date, cat, title, summary, links는 필수. slug와 body가 있으면 상세 페이지가 생긴다.
body: ["h2",제목] ["p",문단] ["ul",[항목]] ["q",인용문,말한 사람] ["img",그림 번호,대체텍스트,설명,최대 너비(생략하면 820)]   image: id, alt, cap, narrow(1 좁게, 2 중간)"""
import glob,html,json,os,re
R=os.path.dirname(os.path.abspath(__file__))+'/source'
P=R+'/pages/'
e=lambda t:html.escape(t,quote=False); q=html.escape
def links(l):
    return ' · '.join(f'<a href="{q(h)}">{e(t)}</a>' for t,h in l)
def ymd(d): return d.replace('-','.')
def item(n):
    page=f'News-{n["slug"]}.dc.html' if n.get('body') else ''
    title=f'<a href="{page}" style="color: #10233D; text-decoration: none">{e(n["title"])}</a>' if page else e(n['title'])
    more=f'<p style="font-size: 15px; font-weight: 700"><a href="{page}" aria-label="{q(n["title"])} 자세히 보기">자세히 보기</a></p>' if page else (f'<p style="font-size: 14px; font-weight: 700">{links(n["links"])}</p>' if n.get('links') else '')
    im=n.get('image'); pic=''
    if im and page and not im.get('narrow'):
        pic=f'\n<a href="{page}" tabindex="-1" aria-hidden="true" style="flex: 0 0 210px; display: block"><img src="/_blob/{im["id"]}" alt="" style="width: 210px; height: 140px; object-fit: cover; border-radius: 8px; display: block"></a>'
    return f'''<article style="padding: 28px 0; border-top: 1px solid #D5DEEA; display: flex; flex-wrap: wrap; gap: 12px 32px">
<p style="flex: 0 0 150px; font-size: 14px; line-height: 1.8; font-weight: 700; color: #0058A8"><time datetime="{n['date']}">{ymd(n['date'])}</time><br><span style="font-weight: 500; color: #47566F">{e(n['cat'])}</span></p>
<div style="flex: 1 1 420px; min-width: 0; display: flex; flex-direction: column; gap: 10px">
<h3 style="font-size: 20px; line-height: 1.5; font-weight: 700">{title}</h3>
<p style="font-size: 16px; line-height: 1.75; color: #47566F">{e(n['summary'])}</p>
{more}
</div>{pic}
</article>
'''.replace('\n\n','\n')
def section(i,name,items,pad):
    return f'''<section id="{i}">
<div style="max-width: 1200px; margin: 0 auto; padding: {pad}; display: flex; flex-direction: column; gap: 28px">
<div style="display: flex; flex-direction: column; gap: 12px">
<h2 style="font-size: 32px; font-weight: 900; letter-spacing: -0.02em">{name}</h2>
</div>
<div>
{''.join(map(item,items))}</div>
</div>
</section>
'''
def figure(i,alt,cap,w):
    return f'<figure style="margin: 0; max-width: {w}px"><img src="/_blob/{i}" alt="{q(alt)}" style="width: 100%; height: auto; border-radius: 10px; border: 1px solid #E2E8F1; display: block"><figcaption style="font-size: 14px; line-height: 1.6; color: #47566F; margin-top: 10px">{e(cap)}</figcaption></figure>'
def block(b):
    k=b[0]
    if k=='h2': return f'<h2 style="font-size: 26px; line-height: 1.45; font-weight: 900; letter-spacing: -0.02em; margin-top: 20px">{e(b[1])}</h2>'
    if k=='p': return f'<p style="font-size: 17px; line-height: 1.85; color: #2F405A">{e(b[1])}</p>'
    if k=='ul': return '<ul style="display: flex; flex-direction: column; gap: 10px; font-size: 17px; line-height: 1.75; color: #2F405A; list-style: disc; padding-left: 22px">'+''.join(f'<li>{e(x)}</li>' for x in b[1])+'</ul>'
    if k=='q': return f'<blockquote style="margin: 8px 0; padding: 20px 24px; border-radius: 10px; background: #F3F7FC"><p style="font-size: 18px; line-height: 1.75; font-weight: 500; color: #10233D">"{e(b[1])}"</p><p style="font-size: 15px; color: #47566F; margin-top: 8px">{e(b[2])}</p></blockquote>'
    if k=='img': return figure(b[1],b[2],b[3],b[4] if len(b)>4 else 820)
    raise SystemExit('모르는 종류: '+k)
def detail(n,shell):
    im=n.get('image'); fig=''
    if im:
        w={0:820,1:320,2:520}[im.get('narrow',0)]
        fig=figure(im['id'],im['alt'],im['cap'],w)+'\n'
    rel=''.join(f'<li><a href="{q(h)}"'+(' target="_blank" rel="noopener"' if h.startswith('http') else '')+f' style="font-weight: 700">{e(t)}</a></li>' for t,h in n['links'])
    mid=f'''<section style="background: #F3F7FC">
<div style="max-width: 1200px; margin: 0 auto; padding: 28px 32px 56px; display: flex; flex-direction: column; gap: 32px">
<p style="font-size: 14px; color: #47566F"><a href="Main.dc.html" style="color: #47566F">홈</a> / <a href="News.dc.html" style="color: #47566F">소식</a> / {e(n['cat'])}</p>
<div style="display: flex; flex-direction: column; gap: 18px; max-width: 860px">
<p style="font-size: 15px; font-weight: 700; color: #0058A8"><time datetime="{n['date']}">{ymd(n['date'])}</time> · {e(n['cat'])}</p>
<h1 style="font-size: 40px; line-height: 1.35; font-weight: 900; letter-spacing: -0.03em">{e(n['title'])}</h1>
<p style="font-size: 19px; line-height: 1.7; color: #2F405A">{e(n['summary'])}</p>
</div>
</div>
</section>

<section id="body">
<div style="max-width: 1200px; margin: 0 auto; padding: 56px 32px 88px">
<div style="max-width: 820px; display: flex; flex-direction: column; gap: 18px">
{fig}{chr(10).join(map(block,n['body']))}
<div style="margin-top: 28px; padding-top: 24px; border-top: 1px solid #D5DEEA; display: flex; flex-direction: column; gap: 12px">
<h3 style="font-size: 18px; font-weight: 700">함께 보기</h3>
<ul style="display: flex; flex-wrap: wrap; gap: 10px 28px; font-size: 16px">{rel}</ul>
<p style="font-size: 16px; margin-top: 12px"><a href="News.dc.html">소식 목록으로</a></p>
</div>
</div>
</div>
</section>

'''
    s=shell[0]+mid+shell[1]
    return s.replace('<title>소식 페이지</title>',f'<title>{e(n["title"])}</title>')
def make():
    N=json.load(open(R+'/news.json',encoding='utf-8'))
    assert [n['date'] for n in N]==sorted((n['date'] for n in N),reverse=True),'news.json은 최신 날짜가 위로 오게 적는다'
    slugs=[n['slug'] for n in N if n.get('body')]; assert len(slugs)==len(set(slugs)),'slug가 겹침'
    s=open(P+'News.dc.html',encoding='utf-8').read()
    a=s.index('<section id="y'); b=s.index('<section id="contact"')
    ys=sorted({n['date'][:4] for n in N if n['date']>='2026'},reverse=True)
    groups=[(f'y{y}',f'{y}년',[n for n in N if n['date'][:4]==y]) for y in ys]+[('before','2025년 이전',[n for n in N if n['date']<'2026'])]
    lst=''.join(section(i,t,x,('72' if g==0 else '56')+'px 32px '+('88px' if g==len(groups)-1 else '0'))+('\n' if g==len(groups)-1 else '') for g,(i,t,x) in enumerate(groups))
    s=s[:a]+lst+s[b:]; open(P+'News.dc.html','w',encoding='utf-8').write(s)
    shell=(s[:s.index('<section style="background: #F3F7FC">')],s[s.index('<section id="contact"'):])
    for f in glob.glob(P+'News-*.dc.html'): os.remove(f)
    for n in N:
        if n.get('body'): open(P+f'News-{n["slug"]}.dc.html','w',encoding='utf-8').write(detail(n,shell))
    m=open(P+'Main.dc.html',encoding='utf-8').read()
    a=m.index('<div style="display: flex; flex-wrap: wrap; gap: 20px">',m.index('<section id="news"')); b=m.index('<p style="font-size: 15px"><a href="News.dc.html"',a)
    cards=''.join(f'''<a href="{'News-'+n['slug'] if n.get('body') else 'News'}.dc.html" style="flex: 1 1 300px; min-width: 0; display: flex; flex-direction: column; gap: 12px; padding: 26px; border-radius: 12px; background: #FFFFFF; border: 1px solid #E2E8F1; text-decoration: none; color: #10233D">
<p style="font-size: 13px; font-weight: 700; color: #0058A8">{ymd(n['date'])} · {e(n['cat'])}</p>
<h3 style="font-size: 18px; line-height: 1.5; font-weight: 700">{e(n['title'])}</h3>
<p style="font-size: 15px; line-height: 1.7; color: #47566F">{e(n['summary'])}</p>
</a>
''' for n in N[:3])
    open(P+'Main.dc.html','w',encoding='utf-8').write(m[:a]+'<div style="display: flex; flex-wrap: wrap; gap: 20px">\n'+cards+'</div>\n'+m[b:])
    return N
if __name__=='__main__': print(len(make()),'건')
