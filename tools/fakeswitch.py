#!/usr/bin/env python3
"""Fake MPRIS player that changes track: emits Metadata for track A at <t1> s, track B at <t2> s.

usage: fakeswitch.py <artUrlA> <artUrlB> [t1=4] [t2=12] [lifetime=90]
The engine handles PropertiesChanged from any player, so this works even while Spotify is the detected player.
"""
import sys
from gi.repository import Gio, GLib

ART_A, ART_B = sys.argv[1], sys.argv[2]
T1 = float(sys.argv[3]) if len(sys.argv) > 3 else 4
T2 = float(sys.argv[4]) if len(sys.argv) > 4 else 12
LIFE = float(sys.argv[5]) if len(sys.argv) > 5 else 90

XML = """
<node>
  <interface name="org.mpris.MediaPlayer2">
    <property name="Identity" type="s" access="read"/>
  </interface>
  <interface name="org.mpris.MediaPlayer2.Player">
    <property name="PlaybackStatus" type="s" access="read"/>
    <property name="Metadata" type="a{sv}" access="read"/>
    <property name="Position" type="x" access="read"/>
  </interface>
</node>
"""


def track(n, art):
    return {
        "mpris:trackid": GLib.Variant("o", f"/org/ricelin/track/{n}"),
        "xesam:title": GLib.Variant("s", f"Test Track {n}"),
        "xesam:artist": GLib.Variant("as", [f"Test Artist {n}"]),
        "xesam:album": GLib.Variant("s", f"Test Album {n}"),
        "mpris:length": GLib.Variant("x", 200000000),
        "mpris:artUrl": GLib.Variant("s", art),
    }


state = {"meta": track(1, ART_A), "conn": None}


def get_property(conn, sender, path, iface, prop):
    if prop == "Identity":
        return GLib.Variant("s", "Ricelin test player")
    if prop == "PlaybackStatus":
        return GLib.Variant("s", "Playing")
    if prop == "Metadata":
        return GLib.Variant("a{sv}", state["meta"])
    if prop == "Position":
        return GLib.Variant("x", 10000000)
    return None


def emit(meta, label):
    state["meta"] = meta
    body = GLib.Variant("(sa{sv}as)", ("org.mpris.MediaPlayer2.Player", {
        "Metadata": GLib.Variant("a{sv}", meta),
        "PlaybackStatus": GLib.Variant("s", "Playing"),
    }, []))
    state["conn"].emit_signal(None, "/org/mpris/MediaPlayer2", "org.freedesktop.DBus.Properties",
                              "PropertiesChanged", body)
    print(f"emitted {label}", flush=True)
    return False


def on_bus(conn, name):
    state["conn"] = conn
    node = Gio.DBusNodeInfo.new_for_xml(XML)
    for iface in node.interfaces:
        conn.register_object("/org/mpris/MediaPlayer2", iface, None, get_property, None)


Gio.bus_own_name(Gio.BusType.SESSION, "org.mpris.MediaPlayer2.ricelinswitch", Gio.BusNameOwnerFlags.NONE,
                 on_bus, None, None)
GLib.timeout_add(int(T1 * 1000), lambda: emit(track(1, ART_A), "A"))
GLib.timeout_add(int(T2 * 1000), lambda: emit(track(2, ART_B), "B"))
GLib.timeout_add(int(LIFE * 1000), lambda: sys.exit(0))
GLib.MainLoop().run()
