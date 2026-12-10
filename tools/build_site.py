from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,shutil

R=Path(__file__).resolve().parents[1];D=R/'dist';D.mkdir(exist_ok=True)
load=lambda n:json.loads((R/'content'/n).read_text(encoding='utf-8-sig'))
items=load('experiences.json');profile=load('profile.json');media=load('media.json');publications=load('publications.json')
byid={x['id']:x for x in items}
assert len(byid)==13
choices=load('site-config.json')
assert choices['visual']=='fusion' and choices['homepageStructure']=='selected-with-timeline' and choices['projectDetails']=='inline-star'
# These dates override inherited source dictionaries throughout the site.
zhdates={'2026':'2026','Summer 2026':'2026 年夏','Fall 2025':'2025 年秋','Summer 2025 - Apr 2026':'2025 年夏至 2026 年 4 月','Summer 2025':'2025 年夏','Fall 2024':'2024 年秋','Fall to Winter 2024':'2024 年秋至冬','Aug 2 - Sep 8, 2024':'2024.08.02 - 09.08','Summer 2024':'2024 年夏','Spring 2024':'2024 年春'}
zhrole={'yolo-cdc':'独立作者','relialoc':'异构室内定位研究','multisensor-vehicle':'项目负责人 · PCB 设计、焊接与迭代','ml-agents':'课题组学习','cim-vtc':'本科研究助理 · 独立电路创新','cloud-claw':'队长','pannet':'研究组成员 · 模型复现学习','knowledge-graph':'独立开发者','fpga-arm':'组长兼主程序员','cumcm':'主建模负责人','line-following':'队长','openmv':'模型训练与端侧集成负责人','six-axis-arm':'独立项目'}
shorttitles={'yolo-cdc':('YOLO-CDC','YOLO-CDC'),'relialoc':('ReliaLoc','ReliaLoc'),'cim-vtc':('存算一体电路','Computing-in-memory circuits')}
zhbody={
'fpga-arm':('FPGA 与 STM32 机械臂','延续六轴机械臂原型，设计 FPGA 与 STM32 通信，用 Verilog HDL 和 C++ 实现齿轮夹爪协同控制，带队参加全国 FPGA 设计竞赛。'),
'six-axis-arm':('六轴机械臂设计','选用 STM32F103C8T6 与六个 360 度舵机，使用 Keil 和 C++ 编写控制逻辑，完成运动与抓取原型。'),
'ml-agents':('机器学习与智能体学习','学习语言模型部署、智能体构建和全栈应用流程。')}
briefs={
'yolo-cdc':{
'zh':('用动态采样与跨注意力改进轻量目标检测中的跨层特征融合。','相较论文中的对比模型，在 VisDrone 和 COCO 上分别相对提升 11.04% 和 7.03%；在 UA-DETRAC 上也取得提升。'),
'en':('Dynamic sampling and cross-attention for feature fusion in lightweight object detection.','Relative improvements over the comparison models are 11.04% on VisDrone and 7.03% on COCO, with additional gains on UA-DETRAC.')},
'relialoc':{
'zh':('研究传感输入变化时的在线可靠性估计与不确定性校准。','项目实验中，正常与严重扰动条件下的 P95 误差分别降低 32.8% 和 38.5%；单次更新 21.3 ms。'),
'en':('Online reliability estimation and uncertainty calibration for heterogeneous indoor localization.','Project evaluations reported 32.8% and 38.5% lower P95 error in normal and severely corrupted conditions, with a 21.3 ms update time.')},
'cim-vtc':{
'zh':('独立提出并设计原创电压到时间转换电路，用 Cadence Virtuoso 分析线性度与工作区间。','论文于 2026 年 4 月结稿。'),
'en':('An original voltage-to-time converter, independently designed and iterated in Cadence Virtuoso.','Examined linearity and operating range. The manuscript was completed in April 2026.')}}

def title(x,lang):
    if x['id'] in shorttitles:return shorttitles[x['id']][lang=='en']
    if lang=='zh':
        if x['id'] in zhbody:return zhbody[x['id']][0]
        return (x.get('star_source') or {}).get('zh',{}).get('title',x['title'])
    return x['title']
