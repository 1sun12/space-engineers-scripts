# Space Engineers scripts

Programmable block scripts, written in Neovim on Linux.

## Everyday use

1. Copy `scripts/Hello.cs`, rename it, and change its `namespace` to match.
2. Write the script inside the `Program` braces.
3. Run `dotnet build`. It checks for mistakes and, if there are none, `deploy.py` copies every
   script into the game as `IngameScripts/local/<camelCaseName>/Script.cs` (`Hello.cs` becomes `hello`).
4. In game: programmable block > Edit > Browse Scripts > pick it > OK > Check Code > OK > Run.

`deploy.py` overwrites a local script of the same name, so don't save edits made in game under that name.
Without the build: put the cursor on a line directly inside `Program` and press `"+yi{`, then paste in game.
Check Code has the final say, because the game blocks some C# that `dotnet build` allows.

## API reference

- https://malforge.github.io/spaceengineers/pbapi
- https://keensoftwarehouse.github.io/SpaceEngineersModAPI/api/Sandbox.ModAPI.Ingame.html
