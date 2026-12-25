# First-time setup

Instructions for Claude Code. Work through these in order. Check before changing anything, and skip
steps that are already done.

**Ask Sun before** running `sudo`, editing his Neovim config, or replacing any existing file.

The project file was tested on Ubuntu 24.04 with .NET SDK 10 and stand-in DLLs, not the real game
files. The Neovim part has not been tested.

## 1. Check the machine

- `cat /etc/os-release`, `nvim --version`, `dotnet --list-sdks`
- Game files: `~/.local/share/Steam/steamapps/common/SpaceEngineers/Bin64/Sandbox.Common.dll`

If the game is elsewhere, update `Bin64` in `scripts.csproj`.

## 2. Install the .NET SDK

`sudo apt install dotnet-sdk-10.0`

If the package isn't available, his Pop!_OS release is probably too old for it. Use Microsoft's
current install instructions for Linux instead, and tell him what you're choosing.

## 3. Build

Run `dotnet build` in the repo root. The first run downloads the .NET Framework reference files.

- **Pass:** 0 errors.
- Then prove it reads the real API: copy `scripts/Hello.cs` to a temporary file with a different
  namespace, misspell `Echo`, confirm the build fails on that line, and delete the temporary file.
- If a referenced DLL is missing or a type isn't found, look in `Bin64` for the right DLL and fix
  the reference list. Don't work around it by removing `using` lines.

## 4. Neovim autocomplete

- `roslyn.nvim` needs Neovim 0.11 or newer. If his is older, tell him his options and stop here.
- `dotnet tool install -g roslyn-language-server --prerelease`
- Make sure `~/.dotnet/tools` is on PATH in the shell he uses.
- Find which plugin manager he uses, and show him the change before making it. For lazy.nvim:
  `{ "seblyng/roslyn.nvim", opts = {} }`
- Check the plugin's README for current requirements, since this may be out of date.
- `"+y` needs a clipboard tool: `wl-clipboard` on Wayland, `xclip` on X11.

**Pass:** Sun opens `scripts/Hello.cs`, types `Runtime.` inside `Main`, and sees suggestions such as
`UpdateFrequency`.

## 5. Hand over

Only Sun can do the last check: paste the inside of `Hello.cs` into a programmable block, click
Check Code, then Run. The world needs Experimental mode and in-game scripts turned on.

Finish by telling him, briefly: what you installed, which files outside this repo you changed and how
to undo that, and anything that didn't work. Then stop. Don't suggest next features.
