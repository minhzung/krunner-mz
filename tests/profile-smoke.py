#!/usr/bin/env python3
"""Test the built binary using only isolated, synthetic appearance profiles."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
example = Path(__file__).resolve().parents[1] / "settings.example.json"

with tempfile.TemporaryDirectory(prefix="krunner-mz-test-") as tmp:
    work = Path(tmp)
    config = work / "config"
    runtime = work / "runtime"
    config.mkdir(mode=0o700)
    runtime.mkdir(mode=0o700)
    env = dict(os.environ, HOME=str(work), XDG_RUNTIME_DIR=str(runtime),
               XDG_CONFIG_HOME=str(config), XDG_CONFIG_DIRS=str(config),
               XDG_DATA_HOME=str(work / "data"), XDG_CACHE_HOME=str(work / "cache"),
               QT_QPA_PLATFORM="offscreen", QT_FORCE_STDERR_LOGGING="1")
    env.pop("DBUS_SESSION_BUS_ADDRESS", None)
    destination = work / "export.json"
    active = config / "krunner-mz" / "settings.json"

    def run(option, path, success=True):
        result = subprocess.run([str(binary), f"--{option}={path}"], env=env,
                                check=False, capture_output=True, text=True, timeout=15)
        assert (result.returncode == 0) == success, result.stderr

    # Prove migration/export copies only appearance, not other KDE settings.
    (config / "krunnerrc").write_text("[General]\nMzBackgroundOpacity=72\n"
                                    "MzPathFontSize=8\nUnrelatedSetting=synthetic-private-marker\n")
    run("export-settings", destination)
    legacy = json.loads(destination.read_text())
    assert legacy["backgroundOpacity"] == 72 and legacy["pathFont"]["sizePt"] == 8
    assert "synthetic-private-marker" not in destination.read_text()

    run("import-settings", example)
    assert stat.S_IMODE(active.stat().st_mode) == 0o600
    saved = active.read_bytes()
    run("export-settings", destination)
    assert json.loads(destination.read_bytes()) == json.loads(example.read_bytes())

    profile = json.loads(saved)
    invalid = work / "invalid.json"
    for candidate in ({**profile, "version": 2}, {**profile, "backgroundOpacity": 9},
                      {**profile, "glassEffect": "false"}, {**profile, "extra": True},
                      {**profile, "pathFont": {**profile["pathFont"], "family": "file:///fonts/font"}}):
        invalid.write_text(json.dumps(candidate))
        run("import-settings", invalid, success=False)
        assert active.read_bytes() == saved
    invalid.write_text(" " * 17000 + "{}")
    run("import-settings", invalid, success=False)
    assert active.read_bytes() == saved

print("PASS: appearance-only migration, round trip, permissions, and rejected imports")
