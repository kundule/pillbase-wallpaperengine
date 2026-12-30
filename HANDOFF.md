# Handoff: Ricelin live wallpaper + patched linux-wallpaperengine

Written 2026-12-13, updated 2026-12-15 (through round 21). To continue in a new chat: Paste this file (or point Claude at it):
`~/Ricelin/pkgs/linux-wallpaperengine-git/HANDOFF.md`

## START HERE (2026-12-30, round 34: scripts on sounds, sound per screen, pkgrel 34)
- Persona 4 Revival (3740696461) played its six songs at once, Samurai (2311315748) its four: every song starts by itself and a script on
  its VOLUME stops the ones not picked. CSound was no ScriptableObject, so that script never ran. It is one now and registers "volume"
  (only that: sounds have no place in the scene); thisLayer in such a script is the ISoundLayer (instantiateSoundLayer).
  * Nothing is heard before a sound's first tick (), or before its volume script ran once (CSound::m_ready).
  * layer.volume = x changes the scene's own value; the gain follows it, keyframes too, kept within 0..8.
  * "random" for the music picks again after each song here as well (reroll in CSound::tick).
- --sound-hold-file: names outputs whose sound is held (format of --pause-file). Songs stand still and go on from the same spot
  (CSound::applyPause), videos and web pages are muted. --sound-status-dir: a file per output, 1 while its wallpaper has something
  to play, held or not; gone after a clean exit. Web pages always say 0 (CEF doesn't tell). The pill decides who is heard.
- --silent mutes web pages too now; it did nothing for them. Their stream is called "Chromium" in PipeWire, binary linux-wallpaperengine.
- Checked by comparing recorded sound with the songs: every choice of Persona 4, two of Samurai, hold and resume, held from the start;
  Persona 3, Sonic, The Last of Us and Skyrim as loud as in pkgrel 33 over time. Cases snd_pick and snd_volume_hostile.

## Round 33 (2026-12-30): limits, web wallpapers and the home network, pkgrel 33
- Loops inside one QuickJS call (rounds 29, 30: open) are stopped now: 'x'.repeat(1e8), new Array(1e9).includes (), sort, replaceAll,
  JSON.parse, Proxy and so on. The time limits are as before (5 s to load, 2 s per frame), the wallpaper goes on.
  * QuickJS asks "stop?" only on every 10000th check, and many native loops never checked. They check now, and
    JS_RequestInterrupt makes the next check a real one: ScriptEngine calls it from a CPU time timer, every 100 ms while
    scripts run (SIGRTMAX-2, only the main thread; short scripts never get the signal).
  * Freeing many WeakRefs and sorting long runs of accents (normalize) took forever where nothing can stop them: faster code.
- Video memory has one limit per engine process, all its screens together (Render/VideoMemory): 3/4 of the card's own memory, at least
  3 GB, at most 4 GB (more is left for games). LWE_VIDEO_MEMORY_MB=<MB> overrides it. A framebuffer that doesn't fit stays transparent, a texture that doesn't fit
  leaves its layer out, a text too; the log says "Out of video memory for wallpapers" (20 times at most). The buffer
  a wallpaper itself is drawn in is counted but never refused. Not counted: web pages, video decoding, album covers, meshes.
  Measured at 2560x1440: 7 to 600 MB for the library, 843 MB for the old Persona 5 scene, 1.8 GB for that on three screens.
  Screens with different engine settings are separate processes, each with its own limit.
- sound-layers.patch CHANGES THE QUICKJS SUBMODULE now. Patch regen: cd dev && git add -N <new files> && git diff --submodule=diff --
  src/WallpaperEngine CMakeLists.txt CMakeModules src/External/quickjs > ../sound-layers.patch. The PKGBUILD updates submodules with
  --force, or a second makepkg would patch quickjs twice. When upstream moves quickjs, these changes have to move along.
- Checked: check.sh 82 of 82 and CASES=files.py check.sh 109 of 109, release and ASan. Pictures of 31 library wallpapers: no difference beyond moving parts. Of the 29 x_native_* cases pkgrel 32 fails 28.
- Found in review: a symbol as WeakMap key whose value holds the last WeakRef or registry for it. Upstream QuickJS aborts or uses
  freed memory there (reset_weak_ref); frees wait until the list is walked now. Case x_weak_symbol.

### Web wallpapers: every road to the home network
- Pkgrel 32 let no request through and nothing could be read, but connections were opened to this computer, the home network
  and Tailscale: wss:// from the wallpaper; ws:// and wss:// from any page it loads from the internet (no policy of ours there);
  preconnect; shared and service workers (their http never passes BrowserClient); public names for local addresses. Chromium's
  local network check only acts once connected. An open port made fetch hang and a closed one fail at once: a port scan.
  WebRTC sent STUN packets, UDP and TCP, to any local address. WebTransport was stopped before its first packet.
- NetworkGuard: connect, sendto and sendmsg, which libcef finds in our library before libc. Only on in Chromium's network
  process (--utility-sub-type=network.mojom.NetworkService). Private addresses (RequestPolicy's list) are refused like a closed
  port. Allowed: UDP to port 53 (name servers), and the proxy in http_proxy, https_proxy, all_proxy.
- If a newer CEF renames that process, moves it into the main one or links libc in another way, the guard does nothing
  and netcheck.sh fails. ALWAYS run it after a CEF update, and on the finished package.
- Not covered: a proxy on this computer or the home network set only in KDE's or GNOME's settings no longer works for web
  wallpapers; devices at home with a public IPv6 address count as the internet, as before.
- Check: check.sh runs netcheck.sh too (10 kinds of page and worker, 11 local addresses; the verdict is what the server saw).
  network-guard-test.cpp for the guard alone. Pkgrel 32: 88 lines REACHED; now none, public http, https, ws, wss still work.

## Previous START HERE (2026-12-28, round 32: web wallpapers and covers, pkgrel 32)
Source: ~/Ricelin/break-it-2026-12-27/engine.md, the web and MPRIS findings.
- Chromium 135 -> 156 (CEF 156.0.35). 156 is an extended stable branch, it gets security fixes for longer. MOVE IT UP
  REGULARLY: CEF_VERSION + CEF_KNOWN_SHA1 in CMakeLists.txt, https://cef-builds.spotifycdn.com/index.json. Newer releases
  are .tar.xz (DownloadCEF.cmake).
- Web security is on again, sites are isolated. BrowserClient asks RequestPolicy for every page, frame, file and
  redirect: own files and the internet yes; this computer, home network, Tailscale, file:// and other schemes no.
  Web sockets don't pass there: the wallpaper's files carry a Content-Security-Policy without ws:. A public name that
  points at a local address is stopped by Chromium's own local network check. No popups.
- http:// services still work (--allow-running-insecure-content). A site that doesn't allow other sites (CORS) can no
  longer be read, a wallpaper that needs a program on this computer or plain ws:// doesn't work either.
- Files with spaces or accents in their name load now (they never did).
- Covers: only a regular file that is a picture, at most 20 MB and 8192 px a side; %20 in file:// is understood.
- MPRIS messages are read by their real type: any program on the session bus could crash the engine before.
- Check: S=<empty folder> tools/offscreen/web/check.sh <engine folder>. Package tested unpacked: web check and 8 starts pass;
  hostile suites 157 of 159 (x_native_* as before). Load beside 31 (hidden screen, 30 fps): web Persona 5 34% of a core and 547 MB, was 25% and
  451 MB. CEF no longer ships libEGL/libGLESv2, they are inside libcef.
- pkgs/linux-wallpaperengine-git/dev was STALE (round 28) when this round began; the true source was fixes-2026-12-27/engine/dev.
  This round's source is engine-web-2026-12-28/dev, and sound-layers.patch is always right.
- Patch regen now includes CMakeModules: cd dev && git diff -- src/WallpaperEngine CMakeLists.txt CMakeModules > ../sound-layers.patch

## Previous START HERE (2026-12-28, pkgrel 31: same engine as 30, licences added)
- package () installs the licences of the engine, CEF, Chromium and the bundled libraries to /usr/share/licenses/. When upstream
  adds a library to src/External, add its licence there. No change to the engine itself.

## Previous START HERE (2026-12-28, round 30: broken files, songs that end, pkgrel 30 INSTALLED, next song + loop confirmed by the user)
Source: ~/Ricelin/break-it-2026-12-27/engine.md, all parser, particle, text and shader findings. Web wallpapers (web security off,
old Chromium) and the MPRIS cover art path are still open.
- Songs: a sound with playbackmode single stayed isPlaying () after its end, so Persona 5's and Sonic's players never went on to the
  next song or repeated one. CSound::tick stops and rewinds it now. While nothing is drawn, CScene::tickPaused runs the scripts
  once when such a sound ends. Looped and playlist sounds work as before.
- One layer that can't be read or built is left out (WallpaperParser::parseObjects, CScene::dispatchObjectType); before, it ended the wallpaper.
  A field of the wrong type counts as missing (JSON.h optional), a bad property is skipped.
- BinaryReader throws at the end of a file, lengths are checked against remaining () before making room.
- Textures: no images, mipmaps or frames, and data too short for the size, are refused. Rows are read unpadded (RG88 with odd width).
- Circles of parents or dependencies end; failed layers are not tried again (m_createdObjects). JSON deeper than 200: parseUntrusted.
- Limits: 250000 particles, 200000 rope segments, 500 includes per shader, 32768 bytes of text, text drawn at most 4096 px per em
  into 64 M pixels. Largest real values: 100000 particles, 2048 segments, depth 13, 864 characters.
- Also found on the way: puppet blocks that end before they start (endless loop), particles without a texture (crash), 1 bit
  bitmap fonts, shader parameters without a default.
- Checked: check.sh (55 script cases) and CASES=files.py check.sh (104 file cases), release and ASan; only x_native_* fail, as in round 29.
  803 real textures: same result as pkgrel 29. 25 real scenes: same messages, pictures differ no more than 29 does from itself.
- wallpaper.sh stops every engine named linux-wallpaperengine when the desktop's wallpaper changes: tests run it under another name.
- Open: stop () pauses, it does not rewind: a song skipped halfway goes on from there when it comes round again. Loops
  inside one QuickJS call (round 29). Many layers with huge framebuffers can still fill the video memory.

## Previous START HERE (2026-12-27, round 29: script security, pkgrel 29 INSTALLED)
Source: ~/Ricelin/break-it-2026-12-27/engine.md findings C1, C2, C3 and H1-H4. Parser, shader and web findings are open.
- C1: every scene, layer, vector, sound, input and script property function checks the class of `this` and of its
  arguments (JS_GetOpaque2) and throws a TypeError. Layers hold a handle that empties when the layer is deleted. Sound
  objects have a class id per scene: before, with two scenes in one process, another object could pass as a sound.
- C2/C3: scripts are shared_ptr (LoadedModule); tick and the event loops walk a snapshot. ~ScriptableObject calls
  ScriptEngine::forgetObject, so a layer whose setup () fails takes its scripts with it.
- Limits (ScriptLimits in ScriptEngine.h, CScene.h, VectorAdapter): 5 s CPU for one script to load/start, 2 s CPU for
  all scripts of a frame, 3 overruns stop all scripts of the scene, 256 MB, 1 MB stack, 1000 created layers at a time
  (5000 built, + 1 per second), 200000 vectors, 5 MB localStorage. Persona 5: 16-20 ms load, 20 ms frame, 9 MB.
  LWE_DEBUG_SCRIPT=1 prints what a scene used when the engine closes.
- SIGTERM/SIGINT: if the engine has not closed after 5 s, SIGALRM ends it (exit 142).
- A script returning a value that does not fit its property is logged and stopped; before, it ended the wallpaper.
- Open: a loop inside one built-in QuickJS call ('x'.repeat, indexOf on a huge length) never reaches the time check, so
  the picture freezes until SIGTERM. Needs a change in the quickjs submodule. localStorage limits size, not write rate.
- Two scenes in one process checked on two hidden screens (x_sound_this): old code crashes, new one refuses every call.
- Check: S=<empty folder> tools/offscreen/scripts/check.sh <engine folder>. x_native_len and x_native_repeat fail (above).

## Previous START HERE (2026-12-27, round 28: shader text freed, sounds read from disk, web start crash fixed, pkgrel 28 INSTALLED and user-confirmed)
- Shader source text is freed once a pass is translated (Shader::releaseSource in CPass::setupShaders); parameters,
  combos and default textures stay. Nothing read the text later.
- Sounds in a package are read from the disk as they play: AssetLocator::stream -> PackageAdapter::stream ->
  FileSectionStream (own file handle + pread per stream, so thread-safe). Falls back to memory when no handle is free
  or the package on disk is not the one that was opened (Steam replaced it). One handle per sound: Persona 5 has 96 open.
- Sound reader threads sleep 50 ms (250 ms while paused) instead of 10, and are woken by play/rearm/stop.
- A playlist could repeat a track across a reshuffle: shuffleOrder read past the end of m_order. Fixed.
- Web wallpapers dying at START: cause found and fixed. The browser helpers run our whole constructor before CEF;
  DBusMediaSource there started its cover download thread when a player had an http cover not cached yet, and
  Chromium's zygote must be single-threaded. Helpers (--type=...) now get NoMediaSource. With a fake player and a slow
  cover: old 0 of 12 starts worked, new 12 of 12. Without a player both 24 of 24.
- Persona 5 (old scene), RAM: sound on 987 -> 438 MB, silent 618 -> 390 MB; thread wakeups 7011 -> 1415/s.
  Persona 3: 378 -> 266 MB, wakeups 3567 -> 445/s. VRAM unchanged. 13 library scenes: same error counts and pictures.
- Testing off-screen works: kwin_wayland --virtual (output Virtual-0) in bwrap + dbus-run-session, sound to a file with
  SDL_AUDIODRIVER=disk. Web wallpapers need --xwayland there. Scripts: tools/offscreen/.
- Not tested: two screens in one process, the laptop, real speakers.

## Previous START HERE (2026-12-27, round 27: layer buffers on first use, web wallpapers close cleanly, pkgrel 27)
- CFBO makes its framebuffer + texture the first time it is drawn to or read (createStorage, restores GL state); the
  unnamed stand-in image is 1x1. Old Persona 5 scene 5109 -> 998 MB, 1095 MB peak over a whole sped-up day, 1310 MB
  night + rain; Black just Black 1435 -> 643. 24 scenes: same error counts, none uses more.
- CWeb deleted the render handler CEF still held, and CEF shut down before the wallpaper: crash on every exit. Now
  detach, CloseBrowser, pump until OnBeforeClose (2 s at most), then CefShutdown (clearWallpapers).
- Web wallpapers now and then died at START (zygote ImmediateCrash, then "unusable GPU process"): see round 28.
- Next, from ~/Ricelin/persona5-memory-review-2026-12-27.md: shader text (220 MB RAM), sounds on demand (325 MB RAM).

## Previous START HERE (2026-12-27, round 26: seven fixes from the review, pkgrel 26 INSTALLED)
Source: ~/Ricelin/wallpaperengine-review-2026-12-27.md findings 1, 2, 3, 4, 5, 8, 9.
- Sound playlists go on while an output is paused (CWallpaper::tickPaused, CScene::tickSounds).
- Media player: asked every 2 s instead of every frame; in between the position runs on from the clock at 4 Hz
  (DBusMediaSource::advancePosition). Calls time out after 250 ms, was ~25 s. No exit when the bus drops us.
- TextureCache is keyed by wallpaper path + name (AssetLocator::getSource): before, two wallpapers in one process
  with a texture of the same name shared the first one loaded. Same wallpaper on two screens still shares.
- Puppet: MDAT blocks are skipped, so the animations after them load.
- EGL config without 4x MSAA: ~60 MB VRAM less per 1440p output.
- destroyLayer on a sound frees its streams and threads (CSound::release).
- Tested old vs new: 25 scenes same picture and error counts; each fix has its own before/after test.
  To capture engine audio use SDL_AUDIODRIVER=disk + SDL_DISKAUDIOFILE; PULSE_SINK is ignored.
- Persona 5 measured at 5.1 GB VRAM on one screen. Next: create layer buffers on first use
  (~/Ricelin/persona5-memory-review-2026-12-27.md, prototype patch beside it: 5.1 -> 1.1 GB).
- Steam replaced Persona 5 with a web version on 2026-12-27; the old scene is in ~/Ricelin/persona5-old-scene.
- make-prebuilt.sh builds the package for the GitHub release (generic processor, nothing of this PC inside).
- cmake is needed to build and had been removed by an orphan cleanup.

## Previous START HERE (2026-12-18, round 25: per-output pause, pkgrel 25 INSTALLED, end-to-end test passed)
- Why: user saw ~40% GPU "utilisation" for a simple scene. Measured with hwmon power1_average (gpu_busy_percent is
  inflated at low clocks): idle desktop 22 W, live wallpaper 2 engines @30 fps 37 W, @20 fps 31 W, one process for
  both screens @20 fps 32 W. The cost is GPU wakeups, not drawing. So: fewer frames, or none when nobody sees them.
- Engine (pkgrel 25):
  - --pause-file <path>: outputs listed (one per line, * = all) pause; re-read on inode/size/mtime change
    (WallpaperApplication::readPauseFile/updatePausedOutputs). An output only pauses after 3 s of frames.
  - Fullscreen pause is per output now: FullScreenDetector::fullscreenOutputs (); the Wayland detector binds
    wl_output v4 for names BEFORE the toplevel manager, tracks output_enter/leave; unknown output -> "*".
  - Paused Wayland viewports drop their frame callback and request none (OutputViewport::paused, needsKick);
    a resumed one is rendered by hand once. GLFW loop skips paused viewports.
  - Event loop: wl_display_dispatch replaced by WaylandOpenGLDriver::waitAndDispatch (poll, 250 ms max), and the
    all-paused branch calls VideoDriver::idle (250) (was usleep(250) = 250 us + a roundtrip each: CPU spin during
    fullscreen games, and no event reading while paused).
  - Tested (dev + pkg/): file pause per output, *, removal, resume at same rate; fullscreen on DP-1 pauses only DP-1;
    P5 + 2787880248 screenshots identical to pkgrel 24 (same error counts).
- Shell (Ricelin, not committed): wallpaper.sh groups outputs with identical flags into one process, per-wallpaper
  fps (items[path].fps), adds --pause-file $XDG_RUNTIME_DIR/ricelin-wallpaper-paused when the installed lib has the
  string. Pill Singletons/WallCover.qml writes that file (monitors >= 90% covered by visible windows; toggle
  "Pause when covered" in Live > Performance, WallEngine pauseCovered). Qt V4 has no Array.flatMap.
- Next: user installs pkgrel 25, then `wallpaper.sh media` respawns with --pause-file; check end to end.

## Previous START HERE (2026-12-16, round 24: startup speed, pkgrel 24 INSTALLED and user-confirmed)
- Persona 5 (2955378002) took ~11 s to its first frame. Sampled with eu-stack (launch through a tiny python
  prctl(PR_SET_PTRACER_ANY) wrapper, ptrace_scope is 1): ~half the time was std::regex in
  ShaderUnit::applyLinkedVaryingCompatibility / applyFragmentTexCoordCompatibility (upstream code, run on every
  unit of every pass), ~a third glslang + SPIRV-Cross.
- Fix 1: both rewrites are plain string scanners now (ShaderUnit.cpp anonymous namespace). Checked byte-identical
  against the old regex output on 16 scenes (temporary LWE_VERIFY_SHADER_COMPAT mode, since removed); user said
  that was enough.
- Fix 2: GLSLContext::toGlsl caches translations in memory (P5 has only 48 unique programs) and on disk in
  $XDG_CACHE_HOME/linux-wallpaperengine/glsl/ (key = 2 hashes of both sources + build time; LWE_NO_SHADER_CACHE=1
  turns it off). The uncached path is GLSLContext::translate.
- Result: P5 first frame 11.3 s -> 2.7 s (cold or warm cache, same). 5 s in, old vs new RMSE 0.018 (animation).
  A 1-frame shot looks darker on the new build: that is the P5 "Gameplay Black fade" intro, not a bug.
- Also: build/ needed `cmake .` after a system SDL2 update (stale libSDL2 path in link.txt).
- Shell side, same day (~/.config/quickshell/pill, not committed): Weather "Town" takes a town, coordinates or a
  Google Maps / OSM link (short links resolved by curl; pin !3d!4d wins over @view), "Open Google Maps" button,
  reverse name from Nominatim. Live tab: a scene's weather combo (P5 Sunny/Cloudy/Rainy/Snowy) has
  "Live, from your forecast" (WallEngine.weatherMap/setLive/syncLive, items[path].live in wallpaper-engine.json;
  a change of weather kind respawns the scene once). P5 itself never reads location: its weather is a manual combo.

## START HERE (2026-12-15 late, round 23: pkgrel 23 INSTALLED and user-confirmed, web works too)
- Workshop item 3854448174 "Drunken Goddess" (Femme dancer): only the comic background showed. Fixed in dev/
  (build/output), verified by screenshot on HDMI-A-2: the dancer renders, no script errors.
  - engine.registerAsset (path) -> returns path (builtins.js). Its absence killed the Director script (obj 138) at load.
  - effect.setMaterialProperty / getMaterialProperty (builtins.js __effectGetter + layerEffects "constants";
    CImage registers pass constants of effects that scripts name with getEffect ('x')).
  - createLayer (config, index) inserts at index; createLayer accepts sound configs {sound:[..], playbackmode,
    startsilent, volume}; getLayerIndex accepts a layer name.
  - destroyed runtime image layers are reused by createLayer of the same model (CScene m_destroyedRuntimeLayers).
  - DBus spam fix: DBusMediaSource forgets a player that stops answering, re-detects every 5 s (log had 6900 lines).
  - CTexture frees the CPU copy of mipmap data after GPU upload (all wallpapers). RSS on 3854448174 grew
    ~150 MB/min before (each 4056x4080 clip kept CPU + GPU copies; TextureCache never frees). Result of the
    re-measure after this change: FLAT at ~197 MB over 3 min (was 357 -> 992 MB).
- DONE: regression on a varied pool (user: no need for the whole library, pick a varied set). scratch/r23lib,
  13 scenes incl. Sonic, P3R, TLOU2, Samurai, MK1, 3854448174: same error counts old vs new, RMSE <= 0.055
  (animation only); 1968857845 gives no screenshot on BOTH builds (pre-existing). 3854448174 new has fewer errors.
- DONE: music option (--set-property music=bgm010, sound layers via createLayer): user heard it play.
- DONE: sound-layers.patch regenerated (r22 copy in scratch/sound-layers.r22.patch), pkgrel 23, makepkg.
  pkgrel 23 BUILT 2026-12-15, user installs with sudo pacman -U. Packaged exe renders 3854448174; NEEDED has
  libcef (31) before libc (35). User installed it: "works perfectly", and a web wallpaper they tested works.
- If memory still climbs: TextureCache never evicts; this scene has 45 clips x ~22 MB DXT5 on the GPU.

## Previous START HERE (2026-12-15 end of session, round 22: pkgrel 22 INSTALLED by the user)
- Round 22 = web wallpapers fixed (`LINKER:--no-as-needed` on the exe; see the FIXED note in round 21 below).
  User confirmed: web works on DP-1. Weather widget 3343374776: CPU/RAM stay "LOADING..." (it wants a
  companion stats feeder, nothing on Linux sends it) and its background is a user custom image, unset = black.
- Steam Workshop project is DONE for now and user-tested: helper ~/Ricelin/pkgs/ricelin-steam (0.2.0
  installed, NOTES.md), Workshop tab, and Pick tab library actions (right-click -> Manage panel). All shell
  work is committed in ~/.config/quickshell/pill as 6079f97 on master (local repo, no remote; the user's
  checkpoint style). Commit there only when the user asks; roll back with git checkout/revert.
- Hyprland now uses a LUA config: `hyprctl dispatch closewindow ...` fails silently. Close a window with
  `hyprctl dispatch 'hl.dsp.window.close({ window = "address:0x..." })'`, focus with hl.dsp.focus({...}).
  Settings IPC names are camelCase (`qs -c pill ipc call pill wallPick ""`, `... workshop ""`). Screenshots of
  the settings window need it focused/on top, or grim captures whatever is in front.
- Local git repos (no remotes, master, commit only when the user asks): this folder (tracks PKGBUILD,
  sound-layers.patch, notes, tools, scene-patches; dev/ build/ src/ etc. ignored, so after engine work regenerate
  the patch BEFORE committing) and ~/Ricelin/pkgs/ricelin-steam (d6ecdee, helper/target ignored).
- Kept packages: pkgrel 21 + 22 only (1-20 deleted at the user's tidy-up).
- Still open (all low priority / parked): text-layer blur effects (user skipped), cursor remap for
  zoom/mirror, fog presets, possible Workshop polish (update badges, retry, removed-from-Steam items).

## Previous START HERE (2026-12-15, round 21: pkgrel 21 BUILT, user installs with sudo pacman -U)
**Round 21 = pkgrel 21: leftovers pass.**
- **layer.alignment is script-writable** (CImage::m_alignment, getAlignment (); read every frame by
  updateScenePosition). TLOU2's Direction combo now works. NOTE: the user's saved TLOU2 value is "top", so bars now
  hang DOWN from their line (before they were centred because the write was ignored). Verified centre/top/bottom
  by screenshots with a fake-audio scene patch (XDG_CONFIG_HOME override, see "Testing tricks" below).
  parallaxDepth was already registered on images: it was never a gap.
- **layer.getEffect (name | index) / getEffectCount ()** (builtins.js __effectGetter, native __layerEffects).
  effect.visible maps onto the layer property effect_<id>_visible. Names match case-insensitively on the scene
  name, the effect file's name (a key like ui_editor_effect_blur_title) and its title ("blur")
  (ImageEffect::scriptNames ()). DynamicValue::setScriptSource records literal getEffect ('x') names (any other
  argument = all effects); CImage then builds and tracks those effects even while hidden, so toggling them
  works. Verified on TLOU2 layer 13: hiding blur gives sharp, enabling a hidden blur gives blurred.
  The only library user, P5 Tokyo's volume slider (getEffect ('NotHover')), names an effect that does not exist:
  author bug, throws in WE too.
- **Puppet FBO corner clipping: measured, closed.** All P5 puppets (all 4 weathers, 50 s) overflow their FBO by a
  constant 3-6 px (meshes are slightly larger than the image even at rest; sleigh root rotation adds ~1 px).
  Those are transparent edges: not worth resizing FBOs (would shift effect UVs).
- Regression (tools/regress-all.sh, 22 scenes old vs new): no new errors, diffs are animation only.

**FIXED in pkgrel 22 (2026-12-15): web wallpapers crashed on the PACKAGED engine.** CMakeLists now has
`target_link_options (linux-wallpaperengine PRIVATE "LINKER:--no-as-needed")`; packaged exe NEEDED lists libcef before
libc; 3343374776 renders from pkg/, P3 Reload scene still fine. History below.
- Symptom: any web item (e.g. 3343374776) -> SIGTRAP in CefInitialize, log line "close symbol missing" (a
  libcef.so string). Scenes/videos are fine (they never start CEF). The dev build (build/output) renders web fine.
- Cause: makepkg LDFLAGS `-Wl,--as-needed` trims the executable's NEEDED to engine-lib, libstdc++, libgcc_s,
  libc, so libc loads BEFORE libcef. Chromium wraps close() and finds the real one with dlsym(RTLD_NEXT,"close")
  from libcef: nothing after libcef defines it -> CHECK. Dev exe lists libcef.so before libc.so.6.
  Bisected on a scratch copy of /opt: stripping and the chrome-sandbox mode are NOT it; the dev engine binary+lib
  with the installed (stripped) CEF libs works; the unstripped package build fails.
- Fix to try: dev/CMakeLists.txt after `add_executable(linux-wallpaperengine` (~line 689):
  `target_link_options (linux-wallpaperengine PRIVATE "LINKER:--no-as-needed")` (or link libcef.so to the
  executable directly), regen sound-layers.patch, bump pkgrel 22, check `readelf -d` NEEDED order on the
  package's /opt binary (libcef before libc), then shot.sh 3343374776 with the packaged binary.

**Leftovers still open:**
1. Text blur effects unsupported (CText has no effect passes). Medium job.
2. Cursor/parallax input not remapped for zoom/mirror (low priority per user).
3. Fog presets heavy/fast (Clementine 1540809373, MK1): parked, needs the user's idea of per-wallpaper control.
4. MDLV>=21 puppets: none in the library, skip unless one shows up.
Then: Steam workshop project (see steam-workshop-plan memory; ask the user for the Linux GUI project they know).

**Testing tricks (round 21):** scene patches are read from $XDG_CONFIG_HOME/linux-wallpaperengine/patches first, so
`XDG_CONFIG_HOME=<scratch dir> tools/shot.sh ...` tests a patched scene without touching the user's config. A patch
can replace a script (e.g. swap `audioData.average[i]` for a sine) to test audio visualisers with no music.
HDMI-A-2 (portrait 1440x2560) is a safe SCREEN for hidden tests; DP-1 runs the user's live wallpaper.

## Previous START HERE (round 20)
**Round 20 = pkgrel 20: TLOU2 createLayer/sortLayer/destroyLayer.** TLOU2's 64-bar audio visualizer now renders
(verified by screenshot with music playing: bars centred under the clock). Only error left there is
`wallpaper.setBlurLevel` (author bug, broken in WE too: leave it).
- CScene::createRuntimeLayer (JSON): fills id (from 1e9 up), name, origin (scene centre), visible; drops
  parent/dependencies; ObjectParser::parse + dispatchObjectType; owns data in m_runtimeObjectData; inserted in
  render order just below the bloom object. sortLayer (id, index) clamps, bloom stays last. destroyRuntimeLayer
  only unlists (JS objects may still point at the layer; freed with the scene).
- SceneObject.cpp: createLayer (path | config object; {x,y,z} values become "x y z" strings; only image layers),
  sortLayer, destroyLayer. Asset paths follow the running module's `__workshopId`: models/bar.json ->
  models/workshop/<id>/bar.json when the plain path does not exist.
- Gaps: `alignment` and `parallaxDepth` are not script-writable layer properties (writes become plain JS
  properties): TLOU2's "Direction" combo (centre/bottom/top) therefore has no effect. Only matters if a user
  wants bars growing from the bottom.
- Zoom/pan/mirror (round 19): user tried it, "works fine", rarely used: cursor remap for zoom (item 2 below)
  deprioritised.

**User's plan (2026-12-15): 1) leftovers below, 2) then a NEW project: link the live wallpaper to Steam so the
shell can browse/subscribe/unsubscribe/delete workshop wallpapers without the WE app (user knows of a Linux GUI
project that might help; ask them for it). Engine fixes first.**

**Leftovers:**
1. Small: big puppet root rotation can clip at the FBO corners; text blur effects unsupported; MDLV>=21 puppets
   still use the old static loader (none in the library); getEffect () not implemented.
2. Cursor/parallax input not remapped for zoom/mirror (low priority per user).
3. Fog presets heavy/fast (Clementine 1540809373, MK1): parked; idea = per-wallpaper smoke/fog control.
4. alignment/parallaxDepth as script-writable properties (see gaps above).

Build/test: edit dev/ -> `cmake --build ../build -j$(nproc)` (from dev/) -> tools/shot.sh (S=<out dir>
DELAY=<frames> SCREEN=DP-1 TMO=<s>, pass `--fps 30`) -> patch regen: `cd dev && git diff -- src/WallpaperEngine
CMakeLists.txt > ../sound-layers.patch` (new files need `git add -N` first) -> bump pkgrel -> `makepkg -f`.
DP-1 is the user's main display: hidden --layer background tests are fine; ask before visible ones.
PKGBUILD prepare () resets src/ to a clean checkout.

## Previous START HERE (round 19)
**Where we are:** everything built today is installed (pkgrel 19); user-confirmed up to the colour filter, the zoom/pan/mirror
  controls were installed but NOT yet tried by the user (ask how they work first):
- Samurai split screen fixed (fullscreen layers ignore alignment).
- **Puppets** (Render/Objects/Puppet.{h,cpp}): MDLV<21 parse, bones, animation layers, opacity curves, CPU skinning,
  root motion moves the layer. Persona 5: clouds drift, Snowy Santa sleigh flies, sparkles fade. Tool: tools/mdl.py.
- **Keyframe-only animations** now play (were silently skipped without a script); `wraploop`; `options.children`.
- Text layers: relative origin keyframes scaled by the text's scale (P5 comment ticker).
- **Scene patches**: `scene-patches/<workshop id>.json` -> /opt/linux-wallpaperengine/patches/ (user override in
  ~/.config/linux-wallpaperengine/patches/). P5 comment ticker fades out instead of leaving its box.
- **WE presets** (Ricelin side: wallpaper-we.sh, wallpaper.sh scene_dir/lwe_args, PageWallpaper.qml): Persona 3
  "gndiego" + "dark hour train main protag" list, run on their dependency with their saved values.
- **Colour correction** (--color-brightness/contrast/saturation/hue, --color-lut/-amount) in the final blit;
  presets' wec_*/wcc_* map onto it (dark hour is green like its preview). Screenshots include it.
- **Zoom / pan / mirror** (--zoom, --offset-x/-y, --flip-h) + Live tab rows Zoom/Horizontal/Vertical/Mirror/Reset.
- PKGBUILD prepare () resets src/ to a clean checkout (files added by the patch survived builds before).
- Patch regen: `cd dev && git diff -- src/WallpaperEngine CMakeLists.txt > ../sound-layers.patch` (new files need
  `git add -N` first; Puppet.* already are). Bump pkgrel, `makepkg -f`, user runs `sudo pacman -U`.

**Next, in the order offered to the user (they pick):**
1. TLOU2 (2961962338): scripts need `createLayer`/`sortLayer` (script-built layers missing). Medium engine job.
2. Cursor/parallax input not remapped for zoom/mirror (round 19 gap): clickable script layers (Sonic player) and
   parallax drift when a scene is zoomed or mirrored. Map the cursor through CWallpaper::applyView's inverse.
3. Fog presets heavy/fast (Clementine 1540809373, MK1): parked; idea = per-wallpaper smoke/fog control.
4. Small: big puppet root rotation can clip at the FBO corners; text blur effects unsupported; MDLV>=21 puppets
   still use the old static loader (none in the library); getEffect () not implemented.
Testing: tools/shot.sh (S=<out dir> DELAY=<frames> SCREEN=DP-1 TMO=<s>) renders hidden-ish on --layer background;
with a still wallpaper on DP-1 the test CAN be visible to the user, keep them short and kill them after.
Visible tests for the user: build/output binary with `--layer bottom` on DP-1, stop by PID.

## Earlier notes (2026-12-14 session onward, newest first)
- **2026-12-15, round 13 (pkgrel 13, installed): Samurai split screen FIXED** (user-confirmed
  "renders fine"). The VHS fullscreen layer 481 has `"alignment": "bottom"`; CImage forced a fullscreen layer's
  size/origin to the scene but still applied the alignment shift, pushing the quad half a scene down (image doubled
  vertically). Fullscreen layers now ignore alignment (both in setup and updateScenePosition). Samurai logo position
  also looks right now. User skipped the waywallen bake-off ("testing makes our work mean nothing"): we stay on our
  engine. **Next: puppets (PUPPET-NOTES.md).**
- **Round 19 = pkgrel 19 (INSTALLED 2026-12-15): ZOOM / PAN / MIRROR.** Engine: --zoom 100-400,
  --offset-x/--offset-y -100..100 (pan inside the room zoom leaves, never past the frame edges; y up), --flip-h.
  CWallpaper::applyView () transforms the final blit texture-coordinate window (normal + span mode) and the
  screenshot copy (scene texture is stored top-down: "up" = smaller v). Ricelin: WallEngine.qml viewValue/
  setView/resetView/hasView store items[path].view {zoom,x,y,flip}; PageWallpaper.qml Live tab rows Zoom,
  Horizontal, Vertical, Mirror, Framing Reset (preset alignmentz/alignmentfliph are the defaults);
  wallpaper.sh lwe_args passes them (alignment* never as --set-property). Known gap: cursor/parallax input is not
  remapped for zoom/mirror (scripted cursor layers like Sonic's player would be off when zoomed).
  CAREFUL: lwe_args jq program is single-quoted: no apostrophes in comments inside it (broke wallpaper.sh once).
- **Round 18 = pkgrel 18 (INSTALLED 2026-12-15): WE app-level COLOUR CORRECTION.** New engine
  options (0-100, 50 = unchanged): --color-brightness/--color-contrast/--color-saturation/--color-hue and
  --color-lut <name|path> (assets materials/lut/<name>.tex) + --color-lut-amount. Implemented in the final blit
  (CWallpaper::setupShaders fragment shader = WE's assets/shaders/ccsimple.frag maths: contrast mix to 0.5, HSV
  value*brs/50, sat*sa/50, hue+(hue-50)/100, then 3D LUT mix). LUT .tex = TEXV0005 header + PNG at byte 99,
  32 x 1024 (x=r, y%32=g, y/32=b) = 32^3 GL_TEXTURE_3D as is (stb_image). Screenshots used to read the scene FBO
  (no final pass): now getScreenshotFramebuffer () renders a corrected copy when a correction is set.
  wallpaper.sh lwe_args: preset wec_e/wec_brs/wec_con/wec_sa/wec_hue and wcc_v/wcc_amt -> these options (never
  --set-property). Verified: dark hour preset green like its preview; saturation 0 greyscale; hue shift works.
- **2026-12-15: Persona 3 "variants" = Wallpaper Engine PRESETS (Ricelin side, live, no package).** Workshop items
  3434394957 "gndiego" and 3580061746 "dark hour train main protag" are project.json files with `"dependency":
  "3151551777"` and a `"preset": {option: value}` block, no type/scene. wallpaper-we.sh list now lists them as
  scenes (own title/preview; metadata split on \x1f, since IFS=tab merged the empty type field). wallpaper.sh:
  `scene_dir ()` resolves a preset to its dependency's folder for --bg; `lwe_args` passes the preset's values
  first, then the item's Live-tab props (user wins). PageWallpaper.qml Live tab: readOptions () reads the
  dependency's options with the preset's values as defaults. Verified renders: dark hour = protagonist/night/
  rainstorm, gndiego = both/day/snowstorm. NOT done: WE app-level post effects saved in presets: `wcc_v`/`wcc_amt`
  (colour LUT, e.g. aliens_2 = dark hour's green; assets at steamapps/common/wallpaper_engine/assets/materials/lut/
  *.tex) and `wec_e`/`wec_brs`/`wec_con`/`wec_sa`/`wec_hue` (brightness/contrast/saturation/hue). Needs an engine
  final pass. Also `alignment*` (zoom/position) ignored.
- **2026-12-15, round 14 = pkgrel 14 (installed; user: "clouds look good"): PUPPETS.**
  New Render/Objects/Puppet.{h,cpp} (own code; waywallen only as a format reference via PUPPET-NOTES.md):
  flag-driven MDLV<21 mesh parse, MDLS bones (local bind matrices, column-major), MDLA tracks (length+1 frames,
  pos/euler rot/scale), MDLA>=3 extra record = per-frame OPACITY curve (u32, u32 n, n x {u8, u32 bytes, floats},
  then 26+3n pad bytes; verified: all 7 P5 files parse exactly to the end; `tools/mdl.py` dumps a file).
  Playback: per-layer time += dt*rate (scripted rate/blend/visible registered as animationlayer_<id>_*),
  loop/mirror/single, slerp, additive layers relative to frame 0 (`additive` added to ImageAnimationLayer),
  CPU skinning, re-upload only when a skin matrix/opacity changed. Opacity multiplies into g_Alpha/g_Color4.
  **Root motion**: the mesh is drawn into the layer's size-bound FBO, so big bone moves were clipped; the skinned
  centroid shift is removed from the vertices and added to the layer origin (rotated by the layer angle).
  MDLV>=21 still goes through the old scanning loader (parts/masks layout unknown).
  Verified by screenshots: Snowy (weather=3) Santa sleigh `rennee` flies right->left with galloping reindeer;
  Cloudy clouds drift left and leave by 40 s (120 s loop); red sparkles fade. Open: big root rotation can clip
  at FBO corners; `models/1x1_puppet.mdl` is missing from the wallpaper itself (author's).
- **Round 15 = pkgrel 15 (installed 2026-12-15): keyframe-only animations.** A property
  with `animation` keyframes but no `script` never animated: DynamicValueParser kept keyframes only next to a
  script, and ScriptEngine::queueScript skipped values without a script. Now keyframes are always stored and a
  keyframe-only value gets a LoadedModule with no module (failed = true, only `__advance` runs); effect
  visibility/constants with only keyframes are registered too. builtins.js __PropertyAnimation: `wraploop`
  (loop mode) adds a virtual key = first key at frame `length`, so the value glides back instead of holding.
  Library scan: ONLY Persona 5 has keyframe-only animations (625: snowy cloud 415, snowflakes, rainy clouds...).
  Sunny/Rainy/Snowy sanity renders fine. PKGBUILD prepare () now does `git reset --hard; git clean -fd` first
  (pkgrel 15's first build failed: Puppet.* from the pkgrel 14 build were still in src/).
- **Round 16 = pkgrel 16 (installed 2026-12-15): comment ticker stays in its box.** User: P5's
  comment line (text 2192 under the volume bar) slid far outside its box (its keyframes only play since round 15).
  Relative ORIGIN keyframes on TEXT layers are now scaled by the text's own scale (__offsetScale, set in
  ScriptEngine scaleTextOffsets () from the Data::Model::Text, since origin is first queued during the base class
  constructor where a CText dynamic_cast fails). Image layers keep scene units: P5's storm clouds ("temporale",
  scale 0.2) only make sense unscaled. Evidence for text: scaled, +-635 lands exactly at the box edges. Judgement
  call, only keyframed text in the library. Also builtins.js: `options.children` (linked animations on the parent's
  clock, by "<property>_<layer id>" via __key/__propertyAnimations) for the clouds' alpha children.
- **Round 17 = pkgrel 17 (INSTALLED + user-confirmed 2026-12-15): SCENE PATCHES + comment fade-out.** User wanted the
  P5 comment to fade instead of sliding out past its box (the author's keyframes slide it out left; a design call).
  New mechanism (WallpaperParser.cpp applyScenePatch): after reading scene.json, `<engine dir>/patches/<workshop
  id>.json` (shipped: repo `scene-patches/`, installed to /opt/linux-wallpaperengine/patches/ by PKGBUILD package())
  or `~/.config/linux-wallpaperengine/patches/<id>.json` (wins) replaces object keys wholesale:
  {"objects": {"<id>": {"<key>": value}}}. Log: "Applied scene patch ...". For build/output tests copy the file into
  build/output/patches/. scene-patches/2955378002.json: object 2192 alpha = 300-frame loop in step with its origin
  slide (0 at the right edge, fade in 30-60, fade out 240-262, 0 while parked left). Verified in screenshots.
  **Packaging this round**: new untracked files + CMakeLists.txt: `git add -N src/WallpaperEngine/Render/Objects/
  Puppet.*` and `git diff -- src/WallpaperEngine CMakeLists.txt > ../sound-layers.patch`.
- **Installed: pkgrel 12** (user, 2026-12-14) (round 12: timers, localStorage, getTextureAnimation, undefined keeps value, writable
  engine timers), `linux-wallpaperengine-ricelin-r643.a0ddce58-12-x86_64.pkg.tar.zst`, waiting for the user's
  `sudo pacman -U`. Regression `scratch/r12lib/` (pkgrel 11 vs 12, DELAY=300 fps 30): all 7 pool wallpapers
  0 script errors before and after, differences are animation noise (Clementine TWDG 0.15 RMSE: smoke/ink phase,
  its scripts all return values, no timers); Persona 5 script errors 5 -> 1 (the author's own).
- **PLAN FOR 2026-12-15 (user's order):**
  1. **waywallen bake-off** (decide whether to switch Ricelin to it, for ease of use and future patching):
     install as Flatpak (isolated), run the hard wallpapers on it side by side with ours on DP-1: Persona 5
     2955378002 (puppets, player), Sonic 2890355714 (music player), MK1 3043830096, Samurai 2311315748,
     Persona 3 3151551777. Check: rendering, puppets, sound/auto-mute, cursor/media, per-monitor, CPU/GPU use,
     and what Ricelin integration would need (waywallen-switch CLI vs our wallpaper.sh: per-output processes,
     Live tab settings, per-item volume/mute, auto-mute). Comparison of the two codebases: see the waywallen
     notes below and PUPPET-NOTES.md.
  2. Persona 3 variants (show up as duplicates in the picker).
  3. Puppets (only if we stay on our engine): PUPPET-NOTES.md.
- **Installed: pkgrel 11** (rounds 10+11, Sonic music player, user-confirmed). Sonic is DONE.
- **NEXT SESSION: Persona 5** (2955378002, "Real time Persona 5 Tokyo Transition screen", Becco38), then the
  **Persona 3 "duplicates"**: the user says they are variants, not duplicates, and wants them to show up (likely the
  Ricelin picker/wallpaper map deduplicating by title; not investigated yet).
  Test visibly on DP-1: `cd build/output && XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib setsid timeout 1200
  ./linux-wallpaperengine --layer bottom --volume 19 --noautomute --fps 30 --screen-root DP-1 --bg <workshop dir>
  --scaling fill &` (stop it by PID). Extracted scene: `scratch/p5/x/`.
  Persona 5 status from the user (new build): renders now (pkgrel 10 gave a blank screen), date/time visible,
  parallax works, **no sound**, **media player visible but not interactive**.
  **Uncommitted in dev/ since pkgrel 11 (built in build/, NOT tested yet):**
  1. VideoPlayback/MPV/GLPlayer.cpp: `audio-client-name=linux-wallpaperengine`. P5 has a video layer; its mpv stream
     was named "mpv", so Ricelin auto-mute took it for another app and muted the wallpaper (that is the "no sound").
  2. ScriptEngine::dispatchCursorEvents: events now go to **every** solid layer under the cursor (was topmost only).
     P5 has two invisible screen-sized handler layers above its buttons (2200 playervolume, 2279
     playerboundsexception) that swallowed every click. m_cursorHover/m_cursorPressed are vectors now.
     Re-check Sonic with the cursor replay after this (scratch/sonic/cur/session.txt, `dbus-run-session`).
  3. `LWE_DEBUG_CURSOR=1` logs each cursor event and its layer.
  **Round 12 (2026-12-14, build/ only, waiting for the user's visible test on DP-1):**
  - Timers were dead in EVERY wallpaper: `engineInstances` was never filled and set*/stop* were registered as
    `JS_CFUNC_generic` instead of `JS_CFUNC_generic_magic` (no instance id reached them), so engine.setTimeout/
    setInterval threw "[uninitialized]". Fixed in EngineObject.cpp, plus: callbacks are JS_DupValue'd, stoppers
    read their id from func_data[0], tick () collects due ids first (callbacks may clear timers), and errors are logged.
  - builtins.js: engine.setTimeout/setInterval and new globals setTimeout/setInterval/clearTimeout/clearInterval
    run callbacks with the scheduling module's thisLayer/thisObject/__currentAnimation (P5 2192's comment ticker).
  - localStorage/localstorage: get/set/delete/remove/clear (+getItem/setItem/removeItem), Vec2/3/4 tagged as
    {__vec, v}, persisted by native __storageRead/__storageWrite (ScriptEngine.cpp, JS_SetContextOpaque) to
    ~/.local/state/linux-wallpaperengine/storage/<workshopId>.json (tmp + rename).
  - Remaining P5 script errors are the author's: 2224 looks up "----MUSIC PLAYER---- (DO NOT TOUCH ME)" (layer is
    "----MUSIC PLAYER ----"), 2200 cursorEnter calls getEffect('NotHover') (no such effect exists). Real WE throws
    too. getEffect () is not implemented; no other wallpaper in the library uses it.
  User test of round 12 (2026-12-14): sound, player skip/back/shuffle/repeat, YouTube title via MPRIS, volume
  poll slider (bottom right, objects 2200/2215) and clicking pause all WORK. Missing: the play/pause icon.
  - Round 12b: **layer.getTextureAnimation () implemented** (was a stub, so sprite-sheet icons sat on frame 0).
    CRenderable owns a scripted cursor (takeScriptedAnimation/advanceAnimation/setAnimationFrame/rate/playing);
    CPass::resolveTextureAnimationState reads getAnimationCursor () (render clock until a script takes control,
    so other wallpapers are unchanged); CImage::render advances it by render-time delta. JS: builtins.js
    __textureAnimationGetter -> native __textureAnimationOp (ScriptableObjectAdapter.cpp). Shuffle icon now
    switches frames (verified in a screenshot). Play icon (2377) is alpha 0.1 until hover by design: needs the
    user's hover check.
  - Round 12c: play/pause icon was invisible (user: clickable after the shuffle button, not visible). Bisected in
    a debug copy (scratch/p5/dbg: copied scene.pkg + project.json + edited scene.json; the engine does NOT follow
    symlinks): its tint effect 2426 has a scripted colour `return shared.accentColor`, undefined on the first
    frames, and jsToDynamicValue turned undefined/null into `source.update (Script)`, which ZEROES the value ->
    black tint on a black box. Now undefined/null leaves the value unchanged (as WE does). This touches every
    script whose update/init returns nothing (they used to zero/false their property): REGRESSION PASS NEEDED.
    Verified: red pause icon visible while a song plays (scratch shots player5/6).
  - Round 12d: comment ticker still frozen (user). The interval ran with a stale thisLayer ("Shooting star suns"):
    engine.setInterval/setTimeout were defined JS_PROP_ENUMERABLE only (read-only), so builtins.js's wrapper that
    restores the module's thisLayer was silently ignored. Now JS_PROP_C_W_E. Verified: ticker rotates on "Comments".
  - User: "whole background is stationary". Cause: the moving parts are PUPPET-animated (bones + animation
    layers): ~360 `circle-xxl_puppet` instances, clouds `nuvola 1-3`, `flare 2`, character `rennee` (animationlayers
    with rate; one rate audio-scripted). Engine puppet support = static mesh only for MDLV0021/0023 (CImage::
    loadPuppetMesh), no skeleton/MDLS bones/MDLA animations/skinning at all; MDLV0019 not even the mesh. This is a
    big standalone feature (parse MDLV0019+ skeleton/weights/animations, CPU or GPU skinning, animation layer blend
    + rate/visible). Waiting for the user's go-ahead before starting.
  - **Puppet research (2026-12-14, web) for when the user green-lights puppets:**
    * catsout/wallpaper-scene-renderer (backend of the archived catsout/wallpaper-engine-kde-plugin, GPL-2.0;
      moved to waywallen/waywallen, check that too), commit 8dde7e7: src/WPMdlParser.cpp (MDLV/MDLS/MDAT/MDLA
      parse), src/WPPuppet.cpp (playback). The ONLY known runtime implementation: layer blend (sum of visible
      blends; >1 normalises), cur_time += dt*rate, frame_a/frame_b linear interp, mirror = ping-pong, rotation =
      Euler->quat (Z*Y*X) deltas from frame 0 slerped, position/scale linear deltas, skinning = local TRS * parent *
      inverse bind (shader combos SKINNING=1, BONECOUNT=n; UINT4 indices, FLOAT4 weights).
    * AzPepoze/linux-wallpaperengine (GPL-3.0, beta, Vulkan): src/wallpaper/2d/puppet/mdl_parser.cpp parses only
      (no playback); docs/wallpaper-engine-knowledge.md has an MDL layout summary. Accepts any MDLV version.
    * They agree on vertex layouts: 80-byte (pos, ..., bone idx u32x4 @+40, weights f32x4 @+56, uv @+72) and
      52-byte (idx @+12, weights @+28, uv @+44); AzPepoze also has 48 (no bones) and 84 (idx +44/w +60/uv +76).
      They DISAGREE on MDLS bone field order and on MDLA frame count (bytes/36 vs (frames+1)*36): verify
      against our own MDLV0019 files (scratch/p5/x/models/*_puppet.mdl) with a hexdump before trusting either.
    * Licence: our engine is GPL-3.0. GPL-2.0-only code cannot be copied in; use catsout as a reference for the
      maths and write our own (or check whether it says "or later"). AzPepoze GPL-3.0 is compatible.
    * waywallen (MIT app, active, updated 2026-12-13) uses **waywallen/open-wallpaper-engine** (GPL-2.0-only, Vulkan,
      active; catsout's successor). README lists Puppet: mesh, skeleton, animation, attachments (MDAT), masks,
      bone simulation, shape animations; Particles: renderers/emitters/initializers/operators/control points/children/
      audio. Code under src/Scene/ (Scene/Scene: SceneModelData.cppm, SceneNode*.cpp; Particle/Particle.cppm,
      ParticleProgram.cppm; also check src/Scene/Pkg). Puppet/MDL files NOT located yet: start there tomorrow,
      it is likely the most complete reference (same GPL-2.0-only caveat: reference only). Also worth checking its
      particle operators for the old sakura work.
    * **Read it (2026-12-14): full MDL format + playback written up in PUPPET-NOTES.md** (own words; source
      waywallen/open-wallpaper-engine src/Scene/Pkg/Parse/Puppet/, versioned parser for MDLV13-23 incl. 0019,
      flag-driven vertex layout, MDLS/MDLA/MDAT/MDMP/MDLE). Start the puppet work from that file.
    * Particles: their operators match what we parse already; the only one we lack is
      `maintaindistancetocontrolpoint`. Their renderer is src/Scene/Particle/{Particle,ParticleProgram}.cppm,
      worth diffing operator maths if the sakura petals still look wrong.
  - NOTE: a regression run (scratch/r12lib) was restarted after the rebuilds; never rebuild build/ while one runs.
  **Still to do for P5:**
  - Global `setTimeout`/`setInterval`/`clearTimeout`/`clearInterval` (only `engine.setTimeout` exists; scripts
    2200/2215 call bare setTimeout). Also BUG: EngineObject `engine_stop_interval/timeout` read the id from argv and
    require argc == 1, but the returned stopper is called with no args: read it from func_data[0].
  - `localStorage` (+ lowercase alias `localstorage`, used by object 645 "mouse drag Clock" to save its dragged
    Vec3 origin): planned as native `__storageRead/__storageWrite` (JS_SetContextOpaque, unused so far) writing
    ~/.local/state/linux-wallpaperengine/storage/<workshopId>.json atomically; JS side get/set/delete/clear with
    Vec2/3/4 type tags. Not written yet.
  - Puppet models `MDLV0019` unsupported (clouds `circle-xxl_puppet`, `nuvola*`, `flare 2`, `rennee`): clouds static.
  - `origin_2224.init: cannot read property 'origin' of undefined`, `text_2192.init: [uninitialized]`: check after
    the timer fix.
- Built: **pkgrel 9** (rounds 1-8), `linux-wallpaperengine-ricelin-r643.a0ddce58-9-x86_64.pkg.tar.zst`, waiting for the
  user's `sudo pacman -U`. Installed is still pkgrel 8 until then. dev/ has no unpackaged changes.
- **Round 8: Sonic's white rectangle FIXED** (2890355714). Not object 13's effects (stripping them all changed
  nothing). It was object 664 "Player Options": a `solidlayer` with `size 0 0` that only holds the music player's
  settings script (`shared.enablePlayer`, accent colour...). Upstream CImage turns a 0x0 solidlayer into a
  scene-sized quad, so it drew a white 3840x2160 rectangle. Now (Render/Objects/CImage.{h,cpp}) a 0x0 solidlayer
  *without effects* gets `m_zeroArea` and `render ()` skips it; it is still set up, so its scripts run (hiding it in
  scene.json instead also killed the player, because the other widgets read its `shared` values). With effects
  the upstream fullscreen fallback is kept. Library survey: only Sonic has a 0x0 solidlayer (fullscreenlayer.json
  is `fullscreen`, not `solidlayer`, and takes its own branch). Regression at DELAY=300 vs pkgrel 8: only Sonic
  changes (plus animation noise on Samurai/Clementine, which the change cannot reach). Output: `scratch/sonic/out/`,
  `scratch/r9reg/`.
- **Round 9 (pkgrel 10, built 2026-12-14, pending `sudo pacman -U`): Mortal Kombat 1 (3043830096)** missing the red forest inside the logo (object
  720 `mkwallpaper`, blend mode 30) and object 28. Both use workshop effect `iris_follow_cursor` (2973943998), whose
  vertex shader does `vec2 da = v_PointerUV * (...)` with `v_PointerUV` a vec4: HLSL narrows implicitly, GLSL fails,
  so setup failed. Fix (Render/Shaders/GLSLContext.cpp `parseWithFallback`/`narrowVectorMismatch`): when glslang
  reports a vecN/vecM operand mismatch (binary op) or a wider-to-narrower '=' conversion, wrap the wider operand on
  that line in `vecK (...)` and retry (max 8). The operand is the one declared with the wider size; with a single
  occurrence of the operator, that one. Logged as "Applied HLSL vector narrowing". Only runs after a parse failure,
  so working shaders are untouched. User confirmed the forest shows.
  Mouse jank (Input/Drivers/WaylandMouseInput.cpp): `update ()` polled Hyprland's cursor at 60 Hz but `position ()`
  never used it, only Wayland pointer events, which arrive only over bare desktop; so cursor effects froze over
  windows and jumped. Now the Hyprland position is used, a cursor on another monitor keeps the last position (it
  reset to 0,0), and the position eases toward the target (tau 60 ms).
  Library check (25 scenes, old pkgrel 9 vs new, `scratch/r10lib/`): shader failures only on MK1 (4 -> 0), none
  elsewhere before or after.
- **PLAN for the next session (user, 2026-12-14):** 1) finish the Sonic media player: library regression pass for
  round 10, then layer cursor events (cursorEnter/Leave/Down/Up/Move/Click + hit testing) so hover reveals the player
  and its buttons/volume drag work; package. 2) Samurai split screen. (Library scan: only Sonic uses layer cursor
  events today; the round 10 alpha/colour fixes reach every scripted wallpaper.)
- **Round 11 (2026-12-14, build/ only, not packaged; installed is pkgrel 10): layer cursor events + round 10 regression.**
  Regression pool (user: a small pool of different kinds, not the whole library) `scratch/r11lib/`, old pkgrel 10 vs
  build: RDR2, Persona 3, Clementine TWDG, Samurai, MK1 identical apart from animation/particle noise. Sonic: play button
  now faint, which is the author's design (`init` sets `thisLayer.alpha = 0.1`; the controller raises it to 0.9 on hover).
  Old builds ignored script alpha. Sonic tests go on **DP-1** (user's request, for visibility); same for Persona 5 next.
  Added: `solid` object flag (default true, script-settable `layer.solid`), `ScriptableObject::hitTest` (CImage: quad
  corners through m_modelViewProjectionScreen, which is y-down: NDC y = 1 - 2*uv.y), MouseInput `overWallpaper ()` and
  `rawPosition ()`, CScene `CursorState`, `ScriptEngine::dispatchCursorEvents` (topmost visible+solid layer with a cursor*
  export; pressed layer captures Move/Up; Click = up over the pressed layer; ICursorEvent.worldPosition/screenPosition),
  `input.cursorWorldPosition`/`cursorLeftDown`. Wayland pointer leave now clears `viewportInFocus` (it never did, so after
  the first desktop hover the Hyprland cursor path was dead again) and enter sets the position.
  Also: **relative keyframe animations** (`"relative": true` adds to the property's base value): Sonic's skip button had
  scale 0 and was invisible. Hit boxes verified against a render (`scratch/sonic/hitbox3.png`).
  Round 11b (after user test "buttons and song text broken"): (1) cursor hit test ignores `visible`, only `solid`
  counts (the controller hides faded layers and keeps invisible playerbounds solid so hover can bring them back);
  (2) text `limitwidth`/`maxwidth` word wrap + `limitrows`/`maxrows` (Data/Model Text, CText::rebuildTextureFrom) and
  the `pointsize` alias (WE spelling; scripts shrink long names): the track name was huge and multi-line.
  **By design:** while an outside MPRIS player plays (`shared.mediaSesPlaying`), the player only shows track name and
  progress; buttons stay hidden/non-solid even on hover. Pause Spotify to get the controls.
  Test hook: `LWE_TEST_CURSOR=<file>` ("seconds x y down" lines, output px, top-left) replays a cursor; run under
  `dbus-run-session --` for no media player. Session + sheets: `scratch/sonic/cur/` (sheet2.png: hover, pause, skip,
  volume drag, shuffle all work).
  Round 11c (user-confirmed "great now", Sonic marked FIXED 2026-12-14):
  - Rotated layers: parallax translate applied before the rotation (CImage::updateScreenSpacePosition), so Sonic's
    skip button (back icon at angle pi) slid against the parallax onto play. Now rotate after translate.
  - Text layers had no parallax: CText now parses parallaxDepth and applies the same shift as CImage.
  - g_ParallaxPosition was never set (shaders read 0 = strongest depth-parallax tilt always): CScene now sets it to
    0.5 + centred mouse * camera mouse influence, eased by the camera parallax delay; 0.5 when parallax is off.
  - WaylandMouseInput used `viewport->position` (never set, so every output sat at 0,0; the user's portrait HDMI-A-2
    at 0,0 drove DP-1's parallax). Now globalPosition/logicalSize (xdg-output). Cursor on another monitor eases to
    this output's centre; entering an output glides in from the centre.
  - Remaining depth-parallax band at the rock's edge is the effect's own parallax-occlusion artifact (sens/center
    constants verified, int 0 == float 0); user accepted. Sonic option `depthparalax` turns it off.
  - **Shutdown crash FIXED** (pre-existing: pkgrel 10 crashed on Persona 3 too, core 19:57): cleanup () called
    SDL_Quit () before the scenes were destroyed, so ~AudioStream's SDL_WaitThread no longer joined reader threads
    and one could outlive its stream (SEGV in audio_read_thread / AudioDriver::getApplicationContext at exit).
    SDL_Quit () now runs in a new ~WallpaperApplication after resetting the members in their usual order.
    SDLAudioDriver::removeStream now locks the stream list and frees the SDLAudioBuffer. ASan with real audio:
    Sonic single/double SIGTERM and Persona 3 with music, 0 errors, exit 0.
  - Ricelin (WallEngine.qml): WirePlumber restores the last mute per application name, so after an auto-mute every
    new wallpaper stream started muted and was never unmuted. A wallpaper stream already muted when first seen is
    now treated as auto-muted (`seenWalls`), and released once nothing else plays.
  Packaged as **pkgrel 11** (rounds 10+11).
  Still open for the player: `getTextureAnimation ()` is a stub (play/pause icon frames, shuffle icon frame).
- **Round 10 (IN PROGRESS, 2026-12-14, not packaged; build/ has it, installed is still pkgrel 10): Sonic music player.**
  Findings: with Spotify playing, the player *by design* hides everything except the "...exception" layers (name,
  duration, progress bar) until hovered (752 alpha script: `shared.mediaSesPlaying` -> fade out). Hover/click needs
  **layer cursor events** (cursorEnter/Leave/Down/Up/Move/Click with hit testing), which the engine does not have
  at all: that is the next big item. The author saved `playstatus: true`, so its own songs play at startup (correct).
  Fixes made in dev/ (uncommitted, build only):
  1. Scripting/Adapters/ScriptableObjectAdapter.cpp: layer property getters return **copies** (`dynamicToJsCopy`).
     `proginit = progbar.scale` followed the live value, so the progress bar grew with every update (ran full width).
  2. Render/Objects/Effects/CPass.cpp: g_Brightness/g_UserAlpha/g_Alpha/g_Color/g_Color4/g_CompositeColor bound
     **by pointer** (they were copied at setup, so scripted alpha fades and colours never reached shaders).
  3. Render/Objects/CImage.{h,cpp}: `g_Color4 = vec4 (colour, layer alpha)` in a member refreshed in render ()
     (a script-written vec3 colour had w = 0, making the colour-blend pass transparent).
  4. Scripting/resources/builtins.js: `createScriptProperties` wrapper keeps add* definitions: defaults for
     unsaved properties, saved values converted to the declared type (colour string -> Vec3, slider/checkbox).
  Verified: progress bar right length, fill in the author's red accent (`scratch/sonic/r11/zoom2.png`). Debug
  print removed from CSound. **TODO before packaging:** run the **regression pass on the whole library** (items 2+3 change alpha/colour for every scripted layer and
  every genericimage3 pass: Persona fades, Clementine, MK1, Samurai...). Debug copy of the scene with console.log
  lines: `scratch/sonic/dbgwp/` (engine accepts an unpacked dir with scene.json + project.json as --bg).
  Also seen: MediaSource::update never advances `m_nextUpdate`, so it does a blocking DBus Position Get every frame.
- **Parked (user: circle back later): Fog 1 preset looks heavy/fast** (Clementine 1540809373 object 165, MK1 653).
  The engine matches WE's documented maths; the author set instanceoverride speed 1.7 / size 5. Idea: a per-wallpaper
  "Smoke / fog" control in the Live tab (off or slow/thin the fog presets) via a new engine option.
- Sonic music player: start only on the user's go-ahead.
- **(Superseded by round 10 above) Sonic music player looks incomplete.** With the rectangle gone the track name and a green progress line
  show (`scratch/sonic/out/fixed.png`), but the progress line runs almost the full width and the player box,
  buttons, volume and thumbnail are not visible. Objects 666-803 (`playerbounds` composelayer + 4 workshop effects,
  `playerblur`, solidlayers with negative scales, `cropped.json` buttons). Compare with the preview / WE.
- Then: Samurai split screen (fullscreen VHS layer), then TLOU2 `createLayer`/`sortLayer`.
- Test output lives in `scratch/` (durable). Preview images for visual comparison: `<workshop dir>/preview.jpg|gif`.

## Setup context
- CachyOS, Hyprland 0.57 with **Lua config** (`~/.config/hypr/*.lua`, `modules/binds.lua`).
- Desktop shell is **Ricelin** (Quickshell): `~/.config/quickshell/pill/`. User owns it, edit directly, ignore upstream (git repo there, nothing committed by Claude).
- Two monitors: DP-1 (main) and HDMI-A-2, both 2560x1440.
- `sudo` needs a password: Claude can't install packages. User runs `sudo pacman -U …` in their own terminal (the `!` prefix can't prompt for a password).

## What was built (all working, user-confirmed)
1. **SUPER+J** = dwindle `togglesplit` (`~/.config/hypr/modules/binds.lua`).
2. **Live wallpaper settings** (`~/.config/hypr/scripts/wallpaper.sh`):
   - Settings in `~/.local/state/ricelin/wallpaper-engine.json`: `sound`, `volume`, `automute`, `fps`, `particles`, `mouse`, `parallax`, `items[<path>] = {muted, volume, props{}}`. Item key = exact path in `~/.local/state/ricelin-wallpaper-map` (a scene's project.json, a video's file).
   - **One linux-wallpaperengine process per scene output** (sound and `--set-property` are process-global). `$SCENES` (`~/.local/state/ricelin-wallpaper-scenes`) holds `output<TAB>spec`; only changed outputs respawn. Logs: `~/.local/state/ricelin/wallpaperengine-<output>.log`.
   - `wallpaper.sh media` = resync sound/options only. `sync_live` uses flock on `$SCENES.lock`; spawned processes get `7>&-` so they don't hold the lock.
   - Engine always gets `--noautomute` (its detector is broken: can't see Spotify, counts paused streams and the other monitor's engine).
   - mpvpaper videos: sound via `volume=N audio-client-name=ricelin-wallpaper`, otherwise `no-audio`; sound only on the first output showing a file.
3. **QML**:
   - `Singletons/WallEngine.qml` (registered in `Singletons/qmldir`): config read/write, map watcher, debounced `wallpaper.sh media`.
   - **Auto-mute**: `pactl subscribe` → when another unmuted, uncorked stream plays (not an event/notification), mute the wallpaper streams (application.name `linux-wallpaperengine` / `ricelin-wallpaper`) with `pactl set-sink-input-mute`. Unmute 2.5s after it stops. Only unmutes what it muted.
   - `App/PageLiveWall.qml`: Settings > Desktop > "Live wallpaper" (pages.js id `livewall`). Global sound/volume/automute/fps/particles/mouse/parallax, plus one group per live screen with mute, volume and the scene's own options from project.json `general.properties` (bool/slider/combo/color/textinput/group, safe condition evaluation, hyprpicker colour pick, reset).
   - `Wallpaper.qml` strip: speaker button (click toggles sound, right-click opens the page). IPC: `qs -c pill ipc call pill liveWall ""` / `wallSound ""`.
   - Search entries in `App/searchIndex.js` + `App/searchDesktop.js`; route `livewall` in `shell.qml` appRoutes.

## Patched engine (own package, installed)
- Dir: `~/Ricelin/pkgs/linux-wallpaperengine-git/`: `PKGBUILD` (pkgname **linux-wallpaperengine-ricelin**, provides/conflicts the AUR one so paru never replaces it; pinned `_commit=a0ddce58`), `sound-layers.patch`, `dev/` (git checkout with the edits = source of truth; regenerate the patch with `git diff -- src/WallpaperEngine > ../sound-layers.patch`), `build/` (incremental cmake build; test binary in `build/output/`).
- Installed: **r643.a0ddce58-6** (user-confirmed 2026-12-14: album art follows the song; Persona fully working per user).
  **pkgrel 6** = pkgrel 5 + round 5 (album cover on track change, property keyframe animations, media events split,
  screenshot-delay clamp lifted), built 2026-12-14, regression pass clean (only clock/VHS/railing motion differs), installed and confirmed.
  **pkgrel 7** = pkgrel 6 + round 6 (shutdown use-after-free fix), ASan sweep clean, installed and confirmed.
  **pkgrel 8** = pkgrel 7 + round 7 (script APIs: audio buffers, enumerateLayers, media timeline seconds), built and installed 2026-12-14. Earlier: **pkgrel 4** (rounds 3+4: music playlists, mono fix, particle camera, text/colour fixes) built 2026-12-14, pending `sudo pacman -U`. Regression pass (6 scripted wallpapers + Persona rain/snow, old vs new) showed no regressions.
  **pkgrel 9** = pkgrel 8 + round 8 (0x0 solidlayer drawn as a white full-scene quad: Sonic), built 2026-12-14, pending `sudo pacman -U`.
  **pkgrel 10** = pkgrel 9 + round 9 (HLSL vector narrowing fallback: MK1 forest; Hyprland cursor for mouse effects + easing), built 2026-12-14, pending `sudo pacman -U`.
- Rebuild flow: edit `dev/` → `cmake --build ../build -j$(nproc)` → test → regenerate patch → bump `pkgrel` → `makepkg -f` → user runs `sudo pacman -U <pkg>`.
- **Testing without disturbing the user**: run the binary hidden behind the real wallpaper, muted:
  `cd build/output && XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib timeout 40 ./linux-wallpaperengine --silent --layer background [--set-property k=v] --screen-root DP-1 --bg <workshop dir> --scaling fill --screenshot out.png --screenshot-delay 150`
  Window mode (`-w`) doesn't render on Wayland. Compare against `/opt/linux-wallpaperengine` (installed) the same way.
- scene.json lives inside `scene.pkg` (PKGV: len-prefixed version string, u32 count, entries {name, u32 off, u32 len}, then data). The python loader used was `/tmp/claude-1000/s/.../scene.py` (scratch, may be gone; trivial to rewrite).

### What the patch fixes
- **Sound**: `startsilent` honoured (streams start paused); per-sound `volume` (user-bindable) applied as gain in the SDL mixer; a multi-sound object plays one track (random if `playbackmode=random`) on repeat, not all at once.
- **Sound layers in scripts**: `thisScene.getLayer(name|id)` returns ISoundLayer with `play/stop/pause/isPlaying` + `volume`; unknown layer → `undefined`, not an exception.
- **Property scripts actually run**: quickjs-ng `JS_Eval` of a module returns a promise, so exports were never reachable. Now compile-only → `JS_EvalFunction` → drain jobs → `JS_GetModuleNamespace`. `init()` and `applyUserProperties(allProps)` run on the first tick (after every layer exists). `thisLayer` is set per module per call. An `update()` that throws is logged once and disabled.
- `createScriptProperties` registered as `JS_CFUNC_generic_magic` (it was generic, so it returned undefined); builder `add*` returns `JS_DupValue(this_val)` (the use-after-free crashed once it worked).
- `engine.userProperties` populated from the project properties (overrides applied).
- `Vec2`/`Vec3` JS classes in `Scripting/resources/builtins.js`.
- `ScriptableObject::registerProperty`: a layer's own visible/origin/etc. replaces the generic base registration (`ScriptEngine::dropScript`). Before this, scripts wrote to a copy the renderer never read; this is what fixed Character.
- Files touched: Audio/AudioStream.{h,cpp}, Audio/Drivers/SDLAudioDriver.cpp, Data/Model/Object.h, Data/Parsers/ObjectParser.{h,cpp}, Render/Objects/CSound.{h,cpp}, Scripting/{SceneObject.cpp, ScriptEngine.{h,cpp}, ScriptPropertiesObject.cpp, ScriptableObject.cpp, resources/builtins.js}.
- Regression-checked (old vs new screenshots) on the scripted wallpapers: Pixel Cyberpunk 2212279721, Samurai 2311315748, Witcher 2449733098, Clementine 2826643824, Sonic 2890355714, TLOU2 2961962338, Persona 3151551777. No regressions; Samurai logo, Sonic media widget and TLOU2 live clock improved.

### Second round (Persona: text widgets, time of day, weather, media). Built as pkgrel 3
Files: Render/Shaders/ShaderUnit.cpp, Render/Objects/{CImage,CText,CParticle}.{h,cpp}, Render/Wallpapers/CScene.{h,cpp},
Render/CWallpaper.h, Scripting/{ScriptEngine.{h,cpp}, Adapters/{VectorAdapter,ScriptableObjectAdapter}.cpp,
Modules/{MathModule,ColorModule}.cpp, resources/builtins.js}, Data/Builders/ColorBuilder.cpp, Media/DBusMediaSource.cpp.
- **Particles (rain/snow/sakura) failed to compile**: shader include hoisting lifted `#include`s out of their
  `#if` blocks. ShaderUnit now re-wraps a hoisted include in the open `#if/#elif/#else` chain.
- **Time of day**: effect `visible` scripts and pass `constantshadervalues` scripts are registered
  (`effect_<id>_visible`, `effect_<id>_pass<i>_<name>`). CImage builds scripted effects even when hidden and
  rebuilds its active pass list when their visibility changes. Particle `instanceoverride` scripts
  (alpha/size/count/colorn/...) registered too.
- **Script runtime**:
  - WEMath/WEColor exports were set at the wrong time (`smoothStep is not a function` broke Cycle).
  - The vector getter didn't fall back to the prototype (`.multiply/.subtract` gave `[uninitialized]`).
  - `subtract`/`divide` operands were swapped.
  - Script string results were stored as bool (the `const char*` → bool overload).
  - `thisLayer` had no get/set hooks installed: `thisLayer.visible = x` did nothing. Now reads/writes the
    layer's registered properties; other names fall back to plain JS properties.
  - `thisObject` is defined (same as thisLayer). `getAnimation()` returns a no-op stub.
- **Text rewrite (CText)**:
  - Parent transforms and visibility are inherited.
  - Scene Y-up.
  - 300 dpi point size.
  - Alignment relative to the origin.
  - Multi-line text.
  - Always draws into the scene FBO.
  - Text dependencies don't reorder the text.
  - Shadows are hard offset copies; blur effects on text are still unsupported.
- **Children of hidden parents are hidden** (CScene::isHiddenByAncestor). The Persona "black triangle" was the
  real `triangle-date` image showing because of this.
- **Colours**: integer colours like "1 1 1" are read as 0-1 unless a channel is > 1. They were read as 0-255,
  which made white text black.
- **Media**:
  - A paused MPRIS player is selected.
  - Media events go through callModule (so thisLayer is right).
  - The current state is replayed when scripts start.
  - Errors are logged.
  - An image shown by a script after setup gets its passes rewired: `setupPasses` decides at setup whether the
    last pass draws to the screen, using the visibility at that moment.
- Verified on Persona:
  - Date Type 1 and 2.
  - Day/Sunset/Night/Cycle.
  - Rain.
  - Media widget (title/artist/album + framed cover).
- Testing tip: the engine **pauses while any window is fullscreen**. Pass `--no-fullscreen-pause` when taking
  test screenshots. Use DP-1: HDMI-A-2 is portrait (transform 3).
- `--render-debug object=<id>` renders a single object.

### Round 7 (2026-12-14, pkgrel 8): failing scripts (missing script APIs)
Script errors at 10 s: Clementine 6 -> 0, Sonic 1170 -> 0, TLOU2 3 -> 3 (expected, see below).
Files: Scripting/{ScriptEngine.{h,cpp}, SceneObject.cpp, Adapters/ScriptableObjectAdapter.cpp, resources/builtins.js}.
- `engine.registerAudioBuffers (16|32|64)` -> `{ left, right, average }` Float32Arrays, refilled every tick from the
  audio recorder (`ScriptEngine::fillAudioBuffers` -> builtins `__fillAudioBuffers`; the recorder is mono, so all
  three carry the same values; only runs once a script registered a buffer). Installed onto `engine` by
  builtins `__installEngineExtensions ()`, called at the end of the ScriptEngine constructor (builtins run before
  `engine` is defined). Also `engine.isScreensaver/isWallpaper/isDesktopDevice/isMobileDevice/isTabletDevice/
  isRunningInEditor` (constants).
- `thisScene.enumerateLayers ()` (all scriptable + sound layers, render order) and `thisScene.getLayerIndex (layer)`
  (via the layer's `id`). ILayer now has read-only `name` and `id`; ISoundLayer has `id`.
- MediaTimelineEvent position/duration in **seconds** (was MPRIS microseconds). Only Sonic uses it in the library.
- Media events are not sent to a module before its init () ran (`LoadedModule::started`); player signals arrive
  during setup, and the startup replay delivers the state afterwards. Fixed Sonic's last errors.
- **init (value) / update (value) get vector copies** (`dynamicToJsCopy`, temporal instantiate). With the live
  binding, Clementine's audio scale script (`initialScale = value` in init, `return initialScale.multiply (k)`)
  compounded k every frame and zoomed in endlessly (a regression caught by the 10 s screenshot, never shipped).
  Layer property getters still return live-bound vectors (unchanged).
- Not done: TLOU2 64-bar visualizer needs `thisScene.createLayer/sortLayer` (runtime layer creation: a bigger
  feature). TLOU2 `wallpaper.setBlurLevel` is not a WE API (the script is broken in WE too): leave it.
- Sonic: script errors gone, but the Sonic character layer renders as the big white rectangle (open problem 6).
- Library scan (25 scene wallpapers): registerAudioBuffers 3, enumerateLayers/isScreensaver/getTextureAnimation 1
  (Sonic), createLayer/sortLayer/getLayerIndex 1 (TLOU2), getAnimation 1 (Persona).
- Regression at 10 s (--fps 30, DELAY=300) vs installed pkgrel 7 (which has the delay fix): clean; only clocks,
  motion and Clementine's now audio-reactive effects differ.

### Round 6 (2026-12-14, pkgrel 7): shutdown crash (heap corruption) FIXED
Symptom: Persona and Sonic aborted at every stop ("corrupted size vs. prev_size while consolidating", or exit 139),
i.e. on every wallpaper switch/reload. Found with an AddressSanitizer build (`build-asan/`, see below):
heap-use-after-free in `~ScriptEngine`. It deletes the vector adapters (`m_adapters.vec3.reset ()`) and *then*
calls `JS_FreeRuntime`, whose final GC finalizes Vec2/3/4 objects scripts still hold (Persona's/Sonic's
colour-transition media scripts keep `event.primaryColor` in module state); `vector_finalizer` then called
`adapter.free (id)` on the deleted adapter. Fix (Scripting/Adapters/VectorAdapter.cpp): each vector's opaque
container records its adapter's `m_instanceId`, and the finalizer only calls back while that id is still in
`vectorAdapterInstances` (the adapter's destructor unregisters itself, and its `m_values` already freed the values).
Verified with ASan: Persona and Sonic run 25 s and stop with SIGTERM, 0 ASan errors and exit status 0
(before: use-after-free). ASan sweep, all 0 errors / exit 0: the other five scripted wallpapers (20 s each) and
Persona with the user's properties through a fake track switch with cover downloads (30 s).
Pitfall: `wallpaper.sh`'s `lwe_stop` does `pkill -f '^\./linux-wallpaperengine'`, which also kills hidden test
runs when the user switches wallpapers (seen as an extra "Stop requested by signal 15" in the log).

**ASan build** (separate from the release `build/`): configure once with
`cmake -B build-asan -S dev -DCMAKE_BUILD_TYPE=Debug -DCMAKE_{C,CXX}_FLAGS="-fsanitize=address -fno-omit-frame-pointer -g -O1 -Wno-builtin-macro-redefined" -DCMAKE_{EXE,SHARED}_LINKER_FLAGS=-fsanitize=address`
(spell out the C/CXX and EXE/SHARED variants), then `cmake --build build-asan -j$(nproc)`.
`tools/asanrun.sh <workshop id> <seconds> [args]` runs it hidden with the dummy SDL audio driver, stops it with
SIGTERM (as wallpaper.sh does) and prints the ASan error count and exit status; full report in `scratch/asan_<id>.log`.
Use it for any crash/corruption hunt before guessing from a release backtrace.

### Round 5 (2026-12-14, pkgrel 6): album cover on track change
Symptom (pkgrel 5): after boot the cover showed; after skipping to the next song the media player showed only the
placeholder (the notification had the art); reloading the wallpaper brought the art back. Three causes:
Files: Render/Objects/Effects/CPass.cpp, Application/ApplicationContext.cpp, Data/Model/DynamicValue.{h,cpp},
Data/Parsers/DynamicValueParser.cpp, Scripting/ScriptEngine.{h,cpp}, Scripting/resources/builtins.js.
- **CPass::resolveTexture0 bug (upstream)**: `auto& chain = it->second; ... chain = chain->next;` walked a *reference*
  into `m_textures`, so a texture that was not ready for one frame was replaced in the map by the next entry in its
  chain for good. On a track change `$mediaThumbnail` is not ready while the new cover downloads, so texture slot 0
  fell back to `util/white` (the placeholder) until reload. Now a copy. (bindTextureOverrides already copied.)
- **Property keyframe animations** were not supported: `getAnimation ()` was a no-op stub. Persona's cover (object
  818, effect blendgradient 931) crossfades from `$mediaPreviousThumbnail` to the new cover by animating
  `multiply` 1 -> 0 (`mode single`, `startpaused`, 50 of 60 frames at 30 fps), started by
  `mediaThumbnailChanged () { thisObject.getAnimation ().play (); }`. With the stub, multiply stayed 1 = the old cover.
  Now: DynamicValueParser keeps a scripted value's `"animation"` block (`DynamicValue::setAnimation`, JSON text);
  ScriptEngine builds a `__PropertyAnimation` (builtins.js: bezier keyframes c0..c3, single/loop/mirror, fps,
  play/pause/stop/isPlaying/getFrame/setFrame/frameCount/rate) per module, exposes it as `__currentAnimation`
  while that module runs (`enterModule`), and each tick calls `__advance ()` and stores the value *before* the
  module's `update ()`. Only properties with a script get this; plain keyframed properties without a script
  are still static (not implemented).
- **Media events were all re-sent on every change**, including the 2 s position poll, so mediaThumbnailChanged
  (which restarts the crossfade) fired every 2 s. `notifyMediaUpdate (media, events)` now sends only the events
  whose data changed (`m_mediaSent`, `changedMediaEvents`); the album-art listener always sends the thumbnail
  event; the startup replay sends all.
- Verified with `tools/covertest.sh` (fake player switches red cover A -> blue cover B, served over local http,
  with `XDG_CACHE_HOME` pointed at `scratch/cache` so the user's cover cache is untouched): the screenshot after
  the switch shows "Test Track 2" and the blue cover.

**`--screenshot-delay` was clamped to 5 frames** (ApplicationContext.cpp, upstream). Every earlier harness
screenshot "with delay 150" was really frame 5. This very likely explains the "screenshot misses the sakura petals"
mystery below: at emitter rate 5/s nothing has spawned by frame 5, while rate 250 fills the pool at once. The clamp
is now 216000 frames. Frames render as fast as possible in the hidden harness, so `--fps 30` is needed for a delay
in real time (600 frames ~ 20 s). Old builds (/opt, pkgrel <= 5) still clamp: compare old vs new only at DELAY=5.

### Third round (packaged in pkgrel 4)
Test helpers are kept in `tools/` (the scratchpad is wiped on reboot; test output now goes to the durable
`~/Ricelin/pkgs/linux-wallpaperengine-git/scratch/`, pass `S=<dir>` to shot.sh/regress.sh):
- `covertest.sh <bindir> <name>` (Persona with the user's DP-1 properties, fake track switch; `DELAY`, `T1`, `T2`)
- `fakeswitch.py <artA> <artB> [t1] [t2] [life]` (fake MPRIS player that emits track A then B)
- `colorcount.py <png>` (red/blue test-cover pixel counts)
- `shot.sh <bindir> <workshop id> <name> [args]`
- `shotdir.sh <bindir> <dir> <name> [args]`
- `regress.sh` (old vs new on six wallpapers)
- `fakempris.py [Paused|Playing]`
- `extract-pkg.py <scene.pkg> <outdir>`

The scripts write screenshots to the hardcoded `S=` scratch path; change it if that folder is gone. Rebuild the
test copies with `extract-pkg.py` (+ copy project.json) and, for music, regenerate **stereo** tones with
`ffmpeg -f lavfi -i sine=frequency=N:duration=3 -ac 2 -ar 44100 -c:a libvorbis <file>`.
Uncommitted dev/ changes since pkgrel 3 (need an old-vs-new regression pass before packaging):
- ScriptEngine `jsToDynamicValue`: z/w of script vectors were never read. Every scripted Vec3 had z = 0 (scripted
  colours lost blue). Fixed. Side effect: scripted origin z now arrives (Persona's date sets z = 50), so
  CText now draws at z = 0 like CImage.
- CParticle:
  - Origin and scale are resolved through parent groups (`resolveSceneOrigin`/`resolveParentScale`, every frame).
  - Perspective particles (`flags & 4`): the eye distance is now `(h/2)/tan(fov/2)`, so z = 0 matches the 2D
    scene. A fixed z = 1000 zoomed them ~2.3x around the centre.
  - `getColor4` returns the colour override with alpha 1. A vec3 default had alpha 0.
- Test helpers in the scratchpad: `shotdir.sh <bindir> <wallpaper dir> <out> [args]`. The engine's VFS doesn't
  follow symlinks, so copy files. `pfull/` is the full extracted Persona pkg (copy it, edit scene.json/presets,
  run on the copy).

- **"Now Playing..." label** fixed: DynamicValueParser read any string with spaces as a vector ("Now Playing..."
  counted as 2 components), which lost the text. Only all-numeric strings are vectors now. Verified on screen.
- **Music playlists** (CSound + AudioStream):
  - Every track of a sound layer gets its own paused stream up front.
  - A playlist (several sounds) plays them one after another in a shuffled order, reshuffled each round with no
    immediate repeat (AudioStream "hold at end" mode: the reader rewinds and waits, `hasFinished`, `rearm`).
  - Streams are never deleted at runtime: `~AudioStream` waits on a condition only the mixer signals, so that
    could hang.
  - "Random": a single looping track that a script started, while a user property is "random", re-runs the
    scripts' `applyUserProperties` with those properties when it ends (`ScriptEngine::reapplyRandomProperties`),
    so Persona picks another song.
  - Test fixture: Persona with 3 s stereo tones (`extract-pkg.py` + ffmpeg, see above). Verify on the real mixer
    with `SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=<file>` (raw float32 stereo 48 kHz) and an FFT per 0.5 s: never use
    the pulse driver for tests, stream-restore sends it to the user's speakers even with PULSE_SINK set.
  - **Status: WORKING (round 4, 2026-12-14).** What was wrong:
    - CSound::render () only ran for visible objects in the render order. The bookkeeping is now `CSound::tick ()`,
      called by CScene every frame for every sound.
    - `AudioStream::decodeFrame` used a function-static `audio_pkt_size` shared by every stream (17 on Persona):
      now the member `m_audioPktSize`.
    - `dequeuePacket` blocked on a condition variable inside the SDL mixer callback, so a held-at-end playlist
      track stalled the whole mixer. It never blocks now (returns false), decodeFrame returns 0, and the mixer
      leaves the rest of that period silent instead of spinning.
    - Verified: music=17 plays one tone at a time, a new shuffled one every 3 s; music=random re-rolls each time a
      song ends.
- **Mono .ogg crash: FIXED.** `resampleAudio` sized its output buffer with the input channel count (new FFmpeg
  channel-layout API branch); swr writes the device channel count, so mono input overflowed the heap.
- Testing note: the media widget only shows while an MPRIS player exists. `fakempris.py [Paused|Playing]`
  provides one for 2 minutes.

**Perspective particle camera (round 4, general fix):** perspective particles (`flags & 4`: rain, snow, petals)
now use the scene's `general.perspectiveoverridefov` (falling back to `general.fov`), `general.nearz`, and
far = max(`general.farz`, eye distance + max(w, h)), as we-layerd's renderer does. Before, they used the
`camera` block's nearz/farz/fov, which scenes usually leave out: near = 0 (a degenerate projection, every particle
at NDC z = 1) and fov 50 instead of e.g. Persona's 95. The main (ortho) camera is unchanged. New model fields:
`projection.{perspectiveOverrideFov, generalFov, generalNearz, generalFarz}`; `Camera::getParticle*`.

**Sakura petals (1180/2301/8876/9563): FIXED in pkgrel 4 (user-confirmed 2026-12-14).** Not visible on pkgrel 3,
visible on pkgrel 4, so the perspective-particle camera fix (fov/nearz) is what fixed them. During the red-shader
tests the user SAW the red quads moving on DP-1 while the `--screenshot` PNGs had 0 red pixels: the engine draws
them, the screenshot path misses them (likely captured from another buffer/frame than what is presented).
> UPDATE (round 5): the cause is most likely the 5-frame clamp on `--screenshot-delay` (see round 5), not the
> capture path. Re-test with the new build, `--fps 30` and a real delay before trusting anything below.
> WARNING: `--screenshot` (shot.sh/shotdir.sh) does NOT capture these particles
> even with the user's exact saved settings, while the live wallpaper does. Every "invisible" result below came from
> that harness and is unreliable. Unknown whether pkgrel 4 (particle-camera fix) fixed them or they already worked
> live. Before more petal work, find out why the harness misses them (compare a live frame grab, e.g. grim on
> DP-1, with the harness screenshot of the same settings). Also seen: timeofday=2 plus sakurapetals,
> sakurapetals2 and weather=2 together rendered as day in the harness (each alone gave night): unexplained.
> The user's saved Persona timeofday is now 1 (Sunset).
>
> (FIXED in round 6 / pkgrel 7) Persona and Sonic aborted at shutdown with "corrupted size vs. prev_size while
> consolidating": a use-after-free in ~ScriptEngine, see round 6.

Old findings (round 4, harness-based, see warning):
- Their parent groups `Transform-SAKURA(-NIGHT)` are bound to the user properties `sakurapetals` /
  `sakurapetals2` (default false). Earlier tests never set them, so most earlier "still invisible" results are void.
  Day petals (1180/2301) count = 1 only for timeofday 0/1; night ones (8876/9563) otherwise.
- They are drawn *before* TRAIN_CLEAN (260): in the real scene they are outside the train, visible only through
  the windows, at 15-30 px on a 2560 screen.
- With the properties on: particles are alive, ~30 on screen per the CPU-side MVP, vertex data valid, no GL errors,
  GL state identical to cases that draw. Isolated (`--render-debug object=1180`) they still draw nothing.
- Snow's preset on object 1180 draws. The sakura preset on snow's object does not. Snow's texture/material in the
  sakura preset does not help. Swapping only the emitter for snow's makes it draw; of the emitter fields only
  `rate` (5 -> 250) does it, which fills the pool at once. Static flat petals (j1 test) draw at ~45% opacity.
- Texture `particle/nature/rosepetals` is fine: 512x128, 5 frames in one row, opaque petals; spritesheet vars
  `g_RenderVar1 = (0.2, 1, 5, 1.25)` are right.
- **Solid-red shader test (reliable method):** copy the stock genericparticle.vert/.frag into the test copy's
  `shaders/` as `redparticle.*`, make the frag end with `gl_FragColor = vec4(1,0,0,1);`, and point the material's
  `"shader"` at `redparticle` (overriding `shaders/genericparticle.frag` by name does NOT load). Results on DP-1:
  rate 250 -> 131k red px; the real preset (rate 5) -> **0 red px**, also with: spawn moved on screen, no motion,
  no rotation, maxcount 5 (pool full), early (45 frames) or late (360 frames) screenshot, X scale +1. So with
  rate 5 the quads are not rasterized at all although valid vertex data and index counts reach glDrawElements with
  no GL error. In the rate-250 case the red quads appear top-left while the CPU-side MVP puts the spawn lower-left
  (a Y mirror between the CPU estimate and the GPU/screenshot). Next step needs a GPU capture (apitrace/RenderDoc)
  of one frame of `rr_e_big` vs `rr_c_rate`.
- Ideas not tried yet: dump the framebuffer right after the 1180 draw (glReadPixels) to see if the pixels are
  written and later overwritten; a solid-colour fragment override that is proven to load (the override in the
  scene's shaders/ dir showed 0 red pixels even in a case that draws, so it probably didn't load); compare with
  we-layerd's `ParticleSystem.cpp` emission/initialisers (`/scratchpad/ext/wer`, re-clone
  github.com/Aromatic05/wallpaper-engine-renderer).
- Test-tool pitfalls found: `--render-debug` honours only one value even though it is declared `.append ()`
  (repeat skip-object doesn't work: hide layers by editing scene.json in a copy instead). Tests now render on
  HDMI-A-2 (portrait): only the middle third of a 16:9 scene is visible there (|NDC x| < 0.32).

## Open problems
1. (FIXED round 13) **Samurai (2311315748) split screen**: VHS fullscreen layer 481 (`--set-property vhseffect=false` removes it).
   Wrong UV/scale when a fullscreen layer samples the scene.
2. (looks right as of round 13) **Samurai logo position**: object 27 origin "parenting" script. Re-check: the vector getter, thisLayer and
   WEMath fixes above may have fixed it.
3. Persona leftovers:
   - (fixed in pkgrel 5, track changes fixed in pkgrel 6 / round 5) Album cover. `$mediaThumbnail` existed upstream but only read `file://` art URLs;
     Spotify sends `https://i.scdn.co/...`. DBusMediaSource now downloads http(s) covers with the system `curl`
     (posix_spawnp, no shell, 15 s, 20 MB, http/https only) in a detached thread into
     `$XDG_CACHE_HOME/linux-wallpaperengine/covers/<hash>` (pruned past 200 files), then hands `file://` on via
     `update ()` -> `pollCoverFetch ()` on the main thread. Verified with Spotify on Persona.
   - (fixed in round 3) the "Now Playing..." label.
   - Sakura/birds/stars not individually checked.
   - Text blur effects unsupported.
4. (fixed in round 4) Shuffle playlist / random music cycling.
5. (mostly FIXED in round 7, only TLOU2 left) Newly wired scripts that still fail to load (`TypeError: not a function`; they keep their default value):
   - Clementine 2826643824: effect pass constants and particle `instanceoverride_rate`.
   - Sonic 2890355714: `origin_752` media script.
   - TLOU2 2961962338: `effect_52_visible_13` ("wallpaper is not defined") and `visible_251`.
   Likely missing engine APIs: check what the scripts call.
6. Sonic: a big white rectangle covers the lower left (same in the old build); its media text now sits in the
   player box but may be oversized. Pixel Cyberpunk's clock moved to the top and grew with the Y-up/300dpi text fix.
7. CText still has an unused `initScriptLayer()` / `m_layerHandle`.

The user's Persona settings in wallpaper-engine.json include music, weather, date1x/yposition, datetime, railingscrollingspeed, character.
date1 position is (872, 421): with Y-up now correct that is lower-left; the user may want to re-adjust it.

## Ricelin pill work (2026-12-14, Quickshell config, live-reloaded, not packaged)
Burn-in care for the user's OLED, in `~/.config/quickshell/pill/` (user-owned, edit directly, nothing committed):
- **Pill auto-hide** (shell.qml overlay): after `Flags.pillHideDelay` s at rest the pill slides up to a thin line
  (`hideLine`), the exclusive zone shrinks to `lineReserve` so windows grow (dynamic-island style), hover the line
  to reveal. Busy = modal/hover/held/non-rest mode/recording; a toast does not reveal a collapsed pill unless
  `Flags.pillHideToasts`. Settings > Pill > Behaviour > Auto-hide (+ Pixel shift: +-6 px x / 0-2 px y every 4 min).
  Hover-menu module `autohide` (PillModules.qml, HoverIcon `leftAction`), hover action `toggle-autohide`,
  IPC `qs -c pill ipc call pill autoHide`.
- **Wallpaper page** (App/PageWallpaper.qml, pageId `wallpaper`, tabs Pick / Cycling / Live) replaced
  PageLiveWall.qml + PageWallCycle.qml (both in the trash). Pick applies a thumbnail to a chosen monitor
  (`Walls.apply`); Cycling = `Singletons/WallCycle.qml` (timer, pool in `Flags.wallCyclePool`, each/same mode,
  instantiated from shell.qml `wallCycleRunning`); Live = the old live-wallpaper settings. Routes may name a tab
  (`"wallpaper:Live"`, AppWindow.present). IPC: `liveWall`, `wallCycle`, `wallPick` (open tabs), `wallNext`.
- Fixed 2026-12-14: with "Notifications reveal the pill" off, a toast still popped the collapsed pill (binding glitch:
  `pillBusy` read a stale `toastWhileHidden` on the mode change). The exemption is now inlined in `pillBusy` and the
  un-collapse is deferred with `Qt.callLater`. Tested both toggle states.
- Possible loose end: the `liveWall` route landed on the Cycling tab once in testing while the user was using the
  window; unconfirmed.

- Fixed 2026-12-14 (late): Spotify track changes still revealed the collapsed pill. They are not toasts but the
  OSD (`pill.mode === "osd"`, kind "track"). Pill.qml now exposes `osdKind`; `pillBusy` in shell.qml exempts the
  automatic OSDs (track, battery) under the same "Notifications reveal the pill" setting. Volume/brightness/
  workspace OSDs (user actions) still reveal it. Quickshell reloaded cleanly; not yet seen on a real track change.

- Added 2026-12-20: per-monitor auto-hide. `Flags.pillHideOn` (output name, "" = all screens; a disconnected name
  counts as all). shell.qml overlay `hideHere` gates the timer, `autoHidden` and the pill input region. Settings >
  Pill > Behaviour > Auto-hide > "Hide on" (shown only with 2+ screens). Reloaded clean; user still to try it.
