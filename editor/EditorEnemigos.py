# Editor de enemigos - Renombrar enemigos (Borderlands: The Pre-Sequel)
# Ventana aparte, estilo Gibbed: eliges un enemigo, ves su tipo, cambias el nombre y guardas.
# El mod aplica los cambios en el juego en unos 2 segundos, sin reiniciar.
# MIT License (c) 2026 Angel
import json
import os
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import locale


def _es_espanol():
    try:
        if sys.platform == "win32":
            import ctypes
            return (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF) == 0x0A
        return (locale.getlocale()[0] or "").lower().startswith("es")
    except Exception:
        return False


ES = _es_espanol()
T = {
    "titulo": ("Renombrar enemigos - Borderlands: The Pre-Sequel", "Rename Enemies - Borderlands: The Pre-Sequel"),
    "buscar": ("Buscar:", "Search:"),
    "tipo": ("Tipo de enemigo:", "Enemy type:"),
    "nombre": ("Nombre:", "Name:"),
    "vacio": ("Vacío = nombre original.", "Empty = original name."),
    "guardar": ("Guardar", "Save"),
    "recargar": ("Recargar lista", "Reload list"),
    "n": (" enemigos en la lista", " enemies in the list"),
    "guardado": ("Guardado. En el juego se aplica en unos segundos.", "Saved. It applies in game within a few seconds."),
    "elige": ("Elige un enemigo de la lista.", "Pick an enemy from the list."),
    "noleo": ("No pude leer ", "Could not read "),
    "nohay": ("No encontré la lista de enemigos.\nAbre el juego con el mod activado, camina cerca de algunos "
              "enemigos y luego elige el archivo enemigos.json (en sdk_mods/settings/RenombrarEnemigos).",
              "Enemy list not found.\nStart the game with the mod enabled, walk near some enemies, then pick "
              "the enemigos.json file (in sdk_mods/settings/RenombrarEnemigos)."),
}


def t(clave):
    return T[clave][0 if ES else 1]


RELATIVA = Path("sdk_mods") / "settings" / "RenombrarEnemigos" / "enemigos.json"
BASE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
CANDIDATAS = [
    BASE.parent / "settings" / "RenombrarEnemigos" / "enemigos.json",
    BASE / "settings" / "RenombrarEnemigos" / "enemigos.json",
    Path.home() / ".local/share/Steam/steamapps/common/BorderlandsPreSequel" / RELATIVA,
    Path("C:/Program Files (x86)/Steam/steamapps/common/BorderlandsPreSequel") / RELATIVA,
    Path("C:/Program Files/Steam/steamapps/common/BorderlandsPreSequel") / RELATIVA,
]


def buscar_archivo():
    for c in CANDIDATAS:
        if c.exists():
            return c
    return None


