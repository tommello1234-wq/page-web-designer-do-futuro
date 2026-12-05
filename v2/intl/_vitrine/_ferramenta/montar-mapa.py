# Junta a lista de textos (textos-pt.txt, uma linha por texto: contexto<TAB>texto) com as traduções
# escritas por número de linha (arquivo .tsv: número<TAB>tradução) e gera o mapa .json do aplicar.py.
# uso: python3 montar-mapa.py <textos-pt.txt> <traducoes.tsv> <saida.json>
# Ver os números: python3 montar-mapa.py <textos-pt.txt> --listar
import sys, json
linhas = [l.rstrip('\n').split('\t', 1) for l in open(sys.argv[1], encoding='utf-8')]
if sys.argv[2] == '--listar':
    for i, (ctx, t) in enumerate(linhas, 1):
        if not ctx.startswith('@') or ctx == '@aria-label':
            print(f'{i}\t{t}')
    sys.exit()
mapa = {}
for l in open(sys.argv[2], encoding='utf-8'):
    l = l.rstrip('\n')
    if not l.strip() or l.startswith('#'):
        continue
    n, trad = l.split('\t', 1)
    # '=texto original' traduz um texto fora da lista (ex.: telefone, que não tem letras)
    mapa[n[1:] if n.startswith('=') else linhas[int(n) - 1][1]] = trad
json.dump(mapa, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'{len(mapa)} traduções')
