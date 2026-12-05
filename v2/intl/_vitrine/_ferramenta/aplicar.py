# Troca os textos de uma página montada usando um mapa {texto em português: tradução}.
# Só mexe em texto entre tags e nos atributos alt/aria-label/title/placeholder (nunca em classe, id ou caminho).
# uso: python3 aplicar.py <pasta-pt> <mapa.json> <pasta-saida> <lang>
# No fim lista o que sobrou em português no texto visível (para completar o mapa).
import sys, re, json, shutil, os, html as H
pt, mapa_arq, saida, lang = sys.argv[1:5]
mapa = json.load(open(mapa_arq, encoding='utf-8'))
norm = lambda s: re.sub(r'\s+', ' ', H.unescape(s).replace('\u00a0', ' ')).strip()
mapa = {norm(k): v for k, v in mapa.items()}
if os.path.exists(saida): shutil.rmtree(saida)
shutil.copytree(pt, saida)
arq = os.path.join(saida, 'index.html')
html = open(arq, encoding='utf-8').read()
usados, sobra = set(), []

def troca_texto(m):
    bruto = m.group(1)
    chave = norm(bruto)
    if chave in mapa:
        usados.add(chave)
        ini = bruto[: len(bruto) - len(bruto.lstrip())]
        fim = bruto[len(bruto.rstrip()):]
        return '>' + ini + H.escape(mapa[chave], quote=False) + fim + '<'
    return m.group(0)

def troca_attr(m):
    chave = norm(m.group(3))
    if chave in mapa:
        usados.add(chave)
        return f'{m.group(1)}={m.group(2)}{H.escape(mapa[chave])}{m.group(2)}'
    return m.group(0)

# separa scripts/estilos para não tocar neles
partes = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', html, flags=re.S)
for i in range(0, len(partes), 2):
    p = partes[i]
    p = re.sub(r'>([^<>]+)<', troca_texto, p)
    p = re.sub(r'\b(alt|aria-label|title|placeholder|content)=(["\'])(.*?)\2', troca_attr, p)
    partes[i] = p
html = ''.join(partes)
html = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}"', html, count=1)
open(arq, 'w', encoding='utf-8').write(html)

# o que ainda parece português no texto visível
for i in range(0, len(partes), 2):
    for t in re.findall(r'>([^<>]+)<', partes[i]):
        t = norm(t)
        if t and re.search(r'[A-Za-zÀ-ú]', t) and t not in mapa.values() and re.search(r'[ãõçáéíóúâêô]|\b(de|do|da|para|com|sua|seu|você|que|não|os|as|em|um|uma)\b', t):
            sobra.append(t)
print(f'trocados: {len(usados)} de {len(mapa)} no mapa')
nao_usados = [k for k in mapa if k not in usados]
if nao_usados: print('no mapa mas não achados:', nao_usados[:15])
if sobra: print('sobrou em português:', sorted(set(sobra))[:40])