class Editor(tk.Tk):
    def __init__(self, archivo):
        super().__init__()
        self.title(t("titulo"))
        self.geometry("680x420")
        self.archivo = archivo
        self.datos = {}
        self.rutas = []

        izq = ttk.Frame(self, padding=8)
        izq.pack(side="left", fill="y")
        ttk.Label(izq, text=t("buscar")).pack(anchor="w")
        self.filtro = tk.StringVar()
        self.filtro.trace_add("write", lambda *a: self.llenar_lista())
        ttk.Entry(izq, textvariable=self.filtro, width=32).pack(fill="x")
        self.lista = tk.Listbox(izq, width=40, height=20, exportselection=False)
        self.lista.pack(fill="y", expand=True, pady=6)
        self.lista.bind("<<ListboxSelect>>", lambda e: self.mostrar())

        der = ttk.Frame(self, padding=12)
        der.pack(side="left", fill="both", expand=True)
        ttk.Label(der, text=t("tipo")).pack(anchor="w")
        self.tipo = ttk.Label(der, text="-", font=("", 11, "bold"))
        self.tipo.pack(anchor="w", pady=(0, 10))
        ttk.Label(der, text=t("nombre")).pack(anchor="w")
        self.nombre = tk.StringVar()
        self._cargando = False
        self._pendiente = None
        self._ruta_editada = None
        entrada = ttk.Entry(der, textvariable=self.nombre, width=40)
        entrada.pack(anchor="w")
        # Se guarda solo: al escribir (medio segundo después), con Enter o al salir del campo.
        self.nombre.trace_add("write", lambda *a: self._programar())
        entrada.bind("<Return>", lambda e: self.guardar())
        entrada.bind("<FocusOut>", lambda e: self._guardar_si_hay())
        ttk.Label(der, text=t("vacio"), foreground="gray").pack(anchor="w")
        botones = ttk.Frame(der)
        botones.pack(side="bottom", fill="x", pady=8)
        ttk.Button(botones, text=t("guardar"), command=self.guardar).pack(side="right")
        ttk.Button(botones, text=t("recargar"), command=self.cargar).pack(side="left")
        self.estado = ttk.Label(der, text="", foreground="green")
        self.estado.pack(side="bottom", anchor="w")
        self.cargar()

    def cargar(self):
        try:
            self.datos = json.loads(self.archivo.read_text(encoding="utf-8"))
        except Exception as e:
            messagebox.showerror("Error", t("noleo") + str(self.archivo) + "\n" + str(e))
            self.datos = {}
        self.llenar_lista()

    def llenar_lista(self):
        # Una línea por nombre de enemigo: el juego tiene varias versiones internas del mismo
        # enemigo (normal, con jetpack, de un jefe...) y todas se renombran juntas.
        f = self.filtro.get().lower()
        grupos = {}
        for r, d in self.datos.items():
            tipo = d.get("tipo", "").strip()
            if tipo:   # sin nombre = NPC o generador invisible: no se muestra
                grupos.setdefault(tipo, []).append(r)
        self.rutas = sorted((tipo for tipo, rs in grupos.items()
                             if f in tipo.lower() or any(f in self.datos[r].get("nombre", "").lower() for r in rs)),
                            key=str.lower)
        self.grupos = grupos
        self.lista.delete(0, "end")
        for tipo in self.rutas:
            nombre = next((self.datos[r]["nombre"] for r in grupos[tipo] if self.datos[r].get("nombre")), "")
            self.lista.insert("end", tipo + ("  →  " + nombre if nombre else ""))
        self.estado.config(text=str(len(self.rutas)) + t("n"))

    def actual(self):
        sel = self.lista.curselection()
        return self.rutas[sel[0]] if sel else None

    def _programar(self):
        if self._cargando:
            return
        self._ruta_editada = self.actual()
        if self._pendiente is not None:
            self.after_cancel(self._pendiente)
        self._pendiente = self.after(500, self._guardar_si_hay)

    def _guardar_si_hay(self):
        if self._pendiente is not None:
            self.after_cancel(self._pendiente)
            self._pendiente = None
        if self._ruta_editada is not None:
            self.guardar(self._ruta_editada)

    def mostrar(self):
        self._guardar_si_hay()   # lo escrito en el enemigo anterior no se pierde
        r = self.actual()
        if r is None:
            return
        self.tipo.config(text=r)
        nombre = next((self.datos[x]["nombre"] for x in self.grupos.get(r, []) if self.datos[x].get("nombre")), "")
        self._cargando = True
        self.nombre.set(nombre)
        self._cargando = False

    def guardar(self, r=None):
        self._ruta_editada = None
        r = r or self.actual()
        if r is None:
            messagebox.showinfo(t("guardar"), t("elige"))
            return
        # releer por si el juego agregó enemigos mientras tanto
        try:
            self.datos = json.loads(self.archivo.read_text(encoding="utf-8"))
        except Exception:
            pass
        nuevo = self.nombre.get().strip()
        for x, d in self.datos.items():   # todas las versiones de ese enemigo
            if d.get("tipo", "").strip() == r:
                d["nombre"] = nuevo
        self.archivo.write_text(json.dumps(self.datos, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        self.llenar_lista()
        if r in self.rutas:   # mantener elegido el mismo enemigo
            i = self.rutas.index(r)
            self.lista.selection_set(i)
            self.lista.see(i)
        self.estado.config(text=t("guardado"))

    def correr_sin_bloquear(self):
        """Bucle del editor que suelta el control al juego entre eventos (dentro del juego,
        mainloop() acapara el intérprete y el menú del SDK deja de responder)."""
        import time
        import _tkinter
        self._vivo = True
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        while self._vivo:
            try:
                while self.tk.dooneevent(_tkinter.DONT_WAIT):
                    pass
            except tk.TclError:
                break
            time.sleep(0.03)

    def _cerrar(self):
        self._guardar_si_hay()
        self._vivo = False
        self.destroy()


def main():
    archivo = Path(sys.argv[1]) if len(sys.argv) > 1 and Path(sys.argv[1]).exists() else buscar_archivo()
    if archivo is None:
        raiz = tk.Tk(); raiz.withdraw()
        messagebox.showinfo(t("titulo"), t("nohay"))
        f = filedialog.askopenfilename(filetypes=[("enemigos.json", "enemigos.json")])
        raiz.destroy()
        if not f:
            return
        archivo = Path(f)
    Editor(archivo).mainloop()


if __name__ == "__main__":
    main()
