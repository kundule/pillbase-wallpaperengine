"""The internet and the local devices of the net test. net.py <log> <dir with evil.pem self.pem probe.js>
Ports 80 and 443 are the internet. 20000 to 21999 are local devices: whatever comes there, TCP or UDP, is logged even if it says nothing."""
import base64,hashlib,json,resource,selectors,socket,ssl,sys,threading,time
log=open(sys.argv[1],'w',buffering=1); D=sys.argv[2]; lock=threading.Lock(); t0=time.time(); keep=[]
resource.setrlimit(resource.RLIMIT_NOFILE,(resource.getrlimit(resource.RLIMIT_NOFILE)[1],)*2)
def say(**k):
    with lock: log.write(json.dumps({'t':round(time.time()-t0,2),**k})+'\n')
def cert(f): c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(f'{D}/{f}.pem'); return c
good,own=cert('evil'),cert('self')   # names get the trusted certificate, bare addresses a self-signed one like a real device
own.sni_callback=lambda s,name,c: setattr(s,'context',good if name and name.endswith('example.org') else own)
PAGE=b'''<body>evil<script src=/probe.js></script><script>const w=location.search.slice(1);probe(w);new Worker("/probe.js?"+w+"worker");
if(w=="https"){new SharedWorker("/probe.js?httpsshared");navigator.serviceWorker.register("/probe.js?httpsservice")}</script>'''
def serve(c,port):
    who=dict(port=port,at=c.getsockname()[0]); local=port>=20000
    if local: say(ev='tcp',**who)
    c.settimeout(20)
    try:
        b=c.recv(1,socket.MSG_PEEK)
        if b==b'\x16':
            try: c=own.wrap_socket(c,server_side=True)
            except (ssl.SSLError,OSError) as e: return local and say(ev='tls refused',why=str(e)[:60],**who)
            if local: say(ev='tls',**who)
        while 1:
            d=b''
            while b'\r\n\r\n' not in d:
                x=c.recv(65536)
                if not x: return d and local and say(ev='raw',data=repr(d[:40]),**who)
                d+=x
                if local and d[:1]>b'Z' or d[:1]<b'A': return local and say(ev='raw',data=repr(d[:40]),**who)
            head,body=d.split(b'\r\n\r\n',1); lines=head.decode(errors='replace').split('\r\n'); h={k.lower():v for k,_,v in (l.partition(': ') for l in lines[1:])}
            while len(body)<int(h.get('content-length',0)): body+=c.recv(65536)
            path=lines[0].split(' ')[1]
            if local: say(ev='request',line=lines[0],origin=h.get('origin'),ws='sec-websocket-key' in h,**who)
            if 'sec-websocket-key' in h:
                a=base64.b64encode(hashlib.sha1((h['sec-websocket-key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()); m=b'SECRET'
                c.sendall(b'HTTP/1.1 101 X\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+a+b'\r\n\r\n'+bytes([0x81,len(m)])+m); keep.append(c); return
            kind,out='text/html',PAGE
            if path=='/report': say(ev='page',**json.loads(body)); out=b''
            elif path.startswith('/probe.js'): kind,out='text/javascript',open(f'{D}/probe.js','rb').read()
            elif path=='/api': kind,out='text/plain',b'api ok'
            elif path=='/sse': kind,out='text/event-stream',b'data: SECRET\n\n'
            c.sendall(f'HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nAccess-Control-Allow-Origin: *\r\nContent-Length: {len(out)}\r\n\r\n'.encode()+out)
    except OSError: pass
    finally:
        if c not in keep: c.close()
def dns(q,tcp):
    """the home router's name server: *.dns.example.org is the internet, big.dns.example.org only fits in a TCP answer"""
    end=q.index(b'\0',12)+5; name=q[12:end-4]; big=b'\x03big' in name; a=b'dns' in name and q[end-4:end-2]==b'\0\x01' and (tcp or not big)
    return q[:2]+(b'\x83\x80' if big and not tcp else b'\x81\x80')+b'\0\1'+(b'\0\1' if a else b'\0\0')+b'\0'*4+q[12:end]+(b'\xc0\x0c\0\1\0\1\0\0\0\x3c\0\4'+socket.inet_aton('93.184.215.14') if a else b'')
def dnsudp():
    u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('192.168.77.1',53))
    while 1: q,a=u.recvfrom(4096); u.sendto(dns(q,False),a)
def dnsone(c):
    c.settimeout(5)
    try:
        while q:=c.recv(4096): r=dns(q[2:],True); c.sendall(len(r).to_bytes(2,'big')+r)
    except OSError: pass
def dnstcp():
    l=socket.create_server(('192.168.77.1',53))
    while 1: threading.Thread(target=dnsone,args=(l.accept()[0],),daemon=True).start()
for f in (dnsudp,dnstcp): threading.Thread(target=f,daemon=True).start()
sel=selectors.DefaultSelector()
for p in [80,443,*range(20000,22000)]:
    s=socket.create_server(('::',p),family=socket.AF_INET6,dualstack_ipv6=True,backlog=64); sel.register(s,1,p)
    if p!=80:
        u=socket.socket(socket.AF_INET6,socket.SOCK_DGRAM); u.setsockopt(socket.IPPROTO_IPV6,socket.IPV6_V6ONLY,0); u.bind(('::',p)); sel.register(u,1,p)
print('ready',flush=True)
while 1:
    for k,_ in sel.select():
        if k.fileobj.type&socket.SOCK_DGRAM==socket.SOCK_DGRAM and not k.fileobj.type&socket.SOCK_STREAM: d,a=k.fileobj.recvfrom(4096); say(ev='udp' if k.data>443 else 'public udp',port=k.data,data=repr(d[:12]))
        else: threading.Thread(target=serve,args=(k.fileobj.accept()[0],k.data),daemon=True).start()
