# Rename Enemies (Renombrar enemigos) - Borderlands: The Pre-Sequel

**Rename any enemy type** in Borderlands: The Pre-Sequel from a separate editor window. Names apply **live in game**, no restart needed.

## English

### Features
- **Editor window** (like a save editor): search the enemy list, see each enemy type, type a new name and press **Save**.
- Open it from the game: **Mods → Renombrar enemigos → Open editor**.
- Enemies are **added to the list automatically** as you meet them.
- New names apply to **every enemy of that type** within a few seconds, including ones that spawn later.
- Leave the name empty to restore the original. Disabling the mod restores all original names.
- Client-side: only you see your names. In co-op, other players see their own (or the original) names.
- Menu and editor in English or Spanish.

### Requirements
- Borderlands: The Pre-Sequel (PC) with the **Python SDK** (willow2-mod-manager, SDK 3.x): https://github.com/bl-sdk/willow2-mod-manager
- Nothing else: the editor runs with the SDK's own Python.

### Installation
1. Install the Python SDK if you don't have it.
2. Copy **both** `RenombrarEnemigos.sdkmod` and the `RenombrarEnemigos_Editor` folder into the game's `sdk_mods` folder.
3. Start the game, enable **Mods → Renombrar enemigos**, walk near some enemies and press **Open editor**.

Uninstall: delete `RenombrarEnemigos.sdkmod` and the `RenombrarEnemigos_Editor` folder. Your names are kept in `sdk_mods/settings/RenombrarEnemigos/enemigos.json`.

> The editor is a plain Python script (`EditorEnemigos.py`). It runs inside the game with the Python SDK's own Python, using the Tk files in `RenombrarEnemigos_Editor/tk` (text files only, no .exe or .dll).

### Changelog
**1.0.0**
- First release.

## Español

**Cambia el nombre de cualquier tipo de enemigo** de Borderlands: The Pre-Sequel desde un editor en una ventana aparte. Los nombres se aplican **en vivo**, sin reiniciar el juego.

### Funciones
- **Editor con ventana**: buscador, tipo de enemigo, nombre nuevo y botón **Guardar**.
- Se abre desde el juego: **Mods → Renombrar enemigos → Abrir editor**.
- Los enemigos **se agregan solos a la lista** a medida que los encuentras.
- El nombre nuevo se aplica a **todos los enemigos de ese tipo** en unos segundos, también a los que aparezcan después.
- Nombre vacío = nombre original. Al desactivar el mod vuelven todos los nombres originales.
- Solo tú ves tus nombres; en cooperativo cada jugador ve los suyos (o los originales).
- Menú y editor en español o inglés.

### Instalación
1. Instala el SDK de Python si no lo tienes.
2. Copia **ambos**, `RenombrarEnemigos.sdkmod` y la carpeta `RenombrarEnemigos_Editor`, en la carpeta `sdk_mods` del juego.
3. Abre el juego, activa **Mods → Renombrar enemigos**, acércate a algunos enemigos y pulsa **Abrir editor**.

## License
MIT - see [LICENSE](LICENSE).
