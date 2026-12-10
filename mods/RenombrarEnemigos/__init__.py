# Renombrar enemigos (Rename Enemies) - Borderlands: The Pre-Sequel
# El mod anota los tipos de enemigo que encuentras y aplica los nombres que guardes
# con el editor (EditorEnemigos), sin reiniciar el juego.
# MIT License (c) 2026 Angel - ver LICENSE
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import unrealsdk
from mods_base import build_mod, hook, get_pc, ButtonOption, SpinnerOption, SETTINGS_DIR, MODS_DIR
from unrealsdk.hooks import Type

DATOS = SETTINGS_DIR / "RenombrarEnemigos"
ARCHIVO = DATOS / "enemigos.json"
REGISTRO = DATOS / "registro.txt"
CARPETA_EDITOR = MODS_DIR / "RenombrarEnemigos_Editor"
PYTHONW = CARPETA_EDITOR / "python" / "pythonw.exe"
EDITOR = CARPETA_EDITOR / "EditorEnemigos.py"

_enemigos = {}      # ruta del balance -> {"tipo": nombre original, "nombre": nombre nuevo}
_mtime = 0.0
_proximo = 0.0


def log(t):
    try:
        DATOS.mkdir(parents=True, exist_ok=True)
        with open(REGISTRO, "a", encoding="utf-8") as f:
            f.write(str(t) + "\n")
    except Exception:
        pass


def _ruta(o):
    try:
        return o._path_name()
    except Exception:
        return str(o)


def _leer():
    """Carga el archivo si el editor lo cambió."""
    global _enemigos, _mtime
    try:
        m = ARCHIVO.stat().st_mtime
    except Exception:
        return False
    if m == _mtime:
        return False
    try:
        _enemigos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
        _mtime = m
        log("Archivo leído: " + str(len(_enemigos)) + " enemigos")
        return True
    except Exception as e:
        log("leer: " + str(e))
        return False


