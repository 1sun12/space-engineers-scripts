#!/usr/bin/env python3
"""Copy every scripts/*.cs into Space Engineers' local scripts (Edit > Browse Scripts in game)."""
import re, shutil, sys, textwrap
from pathlib import Path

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


if not SE_DATA.exists():
    sys.exit(f"Space Engineers data not found at {SE_DATA}. Start the game once first.")

for script in sorted(Path(__file__).parent.glob("scripts/*.cs")):
    target = SE_DATA / "IngameScripts/local" / camel(script.stem)
    target.mkdir(parents=True, exist_ok=True)
    # Same format the game saves: UTF-8 with BOM, \n line endings, no final newline.
    (target / "Script.cs").write_text(body(script.read_text()), encoding="utf-8-sig", newline="\n")
    if not (target / "thumb.png").exists():
        shutil.copy(ICON, target / "thumb.png")
    print(f"deployed {script.name} -> {target.name}")
