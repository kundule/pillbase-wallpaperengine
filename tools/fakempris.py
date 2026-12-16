#!/usr/bin/env python3
"""Minimal fake MPRIS player for testing media widgets: org.mpris.MediaPlayer2.ricelintest, paused, one track."""
import sys
from gi.repository import Gio, GLib

STATUS = sys.argv[1] if len(sys.argv) > 1 else "Paused"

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

metadata = {
    "mpris:trackid": GLib.Variant("o", "/org/ricelin/track/1"),
    "xesam:title": GLib.Variant("s", "Test Track Title"),
    "xesam:artist": GLib.Variant("as", ["Test Artist"]),
    "xesam:album": GLib.Variant("s", "Test Album"),
    "mpris:length": GLib.Variant("x", 200000000),
}


def get_property(conn, sender, path, iface, prop):
    if prop == "Identity":
        return GLib.Variant("s", "Ricelin test player")
    if prop == "PlaybackStatus":
        return GLib.Variant("s", STATUS)
    if prop == "Metadata":
        return GLib.Variant("a{sv}", metadata)
    if prop == "Position":
        return GLib.Variant("x", 10000000)
    return None


def on_bus(conn, name):
    node = Gio.DBusNodeInfo.new_for_xml(XML)
    for iface in node.interfaces:
        conn.register_object("/org/mpris/MediaPlayer2", iface, None, get_property, None)


Gio.bus_own_name(Gio.BusType.SESSION, "org.mpris.MediaPlayer2.ricelintest", Gio.BusNameOwnerFlags.NONE, on_bus, None, None)
GLib.timeout_add_seconds(120, lambda: GLib.MainLoop().quit() or sys.exit(0))
GLib.MainLoop().run()