def period(x,lang):return zhdates[x['period']] if lang=='zh' else x['period']
def role(x,lang):return zhrole[x['id']] if lang=='zh' else x['role'].replace(' | ',' · ')
def description(x,lang):
    if x['id'] in briefs:return briefs[x['id']][lang][0]
    if x['id'] in ['fpga-arm','six-axis-arm','ml-agents']:return zhbody[x['id']][1] if lang=='zh' else ' '.join(x['contributions'])
    return x['star_source'][lang]['description']
def ptext(s):return '<p>'+escape(s)+'</p>'
def gallery(slug,lang):
    m=media.get(slug,{})
    label='项目照片' if lang=='zh' else 'Project photograph'
    images=''.join(f'<a href="{escape(p)}" data-lightbox><img src="{escape(p)}" alt="{escape(title(byid[slug],lang))} · {label} {i+1}" loading="lazy" width="600" height="400"></a>' for i,p in enumerate(m.get('images',[])))
    result=f'<div class="gallery">{images}</div>' if images else ''
    return result

def star(x,lang,with_media=True):
    z=lang=='zh';slug=x['id'];data=(x.get('star_source') or {}).get(lang)
    if data:
        texts=[data[k] for k in ['situation','task','action','result']]
        if slug=='cim-vtc':texts[3]=briefs[slug][lang][1]
        if slug=='relialoc':texts[2]=('该框架结合跨模态时序 Transformer、模态精度后验、贝叶斯滤波与平面图约束。' if z else 'The framework combines a temporal Transformer, modality-precision posteriors, Bayesian filtering, and floor-plan constraints.')
    elif slug=='six-axis-arm':
        texts=(['六轴机械臂需要协调舵机实现运动与抓取。','独立搭建六轴机械臂原型。','使用 STM32F103C8T6、六个 360 度舵机、Keil 和 C++ 实现控制。','完成基础运动与抓取原型。'] if z else ['A six-axis arm needs coordinated servo control for motion and grasping.','Build a six-axis arm prototype as an independent project.','Used an STM32F103C8T6, six 360-degree servos, Keil, and C++ to implement control.','Completed a motion and grasping prototype.'])
    elif slug=='fpga-arm':
        texts=(['已有六轴机械臂原型。','扩展 FPGA 与 STM32 协同控制。','设计板间通信，用 Verilog HDL 与 C++ 实现齿轮夹爪协同控制。','带队参加全国 FPGA 设计竞赛。'] if z else ['An earlier six-axis arm provided the prototype.','Extend the arm with FPGA-STM32 coordination.','Designed inter-board communication and implemented geared-claw control in Verilog HDL and C++.','Led the team in the National FPGA Design Competition.'])
    else:
        return '<div class="star">'+ptext(description(x,lang))+'</div>'
    texts = [*texts, x['learning'][lang]]
    labels=['背景 · S','目标 · T','我的工作 · A','结果 · R','反思 · L'] if z else ['Context · S','Goal · T','My work · A','Result · R','Learning · L']
    if slug=='relialoc':labels[2]='方法 · A' if z else 'Method · A'
    body=f'<dl class="star" data-starl="{escape(slug)}">'+''.join(f'<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>' for a,b in zip(labels,texts))+'</dl>'
    return body+(gallery(slug,lang) if with_media else '')

def details(x,lang):
    publication = publications.get(x['id'])
    status = ''
    if publication:
        label = '论文状态' if lang == 'zh' else 'Manuscript status'
        status = f'<p class="meta">{label} · {escape(publication["status"][lang])}</p>'
    return '<details class="star-details"><summary class="pill details-button">Details</summary>'+status+star(x,lang)+'</details>'

def abstract_details(slug,lang):
    label='摘要' if lang=='zh' else 'Abstract'
    return '<details class="star-details abstract-details"><summary class="pill">'+label+'</summary><div class="abstract-copy" lang="en">'+ptext(publications[slug]['abstract'][lang])+'</div></details>'

def publication_section(lang):
    z = lang == 'zh'
    def entry(slug):
        pub = publications[slug]
        metadata = ' · '.join(filter(None, [pub['citation_venue']]))
        venue = f'<p class="meta">{escape(metadata)}</p>' if metadata else ''
        source = pub.get('conference_source')
        link = f'<a class="pill" href="{escape(source)}">{"会议页面" if z else "Workshop page"}</a>' if source else ''
        return f'<article class="citation"><h4>{escape(pub["title"])}</h4><p><strong>{escape(pub["author"])}</strong></p>{venue}<div class="citation-links">{link}{abstract_details(slug, lang)}</div></article>'
    return (
        f'<section id="publications"><div class="section-heading"><h2>{"论文" if z else "Publications"}</h2></div>'
        f'<h3>{"研讨会论文" if z else "Workshop Papers"}</h3>{entry("relialoc")}'
        f'<h3>{"审稿中与已投稿的稿件" if z else "Manuscripts under Review / Submitted"}</h3>'
        f'{entry("cim-vtc")}{entry("yolo-cdc")}</section>'
    )

