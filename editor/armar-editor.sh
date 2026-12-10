#!/bin/sh
# Arma la carpeta RenombrarEnemigos_Editor: EditorEnemigos.py + tk/ (tkinter y Tcl/Tk 8.6.15 en TEXTO, sin .exe ni .dll).
# El editor corre con el Python del propio SDK de BL2 (3.14.6, que ya trae _tkinter.pyd, tcl86t.dll y tk86t.dll).
# Origen: instalador oficial python-3.14.6.exe (32 bits) instalado en el Wine aparte, C:\py314.
set -e
DEST=${1:-dist/RenombrarEnemigos_Editor}
P=$HOME/.local/share/wine-editor-build/drive_c/py314
rm -rf "$DEST"; mkdir -p "$DEST/tk"
cp -r "$P/Lib/tkinter" "$DEST/tk/"; rm -rf "$DEST/tk/tkinter/__pycache__" "$DEST/tk/tkinter/test"
cp -r "$P/tcl/tcl8.6" "$P/tcl/tk8.6" "$DEST/tk/"; rm -rf "$DEST/tk/tk8.6/demos" "$DEST/tk/tcl8.6/tzdata"
cp "$(dirname "$0")/EditorEnemigos.py" "$DEST/"
echo "Listo: $DEST ($(find "$DEST" -type f | wc -l) archivos, sin .exe/.dll: $(find "$DEST" -name '*.dll' -o -name '*.exe' -o -name '*.pyd' | wc -l))"
