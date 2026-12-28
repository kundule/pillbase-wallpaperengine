# pillbase-wallpaperengine

Wallpaper Engine scenes on Linux, patched so that more of them work.

This is [linux-wallpaperengine](https://github.com/Almamu/linux-wallpaperengine) by Almamu, plus the patches
[Pillbase](https://github.com/kundule/pillbase) uses, as a package for Arch-based systems (x86-64). You need a copy of
[Wallpaper Engine](https://store.steampowered.com/app/431960/) on Steam: this project contains none of its files.

## What the patches add

**Wallpapers that move and react**
- Animated puppets: characters and clouds move instead of standing still
- Scene scripts: timers, saved positions, layers made by scripts, clickable players, audio visualisers
- Keyframe animations, and fixes for rain, snow and other particles, shaders and text

**Sound**
- Music choices, playlists and a volume for each sound
- Players inside a wallpaper go on to the next song or repeat it, and show the cover and title of what you play

**Options for every scene**
- Zoom, position, mirror and colour correction, and Wallpaper Engine presets
- Pause per monitor, for wallpapers you can't see

**Lighter and safer**
- Buffers are made only when a layer needs them, and finished shader text and sounds are freed
- A wallpaper's scripts have limits on time and memory, and a damaged file no longer takes the engine down

Measured on one PC with one large scene (the older scene version of a Persona 5 wallpaper):

| | Before | After |
|---|---|---|
| First picture | 11.3 s | 2.7 s |
| Graphics memory | 5.1 GB | 1.0 GB |
| Memory, with sound | 987 MB | 438 MB |

These compare earlier and later versions of this package at the time of each change. Smaller scenes gain less.

## Install

Pillbase installs it for you: **Settings > Wallpaper > Live > Install**.

By hand, download the package from the [latest release](https://github.com/kundule/pillbase-wallpaperengine/releases/latest)
and run `sudo pacman -U` on it. Or build it yourself, which takes a while:

```sh
git clone https://github.com/kundule/pillbase-wallpaperengine
cd pillbase-wallpaperengine
makepkg -si
```

The package is called `linux-wallpaperengine-ricelin`, so that an update never swaps it for the unpatched one.

## Known gaps

- Blur on text isn't supported, and puppets in the newest file format (MDLV 21 and later) don't move.
- The pointer position is off in scenes that are zoomed or mirrored.
- Widgets that need a companion program on Windows stay empty.
- A script stuck inside one built-in call can still freeze its wallpaper until the engine is closed.
- Web wallpapers run in an older built-in browser with some of its protections off. Only use ones from authors you trust.

## What's here

| | |
|---|---|
| `sound-layers.patch` | all the patches in one file, against upstream commit `a0ddce58` |
| `scene-patches/` | fixes for single wallpapers, by Workshop id |
| `make-prebuilt.sh` | builds the package for a release |
| `tools/` | picture comparison and the broken or hostile wallpapers used for testing |
| `HANDOFF.md`, `PUPPET-NOTES.md` | the running development log, written as working notes |

## Credits and licence

- [linux-wallpaperengine](https://github.com/Almamu/linux-wallpaperengine) by Almamu (Alexis Maiquez) and contributors:
  the engine. This repo holds only a package recipe and patches for it.
- The puppet file format was worked out with the help of
  [open-wallpaper-engine](https://github.com/waywallen/open-wallpaper-engine) by waywallen.
- The ready-built packages also contain [CEF](https://github.com/chromiumembedded/cef) and Chromium (BSD-3-Clause and
  others), [QuickJS-ng](https://github.com/quickjs-ng/quickjs) (MIT),
  [KISS FFT](https://github.com/mborgerding/kissfft) (BSD-3-Clause),
  [glslang](https://github.com/KhronosGroup/glslang) and [SPIRV-Cross](https://github.com/KhronosGroup/SPIRV-Cross) in
  Almamu's versions, [nlohmann/json](https://github.com/nlohmann/json) (MIT),
  [argparse](https://github.com/p-ranav/argparse) (MIT), [MimeTypes](https://github.com/lasselukkari/MimeTypes) (MIT)
  and [stb](https://github.com/nothings/stb) (MIT or public domain).

Copyright Almamu and contributors. Pillbase patches: Copyright (c) 2026 kundule. Licensed under GPL-3.0-only, like the
engine: see [LICENSE](LICENSE). Not affiliated with Wallpaper Engine or Valve.
