import re,json,os,shutil,sys,html,glob,hashlib,datetime
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__))
SRC=ROOT+'/source'; OUT=os.environ.get('OUT',ROOT+'/dist')
BASE=os.environ.get('BASE','').rstrip('/')       # e.g. https://nicesolution.net
NOINDEX=os.environ.get('NOINDEX','1')=='1'
CLEAN=os.environ.get('CLEAN','0')=='1'          # Cloudflare Pages용: 주소 끝의 .html을 뗀다
def addr(o): return '' if o=='index.html' else (o[:-5] if CLEAN and o.endswith('.html') else o)
FORM_URL=os.environ.get('FORM_URL','https://docs.google.com/forms/d/e/1FAIpQLSfiUMYg5xHOeuyxiDvL_MkoJcVuRpT3dvAIMq-JCX2nHJUQfQ/viewform')
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT+'/assets')
PAGES={ # src: (out, seo title, crumb list, kind)
'Main':('index.html','나이스솔루션 | CNC 가공 CAM 자동화·제조 AI 전문기업 (NCASS, PowerMill, Fusion)',[],'home'),
'NcassAix':('ncass-aix.html','엔카스 AIX (NCASS AIX) | AI 형상분석·CAM 공정설계 지능화 솔루션 | 나이스솔루션',['제품','NCASS AIX'],'product'),
'NcassSteel':('ncass-steel.html','엔카스 스틸 (NCASS Steel) | CAM 공정설계 자동화·가공 데이터 표준화 | 나이스솔루션',['제품','NCASS Steel'],'product'),
'ApsAi':('aps-ai.html','APS AI (ENFLO Vi·ENFLO C) | 설비 모니터링·AI 생산 스케줄링 | 나이스솔루션',['제품','APS AI'],'product'),
'PowerMill':('powermill.html','Autodesk PowerMill(파워밀) 국내 도입·갱신·교육·기술지원 | 오토데스크 실버 파트너 나이스솔루션',['제품','Fusion with PowerMill'],'resale'),
'Fusion':('fusion.html','Autodesk Fusion 도입·갱신·교육 | 오토데스크 실버 파트너 나이스솔루션',['제품','Autodesk Fusion'],'resale'),
'Ncbrain':('ncbrain.html','NCBrain | NC 가공조건 최적화 소프트웨어 공급·기술지원 | 나이스솔루션',['제품','NCBrain'],'resale'),
'Nx':('siemens-nx.html','Siemens NX | 통합 CAD/CAM/CAE 공급·기술지원 | 나이스솔루션',['제품','Siemens NX'],'resale'),
'About':('about.html','회사소개 | 나이스솔루션 (NICE SOLUTION)',['회사소개'],'about'),
'TechShape':('tech-shape-analysis.html','AI 3D CAD 형상분석·유사모델 검색·CAM 공정 추천 기술 | 나이스솔루션',['기술','형상분석'],'article'),
'TechAuto':('tech-cam-automation.html','CAM 자동화·CNC 가공공정 자동설계 기술 | 나이스솔루션',['기술','CAM 자동화'],'article'),
'TechCond':('tech-machining-conditions.html','가공조건 최적화 기술 (가공 데이터 표준화) | 나이스솔루션',['기술','가공조건 최적화'],'article'),
'TechKnowhow':('machining-knowhow-data.html','숙련자의 가공 노하우를 데이터로 만드는 방법 | 가공 DB와 AI 활용 | 나이스솔루션',['기술','가공 노하우 데이터화'],'article'),
'TechMonitor':('tech-equipment-monitoring.html','설비 모니터링 기술 | 나이스솔루션',['기술','설비 모니터링'],'article'),
'SolCamTime':('solution-cam-time.html','CAM 작업시간이 오래 걸릴 때 | CAM 자동화로 줄이는 방법 | 나이스솔루션',['솔루션','CAM 작업시간이 오래 걸릴 때'],'article'),
'SolSimilar':('solution-similar-parts.html','비슷한 제품을 매번 처음부터 작업할 때 | AI 유사모델 검색 | 나이스솔루션',['솔루션','비슷한 제품을 매번 처음부터 작업할 때'],'article'),
'SolCamAdopt':('solution-cam-adoption.html','CAM 소프트웨어를 도입·교체할 때 | PowerMill·Fusion 도입과 갱신 | 나이스솔루션',['솔루션','CAM 소프트웨어를 도입·교체할 때'],'article'),
'SolBottleneck':('solution-equipment-bottleneck.html','어느 설비에서 일이 막히는지 모를 때 | 설비 모니터링과 생산 스케줄링 | 나이스솔루션',['솔루션','어느 설비에서 일이 막히는지 모를 때'],'article'),
'IndParts':('industry-precision-parts.html','정밀 부품 CNC 가공 자동화 | 방산·로봇 부품 CAM 자동화·AI 형상분석 | 나이스솔루션',['적용 산업','정밀 부품 가공'],'article'),
'IndMold':('industry-mold.html','금형 가공 CAM 자동화 | 코어·전극 가공 자동화와 도입 사례 | 나이스솔루션',['적용 산업','금형 가공'],'article'),
'Faq':('faq.html','자주 묻는 질문 (FAQ) | 나이스솔루션',['FAQ'],'faq'),
'Contact':('contact.html','문의하기 | 나이스솔루션 02-2027-0077',['문의'],'contact'),
'Cases':('cases.html','도입 사례 | LG전자·삼우코리아·대창금형 CAM 자동화 구축 사례 | 나이스솔루션',['사례'],'article'),
'News':('news.html','소식 | 공지·보도·전시·수상 | 나이스솔루션',['소식'],'plain'),
'Support':('support.html','고객지원 | 원격지원·카카오톡·매뉴얼 | 나이스솔루션 02-2027-0077',['고객지원'],'contact'),
'Privacy':('privacy.html','개인정보 처리방침 | 나이스솔루션',['개인정보 처리방침'],'plain'),
'Privacy20261225':('privacy-20261225.html','개인정보 처리방침 (2026년 12월 25일) | 나이스솔루션',['개인정보 처리방침','2026년 12월 25일 방침'],'plain'),
}
import news
NEWS={'News-'+n['slug']:n for n in news.make() if n.get('body')}
for k,n in NEWS.items(): PAGES[k]=(f'news-{n["slug"]}.html',n['title']+' | 소식 | 나이스솔루션',['소식',n['title']],'news')
AN={'bd16ec53':'homepage-2026-12','3075e83b':'autodesk-design','f13dc05d':'autodesk-cam','761cc1d5':'autodesk-manufacturing','3e2e9ae2':'hero-ai-chip','ad26a510':'mold-day-2026-award-stage','22e8b4f4':'mold-day-2026-stage','c45b9c02':'industrial-ai-expo-2026-booth','084a2a50':'support-program-seminar-2027','6d8212fb':'minister-award-2026','8e54b744':'max-certificate','7de4cbde':'book-discussion-200-talk','3fcdb317':'book-discussion-200-members','3f0a7a21':'gyeonggi-ai-membership-certificate','725f2a7b':'aw-2026-booth','29319136':'nicesolution-logo','f6a00a93':'ncass-steel-screen','024d6e10':'enflo-vi-monitoring-screen','39e39c87':'enflo-c-schedule-screen','d6d7c734':'customer-lg-electronics','9e72d2dc':'customer-samu','e5f1fe89':'customer-jeil-precision','a686d724':'customer-jungwoo-mold','5e667e53':'customer-keonwoo-precision','e7b4084f':'customer-korea-moldtech','ad43b737':'customer-ajin-mold','cffb2a94':'customer-ohsung-tech','a94bda7e':'customer-cozip-tech','5a790716':'customer-shindong-a','770b1719':'customer-daeboo','f97b06a5':'customer-next-test-solution','3dd99ee3':'ncass-aix-similar-model-search','5e31377c':'ncass-aix-shape-clustering','25a8feed':'ncass-aix-new-shape-analysis','f30c092d':'ncass-aix-continuous-learning','b784da01':'ncass-aix-toolpath-prediction','3bdea599':'ncass-aix-data-analysis','153a6d9c':'ncass-aix-screen','c2590f20':'siemens-nx-cae','27c32767':'siemens-nx-cad','fafa53e7':'siemens-nx-cam','49fff93a':'siemens-nx-overview','10546ff7':'ncbrain-feedrate-optimization','5b728ee2':'ncbrain-overload-path','b9f17855':'ncbrain-aircut-before','f8974e20':'ncbrain-aircut-after','e0c61466':'ncass-aix-screen-similar-models','9127fad5':'ncass-aix-screen-process-recommendation','c7dfc796':'ncass-el-three-steps','fcf335bc':'ncass-steel-concept','3dfa8b63':'ncass-process-design-consulting','ff4d4dd5':'ncass-machining-area-colors','ce1acc71':'ncass-equipment-tool-database','5c206ce7':'ncass-knowhow-database','ceefad08':'ncass-area-process-design','ece52cd8':'ncass-process-edit','047575b0':'ncass-usage-scope','762c33d4':'ncass-info-machining-time','9f96b942':'ncass-info-tool-life','05f7b1a3':'ncass-info-process','21030fd9':'ncass-info-cost','c7d9a856':'ncass-info-colors'}
amap={os.path.splitext(os.path.basename(p))[0]:p for p in glob.glob(SRC+'/images/*')}
def asset(i):
    p=amap[i]; ext=os.path.splitext(p)[1].lower().replace('.jpeg','.jpg'); name=AN[i[:8]]+ext
    d=OUT+'/assets/'+name
    if not os.path.exists(d): shutil.copy(p,d)
    return 'assets/'+name
