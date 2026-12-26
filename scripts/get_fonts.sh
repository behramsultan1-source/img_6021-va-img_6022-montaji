#!/usr/bin/env bash
# Downloads the open-licensed (SIL OFL) Google Fonts used for the subtitles.
set -euo pipefail
cd "$(dirname "$0")/.." && mkdir -p fonts && cd fonts
for p in "ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf" "ofl/greatvibes/GreatVibes-Regular.ttf" \
         "ofl/cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf"; do
  curl -sSfL -O "https://raw.githubusercontent.com/google/fonts/main/$p"
done
