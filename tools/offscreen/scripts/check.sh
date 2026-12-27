#!/bin/bash
# check.sh <engine folder> [secs] [case...]: runs hostile scripts (cases.py) in hidden screens without network, own home
# and at most 4 GB each. A case passes when the engine is alive after secs, ends on SIGTERM, and logged what it should.
# Needs S, an empty work folder. x_native_*: loops inside one QuickJS call cannot be stopped, only SIGTERM ends them.
S=${S:?set S to an empty work folder}; D=$(realpath "$1"); secs=${2:-14}; shift; shift 2>/dev/null
here=$(dirname "$(realpath "$0")"); mkdir -p "$S/out"; python3 -I "$here/cases.py" "$S/cases" || exit 1
export S D secs A=$HOME/.local/share/Steam/steamapps/common/wallpaper_engine/assets
declare -A want=([ok_script]='SCRIPT RAN' [js_foreign_this_method]='TypeError' [js_foreign_this_getter]='TypeError' [js_foreign_this_buffer]='TypeError'
 [js_foreign_this_layer]='TypeError' [js_loop]='more than 2 s' [js_memory]='out of memory' [js_storage_fill]='localStorage is full' [js_many_layers]='too many layers'
 [js_return_empty]='must be numbers' [js_uaf_setup]='Failed to setup object' [js_uaf_runtime]='Failed to setup object' [x_classes]='CHECK END' [x_sound_this]='SOUND 30 ACCEPTED \[\] own false 0.5'
 [x_self_destroy]=END [x_failed_leak]='no longer exists' [x_id_clash]=END [x_enum_reenter]=END [x_drop_running]=END [x_drop_running_init]=END
 [x_loop_load]='OTHER RUNS' [x_loop_init]='OTHER RUNS' [x_loop_catch]='OTHER RUNS' [x_loop_timer]='OTHER RUNS' [x_loop_async]='more than 5 s'
 [x_loop_getter]='more than 2 s' [x_loop_tostring]='more than 2 s' [x_loop_regex]='more than 2 s' [x_mem_hoard]='out of memory' [x_mem_vectors]='too many vectors'
 [x_nested_quine]=END [x_storage_ok]='GOT \[{"q":1},"small","two"\]')
cat >"$S/run.sh" <<'R'
cd /home/eng; export WAYLAND_DISPLAY=wt LD_LIBRARY_PATH=/home/eng:/home/eng/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/dev/null ASAN_OPTIONS=detect_leaks=0:allocator_may_return_null=1:detect_odr_violation=0
prlimit --core=1:1 --pid $$
./linux-wallpaperengine --volume 60 --no-fullscreen-pause --fps 30 --window 0x0x640x360 --assets-dir /home/assets /home/s/cases/$1 >/home/s/out/$1.log 2>&1 & p=$!
for i in $(seq $((secs*10))); do kill -0 $p 2>/dev/null || { wait $p; echo "died, code $?"; exit; }; sleep .1; done
kill -TERM $p; for i in $(seq 80); do kill -0 $p 2>/dev/null || { wait $p; echo "alive, exit $?"; exit; }; sleep .1; done
echo 'ignores SIGTERM'; kill -9 $p
R
one() {
 r=$(systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 nice -n 5 bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run --perms 0700 --dir /run/t \
  --tmpfs /home --dir /home/u --bind "$S" /home/s --ro-bind "$A" /home/assets --ro-bind "$D" /home/eng --ro-bind "$(dirname "$D")" "$(dirname "$D")" \
  --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /home/u --setenv LANG C.UTF-8 \
  --setenv XDG_RUNTIME_DIR /run/t --setenv XDG_SESSION_TYPE wayland --setenv LIBGL_ALWAYS_SOFTWARE 1 --setenv LP_NUM_THREADS 3 --setenv secs $secs \
  dbus-run-session -- bash -c 'kwin_wayland --virtual --width 1280 --height 720 --no-lockscreen --no-global-shortcuts --socket wt >/dev/null 2>&1 &
   for i in $(seq 100); do [ -e /run/t/wt ] && break; sleep .1; done; exec bash /home/s/run.sh "$1"' _ $1 2>/dev/null)
 ok=ok; [ "$r" = "alive, exit 0" ] || ok=FAIL
 grep -q 'AddressSanitizer\|runtime error' "$S/out/$1.log" && { ok=FAIL; r+=", sanitizer error"; }
 [ -z "$2" ] || grep -q -- "$2" "$S/out/$1.log" || { ok=FAIL; r+=", never logged '$2'"; }
 echo "$ok $1: ${r:-killed at the memory limit}"
}
export -f one; [ $# -gt 0 ] || set -- $(ls "$S/cases")
for c in "$@"; do printf '%s\0%s\0' "$c" "${want[$c]}"; done | xargs -0 -n 2 -P 4 bash -c 'one "$1" "$2"' _ | tee "$S/result.txt"
! grep -q '^FAIL' "$S/result.txt"