def research(x,lang):
    slug=x['id']
    if slug=='pannet':
        desc=description(x,lang)
        result=('科研起点：复现图像融合模型的训练与推理流程，整理模型权重、运行日志与输出。' if lang=='zh' else 'My starting point in research: reproducing the image-fusion model training and inference pipeline, and organizing weights, logs, and outputs.')
        return f'<article class="research-entry" id="{slug}"><header><p class="meta">{escape(period(x,lang))}</p><h3>PanNet Pansharpening</h3><p class="meta">{escape(role(x,lang))}</p></header><div class="body-copy">{ptext(desc)}<p class="result">{escape(result)}</p>{details(x,lang)}</div></article>'
    pub=publications[slug]
    doi=pub.get('doi')
    paper=f'<div class="paper-links"><a class="pill" href="https://doi.org/{escape(doi)}">DOI</a></div>' if doi else ''
    venue = '<p class="meta">UbiSense 2026</p>' if slug == 'relialoc' else ''
    return f'<article class="research-entry" id="{slug}"><header><p class="meta">{escape(period(x,lang))}</p><h3>{escape(title(x,lang))}</h3><p class="meta">{escape(role(x,lang))}</p>{venue}{paper}</header><div class="body-copy">{ptext(briefs[slug][lang][0])}<p class="result">{escape(briefs[slug][lang][1])}</p><div class="research-actions">{abstract_details(slug,lang)}{details(x,lang)}</div></div></article>'

def engineering(x,lang,featured=False):
    slug=x['id'];m=media.get(slug,{})
    cover=f'<img class="cover" src="{escape(m["cover"])}" alt="{escape(title(x,lang))}" loading="lazy" width="900" height="640">' if m.get('cover') else ''
    if slug == 'openmv':
        label = '数据集样例' if lang == 'zh' else 'dataset sample'
        cover += f'<p class="media-credit"><a href="https://commons.wikimedia.org/wiki/File:MnistExamples.png">MNIST {label} · Josef Steppan</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></p>'
    video = m.get('video')
    controls = details(x,lang)
    if video:
        controls = f'<div class="project-actions">{controls}<a class="pill project-video" href="{escape(video)}" target="_blank" rel="noopener">Video</a></div>'
    return f'<article class="engineering-card{" featured" if featured else ""}" id="{slug}">{cover}<div class="project-text"><p class="meta">{escape(period(x,lang))} · {escape(role(x,lang))}</p><h3>{escape(title(x,lang))}</h3>{ptext(description(x,lang))}{controls}</div></article>'