ORG={"@type":"Organization","@id":(BASE or '')+"/#organization","name":"나이스솔루션(주)","alternateName":["나이스솔루션","NICE SOLUTION","Nice Solution Co., Ltd.","나이스솔루션뱅크"],"url":(BASE or 'https://nicesolution.net')+"/","telephone":"+82-2-2027-0077","faxNumber":"+82-2-2027-1119","foundingDate":"2000-06-02","description":"나이스솔루션은 CNC 가공을 하는 제조기업을 위한 CAM 자동화·제조 AI 소프트웨어를 개발하고 공급하는 회사입니다.","address":{"@type":"PostalAddress","streetAddress":"디지털로9길 99 스타밸리 1114호","addressLocality":"금천구","addressRegion":"서울특별시","addressCountry":"KR"}}
def text(s): return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',s))).strip()
EXTRA_CSS='''
html{scroll-behavior:smooth}
.qform{display:block;width:100%;max-width:820px;height:2420px;border:1px solid #E2E8F1;border-radius:12px;background:#FFFFFF}
@media (max-width:720px){.qform{height:2600px}}
@media (max-width:400px){.qform{height:2780px}}
img{max-width:100%;height:auto}
@keyframes heroZoom{from{transform:scale(1.18)}to{transform:scale(1)}}
.hero-zoom{animation:heroZoom 12s ease-in-out infinite alternate}
@media (prefers-reduced-motion:reduce){.hero-zoom{animation:none}}
@media (max-width:960px){.hero-pic{left:0 !important}.hero-shade{background:rgba(9,20,38,.8) !important}}
html{scroll-padding-top:76px}
header{position:sticky;top:0;z-index:50}
@media (max-width:960px){
html{scroll-padding-top:90px}
header>div{padding-top:8px !important;padding-bottom:0 !important;gap:0 !important}
header>div::before{content:"";order:2;flex:0 0 100%;height:0}
header>div>a img{height:26px !important}
header nav{display:contents !important}
header nav a{order:3;font-size:14px;line-height:20px;padding:10px 0 12px;white-space:nowrap;text-underline-offset:6px !important}
header nav a:last-child{order:1;padding:8px 14px !important;margin-left:auto}
}
@media (max-width:380px){header nav a{font-size:13px}}
@media (max-width:340px){header nav a{font-size:12px;letter-spacing:-0.03em}}
header nav a.on{color:#0058A8 !important;text-decoration:underline !important;text-decoration-thickness:2px !important;text-underline-offset:8px}
@media print{header{position:static !important}}
@media (max-width:720px){
h1{font-size:32px !important;line-height:1.3 !important}
h2{font-size:24px !important}
section>div,header>div,footer>div{padding-left:20px !important;padding-right:20px !important}
}
'''
MENU={'솔루션':'index.html#solutions','제품':'index.html#products','기술':'index.html#tech','사례':'cases.html','소식':'news.html','회사소개':'about.html','고객지원':'support.html','FAQ':'faq.html','문의하기':'contact.html'}
def menu(m):
    n=re.sub(r'<a href="[^"]*"([^>]*>)([^<]+)</a>',lambda x:f'<a href="{MENU[x.group(2)]}"{x.group(1)}{x.group(2)}</a>',m.group(0))
    assert re.findall(r'>([^<\n]+)</a>',n)==list(MENU); return n
