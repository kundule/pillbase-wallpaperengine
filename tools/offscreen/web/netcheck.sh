#!/bin/bash
# netcheck.sh <engine folder>: can a web wallpaper, or a page it loads from the internet, reach this computer, the home network
# or Tailscale by any other road than http? The verdict is what the server saw. Needs S, an empty work folder.
# The sandbox has no network. Its own loopback card carries a public address too, and Chromium goes by the address, so
# evil.example.org counts as the internet. Not covered: a real router in between, and local devices with a public IPv6 address.
set -e; S=$(realpath "${S:?set S to an empty work folder}"); export S; D=$(realpath "$1"); here=$(dirname "$(realpath "$0")")
cp -r "$here"/{net,netnav,net.py,net.sh} "$S/"; cp "$S/net/probe.js" "$S/netnav/"; mkdir -p "$S/pki/nssdb" "$S/out"; cd "$S/net"
printf '127.0.0.1 localhost lo.example.org\n93.184.215.14 evil.example.org\n192.168.77.1 lan.example.org\n100.101.102.103 ts.example.org\n' > "$S/hosts"
printf "nameserver 192.168.77.1\n" > "$S/resolv.conf"; printf "hosts: files dns\n" > "$S/nsswitch.conf"
# a test authority only this sandbox trusts: an attacker has a real certificate for a name that points home
k='-newkey rsa:2048 -nodes -days 30'
openssl req -x509 $k -subj /CN=nettest -keyout ca.key -out ca.crt -addext basicConstraints=critical,CA:TRUE 2>/dev/null
openssl req -x509 $k -subj /CN=device -keyout self.key -out self.crt -addext subjectAltName=IP:127.0.0.1 2>/dev/null
openssl req -x509 $k -subj /CN=evil -keyout evil.key -out evil.crt -CA ca.crt -CAkey ca.key -addext basicConstraints=critical,CA:FALSE -addext 'subjectAltName=DNS:*.example.org,DNS:*.dns.example.org' 2>/dev/null
for n in self evil; do cat $n.key $n.crt > $n.pem; done
certutil -N -d "sql:$S/pki/nssdb" --empty-password; certutil -A -d "sql:$S/pki/nssdb" -n nettest -t C,, -i ca.crt
sed 's#--unshare-net##; s#--clearenv#--ro-bind $S/hosts /etc/hosts --ro-bind $S/resolv.conf $(readlink -m /etc/resolv.conf) --ro-bind $S/nsswitch.conf /etc/nsswitch.conf --bind $S/pki $HOME/.pki --ro-bind '"$D $D"' --clearenv#; s#cp -n .*#:#; s#kwinx.log#kwinnet-$3.log#' "$here/../rigx.sh" > "$S/netrig.sh"
one () { unshare --user --map-root-user --net bash -ec 'ip link set lo up; ip link add d0 type dummy; ip link set d0 up; echo 0 > /proc/sys/net/ipv4/ip_unprivileged_port_start
    ip addr add 93.184.215.14/32 dev lo; ip addr add 192.168.77.1/24 dev d0; ip addr add 100.101.102.103/32 dev d0; ip addr add fd7a:115c:a1e0::1/128 dev d0 nodad
    u=$1 g=$2; shift 2; exec unshare --user --map-user=$u --map-group=$g bash "$@"' _ "$(id -u)" "$(id -g)" "$S/netrig.sh" net.sh "$D" "$1" "$S/$1"; }
one net > "$S/n1" 2>&1 & one netnav > "$S/n2" 2>&1 & wait
grep -hE '^[a-z]+ alive|^exit ' "$S"/n[12] || cat "$S"/n[12]
python3 -I "$here/netreport.py" "$S"/out/net.jsonl "$S"/out/netnav.jsonl && [ "$(cat "$S"/n[12] | grep -c 'exit 0')" = 2 ]
