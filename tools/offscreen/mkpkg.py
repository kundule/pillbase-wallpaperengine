"""Test scenes with short tones as sounds, made from a library scene's package."""
import json,os,struct,subprocess,sys
S=sys.argv[1]; W=os.path.expanduser('~/.local/share/Steam/steamapps/workshop/content/431960/1816306201')
f=open(W+'/scene.pkg','rb'); u=lambda:struct.unpack('<I',f.read(4))[0]; st=lambda:f.read(u()).decode()
st(); e=[(st(),u(),u()) for _ in range(u())]; b=f.tell()
files={}
for n,o,l in e:
    f.seek(b+o)
    if not n.startswith('sounds/'): files[n]=f.read(l)
sc=json.loads(files['scene.json']); snd=[o for o in sc['objects'] if o.get('sound')][0]
print(json.dumps(snd)[:600]); rest=[o for o in sc['objects'] if not o.get('sound')]
os.makedirs(S+'/tones',exist_ok=True); tones={}
for hz in (300,500,700,900,1100,1300):
    p=f'{S}/tones/{hz}.mp3'
    subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f'sine=frequency={hz}:duration=2:sample_rate=44100','-b:a','128k',p],check=True)
    tones[f'sounds/{hz}.mp3']=open(p,'rb').read()
def snds(hz,i,**k): 
    o=json.loads(json.dumps(snd)); o.update(id=9000+i,name=f'snd{i}',sound=[f'sounds/{h}.mp3' for h in hz],volume=1.0); o.update(k); return o
SCRIPT="""'use strict';
let step=0;
export function update(value) {
  const t=engine.runtime; const a=thisScene.getLayer('snd1');
  if (step==0 && t>3) { step=1; a.play(); }
  if (step==1 && t>6) { step=2; a.stop(); }
  if (step==2 && t>8) { step=3; a.play(); }
  if (step==3 && t>10) { step=4; a.stop(); globalThis.mine=thisScene.createLayer({sound:['sounds/1100.mp3'],playbackmode:'loop',startsilent:false,volume:1}); }
  if (step==4 && t>14) { step=5; thisScene.destroyLayer(globalThis.mine); }
  return value;
}"""
def scripted(o):
    o=json.loads(json.dumps(o)); o['alpha']={'script':SCRIPT,'value':1.0}; return o
def write(name,objs):
    d=f'{S}/t_{name}'; os.makedirs(d,exist_ok=True); s2=dict(sc,objects=objs)
    pj=json.load(open(W+'/project.json')); pj['workshopid']='1'; json.dump(pj,open(d+'/project.json','w'))
    fs=dict(files,**tones); fs['scene.json']=json.dumps(s2).encode()
    h=struct.pack('<I',8)+b'PKGV0001'+struct.pack('<I',len(fs)); off=0; data=b''
    for n,c in fs.items(): h+=struct.pack('<I',len(n))+n.encode()+struct.pack('<II',off,len(c)); off+=len(c); data+=c
    open(d+'/scene.pkg','wb').write(h+data)
write('loop',rest+[snds([500],1,playbackmode='loop',startsilent=False)])
write('list',rest+[snds([300,500,700],1,playbackmode='random',startsilent=False)])
write('once',rest+[snds([300,500,700],1,playbackmode='single',startsilent=False)])
img=[i for i,o in enumerate(rest) if o.get('image')][0]; r2=list(rest); r2[img]=scripted(rest[img])
write('script',r2+[snds([300],1,playbackmode='loop',startsilent=True),snds([900,1300],2,playbackmode='random',startsilent=True)])
