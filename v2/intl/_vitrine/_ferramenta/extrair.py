# Lista os textos visíveis de uma página montada (HTML + strings do JS), sem repetir.
# uso: python3 extrair.py <pasta-montada> > textos.txt
import sys, re, glob, os
from html.parser import HTMLParser
pasta = sys.argv[1]
vistos, saida = set(), []
def add(s, ctx):
    s = re.sub(r'\s+', ' ', s).strip()
    if not s or s in vistos or not re.search(r'[A-Za-zÀ-ú]', s): return
    vistos.add(s); saida.append(f'{ctx}\t{s}')
class P(HTMLParser):
    def __init__(s): super().__init__(); s.pilha = []; s.pula = 0
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'svg'): s.pula += 1
        for k in ('alt', 'aria-label', 'placeholder', 'title'):
            if a.get(k): add(a[k], f'@{k}')
        if tag == 'meta' and a.get('content') and (a.get('name') in ('description',) or (a.get('property') or '').startswith('og:') and a.get('property') in ('og:title', 'og:description')):
            add(a['content'], '@meta')
        if tag == 'input' and a.get('value') and a.get('type') in ('submit', 'button'): add(a['value'], '@value')
        s.pilha.append(tag)
    def handle_endtag(s, tag):
        if tag in ('script', 'style', 'svg'): s.pula = max(0, s.pula - 1)
        if s.pilha and tag in s.pilha:
            while s.pilha and s.pilha.pop() != tag: pass
    def handle_data(s, d):
        if s.pula: return
        add(d, (s.pilha[-1] if s.pilha else '') )
    def handle_startendtag(s, tag, attrs): s.handle_starttag(tag, attrs); s.pilha.pop()
P().feed(open(os.path.join(pasta, 'index.html'), encoding='utf-8').read())
for js in glob.glob(os.path.join(pasta, 'assets', '*.js')):
    src = open(js, encoding='utf-8').read()
    for m in re.finditer(r'(["\'`])((?:(?!\1)[^\\\n]|\\.){3,200})\1', src):
        t = m.group(2)
        if re.search(r'[À-ú]', t) or re.search(r'\b(de|do|da|para|com|sua|seu|você|agendar|ver|mais)\b', t):
            if not re.search(r'[{};=]|=>|function|\.css|\.js|https?:', t): add(t, '@js')
print('\n'.join(saida))
