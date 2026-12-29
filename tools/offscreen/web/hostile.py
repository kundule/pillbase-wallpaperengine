"""hostile player: odd types and files, then a good cover. hostile.py <dir> <good|onlyhostile>"""
import sys
from gi.repository import Gio, GLib
D,mode=sys.argv[1:]; V=GLib.Variant
XML='<node><interface name="org.mpris.MediaPlayer2.Player"><property name="PlaybackStatus" type="s" access="read"/><property name="Metadata" type="a{sv}" access="read"/><property name="Position" type="x" access="read"/></interface></node>'
def t(art,**k):
    m={"xesam:title":V("s","T"),"xesam:artist":V("as",["A"]),"mpris:length":V("x",200000000),"mpris:artUrl":V("s",art)}; m.update({a.replace('_',':'):b for a,b in k.items()}); return m
good=f"file://{D}/red%20cover.png"
seq=[] if mode=="plain" else [("Metadata",V("a{sv}",t(f"file://{D}/pipe.png"))),("Metadata",V("a{sv}",t("file:///etc/passwd"))),("Metadata",V("a{sv}",t("file:///dev/zero"))),
 ("Metadata",V("a{sv}",t(f"file://{D}/wide.png"))),("Metadata",V("a{sv}",t("file://"+D))),("Metadata",V("a{sv}",t("x",mpris_artUrl=V("i",5),xesam_title=V("as",[]),xesam_artist=V("s","x"),xesam_album=V("x",3),mpris_length=V("s","long")))),
 ("Metadata",V("a{sv}",t("x",mpris_length=V("t",2**64-1),xesam_artist=V("ai",[1,2])))),("Metadata",V("s","nope")),("Metadata",V("i",7)),("PlaybackStatus",V("x",1)),("PlaybackStatus",V("a{sv}",{}))]
if mode!="onlyhostile": seq+=[("Metadata",V("a{sv}",t(good)))]
conn=Gio.bus_get_sync(Gio.BusType.SESSION)
cur={"m":t(f"file://{D}/green.png")}
def get(c,s,p,i,prop): return {"PlaybackStatus":V("s","Playing"),"Metadata":V("a{sv}",cur["m"]),"Position":V("x",10**7)}[prop]
conn.register_object("/org/mpris/MediaPlayer2",Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0],None,get,None)
Gio.bus_own_name_on_connection(conn,"org.mpris.MediaPlayer2.hostile",0,None,None)
def step():
    if not seq: return False
    k,v=seq.pop(0); 
    conn.emit_signal(None,"/org/mpris/MediaPlayer2","org.freedesktop.DBus.Properties","PropertiesChanged",V("(sa{sv}as)",("org.mpris.MediaPlayer2.Player",{k:v},[])))
    print("sent",k,v.get_type_string(),flush=True); return True
# signals with another shape altogether
def odd():
    for b in (V("(i)",(1,)),V("(ss)",("org.mpris.MediaPlayer2.Player","x")),V("(s)",("org.mpris.MediaPlayer2.Player",))): conn.emit_signal(None,"/org/mpris/MediaPlayer2","org.freedesktop.DBus.Properties","PropertiesChanged",b)
    return False
GLib.timeout_add(4000,odd); GLib.timeout_add(5000,lambda:(GLib.timeout_add(500,step),False)[1]); GLib.timeout_add_seconds(40,lambda:sys.exit())
GLib.MainLoop().run()
