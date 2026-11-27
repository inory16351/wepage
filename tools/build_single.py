# ─────────────────────────────────────────────
# 단일 HTML 굽기: dist/정승운_포트폴리오.html
#  - 페이지에 쓰는 그림 · 데이터(JSON)를 전부 파일 안에 넣는다 (메일 첨부 · 업로드용 파일 하나)
#  - 무거운 것(영상 · 기획서 원본 · 웹빌드)은 GitHub Pages 주소로 연결 → 인터넷이 되면 그대로 열림
#  - 실행: npm run single   (먼저 npm run bake 로 스팀 기록 · 문서 목록을 최신화)
# ─────────────────────────────────────────────
import base64, io, json, os, re, sys
from urllib.parse import unquote
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = 'https://inory16351.github.io/wepage/'
OUT = os.path.join(ROOT, 'dist', '정승운_포트폴리오.html')
IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.svg', '.gif')
BIG = 1920      # 배경 · 대표 그림 최대 폭
THUMB = 600     # 문서 썸네일 폭 (원본이 600)


def data_uri(rel):
    path = os.path.join(ROOT, rel)
    if rel.lower().endswith('.svg'):
        return 'data:image/svg+xml;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
    im = Image.open(path)
    limit = THUMB if rel.startswith('web/docs/') else BIG
    if im.width > limit:
        im = im.resize((limit, round(im.height * limit / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
    im.convert('RGBA' if has_alpha else 'RGB').save(buf, 'WEBP', quality=80, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def main():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    portfolio = json.load(open(os.path.join(ROOT, 'data', 'portfolio.json'), encoding='utf-8'))
    steam = json.load(open(os.path.join(ROOT, 'data', 'steam-playtime.json'), encoding='utf-8'))

    # 1) 넣을 그림: index.html 에 적힌 상대 경로 + 문서 썸네일 · 플레이 카드 · 영화 포스터 폴더 전체
    found = set()
    for m in re.finditer(r"""["'(]([^"'()<>{}$\s][^"'()<>{}$]*?\.(?:png|jpe?g|webp|svg|gif))["')]""", html, re.I):
        p = unquote(m.group(1))
        if not re.match(r'^[a-z]+:', p, re.I) and os.path.isfile(os.path.join(ROOT, p)):
            found.add(p)
    docs_names = {os.path.splitext(d['name'])[0] + '.jpg' for p in portfolio['projects'] for d in p['docs']}
    for f in os.listdir(os.path.join(ROOT, 'web', 'docs')):
        if f in docs_names or f.startswith('play_'):
            found.add('web/docs/' + f)
    for sub in ('web/film', 'posters'):
        d = os.path.join(ROOT, sub)
        if os.path.isdir(d):
            found.update(f'{sub}/{f}' for f in os.listdir(d) if f.lower().endswith(IMG_EXT))
    emb = {}
    for i, p in enumerate(sorted(found)):
        emb[p] = data_uri(p)
    print(f'그림 {len(emb)}개 넣음 · {sum(map(len, emb.values())) / 1048576:.1f} MB')

    # 2) 그림은 파일 안에 한 번만: 한 번 나오는 경로는 바로 바꿔 넣고,
    #    여러 번 나오는 경로는 CSS url() 만 CSS 변수로 바꾸고 나머지(src · JS 문자열)는 실행 중 도우미가 바꿈
    css_vars = []
    for p in sorted(list(emb), key=len, reverse=True):
        pat = r"""(?<=["'(])""" + re.escape(p) + r"""(?=["')])"""
        cnt = len(re.findall(pat, html))
        if cnt <= 1:
            if cnt == 1:
                html = re.sub(pat, lambda _: emb[p], html)
                del emb[p]   # 이미 글 속에 들어갔으니 도우미 목록에서는 뺌
        else:
            var = f'--emb{len(css_vars)}'
            html, n = re.subn(r"""url\((['"]?)""" + re.escape(p) + r"""\1\)""", f'var({var})', html)
            if n:
                css_vars.append(f'{var}:url("{emb[p]}")')
    if css_vars:
        html = html.replace('</head>', '<style>:root{' + ';'.join(css_vars) + '}</style>\n</head>', 1)

    # 3) 남은 상대 경로(영상 · 문서 원본)는 GitHub Pages 주소로
    html = re.sub(r"""(?<=["'(])((?:assets|web|posters|포폴 정리용)/[^"'()<>$]+)(?=["')])""", lambda m: PAGES + m.group(1), html)

    # JS 템플릿의 url('${x}') → url('${window.__fixUrl(x)}')
    html = re.sub(r"""url\((['"])\$\{([^}]+)\}\1\)""", lambda m: "url(" + m.group(1) + "${window.__fixUrl(" + m.group(2) + ")}" + m.group(1) + ")", html)

    # 4) 실행 중에 만들어지는 경로(문서 카드 · 영상 · 링크)를 바꾸는 작은 도우미 + 데이터 JSON
    for p in portfolio['projects']:
        if p.get('play') and p['play'].get('video'):
            p['play']['video'] = PAGES + p['play']['video']
    runtime = """<script>
(() => {
  const E = __EMB__, D = __DATA__, PAGES = '__PAGES__';
  const key = u => { let s = String(u || ''); if (s.startsWith(location.href.replace(/[^/]*$/, ''))) s = s.slice(location.href.replace(/[^/]*$/, '').length);
    if (s.startsWith(PAGES)) s = s.slice(PAGES.length); if (/^[a-z]+:/i.test(s)) return null; try { return decodeURIComponent(s.split('?')[0]); } catch (e) { return s; } };
  const fix = u => { const k = key(u); if (k === null || !k || k.startsWith('#')) return u; return E[k] || PAGES + k.replace(/^\\.?\\//, ''); };
  const hook = (proto, prop) => { const d = Object.getOwnPropertyDescriptor(proto, prop);
    Object.defineProperty(proto, prop, { configurable: true, get() { return d.get.call(this); }, set(v) { d.set.call(this, fix(v)); } }); };
  hook(HTMLImageElement.prototype, 'src'); hook(HTMLMediaElement.prototype, 'src');
  window.__fixUrl = fix;   // JS 가 만드는 url('${x}') 는 빌드 때 이 함수로 감쌈 (style 속성은 가로챌 수 없음)
  const sa = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (n, v) { if ((n === 'src' && /^(IMG|VIDEO|SOURCE)$/.test(this.tagName)) || (n === 'href' && this.tagName === 'A')) v = fix(v); return sa.call(this, n, v); };
  const scan = root => root.querySelectorAll && root.querySelectorAll('img[src], video[src], a[href]').forEach(el => {
    const a = el.tagName === 'A' ? 'href' : 'src', v = el.getAttribute(a), f = fix(v); if (f !== v) sa.call(el, a, f); });
  new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) { scan(n); if (n.matches && n.matches('img, video, a')) scan(n.parentNode || n); } })))
    .observe(document.documentElement, { childList: true, subtree: true });
  const of = window.fetch;
  window.fetch = function (u, o) { const s = String(u && u.url || u);
    if (/\\/api\\//.test(s)) return Promise.reject(new Error('단일 HTML: 서버 없음'));
    const k = key(s); if (k && D[k]) return Promise.resolve(new Response(JSON.stringify(D[k]), { headers: { 'Content-Type': 'application/json' } }));
    return of.apply(this, arguments); };
})();
</script>"""
    runtime = (runtime.replace('__EMB__', json.dumps(emb))
                      .replace('__DATA__', json.dumps({'data/portfolio.json': portfolio, 'data/steam-playtime.json': steam}, ensure_ascii=False))
                      .replace('__PAGES__', PAGES))
    html = re.sub(r'<head([^>]*)>', lambda m: m.group(0) + '\n' + runtime, html, count=1)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(html)
    print(f'{os.path.relpath(OUT, ROOT)} · {os.path.getsize(OUT) / 1048576:.1f} MB')


if __name__ == '__main__':
    main()
