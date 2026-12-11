# HANDOFF — Sola

**Fecha:** 2026-12-10

**Estado:** repositorio y paquete renombrados a `sola`; capa de referencia añadida.

**Rama:** `main`

**Último commit:** consultar `git log -1 --oneline`.

## Ruta canónica

```text
/home/wachin/Dev/sola-Dev/sola
```

Esta es la única ruta que debe usarse para continuar el desarrollo.

El repositorio de GitHub es <https://github.com/wachin/sola>, el paquete de
Python se llama `sola` y su código vive en `src/sola/`. El remoto `origin`
apunta a esa URL.

## Cómo retomar

1. Abrir una terminal o sesión de agente **nueva** en la ruta canónica.
2. Comprobar que el directorio de trabajo sea el correcto:

```bash
cd /home/wachin/Dev/sola-Dev/sola
pwd
git status --short
git remote -v
```

3. Verificar que el estado esperado sigue presente:

```bash
python3 -m pytest -q
ruff check src tests tools
```

Resultado esperado en este handoff:

```text
217 passed
ruff: All checks passed
```

4. Leer este archivo antes de hacer cambios y revisar
   [`ROADMAP.md`](ROADMAP.md), [`docs/PROJECT_STRUCTURE.md`](docs/PROJECT_STRUCTURE.md)
   y [`docs/REFERENCE_DATA.md`](docs/REFERENCE_DATA.md).

Si la sesión del agente sigue apuntando a otra ruta, cambiar el directorio de
trabajo de la sesión a la ruta canónica. No usar `cd` solo dentro de una shell
aislada: el workspace del agente también debe apuntar allí.

## Capa de referencia añadida

MyBible incluye un activo `ReferenceData.SQLite3` con nombres de libros,
correspondencias de numeración inglés/ruso y una prueba de búsqueda. Sola **no**
copia ni redistribuye ese archivo. La alternativa vive en `src/sola/reference/`:

- `books.py` construye un índice de nombres desde los módulos Bible instalados
  más un conjunto canónico en inglés; resuelve ambigüedades por idioma.
- `numbering.py` convierte posiciones entre numeración inglesa y rusa para Job,
  Salmos, Cantares y Daniel con reglas compactas propias.
- `search.py` ofrece plegado Unicode de mayúsculas/minúsculas para búsquedas.
- Las pruebas están en `tests/reference/`.
- El diseño y la procedencia se documentan en [`docs/REFERENCE_DATA.md`](docs/REFERENCE_DATA.md).
- El análisis de MyBible 5.8.7 está en
  `8vo/MyBible-decoded/REFERENCEDATA_ANALYSIS.md` (directorio ignorado por Git).

## Política de plataformas

Ya está commiteada: Windows 10/11 con Python 3.11–3.12, macOS 12+ con Python
3.11–3.13 y Linux con Python 3.11–3.14. El bloqueo de Windows con Python 3.13+
está en [`src/sola/compat.py`](src/sola/compat.py), y la matriz de CI cubre
9 combinaciones. La documentación está en [`docs/PLATFORMS.md`](docs/PLATFORMS.md).

No hacer `git reset`, `git checkout -- .` ni `git clean -fd`: se perdería el
trabajo de la capa de referencia y sus pruebas.

## Siguiente paso recomendado

1. Revisar `git status` y `git diff HEAD` (incluye los renames) y confirmar que
   los cambios son los esperados.
2. Hacer commit y push de la capa de referencia y su documentación.
3. Verificar el CI de GitHub, especialmente:
   - Ubuntu con Python 3.14.
   - macOS con Python 3.13.
   - Windows con Python 3.11 y 3.12.
4. Después del CI, continuar el desarrollo por la capa de renderizado
   (`render/verse_tags.py`) y el acceso a diccionarios/comentarios.
5. La UI PyQt6 de cuatro paneles sigue pendiente; no afirmar que existe.

## Estado del proyecto

- Capa de datos de solo lectura para módulos Bible: funcionando.
- Capa de referencia independiente: funcionando, sin reutilizar el archivo de MyBible.
- Tests: 217 pasando.
- Ruff: limpio.
- Iconos: 94 claros + 94 oscuros, dentro del paquete.
- README profesional y banner en `docs/assets/screenshots/sola-banner.png`.
- UI PyQt6: todavía no implementada.
- Repositorio remoto: <https://github.com/wachin/sola>
- Licencia: GPL-3.0.
- MyBible no está afiliado al proyecto.