def page(lang):
    z=lang=='zh';name=profile['name'][lang]
    nav=['科研','工程','完整经历','关于我'] if z else ['Research','Engineering','Experience','About']
    hero=('我的科研从 PanNet 全色锐化模型复现起步，随后开展原创存算一体电路、轻量化目标检测与可靠传感融合研究。' if z else 'I began research by reproducing PanNet for image pansharpening. My subsequent work spans original computing-in-memory circuits, lightweight object detection, and reliable sensor fusion.')
    identity=('电子信息工程本科生' if z else 'Electronic information engineering undergraduate')
    school=('电子科技大学格拉斯哥海南学院 · 2023 年至今' if z else 'Glasgow College Hainan, UESTC · 2023 - Present')
    links=['<a class="pill" href="assets/documents/cv-research.pdf">CV</a>']
    for key,label in [('github','GitHub'),('orcid','ORCID'),('linkedin','LinkedIn'),('googleScholar','Google Scholar'),('researchGate','ResearchGate')]:
        if profile['links'].get(key):
            if key in ['github','orcid']:
                links.append(f'<a class="social-icon" href="{escape(profile["links"][key])}" aria-label="{label}" title="{label}"><img src="assets/icons/{key}.svg" width="18" height="18" alt="" aria-hidden="true"></a>')
            else:links.append(f'<a class="pill" href="{escape(profile["links"][key])}">{label}</a>')
    contacts=''.join(f'<a href="mailto:{escape(address)}">{escape(address)}</a>' for address in profile.get('emails',{'uestc':profile['email']}).values() if address)
    engineering_ids = ['multisensor-vehicle', 'cloud-claw', 'openmv', 'knowledge-graph', 'fpga-arm', 'line-following', 'six-axis-arm']
    engineering_cards = ''.join(engineering(byid[slug], lang, slug == 'multisensor-vehicle') for slug in engineering_ids)
    featured = ['pannet', 'yolo-cdc', 'relialoc', 'cim-vtc', *engineering_ids]
    timeline=[]
    for x in items:
        slug=x['id'];body=''
        if slug in featured:body=f'<a class="pill details-button" href="#{slug}">Details</a>'
        else:body=ptext(description(x,lang))+details(x,lang)
        timeline.append(f'<li class="timeline-item" data-experience="{slug}"><div class="timeline-date">{escape(period(x,lang))}</div><div class="timeline-body"><h3>{escape(title(x,lang))}</h3><p class="meta">{escape(role(x,lang))}</p>{body}</div></li>')
    about=('我喜欢把电路、算法和原型连接起来，在实验和系统联调中理解设计的边界。科研之外，我喜欢滑板、钢琴、健身和篮球。' if z else 'I enjoy connecting circuits, algorithms, and prototypes, and understanding a design through experiments and system integration. Outside research, I enjoy skateboarding, piano, fitness, and basketball.')
    edu=('电子信息工程双学位项目' if z else "Dual bachelor's degree program in Electronic Information Engineering")
    skills = {"zh":"Python、C++、命令行（CLI）、Cadence Virtuoso、Keil、PCB 设计","en":"Python, C++, CLI, Cadence Virtuoso, Keil, PCB design"}[lang]
    contents = {"zh":[["首页","个人简介与 CV"],["论文","研讨会论文与投稿稿件"],["科研","方法与实验结果"],["工程","硬件与系统原型"],["完整经历","按时间查看项目"],["关于我","教育、技术与工具"]],"en":[["Home","Biography and CV"],["Publications","Workshop paper and manuscripts"],["Research","Methods and experimental results"],["Engineering","Hardware and system prototypes"],["Experience","Project timeline"],["About","Education and technical skills"]]}[lang]
    anchors = ["main","publications","research","engineering","experience","about"]
    toc_items = ''.join(
        f'<li><a href="#{anchor}"><strong>{label}</strong><small>{description}</small></a></li>'
        for anchor, (label, description) in zip(anchors, contents)
    )
    en_current = ' aria-current="page"' if not z else ''
    zh_current = ' aria-current="page"' if z else ''
    close='关闭图片' if z else 'Close image'
    content=f'''<!doctype html><html lang="{'zh-CN' if z else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(hero)}"><title>{escape(name)} · {'科研与工程' if z else 'Research and engineering'}</title><link rel="stylesheet" href="style.css"><link rel="alternate" hreflang="en" href="en.html"><link rel="alternate" hreflang="zh-CN" href="zh.html"><script src="site.js" defer></script></head><body><a class="skip" href="#main">{'跳到正文' if z else 'Skip to content'}</a>
<div class="nav"><div class="nav-inner"><nav class="language-switch" aria-label="{'语言切换' if z else 'Language'}"><a href="en.html" lang="en"{en_current}>EN</a><a href="zh.html" lang="zh-CN"{zh_current}>ZH</a></nav></div></div>
<div class="page-layout"><nav class="page-toc" aria-label="{'页面目录' if z else 'Page contents'}"><h2>{'页面目录' if z else 'On this page'}</h2><ol>{toc_items}</ol></nav><main id="main"><header class="hero"><img class="portrait" src="assets/portrait.jpg" alt="{escape(name)}" width="180" height="180"><div><p class="eyebrow">{identity}</p><h1>{escape(name)}{('<small>Jingyi Huang</small>' if z else '')}</h1><h2 class="bio-title">{'个人简介' if z else 'Biography'}</h2><p class="intro">{hero}</p><p class="school">{school}</p><div class="identity-links">{''.join(links)}</div><div class="contact-links">{contacts}</div></div></header>
{publication_section(lang)}
<section id="research"><div class="section-heading"><h2>{nav[0]}</h2><p>{'图像模型复现 · 电路设计 · 视觉感知 · 传感融合' if z else 'Model reproduction · Circuit design · Perception · Sensor fusion'}</p></div>{''.join(research(byid[s],lang) for s in choices['researchOrder'])}</section>
<section id="engineering"><div class="section-heading"><h2>{nav[1]}</h2><p>{'从板级迭代到完整原型' if z else 'From board iterations to working prototypes'}</p></div><div class="engineering-grid">{engineering_cards}</div></section>
<section id="experience"><div class="section-heading"><h2>{nav[2]}</h2><p>{'本科期间的科研、学习与工程实践' if z else 'Research, learning, and engineering during my undergraduate studies'}</p></div><ol class="timeline">{''.join(timeline)}</ol></section>
<section id="about"><div class="section-heading"><h2>{nav[3]}</h2></div><div class="about-grid"><div>{ptext(about)}<h3>{'教育' if z else 'Education'}</h3>{ptext(edu)}<p class="meta">{school}</p></div><div><h3>{'技术与工具' if z else 'Tools and technical experience'}</h3><p class="skills">{skills}</p></div></div></section></main></div>
<footer class="footer"><span>Jingyi Huang</span><a href="mailto:{escape(profile['email'])}">{escape(profile['email'])}</a><a href="#main">{'返回顶部' if z else 'Back to top'}</a></footer>
<dialog id="image-dialog" aria-label="{'项目图片' if z else 'Project image'}"><button class="lightbox-close" type="button">{close}</button><img class="lightbox-image" alt=""><p class="lightbox-caption"></p></dialog></body></html>'''
    return content

