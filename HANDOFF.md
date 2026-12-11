# HANDOFF — Sola

**Fecha:** 2026-12-10

**Estado:** repositorio y paquete renombrados a `sola`; cambios de plataforma/Python sin commit.

**Rama:** `main`

**Último commit:** `f016d24` — `fix(ci): install Qt runtime libraries on Linux`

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
149 passed
ruff: All checks passed
```

4. Leer este archivo antes de hacer cambios y revisar
   [`ROADMAP.md`](ROADMAP.md) y [`docs/PROJECT_STRUCTURE.md`](docs/PROJECT_STRUCTURE.md).

Si la sesión del agente sigue apuntando a otra ruta, cambiar el directorio de
trabajo de la sesión a la ruta canónica. No usar `cd` solo dentro de una shell
aislada: el workspace del agente también debe apuntar allí.

## Cambios sin commit que deben conservarse

Además del renombrado de archivos y referencias, el árbol de trabajo contiene
cambios de plataforma y de política de Python que aún no se han commiteado:

- Windows 10/11 como objetivo de primera clase, con Python 3.11–3.12.
- macOS 12+ como objetivo de primera clase, con Python 3.11–3.13.
- Linux como objetivo de primera clase, con Python 3.11–3.14.
- Bloqueo explícito de Windows con Python 3.13+ en
  [`src/sola/compat.py`](src/sola/compat.py).
- Matriz de CI de 9 combinaciones:
  - Ubuntu: 3.11, 3.12, 3.13, 3.14
  - Windows: 3.11, 3.12
  - macOS: 3.11, 3.12, 3.13
- Documentación nueva en [`docs/PLATFORMS.md`](docs/PLATFORMS.md).
- README actualizado, incluido el conteo de 149 tests.

No hacer `git reset`, `git checkout -- .` ni `git clean -fd`: se perdería el
trabajo de plataformas, la política de Python y el renombrado.

## Siguiente paso recomendado

1. Revisar `git status` y `git diff HEAD` (incluye los renames) y confirmar que
   los cambios son los esperados.
2. Hacer commit y push del renombrado y de la política de plataformas/Python.
3. Verificar el CI de GitHub, especialmente:
   - Ubuntu con Python 3.14.
   - macOS con Python 3.13.
   - Windows con Python 3.11 y 3.12.
4. Después del CI, continuar el desarrollo por la capa de renderizado
   (`render/verse_tags.py`) y el acceso a diccionarios/comentarios.
5. La UI PyQt6 de cuatro paneles sigue pendiente; no afirmar que existe.

## Estado del proyecto

- Capa de datos de solo lectura para módulos Bible: funcionando.
- Tests: 149 pasando.
- Ruff: limpio.
- Iconos: 94 claros + 94 oscuros, dentro del paquete.
- README profesional y banner en `docs/assets/screenshots/sola-banner.png`.
- UI PyQt6: todavía no implementada.
- Repositorio remoto: <https://github.com/wachin/sola>
- Licencia: GPL-3.0.
- MyBible no está afiliado al proyecto.
