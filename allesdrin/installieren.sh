#!/bin/bash
# Spielt die neue Startseite ein. Bricht ab, bevor etwas geändert wird, wenn eine Prüfsumme nicht stimmt.
set -euo pipefail
cd "${ZIEL:-$HOME/sites/allesdrin.ch}/public"
B=https://raw.githubusercontent.com/imhof23697-sudo/Claude/52e71ef7390c26c02bc83dd0d6b82bb0fa6f90de/allesdrin
F="index.html lib/sprache.js lib/texte-en.json lib/texte-fr.json lib/texte-it.json"
sha256sum -c --quiet <<'ALT' || { echo "ABBRUCH: Der Stand auf dem Server ist anders als erwartet. Nichts geändert."; exit 1; }
1f8d4283283f5c05d65fc2dc8683055c76463fff4567806c3e9387201331c2a6  index.html
ceb6d30c7ab49d73f547e5e86cdc55def55c70366ef45bad519f02efb1cbc433  lib/sprache.js
b917ae977545012461ed45fd53a6f10268c8cb97f5b197bc544f64107fd02cf4  lib/texte-en.json
05c77b317ab3fd73eb1bdbc56f2640fc8cb2057762fa7b6f03c6edb5d870cf76  lib/texte-fr.json
61347fcafcaadf950db3314a28d7b1abc9140ddc7f493a27383bda0daaf608e8  lib/texte-it.json
ALT
T=$(mktemp -d); mkdir "$T/lib"
for f in $F; do curl -sSf -o "$T/$f" "$B/$f"; done
(cd "$T" && sha256sum -c --quiet) <<'NEU' || { echo "ABBRUCH: Download fehlerhaft. Nichts geändert."; exit 1; }
2d6151031f208705aeacb8a8238913895c17cdd1e671ee677e21d376de63373b  index.html
37c9a561aba110be42eac1aa885dfe84986eb095f90b6b51a78ed5f4b1c6523d  lib/sprache.js
bce76b99e73bc821268b4f10aae4578462aaaf631b7ac17bdea53511bb118e62  lib/texte-en.json
6df14143cf02fbfd8dda1654c8566429029956a90431ad7c4e48861203b0a334  lib/texte-fr.json
b60e32ec600cefaf459c03278bb08b0eb555e1fd7e859374d5edb4df6aedf5e9  lib/texte-it.json
NEU
S="$HOME/sicherung-vor-startseite-2026-12-28.tgz"
[ -e "$S" ] && { echo "ABBRUCH: Sicherung $S gibt es schon. Nichts geändert."; exit 1; }
tar czf "$S" $F && tar tzf "$S" >/dev/null
for f in $F; do cat "$T/$f" > "$f"; done
rm -r "$T"
echo "FERTIG: 5 Dateien ersetzt, Sicherung: $S. Jetzt die App neu starten."