# Only public website assets enter dist; application essays, recommendation letters and planning stay outside it.
# Build only approved public assets; unpublished full texts are outside the website.
for base in [R/'assets',D/'assets']:
    for filename in ['YOLO_CDC_EN.pdf','YOLO_CDC_ZH.pdf','ReliaLoc.pdf']:
        old=base/'papers'/filename
        assert old.resolve().is_relative_to((R/'assets').resolve()) or old.resolve().is_relative_to((D/'assets').resolve())
        if old.exists():old.chmod(0o666);old.unlink()
    papers=base/'papers'
    if papers.exists() and not any(papers.iterdir()):papers.rmdir()
for document in (R/'assets').rglob('*.pdf'):
    assert document.parent==(R/'assets/documents'),f'Unapproved paper file: {document}'
shutil.copytree(R/'assets',D/'assets',dirs_exist_ok=True,ignore=shutil.ignore_patterns('papers'))
for name in ['style.css','site.js']:shutil.copyfile(R/'content'/name,D/name)
for lang in ['en','zh']:(D/(lang+'.html')).write_text(page(lang),encoding='utf-8')
shutil.copyfile(D/'en.html',D/'index.html')
(D/'.nojekyll').write_text('',encoding='utf-8')
# Validate static routing, fragments, all 13 experiences and the media file limit.
class Check(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[];self.exp=[];self.video=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs);self.ids += [a['id']] if 'id' in a else [];self.links += [a[k] for k in ['src','href','data-video-src','data-poster'] if a.get(k)];self.exp += [a['data-experience']] if 'data-experience' in a else [];self.video+=t=='video'
for name in ['index.html','en.html','zh.html']:
    text=(D/name).read_text(encoding='utf-8');c=Check();c.feed(text)
    assert len(c.exp)==13 and len(set(c.ids))==len(c.ids),name
    assert 'April 2026' in text if name!='zh.html' else '2026 年 4 月' in text
    assert 'assets/papers/' not in text and 'nnnnnnn' not in text
    assert not any(x in text for x in ['your-glasgow','@qq.com','待确认','TBD','To be confirmed','/api/','0000-000x'])
    for url in c.links:
        u=urlsplit(url)
        if u.scheme:continue
        if u.path:assert (D/unquote(u.path)).is_file(),(name,url)
        elif u.fragment:assert unquote(u.fragment) in c.ids,(name,url)
for p in D.rglob('*'):
    if p.is_file():assert p.stat().st_size<100*1048576,p
print(json.dumps({'pages':['index.html','en.html','zh.html'],'experiences_per_language':13,'HTML_CSS_JS_bytes':sum((D/n).stat().st_size for n in ['en.html','zh.html','style.css','site.js']),'site_MiB':round(sum(p.stat().st_size for p in D.rglob('*') if p.is_file())/1048576,2)},ensure_ascii=False))
