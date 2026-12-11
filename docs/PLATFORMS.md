# Platform support

Sola Study Bible treats **Windows 10/11, macOS, and Linux as first-class
desktop targets**. First-class means each platform gets:

- a supported runtime and test path,
- native packaging and signing where the platform requires it,
- platform-specific window, menu, and input behavior,
- documented installation and uninstall steps,
- release QA on that platform.

There is no "primary" platform with the others bolted on afterward.

## Support matrix

| Platform | Python | Supported target | Architectures | Planned artifacts |
| --- | --- | --- | --- | --- |
| **Windows 10/11** | 3.11–3.12 | Windows 10 and Windows 11, 64-bit | x86_64 | Portable ZIP, `setup.exe` installer |
| **macOS** | 3.11–3.13 | macOS 12 or newer, subject to the Qt/PyQt6 toolchain | Apple Silicon and Intel | Signed/notarized `.app` in a DMG |
| **Linux** | 3.11–3.14 | Debian 12+/Ubuntu 22.04+ class distributions | x86_64 | `.deb`, AppImage |

The minimum macOS version and the universal2 versus per-architecture decision
must be recorded before the first release. If the Qt or PyQt6 wheel raises the
minimum, the matrix moves with the toolchain rather than silently dropping
users.

Mobile, web, and iOS/Android targets remain out of scope.

## Python runtime policy

| Platform | Supported | Release build | Notes |
| --- | --- | --- | --- |
| Windows | 3.11, 3.12 | 3.12 | 3.13 and 3.14 are blocked until a dedicated Windows compatibility pass |
| macOS | 3.11, 3.12, 3.13 | 3.13 | Test both Apple Silicon and Intel artifacts |
| Linux | 3.11, 3.12, 3.13, 3.14 | 3.13 for portable builds; 3.14 for new-distro validation | New distributions shipping 3.14 must pass the suite and a clean install |

Windows is the deliberate exception because of observed Python 3.13 problems in
other desktop projects. `sola.compat.require_supported_python()`
raises a clear error when the package is imported on Windows with Python 3.13+.
Do not remove that guard or publish a Windows artifact built with 3.13 until the
Windows 3.13 compatibility matrix is green and the policy is deliberately
updated.

A future Windows evaluation should cover Python 3.13 and 3.14 with the actual
PyQt6 wheel, file dialogs, Qt platform plugins, packaging, signing, and a clean
install/upgrade/uninstall cycle. Passing unit tests alone is not enough to lift
the cap.

Linux 3.14 is supported and CI-tested because new distributions ship it. The
portable Linux artifact may still be built with Python 3.13 for the older glibc
baseline; a native `.deb` targeting a 3.14 distribution must be built and tested
against that distribution's Python and Qt packages.

## Application data

Do not hard-code XDG paths. Use Qt's
[`QStandardPaths.AppDataLocation`](https://doc.qt.io/qt-6/qstandardpaths.html),
which resolves to the conventional per-user location on each platform:

| Platform | Typical location |
| --- | --- |
| Windows | `%APPDATA%\Sola` |
| macOS | `~/Library/Application Support/Sola` |
| Linux | `$XDG_DATA_HOME/sola` or `~/.local/share/sola` |

Bible modules are **not** stored in the application-data directory. The user
selects a module directory; the app opens module files read-only and never
writes beside them.

## Window chrome and menus

### Windows and Linux

- Frameless main window with the custom pane header controls.
- A native-frame fallback for desktops where frameless move/resize is unreliable.
- No in-window `QMenuBar`; study commands stay in pane toolbars and overflow
  menus.

### macOS

- Native title bar and traffic-light controls.
- The native macOS application menu is expected for **About**, **Preferences**,
  **Hide**, **Quit**, and standard Edit actions. This is not an in-window menu
  bar and does not violate the touch-first toolbar design.
- Do not duplicate the traffic lights inside the pane header.
- Native file and folder dialogs.
- Respect the system accent color only where it does not conflict with the Sola
  palette; the study panes keep the approved light/dark themes.

## Input and display

- **Windows:** Python 3.11–3.12, mouse, keyboard, touch, pen, high-DPI displays,
  and multiple monitors with mixed scaling.
- **macOS:** Python 3.11–3.13, trackpad, keyboard, Retina/HiDPI, full-screen
  Spaces, and Stage Manager.
- **Linux:** Python 3.11–3.14, X11 and Wayland, mouse, keyboard, and touch where
  the compositor supports it.

The UI must remain usable at 1366 × 768 and at 200 % scaling. Platform-specific
font fallback is allowed; the icon set stays identical.

## Packaging strategy

All platforms use an **onedir/standalone payload**, never a self-extracting
single-file executable.

| Platform | Build | Installer | Signing |
| --- | --- | --- | --- |
| Windows | Nuitka `--standalone` (record the measured choice against PyInstaller) | Inno Setup or NSIS | Authenticode for the payload and installer; RFC 3161 timestamp |
| macOS | PyInstaller `-D` | `.app` in a DMG built with `ditto`/`hdiutil` | Inside-out codesign, hardened runtime, notarization, stapled ticket |
| Linux | PyInstaller onedir | `.deb` and AppImage | SHA-256 checksums and provenance; no OS code-signing requirement |

Rules:

- Build on native runners. Do not cross-compile the Windows or macOS artifact on
  Linux.
- Ship no Bible modules in any binary artifact.
- Include `LICENSE`, third-party notices, and the source-availability statement.
- Sign the actual shipped binaries, including nested Qt helpers and the installer.
- Measure the Windows freezer decision; do not treat "PyInstaller gets flagged"
  as a law. The current evidence favors Nuitka standalone for unsigned Windows
  builds, while macOS and Linux use PyInstaller onedir.
- Keep an NSIS/Inno Setup installer and a portable ZIP for Windows.
- macOS: decide universal2 versus separate arm64/x86_64 artifacts before signing;
  a signed universal binary cannot be assembled after notarization.

## CI and release gates

- Unit tests run on Ubuntu (3.11, 3.12, 3.13, 3.14), Windows (3.11, 3.12), and macOS (3.11, 3.12, 3.13).
- Packaging jobs run on native runners and upload artifacts; the release job only
  downloads and publishes them.
- A tag-triggered release must fail if any expected platform artifact is missing.
- Each artifact gets a SHA-256 checksum and a short QA record naming the OS
  version and architecture tested.
- QA covers install, first run, module selection, all four panes, notes, theme
  switching, uninstall, and data preservation on each platform.

## Related documents

- [Roadmap](../ROADMAP.md)
- [Project structure](PROJECT_STRUCTURE.md)
- [Asset provenance](ASSETS.md)
