# KRunner-mz

A user-local KRunner build for Plasma **6.8.4**, with a wider results list, readable filenames and paths, a file-only mode, optional glass, and portable appearance settings. The desktop's original KRunner is not replaced in `/usr`, and the existing KDE shortcut and search settings still work.

## Use

- **Alt+Space:** open KRunner as usual. Matching parts of result titles are amber; file paths use neutral gray and show the final folder more prominently.
- **Ctrl+F:** return from results to the search field and select the current query. Use an arrow key to move the cursor without replacing it.
- **Ctrl+Shift+F** or the folder button: toggle Baloo file-only search without losing the text already entered.
- **Enter:** open the result. **Shift+Enter:** reveal a Baloo result in the file manager. **Ctrl+Shift+C:** copy its full path.
- **Gear → KRunner-mz Settings:** background opacity (10–100%), Glass effect, and path font family, weight, and size. Glass uses the existing KWin blur and a subtle highlight; it does not sample other applications or run a custom shader. Blur requires compositor support.

## Appearance JSON

The live profile is `${XDG_CONFIG_HOME:-$HOME/.config}/krunner-mz/settings.json`. The first run migrates only the old KRunner-mz appearance fields, if present. The in-app controls save back to the JSON. No search history, account, local file paths, machine settings, or credentials are part of this format. KDE's search sources and behavior are still managed in KDE System Settings, not imported with the appearance profile.

```bash
bash krunner-local export-settings ./my-appearance.json
bash krunner-local import-settings ./my-appearance.json
```

Import validates the complete v1 profile before replacing it, then restarts only KRunner. To edit the live file directly, restart KRunner when finished (`systemctl --user restart plasma-krunner.service`). Invalid files are not silently overwritten. See [settings.example.json](settings.example.json) for a sanitized example. Valid font weights are `300` (Light), `400` (Regular), `500` (Medium), and `600` (Semibold); `sizePt` accepts 8–24. Only installed fonts can be used, with Noto Sans Mono as the fallback.

## Build, install, and roll back

Tested on an Arch-based KDE Plasma **6.8.4** desktop. Requires `plasma-workspace`, `milou`, and `libplasma` 6.8.4, Qt 6 with its development tools, KDE Frameworks development files (including KConfig 6.33+), C++23, GNU make, `patch`, `curl`, and `cmake` or `uvx`. It uses the locally installed Milou QML files and downloads pinned KDE source files with SHA-256 checks. If system ECM is missing, a pinned KDE ECM release is built into the user cache.

```bash
bash krunner-local build
bash krunner-local install
bash krunner-local rollback
```

No `sudo` is needed. The installer uses a persistent systemd user drop-in and leaves `/usr/bin/krunner` intact. If a pinned Plasma package changes version, the launcher falls back to the system binary; the JSON remains available for future builds. Installation initially disables a few noisy KDE runners and records just those keys for rollback. Use **Search Sources** in the settings panel to change them. The Baloo index and its directory scope are unchanged. Rollback removes the drop-in, restores the saved runner keys when appropriate, and starts stock KRunner; your appearance JSON is kept.

## Maintainer hand-off

- `ui.patch`: version-pinned changes to KRunner and Milou QML; original source and translations stay with KDE.
- `CMakeLists.txt`: standalone CMake build for the patched launcher.
- `krunner-local` and `launch`: build, install, migration entry point, and stock fallback.
- `settings.example.json`: public v1 profile example, not a desktop backup.
- `tests/profile-smoke.py`: isolated import/export and validation checks. Run `python3 tests/profile-smoke.py "${XDG_CACHE_HOME:-$HOME/.cache}/krunner-local/krunner"` after building.

When updating Plasma, re-pin the source version and hashes, rebase the patch against the new Milou/Plasma QML, run the profile smoke test, and verify Wayland launch, file scope, highlighting, blur, and stock rollback. The native theme frame is a version-specific Plasma implementation detail.

Use the sample profile when sharing a bug report; do not attach `krunnerrc`, real search history, Baloo indexes, shell logs, or screenshots with personal paths. See [NOTICE](NOTICE) for upstream credits and licensing.
