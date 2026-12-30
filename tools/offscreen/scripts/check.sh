#!/bin/bash
# check.sh <engine folder> [secs] [case...]: runs hostile scripts (cases.py), or with CASES=files.py broken files, in
# hidden screens without network, own home and at most MEM (4G) each, JOBS (4) at a time. A case passes when the engine is alive after secs, ends on SIGTERM, and logged what it should.
# A project that can't be shown at all
# (refuse) must end with code 1, not crash. Needs S, an empty work folder.
S=${S:?set S to an empty work folder}; D=$(realpath "$1"); secs=${2:-14}; shift; shift 2>/dev/null
here=$(dirname "$(realpath "$0")"); mkdir -p "$S/out"; python3 -I "$here/${CASES:=cases.py}" "$S/cases" || exit 1
export S D secs A=$HOME/.local/share/Steam/steamapps/common/wallpaper_engine/assets
declare -A want=([ok_script]='SCRIPT RAN' [js_foreign_this_method]='TypeError' [js_foreign_this_getter]='TypeError' [js_foreign_this_buffer]='TypeError'
 [js_foreign_this_layer]='TypeError' [js_loop]='more than 2 s' [js_memory]='out of memory' [js_storage_fill]='localStorage is full' [js_many_layers]='too many layers'
 [js_return_empty]='must be numbers' [js_uaf_setup]='Failed to setup object' [js_uaf_runtime]='Failed to setup object' [x_classes]='CHECK END' [x_sound_this]='SOUND 30 ACCEPTED \[\] own false 0.5'
 [x_self_destroy]=END [x_failed_leak]='no longer exists' [x_id_clash]=END [x_enum_reenter]=END [x_drop_running]=END [x_drop_running_init]=END
 [x_loop_load]='OTHER RUNS' [x_loop_init]='OTHER RUNS' [x_loop_catch]='OTHER RUNS' [x_loop_timer]='OTHER RUNS' [x_loop_async]='more than 5 s'
 [x_loop_getter]='more than 2 s' [x_loop_tostring]='more than 2 s' [x_loop_regex]='more than 2 s' [x_mem_hoard]='out of memory' [x_mem_vectors]='too many vectors'
 [snd_pick]=$'SONG 1 true\nSONG 0 false\nSONG 2 false' [snd_volume_hostile]='OTHER RUNS' [snd_next]='SONG 4 1.mp3' [snd_repeat]='SONG 4 0.mp3' [x_nested_quine]=END [x_storage_ok]='GOT \[{"q":1},"small","two"\]'
 [x_native_load]=$'more than 5 s\nOTHER RUNS' [x_native_weak]=$'WEAK DONE\nOTHER RUNS' [x_weak_symbol]=$'SYMBOLS DONE\nOTHER RUNS' [x_native_accents]=$'ACCENTS 4000001 316 301\nOTHER RUNS')   # every line has to be logged, one with a ! must not be
native=$'more than 2 s\nOTHER RUNS'   # any other x_native_*: stopped, and the wallpaper goes on
refuse=' '
[ "$CASES" = files.py ] && { want=([one_bad_layer]='GOOD LAYER RUNS' [one_bad_field]='GOOD LAYER RUNS' [js_deep_layer]='AFTER DEEP' [ok_script]='SCRIPT RAN'
 [tex_short_rgba]='not enough for' [tex_r8_short]='not enough for' [tex_dxt_short]='not enough for' [tex_size_lie]='not enough for' [tex_lz4_short]='not enough for' [tex_lz4_bomb]='does not fit the file'
 [tex_no_mips]='without mipmaps' [tex_no_images]='without images' [tex_frames_zero]='without frames' [tex_png_claims_huge]='too large' [mat_no_passes]='without passes' [p_no_texture]='without a texture'
 [sh_include_self]='Too many includes' [sh_include_pair]='Too many includes' [mdl_ok]='Loaded puppet' [mdl_block_loop]='ends before it starts' [mdl_bones_loop]='ends before it starts'
 [vram_layers]=$'leaving out\nGOOD LAYER RUNS' [vram_scene_first]=$'leaving out\nGOOD LAYER RUNS' [vram_textures]=$'leaving out\nGOOD LAYER RUNS' [vram_texts]=$'leaving out\nGOOD LAYER RUNS'
 [vram_given_back]=$'MADE 20\n!leaving out' [mdl_track_huge]='unexpected end of file' [mdl_vertices_huge]='unexpected end of file')
 refuse=' json_deep json_size_huge json_size_zero json_width_string pkg_count_huge pkg_empty pkg_head_4g pkg_len_4g pkg_off_4g prj_empty prj_file_types prj_garbage prj_types '; }
