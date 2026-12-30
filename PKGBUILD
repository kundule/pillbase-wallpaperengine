# Local build of linux-wallpaperengine with Ricelin's sound-layer patch.
# Based on the AUR linux-wallpaperengine-git PKGBUILD (Maintainer: Alexis Maiquez <aur@almamu.com>).
#
# Own package name so paru never "updates" it back to the unpatched AUR build. It is pinned to the
# upstream commit the patch was written against; to move to a newer engine, bump _commit, rebuild,
# and fix sound-layers.patch if it no longer applies.
#
#   cd ~/Ricelin/pkgs/linux-wallpaperengine-git && makepkg -si
pkgname=linux-wallpaperengine-ricelin
_pkgname=linux-wallpaperengine
_commit=a0ddce58
pkgver=r643.a0ddce58
pkgrel=34
pkgdesc="Wallpaper Engine scenes on Linux, patched for Pillbase (scene scripts, puppets, sound layers, Workshop fixes, faster startup)"
arch=('x86_64')
url="https://github.com/Almamu/linux-wallpaperengine"
license=('GPL-3.0-only')
depends=('lz4' 'ffmpeg' 'mpv' 'glfw' 'glew' 'freeglut' 'libpulse' 'libcups' 'at-spi2-core' 'nss' 'libxcomposite' 'libxdamage' 'nspr')
makedepends=('git' 'cmake' 'sdl2' 'glm' 'wayland-protocols' 'xorg-xrandr')
provides=("linux-wallpaperengine" "linux-wallpaperengine-git")
conflicts=("linux-wallpaperengine" "linux-wallpaperengine-git")
source=("${_pkgname}::git+https://github.com/Almamu/linux-wallpaperengine.git#commit=${_commit}"
        "sound-layers.patch")
sha512sums=('SKIP'
            'SKIP')

prepare() {
    cd "$_pkgname"
    # start from a clean checkout: files the patch adds (Puppet.cpp/.h) survive from the last build otherwise
    git reset --hard -q
    git clean -fdq
    # --force: the patch changes quickjs too, undo that from the last build
    git submodule update --init --recursive --force
    git -c protocol.file.allow=always submodule update
    patch -Np1 -i "$srcdir/sound-layers.patch"
}

build() {
    cmake -B build -S "$_pkgname" \
        -DCMAKE_BUILD_TYPE='Release' \
        -DCMAKE_INSTALL_PREFIX="/opt/${_pkgname}" \
        -Wno-dev \
        -DCMAKE_CXX_FLAGS="-ffat-lto-objects -Wno-builtin-macro-redefined" \
        -DCMAKE_C_FLAGS="-Wno-builtin-macro-redefined"
    cmake --build build
}

package() {
    DESTDIR="$pkgdir" cmake --install build
    # create forwarding script
    install -d -m755 "${pkgdir}/usr/bin"
    cat > "${pkgdir}/usr/bin/${_pkgname}" << EOF
#!/bin/bash
export LD_LIBRARY_PATH="/opt/${_pkgname}/lib:\$LD_LIBRARY_PATH"
cd /opt/${_pkgname}; exec ./${_pkgname} "\$@"
EOF
    chmod +x ${pkgdir}/usr/bin/${_pkgname}
    chmod +x ${pkgdir}/opt/${_pkgname}/linux-wallpaperengine
    # the licences of the engine and of everything built into it or shipped beside it
    local ext="$srcdir/$_pkgname/src/External" lic="$pkgdir/usr/share/licenses/$pkgname" cef name
    cef=$(echo "$srcdir"/build/cef/cef_binary_*/)
    install -Dm644 "$srcdir/$_pkgname/LICENSE" "$lic/LICENSE"
    install -Dm644 "$cef/LICENSE.txt" "$lic/CEF.txt"
    install -Dm644 "$cef/CREDITS.html" "$lic/Chromium-CREDITS.html"
    install -Dm644 "$ext/kissfft/COPYING" "$lic/kissfft.txt"
    cat "$ext/kissfft/LICENSES/BSD-3-Clause" >> "$lic/kissfft.txt"
    install -Dm644 "$ext/glslang-WallpaperEngine/LICENSE.txt" "$lic/glslang.txt"
    install -Dm644 "$ext/SPIRV-Cross-WallpaperEngine/LICENSE" "$lic/SPIRV-Cross.txt"
    install -Dm644 "$ext/json/LICENSE.MIT" "$lic/nlohmann-json.txt"
    for name in argparse MimeTypes stb quickjs; do
        install -Dm644 "$ext/$name/LICENSE" "$lic/$name.txt"
    done
    for name in "$srcdir/$_pkgname"/protocols/*.xml; do
        { basename "$name"; sed -n '/<copyright>/,/<\/copyright>/p' "$name"; } >> "$lic/wayland-protocols.txt"
    done
    chmod 644 "$lic/wayland-protocols.txt"
    # Ricelin per-wallpaper scene patches (read from <engine dir>/patches/<workshop id>.json)
    install -Dm644 -t "${pkgdir}/opt/${_pkgname}/patches" "$startdir"/scene-patches/*.json
}
