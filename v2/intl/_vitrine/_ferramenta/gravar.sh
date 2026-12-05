#!/bin/zsh
# Grava a rolagem de um site traduzido e gera os arquivos da vitrine.
# uso: zsh gravar.sh <site> [en es]   (precisa do servidor: python3 -m http.server 8100 dentro de v2/intl/_vitrine)
# Saída: ASSETS/videos-paginas/<site>-<idioma>-web.mp4 (1280x720) e -m.mp4 (854x480);
#        v2/img/posters/sc-<site>-<idioma>.webp (960x540) e -480.webp
set -e
SITE=$1; shift
IDIOMAS=(${@:-en es})
RAIZ=/Users/washingtonmelodesouza/Documents/Central/paginas/web-designer-do-futuro
LIB=/Users/washingtonmelodesouza/Documents/Central/sistemas/area-de-membros/_biblioteca
FF=$LIB/_ferramentas/node_modules/ffmpeg-static/ffmpeg
TMP=/private/tmp/claude-501/s/697461571715/scratchpad/vitrine
mkdir -p $TMP
for L in $IDIOMAS; do
  (cd $LIB/lote-16-zenite && node _grava-vitrine.mjs http://127.0.0.1:8100/$SITE/$L/index.html $TMP/$SITE-$L.mp4 $TMP/$SITE-$L.jpg | tail -1 | cut -c1-200)
  $FF -y -hide_banner -loglevel error -i $TMP/$SITE-$L.mp4 -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart -an $RAIZ/ASSETS/videos-paginas/$SITE-$L-web.mp4
  $FF -y -hide_banner -loglevel error -i $TMP/$SITE-$L.mp4 -vf scale=854:480:flags=lanczos -c:v libx264 -preset slow -crf 28 -pix_fmt yuv420p -movflags +faststart -an $RAIZ/ASSETS/videos-paginas/$SITE-$L-m.mp4
  $FF -y -hide_banner -loglevel error -i $TMP/$SITE-$L.jpg -vf scale=960:540:flags=lanczos -c:v libwebp -quality 80 $RAIZ/v2/img/posters/sc-$SITE-$L.webp
  $FF -y -hide_banner -loglevel error -i $TMP/$SITE-$L.jpg -vf scale=480:270:flags=lanczos -c:v libwebp -quality 80 $RAIZ/v2/img/posters/sc-$SITE-$L-480.webp
  echo "$SITE-$L: $($FF -i $RAIZ/ASSETS/videos-paginas/$SITE-$L-web.mp4 2>&1 | grep -o 'Duration: [0-9:.]*') · $(du -k $RAIZ/ASSETS/videos-paginas/$SITE-$L-web.mp4 | cut -f1) KB"
done
