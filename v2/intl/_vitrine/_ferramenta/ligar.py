# Troca, nas páginas EN/ES, o vídeo e a capa de um projeto da vitrine pelos traduzidos.
# uso: python3 ligar.py <nome antigo> <site> <idioma> [<duração em s>]
# ex.:  python3 ligar.py dentista dentista en 22.2   |   python3 ligar.py 07 drone es 48.0
# Mexe em v2/intl/<idioma>/sections/showcase/showcase.html e hero/hero.html.
import sys, re, os
antigo, site, l = sys.argv[1:4]
dur = sys.argv[4] if len(sys.argv) > 4 else None
raiz = os.path.join(os.path.dirname(__file__), '..', '..', l, 'sections')
for arq in ('showcase/showcase.html', 'hero/hero.html'):
    f = os.path.join(raiz, arq)
    s = open(f, encoding='utf-8').read()
    n0 = s
    s = s.replace(f'/ASSETS/videos-paginas/{antigo}-web.mp4', f'/ASSETS/videos-paginas/{site}-{l}-web.mp4')
    s = s.replace(f'/ASSETS/videos-paginas/{antigo}-m.mp4', f'/ASSETS/videos-paginas/{site}-{l}-m.mp4')
    s = s.replace(f'/v2/img/posters/sc-{antigo}-480.webp', f'/v2/img/posters/sc-{site}-{l}-480.webp')
    s = s.replace(f'/v2/img/posters/sc-{antigo}.webp', f'/v2/img/posters/sc-{site}-{l}.webp')
    if dur and arq.startswith('showcase'):
        # a legenda "1280×720 · 24.4 s · LOOP" que vem depois do vídeo deste projeto
        i = s.find(f'/ASSETS/videos-paginas/{site}-{l}-web.mp4')
        m = re.compile(r'(1280×720 · )([0-9.,]+)( [sS] · )').search(s, i)
        if m:
            num = dur.replace('.', ',') if l == 'es' else dur
            s = s[:m.start(2)] + num + s[m.end(2):]
    if s != n0:
        open(f, 'w', encoding='utf-8').write(s)
        print('trocado em', arq)
