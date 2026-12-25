# Working in this repo

Sun's Space Engineers programmable block scripts. Linux (Pop!_OS), Neovim, no Visual Studio.

Read `docs/CONTEXT.md` before your first change. For first-time setup, follow `docs/SETUP.md`.

## Who does what

- **Sun writes the scripts.** Do not write, complete or rewrite anything in `scripts/`
  unless he asks for it in that message.
- **You handle the setup:** the .NET SDK, the project file, the Neovim language server, build errors
  caused by the environment.
- When he asks about a bug or the API, explain and point to the place to look. Give code only if he
  asks for code.
- Don't offer extra help at the end of an answer. He'll ask.

## Keep it small

- No new tools, scripts, helper libraries, doc generators, MDK2 or servers unless he asks.
- If something seems worth adding, say so in one line and leave it. The bar: he has hit the same
  annoyance twice.

## Technical facts

- Scripts must be C# 6. The project targets .NET Framework 4.8 to match the game.
- References come from the game's own DLLs in `SpaceEngineers/Bin64`. Never copy them into the repo.
- Each script is one file with its own `namespace`, so the `Program` classes don't clash.
- Only the text inside the `Program` braces goes into the game.
- The game's limits: 100,000 characters per script, no network or file access.
- `dotnet build` passing does not prove a script works. Only the game can. Never claim otherwise.
- Don't guess at the API. Check the DLLs or the references in `README.md`. If behavior is
  undocumented, say so.

## Git

- Don't push, publish or change the repo's visibility without asking.