SPY="""
<script>
(function(){
var ids=['solutions','products','tech'],links={},secs={},tick=false;
ids.forEach(function(i){links[i]=document.querySelector('header nav a[href$="#'+i+'"]');secs[i]=document.getElementById(i);});
function run(){tick=false;var line=Math.min(window.innerHeight*0.35,260),cur='';
ids.forEach(function(i){var r=secs[i].getBoundingClientRect();if(r.top<=line&&r.bottom>line)cur=i;});
ids.forEach(function(i){links[i].classList.toggle('on',i===cur);if(i===cur)links[i].setAttribute('aria-current','true');else links[i].removeAttribute('aria-current');});}
function ask(){if(!tick){tick=true;requestAnimationFrame(run);}}
window.addEventListener('scroll',ask,{passive:true});window.addEventListener('resize',ask);window.addEventListener('load',ask);run();
})();
</script>"""
VID={'llYUW3Jul_s':('정우몰드 CAM 담당자가 말하는 NCASS Steel 도입 효과','2026-11-24T00:51:17-08:00',360),'ZEGLkqaPXH8':('SY Tech의 NCASS Steel 도입 후기 인터뷰','2023-03-14T01:41:25-07:00',229),'msgtxUHORC4':('충남 AI융합 지역특화산업: 삼우코리아 적용 사례 (YTN)','2023-01-31T00:32:05-08:00',188),'Gcbyunq3soE':('SY Tech의 NCASS Steel 실제 작업 시연 (1)','2023-03-13T23:20:53-07:00',141),'CPtn_ow8CS4':('NCASS Steel 코어 CAM 작업 시연','2023-01-30T23:45:15-08:00',137),'Ew18rkuFE-w':('NCASS Steel 원판 CAM 작업 시연','2023-01-31T00:28:43-08:00',196),'37QBoZXIDBE':('NCASS Steel 드릴 가공 시연','2021-08-18T02:17:29-07:00',423),'HvrHj2L5NH4':('NCASS Steel 알루미늄 부품 가공','2021-08-18T00:14:32-07:00',214),'WNfqB_wuXbY':('NCASS Steel 사용자 인터뷰 (J사)','2021-09-15T18:02:37-07:00',293)}
DATES=json.load(open(SRC+'/dates.json')) if os.path.exists(SRC+'/dates.json') else {}
TODAY=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
def size(m):
    p=OUT+'/'+m.group(1)
    w,h=Image.open(p).size
    return m.group(0)+f' width="{w}" height="{h}"'
