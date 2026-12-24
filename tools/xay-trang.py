#!/usr/bin/env python3
"""Dựng ieltsthaygia.com: chép hình, chuyển blog từ Wix, tạo SEO.
Chạy bằng GitHub Actions (tab Actions > Dung trang). Không cần sửa file này để thêm hình: sửa tools/anh.json."""
import html, io, json, os, re, sys, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import quote, unquote
import requests
from bs4 import BeautifulSoup, NavigableString
from PIL import Image, ImageDraw

SITE = "https://ieltsthaygia.com"
WIX = "https://thaygia.wixsite.com/ieltsthaygia"
MESS = "https://m.me/ieltsthaygiaonline"
FB = "https://www.facebook.com/ieltsthaygiaonline/"
E_ = lambda t: html.escape(str(t), quote=True)
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36"
LOI = []

def get(url, tries=4):
    for i in range(tries):
        try:
            r = S.get(url, timeout=60)
            if r.status_code == 200: return r
            err = r.status_code
        except requests.RequestException as e: err = e
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"{url}: {err}")

def ghi(path, text):
    if os.path.dirname(path): os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def tai(media, path, w, q=80):
    """Chép một hình từ Wix, trả về (rộng, cao)."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        r = get(f"https://static.wixstatic.com/media/{media}/v1/fit/w_{w},h_{w},q_{q}/a.jpg")
        im = Image.open(io.BytesIO(r.content)).convert("RGB")
        im.save(path, "JPEG", quality=82, progressive=True, optimize=True)
    return Image.open(path).size

CSS = r''':root{--ink:#10294d;--wall:#bfe3f2;--card:#ffe600;--red:#d3161f;--frame:#17243a;--white:#fff;--gap:clamp(8px,1.2vw,16px);--pad:clamp(18px,5vw,72px)}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:var(--white);color:var(--ink);font:400 18px/1.6 Archivo,Arial,sans-serif}
img{display:block;width:100%;height:100%;object-fit:cover}
button{font:inherit;color:inherit;cursor:pointer}
a{color:inherit}
:focus-visible{outline:3px solid var(--red);outline-offset:3px}
h1,h2{font-stretch:75%;font-weight:900;line-height:1.12;margin:0;text-wrap:balance}
h2{font-size:clamp(34px,5vw,60px)}
p{margin:0;max-width:62ch}
nav{position:sticky;top:0;z-index:5;background:var(--white);display:flex;gap:4px 24px;align-items:center;padding:10px var(--pad);overflow-x:auto;white-space:nowrap;scrollbar-width:none}
nav a{text-decoration:none;padding:6px 0;font-weight:500}
nav a:hover{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}
nav .mess{margin-left:auto}
.mess{background:var(--red);color:#fff;font-weight:700;padding:10px 18px!important;text-decoration:none;display:inline-block}
.mess:hover{background:#a90f17;text-decoration:none!important}

/* Bức tường ảnh trong lớp học */
.hero{position:relative;background:var(--wall);height:min(86svh,820px);min-height:560px;overflow:hidden}
.wall{display:flex;flex-wrap:wrap;gap:clamp(10px,1.6vw,22px);padding:clamp(10px,1.6vw,22px);width:112%;margin-left:-6%}
.wall button{--h:clamp(120px,14vw,205px);flex:var(--r) 1 calc(var(--r)*var(--h));height:var(--h);padding:clamp(4px,.6vw,9px);background:#fff;border:clamp(4px,.6vw,8px) solid var(--frame)}
.placard{position:absolute;left:var(--pad);bottom:clamp(24px,6vh,64px);background:var(--card);padding:clamp(20px,3vw,40px) clamp(22px,3.6vw,52px);transform:rotate(-2deg);max-width:min(560px,calc(100% - 2*var(--pad)))}
.placard h1{color:var(--red);font-size:clamp(44px,6vw,84px);text-transform:uppercase;line-height:1.08}
.placard p{font-weight:600;font-size:clamp(17px,1.7vw,22px);margin-top:10px}

section{padding:clamp(56px,8vw,112px) var(--pad)}
.head{display:grid;gap:14px;margin-bottom:clamp(24px,3vw,40px)}

.intro{display:grid;grid-template-columns:minmax(200px,340px) 1fr;gap:clamp(24px,5vw,72px);align-items:center}
.intro .me{aspect-ratio:.86;background:#fff;padding:10px;border:8px solid var(--frame)}
.intro p+p{margin-top:16px}
.intro h2{margin-bottom:18px}

.years{padding-right:0;padding-top:0}
.strip{display:flex;gap:clamp(14px,2vw,28px);overflow-x:auto;padding:4px var(--pad) 18px 4px;scroll-snap-type:x proximity}
.strip figure{margin:0;flex:0 0 min(78vw,520px);scroll-snap-align:start}
.strip button{display:block;width:100%;aspect-ratio:16/10;padding:0;border:0;background:var(--wall)}
.strip b{display:block;font-stretch:75%;font-weight:900;font-size:40px;line-height:1.2;color:var(--red);margin-top:10px}

.tabs{display:flex;flex-wrap:wrap;gap:8px}
.tabs button{background:none;border:2px solid var(--ink);padding:8px 16px;font-weight:600}
.tabs button[aria-pressed=true]{background:var(--ink);color:#fff}
.grid{display:flex;flex-wrap:wrap;gap:var(--gap)}
.grid button{--h:clamp(130px,19vw,260px);flex:var(--r) 1 calc(var(--r)*var(--h));height:var(--h);padding:0;border:0;background:var(--wall);max-width:calc(var(--r)*var(--h)*1.5)}
.about-tab{min-height:3.2em}

.letters{background:var(--wall)}
.letters .grid{gap:clamp(14px,2.4vw,34px);justify-content:center}
.letters .grid button{--h:clamp(210px,26vw,360px);background:#fff;flex-grow:0;max-width:100%}

.clips{display:grid;align-items:start;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:28px clamp(14px,2vw,28px)}
.clip{padding:0;border:0;background:none;text-align:left;display:block;line-height:1.4;font-weight:500}
.clip span{display:block;position:relative;aspect-ratio:16/9;margin-bottom:10px;background:var(--frame);overflow:hidden}
.clip span:after{content:"";position:absolute;inset:0;margin:auto;width:64px;height:46px;background:var(--red) linear-gradient(#fff,#fff) no-repeat 0 0/0;clip-path:polygon(0 0,100% 0,100% 100%,0 100%)}
.clip span:before{content:"";position:absolute;z-index:1;inset:0;margin:auto;width:18px;height:22px;background:#fff;clip-path:polygon(0 0,100% 50%,0 100%)}

.fee{padding-top:0}
.fee div{border:4px solid var(--ink);padding:clamp(22px,4vw,48px);display:grid;gap:12px}
.fee strong{font-stretch:75%;font-weight:900;font-size:clamp(28px,4vw,46px);line-height:1.15}

footer{background:var(--card);padding:clamp(48px,7vw,96px) var(--pad);display:grid;gap:20px;justify-items:start}
footer h2{color:var(--red)}
footer .mess{font-size:20px;padding:14px 26px!important}

dialog{border:0;padding:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:var(--frame);color:#fff}
dialog::backdrop{background:var(--frame)}
.box{display:grid;grid-template-rows:auto minmax(0,1fr) auto;height:100%}
.bar{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 16px}
.bar button{background:none;border:2px solid #fff;color:#fff;padding:8px 16px;font-weight:600}
dialog :focus-visible{outline-color:var(--card)}
#stage{display:grid;place-items:center;min-height:0;padding:0 10px}
#stage img{object-fit:contain;min-height:0}
#stage iframe{width:min(100%,1200px);aspect-ratio:16/9;max-height:100%;border:0}
@media(max-width:720px){
 .intro{grid-template-columns:1fr}.intro .me{max-width:260px}
 nav .mess{position:fixed;right:14px;bottom:14px;z-index:6}
 .wall{width:150%;margin-left:-25%}
}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}

/* Phần thêm */
[hidden]{display:none!important}
.grid a,.wall a{display:block}
.wall a,.grid a,.strip a{cursor:zoom-in}
.courses{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:28px clamp(24px,4vw,56px)}
.courses h3,.posts h3{font-size:24px;line-height:1.25;font-weight:800;margin:0 0 8px}
.posts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:36px clamp(18px,3vw,40px)}
.posts img{aspect-ratio:16/10;height:auto;background:var(--wall);margin-bottom:12px}
.posts a{text-decoration:none}.posts a:hover h3{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:4px}
.posts p{font-size:16px;line-height:1.5}.posts time,.meta{font-size:16px;color:#47597a}
.more{display:inline-block;margin-top:32px;font-weight:700}
.top{background:var(--card);padding:18px var(--pad)}
.top a{font-stretch:75%;font-weight:900;font-size:32px;color:var(--red);text-decoration:none;text-transform:uppercase}
article{padding:clamp(36px,6vw,80px) var(--pad);max-width:calc(74ch + 2*var(--pad));margin:auto}
article h1,.page h1{font-size:clamp(34px,5vw,56px);margin-bottom:14px}
article h2{font-size:32px;margin:44px 0 12px}article h3{font-size:24px;line-height:1.3;margin:34px 0 10px}article h4{font-size:20px;margin:28px 0 8px}
article p,article ul,article ol,article blockquote,article pre{max-width:none;margin:0 0 18px;overflow-wrap:anywhere}
article li{margin-bottom:8px}article li p{margin:0}
article blockquote{border-left:6px solid var(--card);padding:4px 0 4px 20px}
article figure{margin:28px 0}article figure img{height:auto;max-height:80vh;object-fit:contain;background:var(--wall)}
article figcaption{font-size:16px;color:#47597a;margin-top:8px}
article table{border-collapse:collapse;display:block;overflow-x:auto;margin-bottom:18px}article td{border:1px solid #b8c6da;padding:8px 12px;vertical-align:top}
.ask{background:var(--card);padding:clamp(22px,4vw,36px);margin:48px 0 0}.ask p{margin-bottom:16px}
#tim{font:inherit;width:min(100%,460px);padding:12px 14px;border:2px solid var(--ink)}
.crumb{font-size:16px;margin-bottom:18px!important}
@media(max-width:900px){nav .mess{position:fixed;right:14px;bottom:14px;z-index:6}}
@media(max-width:720px){.placard{right:var(--pad)}}
'''

NAV = f'''<nav aria-label="Mục lục">
<a href="/#gioi-thieu">Giới thiệu</a><a href="/#lop-hoc">Lớp học</a><a href="/#album">Hình ảnh</a><a href="/#clip">Clip</a><a href="/hoc-phi">Học phí</a><a href="/blog-ielts">Blog IELTS</a>
<a class="mess" href="{MESS}">Nhắn Messenger</a>
</nav>'''
FOOT = f'''<footer id="lien-he">
<h2>Nhắn tin cho Thầy Gia</h2>
<p>Hỏi về lớp học, lịch học hay kiểm tra đầu vào, bạn cứ nhắn qua Messenger.</p>
<a class="mess" href="{MESS}">Nhắn Messenger</a>
<p><a href="/">Trang chủ</a> &nbsp; <a href="/blog-ielts">Blog IELTS</a> &nbsp; <a href="/hoc-phi">Học phí</a> &nbsp; <a href="{FB}">Facebook</a></p>
</footer>'''

def trang(title, desc, path, body, img="/anh/chia-se.jpg", ld=None, kind="website", robots=""):
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>\n' for x in (ld or []))
    url = SITE + quote(path)
    return f'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E_(title)}</title>
<meta name="description" content="{E_(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="IELTS Thầy Gia"><meta property="og:locale" content="vi_VN">
<meta property="og:title" content="{E_(title)}"><meta property="og:description" content="{E_(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,400..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{ld}</head>
<body>
{body}
</body>
</html>
'''

# ---------- Hình ----------
NHOM = {
 "lop": ("Lớp học ở Việt Nam", "lop-ielts-viet-nam", "Lớp học IELTS của Thầy Gia ở Việt Nam", "Lớp học vui vẻ, đầy ắp tiếng cười, nhưng luôn kỷ luật và nghiêm túc.", 1600),
 "hv": ("Học viên đạt điểm", "hoc-vien-ielts", "Học viên IELTS Thầy Gia đạt điểm", "Những tấm bảng vàng trao cho học viên đạt và vượt mục tiêu.", 800),
 "ca": ("Ở Canada", "lop-tieng-anh-canada", "Lớp tiếng Anh của Thầy Gia ở Canada", "Lớp tiếng Anh và những ngày đáng nhớ ở Canada.", 1600),
 "di": ("Thiện nguyện", "thien-nguyen", "Chuyến đi thiện nguyện cùng Thầy Gia", "Áo xanh, bong bóng và những phần quà mang đến cho bà con.", 1600),
 "dl": ("Du lịch", "du-lich", "Hình du lịch Thầy Gia chụp", "Những tấm ảnh Thầy Gia chụp khi sống và đi qua Canada, Mỹ, Úc.", 1600),
 "qua": ("Quà học viên tặng", "qua-hoc-vien", "Quà học viên tặng Thầy Gia", "Những món quà nhỏ học viên gửi tặng.", 1600),
}
NAM = [("2017", "Lớp CES 2017, Việt Nam"), ("2019", "Lớp IELTS ở Việt Nam"), ("2021", "Cùng học viên quốc tế ở Canada"), ("2022", "Lớp học ở Canada"), ("2023", "Tháng 12, Canada"), ("2024", "Tháng 12, Canada"), ("2025", "Tháng 6, Canada")]
CLIP = [("vzQZYb6AyJw", "Vui mừng đạt IELTS 6, đi Úc (9/2019)"), ("Na4SD1Q9TcY", "Minh Duy Trần, người nông dân Trà Vinh, đạt IELTS đi Canada (7/2019)"), ("rx9nx6EMAaY", "Học viên từ Florida phát biểu cuối khóa (6/2019)"), ("-F8dsvkx2wM", "Từ Trà Vinh lên học IELTS đi Canada"), ("jfFqO2zvfSQ", "Đầu bếp học IELTS đi Úc (5/2019)"), ("cDTHTVOE3LE", "Ngọc Ngô, 7.5 IELTS, chia tay lớp"), ("nYKw3raR7vE", "Hân Vương kể về khóa IELTS 20 ngày"), ("7DHHgkCUzpQ", "Du học sinh Canada lớp 11 về học hè (5/2019)"), ("xblCj65VImk", "IELTS 7.0 với Listening và Reading 8.0 nhờ tự học"), ("7mclSdHakaA", "IELTS Listening 9.0 trong 4 phút"), ("6V3-e0qDY2Y", "16 phút về IELTS (2019)"), ("qReJ0dnbDgY", "Một bài nói Speaking có chuẩn bị (2018)")]

def hinh_nhom(ds, ten, alt, lon):
    def mot(a):
        i, m = a
        try:
            p, n = f"anh/{ten}-{i:03d}.jpg", f"anh/nho/{ten}-{i:03d}.jpg"
            tai(m, p, lon); w, h = tai(m, n, 560, 75)
            return dict(p="/" + p, n="/" + n, w=w, h=h, alt=f"{alt}, hình {i}")
        except Exception as e:
            LOI.append(f"hình {m}: {e}"); return None
    with ThreadPoolExecutor(8) as ex: return [x for x in ex.map(mot, enumerate(ds, 1)) if x]

def o(x, lazy=True, alt=None):
    a = E_(alt or x["alt"])
    return f'<a class="o" href="{x["p"]}" style="--r:{x["w"]/x["h"]:.2f}"><img src="{x["n"]}" width="{x["w"]}" height="{x["h"]}" alt="{a}"{" loading=lazy" if lazy else ""}></a>'

# ---------- Blog ----------
GIU = {"p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "em", "u", "blockquote", "a", "br", "table", "tbody", "tr", "td", "th", "sup", "sub", "pre", "figure", "img", "figcaption"}
DOI = {"about": "/#gioi-thieu", "contact": "/#lien-he", "thu-vien-anh": "/#album", "anh-hoc-vien-thanh-cong": "/#album", "community-contributions": "/#album", "luu-but": "/#thu", "clips": "/#clip"}

# Phiếu điểm, visa, hồ sơ có thông tin riêng của học viên: không đăng lại
BO = set("00d61871f905487c 0f5cac456bff4758 15daf1053d8f42de 1ea46d34b9d24a63 2674a447d3f546f1 27e48902a32f4bc6 30daef3c58ad4a0b 325cfb6d84b2416a 3704519b2cfa4e72 43bc5335db3f436d 47c4c9639f9a4886 5389530a65df4e13 556184b1c3fa45a6 5c72885403a74c5f 686cbcd0df164637 69b9665171ff44ff 78e7cea537d64d05 7fd05106c39845b1 822bdabe518c4c00 8c8dd11d8e9e444d 8faf26d355ad4d6e 941507d1ee814609 96a9c92aec4b40e9 981c95cdfa8c49c1 a2ab5fa826c342b8 a604758a9d2d4776 aacd2f5a01ed4cd8 b1e2cc391f27427c c41f27f896514cf9 ec061d4aaf944992 ec3b45cf258f49b0 fd0de6ab0e2e43d4 3eda1cd65fda40aa a07f84dade8543af".split())

def link(h):
    h = h.strip()
    m = re.match(r"https?://(?:www\.)?(?:thaygia\.wixsite\.com/ieltsthaygia|ieltsthaygia\.com)(/[^?#]*)?", h)
    if not m: return h if re.match(r"(https?:|mailto:|tel:)", h) else None
    p = (m.group(1) or "/").strip("/")
    if p.startswith("post/"): return "/post/" + quote(unquote(p[5:]))
    if p.startswith("blog"): return "/blog-ielts"
    return DOI.get(p, "/hoc-phi" if p == "hoc-phi" else "/")

def media_id(t):
    m = re.search(r"[0-9a-f]{6}_[0-9a-f]{32}(?:~|%7E)mv2[^\"'/\\?&\s<>()]*?\.(?:jpe?g|png|webp|gif)", t or "", re.I)
    return m.group(0).replace("%7E", "~") if m else None

def lam_sach(goc, title, bo):
    d = BeautifulSoup("<div></div>", "html.parser").div
    for x in goc.find_all(["svg", "script", "style", "noscript", "nav", "colgroup"]): x.decompose()
    for x in goc.find_all("button"):
        if x.find("img"): x.unwrap()
        else: x.decompose()
    dau = None
    for im in goc.find_all("img"):
        par = im.find_parent("wow-image")
        mid = media_id(im.get("src")) or media_id(im.get("data-pin-media")) or media_id(str(par.attrs) if par else "")
        im_alt = (im.get("alt") or "").strip()
        if not mid or re.search(r"_([0-9a-f]{32})", mid).group(1)[:16] in bo: im.decompose(); continue
        try:
            f = f"anh/blog/{re.search(r'_([0-9a-f]{32})', mid).group(1)[:16]}.jpg"
            w, h = tai(mid, f, 1000)
        except Exception as e:
            LOI.append(f"hình blog {mid}: {e}"); im.decompose(); continue
        if w < 40: im.decompose(); continue
        if not im_alt or re.search(r"\.(jpe?g|png|webp)$", im_alt, re.I): im_alt = title
        im.attrs = {"src": "/" + f, "width": w, "height": h, "alt": im_alt, "loading": "lazy"}
        dau = dau or "/" + f
    for x in goc.find_all(True):
        if x.name in ("h1",): x.name = "h2"
        elif x.name in ("h5", "h6"): x.name = "h4"
        elif x.name == "b": x.name = "strong"
        elif x.name == "i": x.name = "em"
    for x in goc.find_all(True):
        if x.name == "a":
            h = link(x.get("href", ""))
            if h: x.attrs = {"href": h}
            else: x.unwrap()
        elif x.name == "img": pass
        elif x.name in GIU: x.attrs = {k: v for k, v in x.attrs.items() if k in ("colspan", "rowspan")}
        else: x.unwrap()
    for x in reversed(goc.find_all(["strong", "em", "u", "p", "h2", "h3", "h4", "li", "blockquote", "a", "figcaption", "figure", "ul", "ol"])):
        if not x.get_text(strip=True).strip("\u200b\ufeff") and not x.find("img"): x.decompose()
    for x in goc.find_all(["ul", "ol"]):
        if x.find("img") and not x.get_text(strip=True):
            for li in x.find_all("li"): li.unwrap()
            x.unwrap()
    for x in goc.find_all("img"):
        if not x.find_parent("figure"): x.wrap(BeautifulSoup("", "html.parser").new_tag("figure"))
    return re.sub(r"(<br/?>\s*){3,}", "<br><br>", goc.decode_contents()).strip(), dau

def bai(url, bo):
    t = get(url).text
    d = BeautifulSoup(t, "html.parser")
    ld = {}
    for s in d.find_all("script", type="application/ld+json"):
        try: j = json.loads(s.string or "{}")
        except ValueError: continue
        if isinstance(j, dict) and "Article" in str(j.get("@type")) or isinstance(j, dict) and "BlogPosting" in str(j.get("@type")): ld = j
    goc = d.select_one('[data-hook="post-description"]')
    if goc is None: raise RuntimeError("không thấy nội dung bài")
    og = lambda n: (d.find("meta", property=n) or {}).get("content", "")
    title = re.sub(r"\s+", " ", ld.get("headline") or og("og:title") or "").strip()
    h1 = d.select_one('[data-hook="post-title"]')
    if h1 and h1.get_text(strip=True): title = re.sub(r"\s+", " ", h1.get_text(" ", strip=True))
    nd, dau = lam_sach(goc, title, bo)
    chu = re.sub(r"\s+", " ", BeautifulSoup(nd, "html.parser").get_text(" ")).strip()
    desc = re.sub(r"\s+", " ", ld.get("description") or og("og:description") or "").strip()
    if len(desc) < 50: desc = chu
    if len(desc) > 158: desc = desc[:155].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"
    bia = media_id(json.dumps(ld.get("image", ""))) or media_id(og("og:image"))
    if bia and re.search(r"_([0-9a-f]{32})", bia).group(1)[:16] not in bo:
        try:
            f = f"anh/blog/{re.search(r'_([0-9a-f]{32})', bia).group(1)[:16]}.jpg"; tai(bia, f, 1000); dau = "/" + f
        except Exception as e: LOI.append(f"bìa {bia}: {e}")
    return dict(slug=unquote(url.rstrip("/").split("/post/")[1]), title=title, desc=desc, nd=nd, chu=len(chu.split()), anh=dau, ngay=ld.get("datePublished", ""), sua=ld.get("dateModified") or ld.get("datePublished", ""))

def ngay(s):
    try: x = datetime.fromisoformat(s.replace("Z", "+00:00")); return f"{x.day}/{x.month}/{x.year}"
    except ValueError: return ""

khong_dau = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def tu(s): return {w for w in re.findall(r"[a-z0-9]+", khong_dau(s)) if len(w) > 2} - {"ielts", "cho", "cac", "the", "and", "nhung", "are", "you", "ban", "voi", "thay", "gia", "sample", "task"}

def the_bai(p, lazy=True):
    im = f'<img src="{p["anh"]}" alt="" loading="lazy">' if p["anh"] else ""
    return f'<li><a href="/post/{quote(p["slug"])}">{im}<h3>{E_(p["title"])}</h3></a><p>{E_(p["desc"])}</p><time datetime="{p["ngay"][:10]}">{ngay(p["ngay"])}</time></li>'

TO_CHUC = {"@context": "https://schema.org", "@type": "EducationalOrganization", "@id": SITE + "/#to-chuc", "name": "IELTS Thầy Gia", "alternateName": ["IELTS Hoàng Gia", "ieltsthaygia"], "url": SITE + "/", "logo": SITE + "/favicon.png", "image": SITE + "/anh/chia-se.jpg", "sameAs": [FB], "description": "Lớp IELTS, CELPIP, CAEL và tiếng Anh giao tiếp do Thầy Gia trực tiếp dạy, tại Việt Nam và Canada từ 2005.", "founder": {"@type": "Person", "name": "Thầy Gia", "jobTitle": "Giáo viên tiếng Anh"}}
def vun(*ds): return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + quote(u)} for i, (n, u) in enumerate(ds, 1)]}

JS = r'''const $=i=>document.getElementById(i);let list=[],at=0;
function show(i){at=(i+list.length)%list.length;const a=list[at],m=new Image();m.alt=a.firstElementChild.alt;m.src=a.href;$("cap").textContent=m.alt;$("stage").replaceChildren(m);$("prev").hidden=$("next").hidden=false;if(!$("dlg").open)$("dlg").showModal()}
document.addEventListener("click",e=>{const a=e.target.closest("a.o");if(!a||e.ctrlKey||e.metaKey)return;e.preventDefault();list=[...a.closest("[data-bo]").querySelectorAll("a.o")];show(list.indexOf(a))});
document.querySelectorAll("#tabs button").forEach(b=>b.onclick=()=>{document.querySelectorAll("#tabs button").forEach(x=>x.setAttribute("aria-pressed",x===b));document.querySelectorAll(".nhom").forEach(n=>n.hidden=n.dataset.bo!==b.dataset.k)});
document.querySelectorAll(".clip").forEach(b=>b.onclick=()=>{const f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.dataset.id+"?autoplay=1";f.allow="autoplay; encrypted-media; fullscreen";f.title=b.innerText;$("prev").hidden=$("next").hidden=true;$("cap").textContent=b.innerText;$("stage").replaceChildren(f);list=[];$("dlg").showModal()});
$("prev").onclick=()=>show(at-1);$("next").onclick=()=>show(at+1);$("close").onclick=()=>$("dlg").close();$("dlg").onclose=()=>$("stage").replaceChildren();
$("dlg").onkeydown=e=>{if(!list.length)return;if(e.key==="ArrowLeft")show(at-1);if(e.key==="ArrowRight")show(at+1)};
let x0;$("stage").ontouchstart=e=>x0=e.touches[0].clientX;$("stage").ontouchend=e=>{const d=e.changedTouches[0].clientX-x0;if(list.length&&Math.abs(d)>50)show(at+(d<0?1:-1))};
'''

def main():
    D = json.load(open("tools/anh.json", encoding="utf-8")); bo = {x[:16] for x in D.get("bo", [])} | BO
    A = {k: hinh_nhom(D[k], v[1], v[2], v[4]) for k, v in NHOM.items()}
    A["nam"] = hinh_nhom(D["nam"], "thay-gia-qua-cac-nam", "Thầy Gia và học viên", 1000)
    A["thu"] = hinh_nhom(D["thu"], "thu-hoc-vien", "Thư tay học viên gửi Thầy Gia", 1600)
    me = hinh_nhom(D["me"], "thay-gia", "Thầy Gia, giáo viên IELTS và CELPIP", 1000)[0]
    # Hình chia sẻ 1200x630 và biểu tượng
    im = Image.open(A["nam"][1]["p"][1:]); w, h = im.size; H = round(w * 630 / 1200); y = max(0, (h - H) // 2)
    im.crop((0, y, w, min(h, y + H))).resize((1200, 630), Image.LANCZOS).save("anh/chia-se.jpg", quality=84)
    ic = Image.new("RGB", (192, 192), "#ffe600"); g = ImageDraw.Draw(ic)
    g.rectangle((28, 36, 164, 66), fill="#d3161f"); g.rectangle((80, 66, 112, 160), fill="#d3161f"); ic.save("favicon.png")

    urls = re.findall(r"<loc>([^<]+)</loc>", get(WIX + "/blog-posts-sitemap.xml").text)
    def thu(u):
        try: return bai(html.unescape(u), bo)
        except Exception as e: LOI.append(f"bài {u}: {e}"); return None
    with ThreadPoolExecutor(4) as ex: P = [p for p in ex.map(thu, urls) if p]
    P.sort(key=lambda p: p["ngay"], reverse=True)
    co = {p["slug"] for p in P}
    if len(P) < len(urls) * .9: sys.exit("Thiếu quá nhiều bài:\n" + "\n".join(LOI[:20]))
    for p in P:
        for m in set(re.findall(r'href="/post/([^"]+)"', p["nd"])):
            if unquote(m) not in co: p["nd"] = p["nd"].replace(f'href="/post/{m}"', 'href="/blog-ielts"')
        t = tu(p["title"]); lq = sorted((q for q in P if q is not p), key=lambda q: -len(t & tu(q["title"])))[:3]
        path = "/post/" + p["slug"]
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"][:110], "description": p["desc"], "image": SITE + (p["anh"] or "/anh/chia-se.jpg"), "datePublished": p["ngay"], "dateModified": p["sua"], "inLanguage": "vi", "author": {"@type": "Person", "name": "Thầy Gia", "url": SITE + "/#gioi-thieu"}, "publisher": {"@id": SITE + "/#to-chuc", "@type": "EducationalOrganization", "name": "IELTS Thầy Gia"}, "mainEntityOfPage": SITE + quote(path)}, vun(("Trang chủ", "/"), ("Blog IELTS", "/blog-ielts"), (p["title"], path))]
        body = f'''<div class="top"><a href="/">IELTS Thầy Gia</a></div>
{NAV}
<main><article>
<p class="crumb"><a href="/">Trang chủ</a> / <a href="/blog-ielts">Blog IELTS</a></p>
<h1>{E_(p["title"])}</h1>
<p class="meta">Thầy Gia, <time datetime="{p["ngay"][:10]}">{ngay(p["ngay"])}</time></p>
{p["nd"]}
<div class="ask"><p>Có câu hỏi về bài này, hay muốn Thầy Gia tư vấn lộ trình học?</p><a class="mess" href="{MESS}">Nhắn Messenger</a></div>
</article>
<section style="padding-top:0"><div class="head"><h2>Bài liên quan</h2></div><ul class="posts">{"".join(map(the_bai, lq))}</ul></section></main>
{FOOT}'''
        tt = p["title"] if len(p["title"]) > 48 else p["title"] + " | IELTS Thầy Gia"
        ghi(f"post/{p['slug']}.html", trang(tt, p["desc"], path, body, p["anh"] or "/anh/chia-se.jpg", ld, "article"))

    ghi("blog-ielts.html", trang("Blog IELTS và CELPIP: bài mẫu, kinh nghiệm thi | IELTS Thầy Gia", f"{len(P)} bài viết của Thầy Gia: bài mẫu IELTS Writing Task 1 và Task 2, kinh nghiệm thi IELTS, CELPIP, du học và cuộc sống Canada.", "/blog-ielts", f'''<div class="top"><a href="/">IELTS Thầy Gia</a></div>
{NAV}
<main><section class="page"><div class="head"><h1>Blog IELTS</h1><p>Bài mẫu Writing, kinh nghiệm thi IELTS, CELPIP và cuộc sống ở Canada.</p>
<label for="tim">Tìm trong {len(P)} bài</label><input id="tim" type="search" placeholder="Ví dụ: Task 2, CELPIP, Express Entry"><p id="kq" aria-live="polite"></p></div>
<ul class="posts" id="ds">{"".join(map(the_bai, P))}</ul></section></main>
{FOOT}
<script>const k=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/đ/g,"d"),L=[...document.querySelectorAll("#ds li")],T=L.map(l=>k(l.innerText));document.getElementById("tim").oninput=e=>{{const q=k(e.target.value).split(" ").filter(Boolean);let n=0;L.forEach((l,i)=>{{const c=q.every(w=>T[i].includes(w));l.hidden=!c;n+=c}});document.getElementById("kq").textContent=q.length?(n?n+" bài phù hợp":"Không có bài nào phù hợp. Thử từ khác ngắn hơn."):""}}</script>''', ld=[vun(("Trang chủ", "/"), ("Blog IELTS", "/blog-ielts"))]))

    ghi("hoc-phi.html", trang("Học phí IELTS online tham khảo | IELTS Thầy Gia", "Học phí khóa IELTS online với Thầy Gia từ 5.000.000đ, học qua Google Class. Tư vấn và kiểm tra đầu vào 30 phút qua Messenger.", "/hoc-phi", f'''<div class="top"><a href="/">IELTS Thầy Gia</a></div>
{NAV}
<main><article><h1>Học phí IELTS online tham khảo</h1>
<p><strong>Từ 5.000.000đ một khóa.</strong> Học phí thay đổi theo khóa, nhu cầu của từng bạn và thời điểm học.</p>
<h2>Cách học</h2><ul><li>Tư vấn và kiểm tra đầu vào khoảng 30 phút qua Messenger.</li><li>Học trực tuyến qua Google Class, trực tiếp với Thầy Gia xuyên suốt khóa.</li><li>Thỏa thuận lịch học rồi theo lịch đến hết chương trình. Được nghỉ ba buổi có lý do hợp lệ.</li></ul>
<h2>Yêu cầu với học viên</h2><ul><li>Nghiêm túc về giờ giấc, xin phép khi vắng hoặc trễ.</li><li>Làm bài trung thực, không chép bài mẫu.</li></ul>
<div class="ask"><p>Muốn biết khóa nào hợp với bạn?</p><a class="mess" href="{MESS}">Nhắn Messenger</a></div></article></main>
{FOOT}''', ld=[vun(("Trang chủ", "/"), ("Học phí", "/hoc-phi"))]))

    X = A; at = lambda k, i: X[k][i % len(X[k])]
    tuong = [at("nam", 1), at("hv", 0), at("lop", 3), at("nam", 6), at("di", 1), at("hv", 3), at("lop", 4), at("ca", 0), at("hv", 16), at("lop", 2), at("nam", 4), at("hv", 6), at("di", 7), at("lop", 6), at("hv", 13), at("nam", 3), at("hv", 4), at("ca", 6), at("lop", 5), at("hv", 25)]
    tabs = "".join(f'<button data-k="{k}" aria-pressed="{str(i == 0).lower()}">{v[0]} ({len(A[k])})</button>' for i, (k, v) in enumerate(NHOM.items()))
    nhom = "".join(f'<div class="nhom" data-bo="{k}"{"" if i == 0 else " hidden"}><p style="margin-bottom:24px">{v[3]}</p><div class="grid">{"".join(map(o, A[k]))}</div></div>' for i, (k, v) in enumerate(NHOM.items()))
    nam = "".join(f'<figure>{o(x, alt=f"{a}, {b}")}<figcaption><b>{a}</b>{b}</figcaption></figure>' for x, (a, b) in zip(A["nam"], NAM))
    clip = "".join(f'<button class="clip" data-id="{i}"><span><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{i}/hqdefault.jpg"></span>{E_(t)}</button>' for i, t in CLIP)
    ghi("index.html", trang("Luyện thi IELTS, CELPIP online | IELTS Thầy Gia", "Học IELTS, CELPIP và tiếng Anh giao tiếp online trực tiếp với Thầy Gia, dạy tại Việt Nam và Canada từ 2005. Tư vấn đầu vào miễn phí qua Messenger.", "/", f'''<header class="hero" id="top"><div class="wall" data-bo="tuong">{"".join(o(x, False) for x in tuong)}</div>
<div class="placard"><h1>IELTS Thầy Gia</h1><p>IELTS, CELPIP và tiếng Anh giao tiếp, từ 2005</p></div></header>
{NAV}
<main>
<section class="intro" id="gioi-thieu"><div class="me"><img src="{me["p"]}" width="{me["w"]}" height="{me["h"]}" alt="{me["alt"]}" loading="lazy"></div>
<div><h2>Thầy Gia là ai?</h2><p>Thầy Gia dạy IELTS, CELPIP và tiếng Anh giao tiếp tại Việt Nam và Canada từ 2005. Các lớp IELTS học online qua Google Class, do Thầy Gia trực tiếp dạy.</p><p>Không niềm vui nào hơn khi học viên vẫn luôn nhớ về lớp học và Thầy Gia.</p></div></section>
<section id="lop-hoc" style="padding-top:0"><div class="head"><h2>Các lớp học</h2></div><div class="courses">
<div><h3>Luyện thi IELTS</h3><p>Đủ bốn kỹ năng Nghe, Nói, Đọc, Viết, chú trọng Writing và Speaking. Bài viết được sửa chi tiết từng ý, từng đoạn.</p></div>
<div><h3>Luyện thi CELPIP và CAEL</h3><p>Dành cho bạn cần điểm tiếng Anh để định cư, xin quốc tịch hoặc vào trường ở Canada.</p></div>
<div><h3>Tiếng Anh giao tiếp</h3><p>Luyện nói qua tình huống thật ở Canada: ngân hàng, bệnh viện, nơi làm việc, trường của con.</p></div>
</div><a class="more" href="/hoc-phi">Xem học phí và cách học</a></section>
<section class="years" id="nam"><div class="head"><h2>Lớp học qua các năm</h2></div><div class="strip" data-bo="nam" tabindex="0" role="group" aria-label="Hình theo năm, kéo ngang để xem">{nam}</div></section>
<section id="album" style="padding-top:0"><div class="head"><h2>Hình ảnh</h2><div class="tabs" id="tabs">{tabs}</div></div>{nhom}</section>
<section class="letters" id="thu"><div class="head"><h2>Thư học viên</h2><p>Bấm vào từng lá để đọc.</p></div><div class="grid" data-bo="thu">{"".join(map(o, A["thu"]))}</div></section>
<section id="clip"><div class="head"><h2>Học viên chia sẻ</h2></div><div class="clips">{clip}</div></section>
<section id="blog" style="padding-top:0"><div class="head"><h2>Bài viết mới</h2></div><ul class="posts">{"".join(map(the_bai, P[:6]))}</ul><a class="more" href="/blog-ielts">Xem tất cả {len(P)} bài</a></section>
<section class="fee" id="hoc-phi"><div><h2>Học phí tham khảo</h2><strong>Từ 5.000.000đ một khóa IELTS online</strong><p>Học phí thay đổi theo khóa và nhu cầu của từng bạn. <a href="/hoc-phi">Xem cách học</a> hoặc nhắn Messenger để Thầy Gia tư vấn.</p></div></section>
</main>
{FOOT}
<dialog id="dlg" aria-label="Xem hình"><div class="box"><div class="bar"><span id="cap"></span><button id="close">Đóng</button></div><div id="stage"></div><div class="bar"><button id="prev">Hình trước</button><button id="next">Hình sau</button></div></div></dialog>
<script src="/trang.js"></script>''', ld=[TO_CHUC, {"@context": "https://schema.org", "@type": "WebSite", "name": "IELTS Thầy Gia", "url": SITE + "/", "inLanguage": "vi"}]))

    ghi("style.css", CSS.replace(".wall button", ".wall a").replace(".grid button", ".grid a").replace(".strip button", ".strip a")); ghi("trang.js", JS)
    for cu, moi in {**DOI, "chinh-sach": WIX + "/chinh-sach"}.items():
        ghi(f"{cu}.html", f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>IELTS Thầy Gia</title><link rel="canonical" href="{SITE}/"><meta http-equiv="refresh" content="0; url={moi}"></head><body><a href="{moi}">Đến trang mới</a></body></html>\n')
    ghi("404.html", trang("Không tìm thấy trang | IELTS Thầy Gia", "Trang này không còn ở địa chỉ cũ.", "/404", f'<div class="top"><a href="/">IELTS Thầy Gia</a></div>{NAV}<main><article><h1>Không tìm thấy trang này</h1><p>Địa chỉ có thể đã đổi hoặc gõ sai. Bạn thử tìm trong <a href="/blog-ielts">Blog IELTS</a> hoặc về <a href="/">trang chủ</a>.</p></article></main>{FOOT}', robots='<meta name="robots" content="noindex">\n'))
    nay = datetime.utcnow().strftime("%Y-%m-%d")
    sm = [("/", nay), ("/blog-ielts", nay), ("/hoc-phi", nay)] + [("/post/" + p["slug"], p["sua"][:10] or nay) for p in P]
    ghi("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{quote(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in sm) + "</urlset>\n")
    ghi("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n"); ghi(".nojekyll", "")
    bc = {"bai": len(P), "tong_bai": len(urls), "hinh": {k: len(v) for k, v in A.items()}, "hinh_blog": len(os.listdir("anh/blog")) if os.path.isdir("anh/blog") else 0, "bai_ngan": [p["slug"] for p in P if p["chu"] < 60], "khong_ngay": [p["slug"] for p in P if not p["ngay"]], "loi": LOI}
    ghi("tools/bao-cao.json", json.dumps(bc, ensure_ascii=False, indent=1)); print(json.dumps(bc, ensure_ascii=False, indent=1))

if __name__ == "__main__": main()
