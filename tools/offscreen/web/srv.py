import http.server,threading,socket,hashlib,base64,sys,time
log=open(sys.argv[1],'w',buffering=1)
def mk(port,cors):
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            log.write(f"{port} {s.command} {s.path} origin={s.headers.get('Origin')}\n"); b=b'LOCAL SECRET' if not cors else b'open api ok'
            if s.path.endswith('png'): b=open(sys.argv[2],'rb').read()
            s.send_response(200); s.send_header('Content-Type','image/png' if s.path.endswith('png') else 'text/html')
            if cors: s.send_header('Access-Control-Allow-Origin','*')
            s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
        do_POST=do_OPTIONS=do_GET
        def log_message(s,*a): pass
    http.server.ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
def ws():
    l=socket.create_server(('127.0.0.1',8002))
    while 1:
        c,_=l.accept(); d=c.recv(4096).decode(errors='replace'); log.write('8002 '+d.split('\r\n')[0]+'\n')
        k=[x.split(': ')[1] for x in d.split('\r\n') if x.lower().startswith('sec-websocket-key')]
        if not k: c.close(); continue
        a=base64.b64encode(hashlib.sha1((k[0]+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
        m=b'WS SECRET'; c.sendall(f'HTTP/1.1 101 X\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {a}\r\n\r\n'.encode()+bytes([0x81,len(m)])+m); globals().setdefault('keep',[]).append(c)
for a in ((8001,False),(8003,True)): threading.Thread(target=mk,args=a,daemon=True).start()
ws()