urls=[]
for k,(out,title,crumb,kind) in PAGES.items():
    s=open(f'{SRC}/pages/{k}.dc.html',encoding='utf-8').read()
    hel=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1).strip()
    body=s[s.index('</helmet>')+9:s.index('</x-dc>')].strip()
    # links
    for kk,(oo,_,_,_) in PAGES.items(): body=re.sub(rf'href="{kk}\.dc\.html(#[\w-]+)?"',lambda m,oo=oo:f'href="{oo}{m.group(1) or ""}"',body)
    assert '.dc.html' not in body,(k,re.findall(r'href="[^"]*dc.html"',body))
    if k!='Main':
        body=re.sub(r'<a href="index.html"( style="color: #(?:10233D|0058A8); text-decoration: none(?:; font-weight: 700)?")>제품</a>',r'<a href="index.html#products"\1>제품</a>',body)
        body=body.replace('<a href="#faq" style="color: #10233D; text-decoration: none">FAQ</a>','<a href="faq.html" style="color: #10233D; text-decoration: none">FAQ</a>') if k in('Contact','Privacy','Privacy20261225') else body
    body=body.replace('href="https://nicesolution.net" style="color: #C6D1E2">고객지원 · 원격지원','href="https://nicesolution.net" rel="noopener" style="color: #C6D1E2">고객지원 · 원격지원')
    if k=='Main':
        # drop video placeholder section and bracket placeholders
        m=re.search(r'<section[^>]*>(?:(?!<section).)*?영상으로 보는 NCASS AIX.*?</section>',body,re.S)
        if m: body=body.replace(m.group(0),'')
        body=re.sub(r'<p[^>]*>\[[^\]<]*(?:확인 후 입력)\]</p>\n?','',body)
        body=body.replace('<a href="#contact" style="display: inline-block; padding: 16px','<a href="contact.html" style="display: inline-block; padding: 16px')
    if k=='Contact':
        a=body.index('<section id="form">'); b=body.index('</section>',a)+10
        if FORM_URL:
            inner=f'''<p style="font-size: 17px; line-height: 1.75; color: #47566F; max-width: 820px">관심 제품, 문의 유형, 회사명, 이름, 전화번호, 이메일, 문의 내용을 적어 주시면 담당자가 전화나 이메일로 연락드립니다. 샘플 도면은 상담할 때 따로 전달해 주십시오.</p>
<p style="font-size: 15px; line-height: 1.7; color: #47566F">양식이 보이지 않으면 <a href="{FORM_URL}" target="_blank" rel="noopener" style="font-weight: 700">새 창에서 문의 양식 열기</a>를 눌러 주십시오. 급한 문의는 <a href="tel:0220270077" style="font-weight: 700">02-2027-0077</a>로 전화해 주십시오.</p>
<iframe id="qform" class="qform" src="{FORM_URL}?embedded=true" title="나이스솔루션 문의 양식"></iframe>
<script>
(function(){{var f=document.getElementById('qform'),n=0;f.addEventListener('load',function(){{n++;if(n>1){{f.style.height='420px';document.getElementById('form').scrollIntoView();}}}});}})();
</script>'''
        else:
            inner='<p style="font-size: 17px; line-height: 1.75; color: #47566F; max-width: 820px">온라인 문의 양식은 준비 중입니다. 지금은 대표 전화 <a href="tel:0220270077">02-2027-0077</a>(영업일 09~18시)로 문의해 주십시오.</p>'
        body=body[:a]+f'<section id="form">\n<div style="max-width: 1200px; margin: 0 auto; padding: 88px 32px 0; display: flex; flex-direction: column; gap: 20px">\n<h2 style="font-size: 32px; font-weight: 900; letter-spacing: -0.02em">문의 양식</h2>\n{inner}\n</div>\n</section>'+body[b:]
    body=re.sub(r'(<a [^>]*data-yt="([\w-]{11})"[^>]*>)',r'\1\n<img src="https://i.ytimg.com/vi/\2/hqdefault.jpg" alt="" width="480" height="270" style="width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 8px; display: block; background: #E2E8F1">',body)
    body=re.sub(r'/_blob/([0-9a-f]{32})',lambda m:asset(m.group(1)),body)
    body=body.replace('대표 전화 02-2027-0077</p>','대표 전화 <a href="tel:0220270077" style="color: inherit; text-decoration: none">02-2027-0077</a></p>')
    body=re.sub(r'<img (?!loading)',r'<img loading="lazy" decoding="async" ',body)
    body=body.replace('<img loading="lazy" decoding="async" src="assets/nicesolution-logo','<img src="assets/nicesolution-logo')
    body=body.replace('<img loading="lazy" decoding="async" ','<img fetchpriority="high" ',1)
    body=re.sub(r'<nav.*?</nav>',menu,body,count=1,flags=re.S)
    core=text(body[body.index('</header>'):body.index('<footer')]); hsh=hashlib.sha256(core.encode()).hexdigest()[:16]
    if DATES.get(out,{}).get('hash')!=hsh: DATES[out]={'hash':hsh,'date':TODAY}
    mod=DATES[out]['date']
    body=re.sub(r'(<p>TEL 02-2027-0077[^<]*</p>)',lambda m:m.group(1)+f'\n<p>최종 수정 <time datetime="{mod}">{mod.replace("-",".")}</time></p>',body)
    body=re.sub(r'src="(assets/[^"]+)"',size,body)
    # description
    m=re.search(r'<p style="font-size: 19px[^>]*>(.*?)</p>',body,re.S) or re.search(r'<p style="font-size: 20px[^>]*>(.*?)</p>',body,re.S)
    desc=text(m.group(1)) if m else '나이스솔루션은 CNC 가공을 하는 제조기업을 위한 CAM 자동화·제조 AI 소프트웨어를 개발하고 공급하는 회사입니다.'
    if k=='Main': desc='나이스솔루션은 CNC 가공을 하는 제조기업을 위한 CAM 자동화·제조 AI 소프트웨어를 개발하고 공급하는 회사입니다. 금형 분야에서 26년간 쌓은 가공 기술을 방산·로봇 등 정밀 부품 가공으로 넓히고 있습니다.'
    if len(desc)>180: desc=desc[:desc.rfind('.',0,180)+1] or desc[:177]+'…'
    url=(BASE+'/'+addr(out)) if BASE else ''
    # json-ld
    graph=[ORG] if kind in('home','about','contact') else []
    if kind=='home': graph.append({"@type":"WebSite","name":"나이스솔루션","url":(BASE or 'https://nicesolution.net')+"/","inLanguage":"ko"})
    h1=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S); h1t=text(h1.group(1)) if h1 else title
    orgref={"@type":"Organization","name":"나이스솔루션(주)","url":(BASE or 'https://nicesolution.net')+"/"}
    if kind=='product':
        graph.append({"@type":"SoftwareApplication","dateModified":mod,"name":h1t,"applicationCategory":"BusinessApplication","operatingSystem":"Windows","description":desc,"author":orgref,"publisher":orgref,**({"url":url} if url else {})})
    elif kind=='resale':
        dev={'PowerMill':'Autodesk','Fusion':'Autodesk','Ncbrain':'(주)엔씨비','Nx':'Siemens'}[k]
        graph.append({"@type":"SoftwareApplication","dateModified":mod,"name":h1t,"applicationCategory":"BusinessApplication","description":desc,"author":{"@type":"Organization","name":dev},"provider":orgref,**({"url":url} if url else {})})
    elif kind=='article':
        graph.append({"@type":"TechArticle" if k.startswith("Tech") else "Article","dateModified":mod,"headline":h1t,"description":desc,"inLanguage":"ko","author":orgref,"publisher":orgref,**({"url":url} if url else {})})
    elif kind=='news':
        pic=re.search(r'<figure.*?src="(assets/[^"]+)"',body,re.S)
        graph.append({"@type":"NewsArticle","headline":h1t,"datePublished":NEWS[k]['date'],"dateModified":max(mod,NEWS[k]['date']),"description":desc,"inLanguage":"ko","author":orgref,"publisher":orgref,**({"image":BASE+'/'+pic.group(1)} if pic and BASE else {}),**({"url":url} if url else {})})
    faqs=[]
    for m in re.finditer(r'<div style="padding: 24px 28px;[^>]*><h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p></div>',body,re.S):
        faqs.append({"@type":"Question","name":text(m.group(1)),"acceptedAnswer":{"@type":"Answer","text":text(m.group(2))}})
    for v in dict.fromkeys(re.findall(r'data-yt="([\w-]{11})"',body)):
        n,u,sec=VID[v]; graph.append({"@type":"VideoObject","name":n,"description":n+'. 나이스솔루션 유튜브 채널의 영상입니다.',"uploadDate":u,"duration":f"PT{sec//60}M{sec%60}S","thumbnailUrl":f"https://i.ytimg.com/vi/{v}/hqdefault.jpg","embedUrl":f"https://www.youtube.com/embed/{v}","url":f"https://www.youtube.com/watch?v={v}","publisher":orgref})
    if faqs: graph.append({"@type":"FAQPage","mainEntity":faqs})
    if crumb and BASE:
        items=[{"@type":"ListItem","position":1,"name":"홈","item":BASE+"/"}]
        # 구글은 마지막을 뺀 모든 단계에 주소(item)를 요구한다. 주소가 없는 묶음 이름(제품 등)은 넣지 않는다.
        items.append({"@type":"ListItem","position":2,"name":crumb[-1],"item":url})
        graph.append({"@type":"BreadcrumbList","itemListElement":items})
    ld=json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False) if graph else ''
    hel=hel.replace('<link href="https://fonts.googleapis.com','<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com').replace('</style>',EXTRA_CSS+'</style>')
    head=f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{'<meta name="robots" content="noindex, nofollow">' if NOINDEX else '<meta name="robots" content="index, follow">'}
{f'<link rel="canonical" href="{url}">' if url else ''}
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<meta name="apple-mobile-web-app-title" content="나이스솔루션">
<meta property="og:type" content="website">
<meta property="og:site_name" content="나이스솔루션">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:locale" content="ko_KR">
{f'<meta property="og:url" content="{url}">' if url else ''}
{f'<meta property="og:image" content="{BASE}/assets/ncass-aix-screen.png">' if BASE else ''}
{hel}
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}
</head>
<body>
'''
    head=re.sub(r'\n\n+','\n',head)
    open(f'{OUT}/{out}','w',encoding='utf-8').write(head+body+(SPY if k=='Main' else '')+'\n</body>\n</html>\n')
    urls.append((out,title,desc))
shutil.copytree(SRC+'/files',OUT+'/files')
# 검색엔진 소유 확인 파일(구글, IndexNow). 이 이름 그대로 사이트 맨 위에 둔다. 지우면 확인이 풀린다.
shutil.copytree(SRC+'/root',OUT,dirs_exist_ok=True)
# robots / sitemap / llms
open(OUT+'/robots.txt','w').write('User-agent: *\nAllow: /\n'+(f'Sitemap: {BASE}/sitemap.xml\n' if BASE and not NOINDEX else ''))
if BASE and not NOINDEX:
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}/{addr(o)}</loc><lastmod>{DATES[o]["date"]}</lastmod></url>\n' for o,_,_ in urls)+'</urlset>\n'
    open(OUT+'/sitemap.xml','w').write(sm)
b=BASE or ''
ll='# 나이스솔루션 (NICE SOLUTION)\n\n> 나이스솔루션은 CNC 가공을 하는 제조기업을 위한 CAM 자동화·제조 AI 소프트웨어를 개발하고 공급하는 회사입니다. 금형 분야에서 26년간 쌓은 가공 기술을 방산·로봇 등 정밀 부품 가공으로 넓히고 있습니다. 2000년에 설립했고, NCASS AIX, NCASS Steel, APS AI를 직접 개발하며, 오토데스크코리아 실버 파트너로서 Autodesk Fusion with PowerMill과 Autodesk Fusion을 공급합니다. 대표 전화 02-2027-0077.\n\n'
groups=[('자사 개발 제품',['ncass-aix.html','ncass-steel.html','aps-ai.html']),('공급·지원 제품',['powermill.html','fusion.html','ncbrain.html','siemens-nx.html']),('해결하는 문제',['solution-cam-time.html','solution-similar-parts.html','solution-cam-adoption.html','solution-equipment-bottleneck.html']),('적용 산업',['industry-precision-parts.html','industry-mold.html']),('기술',['tech-shape-analysis.html','tech-cam-automation.html','tech-machining-conditions.html','machining-knowhow-data.html','tech-equipment-monitoring.html']),('사례와 소식',['cases.html','news.html']+[PAGES[k][0] for k in NEWS]),('회사와 문의',['about.html','faq.html','support.html','contact.html'])]
d={o:(t,ds) for o,t,ds in urls}
for g,os_ in groups:
    ll+=f'## {g}\n\n'+''.join(f'- [{d[o][0].split(" | ")[0]}]({(b+'/') if b else ''}{addr(o)}): {d[o][1]}\n' for o in os_)+'\n'
open(OUT+'/llms.txt','w',encoding='utf-8').write(ll)
open(OUT+'/404.html','w',encoding='utf-8').write('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>페이지를 찾을 수 없습니다 | 나이스솔루션</title></head><body style="font-family:sans-serif;padding:48px"><h1>페이지를 찾을 수 없습니다</h1><p><a href="index.html">나이스솔루션 홈으로 가기</a></p></body></html>')
# Cloudflare Pages: 짧은 주소, 기존 주소 연결, 머리말
if CLEAN:
    for f in glob.glob(OUT+'/*.html'):
        s=open(f,encoding='utf-8').read(); root='/' if f.endswith('/404.html') else './'
        s=re.sub(r'href="([\w-]+)\.html(#[\w-]+)?"',lambda m:f'href="{root if m.group(1)=="index" else ("/" if root=="/" else "")+m.group(1)}{m.group(2) or ""}"',s)
        open(f,'w',encoding='utf-8').write(s)
    rd=['/main / 301','/main/ / 301','/main_e / 301','/main_e/ / 301']
    for l in open(SRC+'/redirects.txt',encoding='utf-8'):
        l=l.split()
        if not l or l[0].startswith('#'): continue
        p,_,h=l[1].partition('#'); to='/'+addr(p.lstrip('/'))+('#'+h if h else '')
        rd+=[f'/{d}/{l[0]}.html {to} 301' for d in('main','main_e')]
    open(OUT+'/_redirects','w',encoding='utf-8').write('\n'.join(rd)+'\n')
    open(OUT+'/_headers','w',encoding='utf-8').write('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n\nhttps://:project.pages.dev/*\n  X-Robots-Tag: noindex\n\nhttps://:version.:project.pages.dev/*\n  X-Robots-Tag: noindex\n\nhttps://:project.:account.workers.dev/*\n  X-Robots-Tag: noindex\n')
json.dump(DATES,open(SRC+'/dates.json','w'),ensure_ascii=False,indent=1,sort_keys=True)
print(len(urls),'pages;',len(os.listdir(OUT+'/assets')),'assets')