def _guardar():
    global _mtime
    try:
        DATOS.mkdir(parents=True, exist_ok=True)
        ARCHIVO.write_text(json.dumps(_enemigos, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        _mtime = ARCHIVO.stat().st_mtime
    except Exception as e:
        log("guardar: " + str(e))


def _aplicar_balance(bal, datos):
    """Pone el nombre nuevo (o el original si está vacío) en todos los modos del enemigo."""
    nuevo = (datos.get("nombre") or "").strip() or datos.get("tipo", "")
    for pt in bal.PlayThroughs:
        if pt.DisplayName != nuevo:
            pt.DisplayName = nuevo


def _aplicar_todo():
    for ruta, datos in _enemigos.items():
        try:
            bal = unrealsdk.find_object("AIPawnBalanceDefinition", ruta)
            _aplicar_balance(bal, datos)
        except Exception:
            pass   # ese enemigo no está cargado en este mapa


def _anotar_nuevos(pc):
    """Agrega al archivo los tipos de enemigo del mapa que todavía no estén."""
    nuevos = 0
    q = pc.WorldInfo.PawnList
    n = 0
    while q is not None and n < 500:
        n += 1
        try:
            if q.Class.Name != "WillowPlayerPawn" and q.Controller != pc:
                bal = q.BalanceDefinitionState.BalanceDefinition
                if bal is not None:
                    ruta = _ruta(bal)
                    if ruta not in _enemigos and bal.PlayThroughs:
                        tipo = bal.PlayThroughs[0].DisplayName
                        # si ya renombraste otra versión de este enemigo, esta hereda el nombre
                        nombre = next((d.get("nombre", "") for d in _enemigos.values()
                                       if d.get("tipo") == tipo and d.get("nombre")), "")
                        _enemigos[ruta] = {"tipo": tipo, "nombre": nombre}
                        nuevos += 1
        except Exception:
            pass
        q = q.NextPawn
    if nuevos:
        _guardar()
        log("Enemigos nuevos anotados: " + str(nuevos))


@hook("WillowGame.WillowPlayerController:PlayerTick", Type.POST)
def _tick(obj, args, ret, fn):
    global _proximo
    pc = get_pc()
    if pc is None or obj != pc:
        return
    try:
        t = pc.WorldInfo.TimeSeconds
    except Exception:
        return
    if _proximo - t > 5:
        _proximo = 0.0
    if t < _proximo:
        return
    _proximo = t + 2.0
    try:
        _leer()
        _anotar_nuevos(pc)
        _aplicar_todo()
    except Exception as e:
        log("tick: " + str(e))


# ---------- abrir el editor ----------
def _buscar_python():
    """1) Python incluido en la carpeta del editor; 2) Python instalado en el PC (python.org)."""
    if PYTHONW.exists():
        return [str(PYTHONW)]
    lanzador = shutil.which("pyw") or (r"C:\Windows\pyw.exe" if os.path.exists(r"C:\Windows\pyw.exe") else None)
    if lanzador:
        return [lanzador, "-3"]
    for patron in (os.path.expandvars(r"%LOCALAPPDATA%\Programs\Python\Python3*\pythonw.exe"),
                   r"C:\Program Files\Python3*\pythonw.exe", r"C:\Python3*\pythonw.exe"):
        encontrados = sorted(glob.glob(patron))
        if encontrados:
            return [encontrados[-1]]
    w = shutil.which("pythonw")
    return [w] if w else None


_hilo_editor = None


def _abrir_interno():
    """Abre el editor con el Python del propio SDK (sin instalar nada), en un hilo aparte."""
    global _hilo_editor
    if _hilo_editor is not None and _hilo_editor.is_alive():
        log("El editor ya está abierto")
        return True
    tk = CARPETA_EDITOR / "tk"
    if not (tk / "tkinter").exists():
        return False
    os.environ["TCL_LIBRARY"] = str(tk / "tcl8.6")
    os.environ["TK_LIBRARY"] = str(tk / "tk8.6")
    for ruta in (str(tk), str(CARPETA_EDITOR)):
        if ruta not in sys.path:
            sys.path.insert(0, ruta)
    import tkinter  # noqa: F401  (falla aquí si el SDK no trae _tkinter)
    import EditorEnemigos

    def correr():
        try:
            EditorEnemigos.Editor(ARCHIVO).correr_sin_bloquear()
        except Exception as e:
            log("editor interno: " + str(e))

    _hilo_editor = threading.Thread(target=correr, daemon=True)
    _hilo_editor.start()
    log("Editor abierto (Python del SDK)")
    return True


def _abrir_editor(_b=None):
    try:
        if EDITOR.exists():
            try:
                if _abrir_interno():
                    return
            except Exception as e:
                log("No se pudo abrir con el Python del SDK: " + str(e))
        if not EDITOR.exists():
            log("No encontré el editor en " + str(CARPETA_EDITOR))
            _aviso("Falta la carpeta RenombrarEnemigos_Editor en sdk_mods." if not _ingles else
                   "The RenombrarEnemigos_Editor folder is missing from sdk_mods.")
            return
        py = _buscar_python()
        if py is None:
            log("No encontré Python")
            _aviso("Instala Python 3 desde python.org para usar el editor." if not _ingles else
                   "Install Python 3 from python.org to use the editor.")
            return
        subprocess.Popen(py + [str(EDITOR), str(ARCHIVO)], cwd=str(CARPETA_EDITOR))
        log("Editor abierto con " + py[0])
    except Exception as e:
        log("abrir editor: " + str(e))


def _aviso(texto):
    try:
        from ui_utils import show_hud_message
        show_hud_message("Renombrar enemigos", texto)
    except Exception:
        pass


op_editor = ButtonOption("Abrir editor", on_press=_abrir_editor,
                         description="Abre el editor de enemigos en una ventana aparte.")


def _al_desactivar():
    """Devuelve los nombres originales."""
    for ruta, datos in _enemigos.items():
        try:
            bal = unrealsdk.find_object("AIPawnBalanceDefinition", ruta)
            _aplicar_balance(bal, {"tipo": datos.get("tipo", ""), "nombre": ""})
        except Exception:
            pass


_ingles = False


def _textos(ingles):
    global _ingles
    _ingles = ingles
    op_editor.display_name = "Open editor" if ingles else "Abrir editor"
    op_editor.description = ("Opens the enemy editor in a separate window. Enemies are added to the list as you meet them."
                             if ingles else
                             "Abre el editor de enemigos en una ventana aparte. Los enemigos se agregan a la lista a medida que los encuentras.")
    op_editor.description_title = op_editor.display_name


def _aplicar_idioma(_op, valor):
    _textos(valor == "English")


op_idioma = SpinnerOption("Idioma / Language", "Español", ["Español", "English"], wrap_enabled=True,
                          description="Idioma del menú del mod / Mod menu language. "
                                      "Cierra y vuelve a abrir el menú / Close and reopen the menu.",
                          on_change_anytime=_aplicar_idioma)

if not _leer() and not ARCHIVO.exists():
    _guardar()   # lista vacía para que el editor la encuentre desde el principio
try:
    if REGISTRO.exists() and REGISTRO.stat().st_size > 500_000:
        REGISTRO.write_text("", encoding="utf-8")
except Exception:
    pass
log("=== Renombrar enemigos 1.0.0 cargado")
build_mod(options=[op_idioma, op_editor], on_disable=_al_desactivar)
_aplicar_idioma(op_idioma, op_idioma.value)