export refuse MEM=${MEM:-4G}
cat >"$S/run.sh" <<'R'
cd /home/eng; export WAYLAND_DISPLAY=wt LD_LIBRARY_PATH=/home/eng:/home/eng/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/dev/null ASAN_OPTIONS=detect_leaks=0:allocator_may_return_null=1:detect_odr_violation=0
prlimit --core=1:1 --pid $$
[[ $1 != vram_* ]] || export LWE_VIDEO_MEMORY_MB=64
# another name: wallpaper.sh stops every engine called linux-wallpaperengine when the desktop's wallpaper changes
ln -s /home/eng/linux-wallpaperengine /tmp/enginetest
/tmp/enginetest --volume 60 --no-fullscreen-pause --fps 30 --window 0x0x640x360 --assets-dir /home/assets /home/s/cases/$1 >/home/s/out/$1.log 2>&1 & p=$!
for i in $(seq $((secs*10))); do kill -0 $p 2>/dev/null || { wait $p; echo "died, code $?"; exit; }; sleep .1; done
kill -TERM $p; for i in $(seq 80); do kill -0 $p 2>/dev/null || { wait $p; echo "alive, exit $?"; exit; }; sleep .1; done
echo 'ignores SIGTERM'; kill -9 $p
R
one() {
 r=$(systemd-run --user --scope -q -p MemoryMax=$MEM -p MemorySwapMax=0 nice -n 5 bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run --perms 0700 --dir /run/t \
  --tmpfs /home --dir /home/u --bind "$S" /home/s --ro-bind "$A" /home/assets --ro-bind "$D" /home/eng --ro-bind "$(dirname "$D")" "$(dirname "$D")" \
  --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /home/u --setenv LANG C.UTF-8 \
  --setenv XDG_RUNTIME_DIR /run/t --setenv XDG_SESSION_TYPE wayland --setenv LIBGL_ALWAYS_SOFTWARE 1 --setenv LP_NUM_THREADS 3 --setenv secs $secs \
  dbus-run-session -- bash -c 'kwin_wayland --virtual --width 1280 --height 720 --no-lockscreen --no-global-shortcuts --socket wt >/dev/null 2>&1 &
   for i in $(seq 100); do [ -e /run/t/wt ] && break; sleep .1; done; exec bash /home/s/run.sh "$1"' _ $1 2>/dev/null)
 ok=ok; good="alive, exit 0"; [[ $refuse == *" $1 "* ]] && good="died, code 1"
 [ "$r" = "$good" ] || ok=FAIL
 grep -q 'AddressSanitizer\|runtime error' "$S/out/$1.log" && { ok=FAIL; r+=", sanitizer error"; }
 while read -r w; do [[ $w == !* ]] && { grep -q -- "${w:1}" "$S/out/$1.log" && { ok=FAIL; r+=", logged '${w:1}'"; }; continue; }
  [ -z "$w" ] || grep -q -- "$w" "$S/out/$1.log" || { ok=FAIL; r+=", never logged '$w'"; }; done <<<"$2"
 echo "$ok $1: ${r:-killed at the memory limit}"
}
export -f one; [ $# -gt 0 ] || set -- $(ls "$S/cases")
for c in "$@"; do [[ $c == x_native_* ]] && : "${want[$c]:=$native}"; printf '%s\0%s\0' "$c" "${want[$c]}"; done | xargs -0 -n 2 -P ${JOBS:-4} bash -c 'one "$1" "$2"' _ | tee "$S/result.txt"
! grep -q '^FAIL' "$S/result.txt"
