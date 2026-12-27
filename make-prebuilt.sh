#!/usr/bin/env bash
# Builds the package that goes on the GitHub release, for computers that should not compile it themselves:
#
#   bash make-prebuilt.sh [work folder]
#
# Unlike a plain makepkg this doesn't use this computer's makepkg.conf (which may say -march=native, and then the
# result crashes on other processors), and nothing about this computer ends up inside: it builds in /build with an
# empty home, and .BUILDINFO lists only what the recipe asks for, not every installed package.
#
# Leaves the package and prebuilt.json in the work folder (default: ./prebuilt). pillbase-pkgs.py reads
# prebuilt.json from the main branch, so upload the package to the release first and push prebuilt.json after.
# Environment: JOBS, compile jobs at once (default: one per 2 GB of free memory).
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
work=${1:-$here/prebuilt}
mkdir -p "$work"
work=$(cd "$work" && pwd)
free_kb=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
jobs=${JOBS:-$(( free_kb / 2097152 ))}
[ "$jobs" -ge 1 ] || jobs=1
[ "$jobs" -le "$(nproc)" ] || jobs=$(nproc)

rm -rf "$work/build"
mkdir -p "$work/build/home" "$work/build/bin"
cp -r "$here/PKGBUILD" "$here/sound-layers.patch" "$here/scene-patches" "$work/build/"

# shellcheck disable=SC1091
names=$(source "$here/PKGBUILD"; printf '%s\n' "${depends[@]}" "${makedepends[@]}")

cat > "$work/build/makepkg.conf" <<CONF
DLAGENTS=('https::/usr/bin/curl -qgb "" -fLC - --retry 3 --retry-delay 3 -o %o %u')
VCSCLIENTS=('git::git')
CARCH="x86_64"
CHOST="x86_64-pc-linux-gnu"
CFLAGS="-march=x86-64 -mtune=generic -O2 -pipe -fno-plt -fexceptions -Wp,-D_FORTIFY_SOURCE=3 -fstack-clash-protection -fcf-protection"
CXXFLAGS="\$CFLAGS"
LDFLAGS="-Wl,-O1 -Wl,--sort-common -Wl,--as-needed -Wl,-z,relro -Wl,-z,now -Wl,-z,pack-relative-relocs"
MAKEFLAGS="-j$jobs"
BUILDENV=(!distcc color !ccache check !sign)
OPTIONS=(strip docs !libtool !staticlibs emptydirs zipman purge !debug !lto)
INTEGRITY_CHECK=(sha256)
STRIP_BINARIES="--strip-all"
STRIP_SHARED="--strip-unneeded"
STRIP_STATIC="--strip-debug"
COMPRESSZST=(zstd -c -T0 -19 -)
PACKAGER="Pillbase"
PKGEXT='.pkg.tar.zst'
SRCEXT='.src.tar.gz'
CONF

# makepkg records every installed package in .BUILDINFO; answer that question with the recipe's own only
cat > "$work/build/bin/pacman" <<PAC
#!/bin/sh
if [ "\$#" = 1 ] && { [ "\$1" = "-Q" ] || [ "\$1" = "-Qi" ]; }; then
    exec /usr/bin/pacman "\$1" $(printf '%s' "$names" | tr '\n' ' ')
fi
exec /usr/bin/pacman "\$@"
PAC
chmod +x "$work/build/bin/pacman"

nice -n 10 bwrap --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/bin /sbin --symlink usr/lib /lib \
    --symlink usr/lib /lib64 --ro-bind /etc /etc --ro-bind /var /var --ro-bind-try /opt /opt \
    --ro-bind-try /run/systemd/resolve /run/systemd/resolve --proc /proc --dev /dev --tmpfs /tmp \
    --bind "$work/build" /build --chdir /build \
    --unshare-pid --die-with-parent --clearenv \
    --setenv HOME /build/home --setenv PATH /usr/local/bin:/usr/bin:/usr/bin/core_perl --setenv LANG C.UTF-8 \
    --setenv PACMAN /build/bin/pacman --setenv CMAKE_BUILD_PARALLEL_LEVEL "$jobs" --setenv TERM "${TERM:-dumb}" \
    makepkg --config /build/makepkg.conf --force --noconfirm

file=$(cd "$work/build" && ls ./*.pkg.tar.zst | head -n1)
file=${file#./}
mv "$work/build/$file" "$work/$file"
listed=$(bsdtar -xOf "$work/$file" .BUILDINFO | grep -c '^installed = ' || true)
if [ "$listed" -gt "$(printf '%s\n' "$names" | wc -l)" ]; then
    echo "The package lists $listed packages of this computer; don't publish it" >&2
    exit 1
fi
version=$(bsdtar -xOf "$work/$file" .PKGINFO | sed -n 's/^pkgver = //p')
sum=$(sha256sum "$work/$file" | cut -d' ' -f1)
printf '{\n  "version": "%s",\n  "arch": "x86_64",\n  "file": "%s",\n  "sha256": "%s",\n  "size": %s\n}\n' \
    "$version" "$file" "$sum" "$(stat -c %s "$work/$file")" > "$work/prebuilt.json"
rm -rf "$work/build"
echo "Built $work/$file"
