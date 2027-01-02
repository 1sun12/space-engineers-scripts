# Space Engineers scripts

Programmable block scripts, written in Neovim on Linux.

## Everyday use

1. Copy `scripts/Hello.cs`, rename it, and change its `namespace` to match.
2. Write the script inside the `Program` braces.
3. Run `python3 deploy.py` (or `dotnet build`). It turns `.py` scripts into C# with `transpiler/pytose.py`, checks for mistakes and, if there are none, copies every
   script (`scripts/` is hand-written, `AI-Gen/` is AI-generated) into the game as `IngameScripts/local/<camelCaseName>/Script.cs` (`Hello.cs` becomes `hello`).
4. In game: programmable block > Edit > Browse Scripts > pick it > OK > Check Code > OK > Run.

`python3 ci.py` does the same, but runs all tests first and deploys only when everything passes. `--check` tests without deploying.
It also stops when a script was changed in the game since the last deploy.

Git runs `ci.py --check` before every commit and stops the commit if it fails. `git commit --no-verify` skips it once.
Switch this on once per computer: `git config core.hooksPath hooks`

`deploy.py` overwrites a local script of the same name, so don't save edits made in game under that name.
Without the build: put the cursor on a line directly inside `Program` and press `"+yi{`, then paste in game.
Check Code has the final say, because the game blocks some C# that `dotnet build` allows.

## Ready-made scripts

- [Auto Miner](AI-Gen/docs/Auto-Miner.md): digs out a box, hauls the ore home, refuels. With a base screen that gives orders.
- [Bodyguard](AI-Gen/docs/Bodyguard.md): follows a ship and attacks enemies near it.
- [SEOS](AI-Gen/docs/SEOS.md): a Linux-like terminal for a grid, on any number of LCDs.

Parts to reuse are in `AI-Gen/lib/`, each explained at its top: `from lib.pathfinder import Pathfinder` pastes that file in.
`python3 AI-Gen/tests/test_scripts.py` flies the first two in a simulated world, `test_seos_units.py` and `test_seos.py` next to it test SEOS, `test_print.py` its 3D printer.
`AI-Gen/tools/blueprint.py` lists the parts of a saved blueprint and the ore they take.

## API reference

- https://malforge.github.io/spaceengineers/pbapi
- https://keensoftwarehouse.github.io/SpaceEngineersModAPI/api/Sandbox.ModAPI.Ingame.html
