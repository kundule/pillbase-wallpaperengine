"""A playing media player whose cover is on a slow web server; both live only inside the test session."""
import http.server,sys,threading,time
from gi.repository import Gio,GLib
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): time.sleep(6); s.send_response(404); s.end_headers()
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8099),H).serve_forever,daemon=True).start()
X='<node><interface name="org.mpris.MediaPlayer2"><property name="Identity" type="s" access="read"/></interface><interface name="org.mpris.MediaPlayer2.Player"><property name="PlaybackStatus" type="s" access="read"/><property name="Metadata" type="a{sv}" access="read"/><property name="Position" type="x" access="read"/></interface></node>'
def get(c,s,p,i,n):
    return {'Identity':GLib.Variant('s','t'),'PlaybackStatus':GLib.Variant('s','Playing'),'Position':GLib.Variant('x',0),'Metadata':GLib.Variant('a{sv}',{'mpris:trackid':GLib.Variant('o','/t/1'),'xesam:title':GLib.Variant('s','T'),'xesam:artist':GLib.Variant('as',['A']),'xesam:album':GLib.Variant('s','B'),'mpris:length':GLib.Variant('x',9),'mpris:artUrl':GLib.Variant('s','http://127.0.0.1:8099/%d.jpg'%time.time())})}[n]
def bus(c,n):
    for i in Gio.DBusNodeInfo.new_for_xml(X).interfaces: c.register_object('/org/mpris/MediaPlayer2',i,None,get,None)
Gio.bus_own_name(Gio.BusType.SESSION,'org.mpris.MediaPlayer2.test',0,bus,None,None)
GLib.MainLoop().run()
