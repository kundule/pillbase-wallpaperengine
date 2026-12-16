# pillbase-wallpaperengine

Arch package of [Almamu/linux-wallpaperengine](https://github.com/Almamu/linux-wallpaperengine) with the
patches [Pillbase](https://github.com/kundule/pillbase) uses (all in `sound-layers.patch`):

- scene scripts: timers, localStorage, createLayer / sortLayer / destroyLayer, getEffect, registerAudioBuffers,
  media and cursor events, user properties and Wallpaper Engine presets
- MDL puppets (skinned characters), keyframe animations, text layers, particle and shader fixes
- sound layers and music options, colour correction, zoom / pan / mirror
- scene patches (`scene-patches/<workshop id>.json`) for wallpaper-specific fixes
- startup: shader rewrites without std::regex plus a GLSL translation cache (Persona 5: 11 s to 3 s)

Build: `makepkg -si`. The Pillbase installer does this for you. `HANDOFF.md` is the running development
log, `tools/` holds the screenshot and regression helpers used while patching.

The upstream engine is GPL-3.0; this patch is under the same licence.
