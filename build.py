#!/usr/bin/env python3
import os
import re
import shutil
import html
import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist')
INTERVIEWS = [f for f in os.listdir(ROOT)
              if f.endswith('.md') and f not in ('README.md',)]


def extract_title(filepath):
    with open(filepath, encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^#\s+(.+)', line.strip())
            if m:
                return m.group(1).strip()
    return None


def md_to_html(md_text):
    return markdown.markdown(md_text, extensions=['extra', 'sane_lists', 'toc'])


def html_wrap(title, body, is_root=False):
    up = '.' if is_root else '..'
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{up}/style.css">
</head>
<body>
<div class="wrap">
{body}
</div>
</body>
</html>"""


def build_index(entries):
    cards = '\n'.join(
        f'<a class="card" href="./{e["href"]}">'
        f'<h2>{html.escape(e["title"])}</h2></a>'
        for e in entries
    )
    body = f"""<header>
<h1>访谈记录</h1>
<p>收集有启发和阅读意义的访谈，共 {len(entries)} 篇</p>
</header>
<main>{cards}</main>
<footer>
<p><a href="https://github.com/panhaoneo/InterviewRecord">GitHub</a></p>
</footer>"""
    return html_wrap('访谈记录', body, is_root=True)


def build_article(title, md_text):
    content = md_to_html(md_text)
    body = f"""<header>
<a href="./index.html" class="back">&larr; 返回列表</a>
<h1>{html.escape(title)}</h1>
</header>
<article>{content}</article>"""
    return html_wrap(title, body)


CSS = r"""*,*::before,*::after{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;color:#1a1a1a;background:#fafafa;line-height:1.8;-webkit-font-smoothing:antialiased}
.wrap{max-width:720px;margin:0 auto;padding:2rem 1.5rem}
header{margin-bottom:2rem;padding-bottom:1.5rem;border-bottom:1px solid #e0e0e0}
h1{font-size:1.75rem;margin:0 0 .5rem;font-weight:700;line-height:1.3}
header p{color:#666;margin:.25rem 0;font-size:1rem}
.back{color:#4a90d9;text-decoration:none;font-size:.95rem}
.back:hover{text-decoration:underline}
.card{display:block;padding:1.25rem 1.5rem;margin-bottom:.75rem;background:#fff;border:1px solid #e8e8e8;border-radius:8px;text-decoration:none;color:#1a1a1a;transition:border-color .2s,box-shadow .2s}
.card:hover{border-color:#4a90d9;box-shadow:0 2px 8px rgba(74,144,217,.1)}
.card h2{margin:0;font-size:1.1rem;font-weight:600;line-height:1.4}
article{line-height:1.9;font-size:1.05rem}
article h1{font-size:1.6rem;margin-top:2rem}
article h2{font-size:1.35rem;margin-top:1.8rem}
article h3{font-size:1.15rem;margin-top:1.5rem}
article p{margin:.8rem 0}
article img{max-width:100%;height:auto;border-radius:4px}
article blockquote{margin:1rem 0;padding:.5rem 1rem;border-left:4px solid #4a90d9;background:#f5f8fc;color:#444}
article pre{background:#f5f5f5;padding:1rem;border-radius:6px;overflow-x:auto;font-size:.9rem}
article code{background:#f0f0f0;padding:.15rem .35rem;border-radius:3px;font-size:.9em}
article pre code{background:none;padding:0}
article a{color:#4a90d9;text-decoration:none}
article a:hover{text-decoration:underline}
article ul,article ol{padding-left:1.5rem}
article li{margin:.3rem 0}
article hr{border:none;border-top:1px solid #e0e0e0;margin:2rem 0}
footer{margin-top:3rem;padding-top:1.5rem;border-top:1px solid #e0e0e0;text-align:center;color:#999;font-size:.85rem}
footer a{color:#999}
@media(max-width:600px){.wrap{padding:1rem}h1{font-size:1.4rem}.card{padding:1rem}}
"""


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    entries = []
    for fname in INTERVIEWS:
        filepath = os.path.join(ROOT, fname)
        title = extract_title(filepath) or fname[:-3]
        with open(filepath, encoding='utf-8') as f:
            md_text = f.read()
        page = build_article(title, md_text)
        out = os.path.join(DIST, fname[:-3] + '.html')
        with open(out, 'w', encoding='utf-8') as f:
            f.write(page)
        entries.append({'title': title, 'href': fname[:-3] + '.html'})

    entries.sort(key=lambda e: e['href'], reverse=True)
    idx = build_index(entries)
    with open(os.path.join(DIST, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(idx)

    with open(os.path.join(DIST, 'style.css'), 'w', encoding='utf-8') as f:
        f.write(CSS)

    with open(os.path.join(DIST, '.nojekyll'), 'w') as f:
        pass

    print(f"Built {len(entries)} interviews -> {DIST}/")


if __name__ == '__main__':
    main()
