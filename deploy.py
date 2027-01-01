#!/usr/bin/env python3
"""Transpile the Python scripts, build, and copy every script into Space Engineers (Edit > Browse Scripts in game).

Run with no arguments. That runs `dotnet build`, which calls back with --transpile before compiling
and --copy after a clean build.
"""
import re, shutil, subprocess, sys, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GENERATED = ROOT / "AI-Gen/out"  # C# made from the .py files; wiped on every build
STEAM = Path.home() / ".local/share/Steam/steamapps"
SE_DATA = STEAM / "compatdata/244850/pfx/drive_c/users/steamuser/AppData/Roaming/SpaceEngineers"
ICON = STEAM / "common/SpaceEngineers/Content/Textures/GUI/Icons/IngameProgrammingIcon.png"


def body(source):
    # What goes in game: inside "class Program {", up to the last two "}" (class, then namespace).
    start = source.index("{", source.index("class Program")) + 1
    end = source.rindex("}", 0, source.rindex("}"))
    return textwrap.dedent(source[start:end]).strip()


def camel(name):
    parts = re.split(r"[-_ ]+", name)
    joined = "".join(p[:1].upper() + p[1:] for p in parts)
    return joined[:1].lower() + joined[1:]  # Hello -> hello, ship-door -> shipDoor


def python_scripts():
    return sorted(ROOT.glob("scripts/*.py")) + sorted(ROOT.glob("AI-Gen/*.py"))


def transpile():
    # One game folder per name: a duplicate would silently overwrite the other.
    names = [camel(s.stem) for s in sorted(ROOT.glob("scripts/*.cs")) + python_scripts()]
    clashes = sorted({n for n in names if names.count(n) > 1})
    if clashes:
        sys.exit(f"Same script name used twice: {', '.join(clashes)}")
    shutil.rmtree(GENERATED, ignore_errors=True)
    GENERATED.mkdir(parents=True)
    for script in python_scripts():
        command = [sys.executable, ROOT / "transpiler/pytose.py", script, "-o", GENERATED / f"{script.stem}.cs"]
        if subprocess.run(command).returncode:
            sys.exit(1)  # pytose has already printed the file, line and reason


def copy():
    if not SE_DATA.exists():
        sys.exit(f"Space Engineers data not found at {SE_DATA}. Start the game once first.")
    for script in sorted(ROOT.glob("scripts/*.cs")) + sorted(GENERATED.glob("*.cs")):
        target = SE_DATA / "IngameScripts/local" / camel(script.stem)
        target.mkdir(parents=True, exist_ok=True)
        # Same format the game saves: UTF-8 with BOM, \n line endings, no final newline.
        text = body(script.read_text())
        (target / "Script.cs").write_text(text, encoding="utf-8-sig", newline="\n")
        if not (target / "thumb.png").exists():
            shutil.copy(ICON, target / "thumb.png")
        print(f"deployed {script.name} -> {target.name}, {len(text):,} of 100,000 characters")


if __name__ == "__main__":
    if "--transpile" in sys.argv:
        transpile()
    elif "--copy" in sys.argv:
        copy()
    else:
        sys.exit(subprocess.run(["dotnet", "build"], cwd=ROOT).returncode)
