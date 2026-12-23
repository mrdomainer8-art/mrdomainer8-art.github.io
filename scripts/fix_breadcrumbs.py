import re, json, html, os

SECTION = {
    'news': ('الأخبار', 'https://asipic.com/news/'),
    'articles': ('المقالات', 'https://asipic.com/articles/'),
    'guides': ('أدلة عملية', 'https://asipic.com/guides/'),
    'trends': ('الترند', 'https://asipic.com/trends/'),
}
HOME = ('الرئيسية', 'https://asipic.com/')
SKIP = {'googlee64085bbc6ca2332.html'}

def clean(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()

def fix(text, rel):
    parts = [p for p in rel.split('/') if p]
    sec = parts[0] if parts else ''
    if sec not in SECTION:
        return text, False
    m = re.search(r'rel="canonical" href="([^"]+)"', text)
    if not m:
        return text, False
    canon = m.group(1)
    is_index = (len(parts) == 1) or (len(parts) == 2 and parts[1].startswith('index.'))
    secname, securl = SECTION[sec]
    state = {'changed': False}

    def repl(mo):
        try:
            d = json.loads(mo.group(1))
        except Exception:
            return mo.group(0)
        if not isinstance(d, dict) or d.get('@type') != 'BreadcrumbList':
            return mo.group(0)
        items = d.get('itemListElement', [])
        cur = [(i.get('name'), i.get('item')) for i in items]
        if is_index:
            want = [HOME, (secname, securl)]
        else:
            if not cur:
                return mo.group(0)
            last_name, last_item = cur[-1]
            mid_name, mid_item = cur[-2] if len(cur) >= 2 else (secname, securl)
            page_name = last_name if last_item == canon else None
            if page_name is None:
                h1 = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
                title = re.search(r'<title>(.*?)</title>', text, re.S)
                page_name = clean(h1.group(1)) if h1 else (clean(title.group(1)).replace('| asipic.com', '').strip() if title else '')
            mid = (mid_name, securl) if mid_item == securl else (secname, securl)
            want = [HOME, mid, (page_name, canon)]
        if cur == want:
            return mo.group(0)
        d['itemListElement'] = [{'@type': 'ListItem', 'position': n + 1, 'name': nm, 'item': it} for n, (nm, it) in enumerate(want)]
        state['changed'] = True
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

    out = re.sub(r'<script type="application/ld\+json">(.*?)</script>', repl, text, flags=re.S)
    return out, state['changed']

total = 0
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('.git', '.github')]
    for f in files:
        if not f.endswith('.html') or f in SKIP:
            continue
        p = os.path.join(root, f)[2:]
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        out, ch = fix(s, p)
        if ch:
            open(p, 'w', encoding='utf-8').write(out)
            total += 1
            print('fixed', p)
print('total', total)
