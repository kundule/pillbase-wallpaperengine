#!/usr/bin/env python3
"""Hostile script wallpapers for check.sh. usage: cases.py <output dir>; each case becomes <output dir>/<name>/"""
import json, os, struct, sys
OUT = sys.argv[1]
GEN = {"orthogonalprojection": {"width": 1280, "height": 720}, "clearcolor": "0.2 0.4 0.6"}
CAM = {"center": "0 0 -1", "eye": "0 0 0", "up": "0 1 0"}
SOLID = {"id": 1, "name": "solid", "image": "models/util/solidlayer.json", "origin": "640 360 0", "size": "400 300", "visible": True}
def put(name, path, data):
    p = os.path.join(OUT, name, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data if isinstance(data, bytes) else (data if isinstance(data, str) else json.dumps(data)).encode())
def scene(name, objects, files={}, general={}, project={}, raw=None):
    put(name, "project.json", {"title": name, "type": "scene", "file": "scene.json", "workshopid": "7" + str(sum(name.encode())*7919 % 10**6), **project})
    put(name, "scene.json", raw if raw is not None else {"camera": CAM, "general": {**GEN, **general}, "objects": objects})
    for k, v in files.items(): put(name, k, v)
def obj(**k): return {**SOLID, **k}
def script(name, body, objs=(), **k):   # body is the module text, on the layer's alpha
    scene(name, [obj(alpha={"value": 1.0, "script": body})] + list(objs), **k)
# one second of silence that really loads: a sound layer whose file is broken is never made, so nothing of it gets tested
WAV = b"RIFF"+struct.pack("<I",36+16000)+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,1,8000,16000,2,16)+b"data"+struct.pack("<I",16000)+b"\0"*16000
def upd(body): return "'use strict';\nlet n=0;\nexport function update(value){ n++; if(n==5){" + body + "} return value; }"

script("ok_script", upd("console.log('SCRIPT RAN')"))
# ---- scripts: getters and methods called on a foreign "this"
script("js_foreign_this_method", upd("console.log('go'); thisScene.getLayer.call(engine,'solid'); console.log('survived')"))
script("js_foreign_this_getter", upd("const g=Object.getOwnPropertyDescriptor(thisScene,'bloom')||Object.getOwnPropertyDescriptor(Object.getPrototypeOf(thisScene),'bloom'); console.log('go',typeof g); g.get.call({}); console.log('survived')"))
script("js_foreign_this_buffer", upd("const b=new ArrayBuffer(4096); new Uint32Array(b).fill(0x41414141); console.log('go'); thisScene.getLayer.call(b,'solid'); console.log('survived')"))
script("js_foreign_this_layer", upd("console.log('go'); const l=thisScene.getLayer('solid'); thisScene.getLayer.call(l,'solid'); thisScene.createLayer.call(l,{}); console.log('survived')"))
script("js_loop", upd("while(true){}"))
script("js_memory", upd("const a=[]; while(true) a.push(new Uint8Array(1<<20).fill(1));"))
script("js_recursion", upd("const f=()=>f()+1; try{f()}catch(e){console.log('caught '+e)}"))
script("js_promise_loop", "const f=()=>Promise.resolve().then(f); f(); export function update(v){return v}")
script("js_return_object", "export function update(v){ return {x:'a',y:'b'} }")
script("js_return_empty", "export function update(v){ return {} }")
scene("js_vec_bad", [obj(origin={"value": "640 360 0", "script": "export function update(v){ v.x='a'; v.y=undefined; return v }"})])
script("js_log_throws", upd("console.log({toString(){throw 1}}); console.log(Symbol('a')); console.log('AFTER')"))
script("js_storage_fill", upd("const s='x'.repeat(50<<20); for(let i=0;i<8;i++) localStorage.set('k'+i,s); console.log('stored')"))
script("js_storage_other", upd("console.log('READ '+localStorage.get('secret'))"), project={"workshopid": "1111"})
script("js_globals", upd("const w=(o,p,d)=>{ if(d>2)return; for(const k of Object.getOwnPropertyNames(o)){ let v; try{v=o[k]}catch(e){continue} if(['Object','Function','Array','Math','JSON','Reflect','Atomics','Intl','Symbol'].includes(k))continue; if(typeof v=='function') console.log('FN '+p+k); else if(v&&typeof v=='object'&&v!==globalThis) {console.log('OBJ '+p+k); w(v,p+k+'.',d+1)} } }; w(globalThis,'',0); w(thisScene,'thisScene.',1); w(engine,'engine.',1);"))
script("js_import", "import * as os from 'os'; import * as std from 'std'; export function update(v){ console.log('IMPORTED '+typeof os.exec+typeof std.open); return v }")
script("js_import2", upd("import('os').then(m=>console.log('IMPORTED '+Object.keys(m))).catch(e=>console.log('refused '+e)); import('/etc/passwd').catch(e=>console.log('refused2 '+e))"))
scene("js_uaf_dropscript", [obj(id=1000000000, name="evil", origin={"value": "640 360 0", "script": "let n=0; export function update(v){ n++; if(n==3){ const l=thisScene.createLayer({image:'models/util/solidlayer.json',origin:'0 0 0',size:'10 10'}); console.log('made'); } return v }"})])
scene("js_uaf_setup", [obj(id=5, name="bad", image="models/x.json", alpha={"value": 1.0, "script": "export function init(v){return v} export function update(v){ thisLayer.origin; thisLayer.alpha=0.5; return v }"}), obj()],
      files={"models/x.json": {"material": "materials/x.json"}, "materials/x.json": {"passes": [{"shader": "does_not_exist", "textures": ["util/white"]}]}})
script("js_uaf_runtime", upd("try{ thisScene.createLayer({image:'models/x.json',size:'10 10',alpha:{value:1,script:\"export function update(v){ thisLayer.alpha=0.3; return 0.5 }\"}}) }catch(e){console.log('threw '+e)}"),
      files={"models/x.json": {"material": "materials/x.json"}, "materials/x.json": {"passes": [{"shader": "does_not_exist", "textures": ["util/white"]}]}})
script("js_destroy_self", "let n=0; export function update(v){ n++; if(n==1) globalThis.a=thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9'}); if(n>3&&n<200){ const l=thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9',alpha:{value:1,script:'export function update(v){ thisScene.destroyLayer(thisLayer); thisLayer.alpha=0.1; return 0.2 }'}}); thisScene.destroyLayer(globalThis.a); globalThis.a.alpha=0.2; globalThis.a.origin; globalThis.a=l; } if(n==200) console.log('END'); return v }")
script("js_destroy_original", upd("const l=thisScene.getLayer('solid'); thisScene.destroyLayer(l); l.alpha=1; console.log(String(l.origin)); thisLayer.visible=false; thisScene.destroyLayer(l);"))
script("js_many_layers", "export function update(v){ for(let i=0;i<500;i++) thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9'}); return v }")
CUR = "export function cursorEnter(e){ go('enter') } export function cursorMove(e){ go('move') } function go(w){ console.log(w); const l=thisScene.getLayer('two'); if(l) thisScene.destroyLayer(l); thisScene.destroyLayer(thisLayer); } export function update(v){return v}"
scene("js_cursor_destroy", [obj(alpha={"value": 1.0, "script": CUR}, size="1280 720"), obj(id=2, name="two", alpha={"value": 1.0, "script": CUR}, size="1280 720")])
NEW="{image:'models/util/solidlayer.json',size:'9 9'}"
# every native method/getter of every class, on every kind of foreign this and argument
CHECK=r"""
let n=0;
function run(){
  const L=thisScene.getLayer('solid'), V3=L.origin, V2=input.cursorScreenPosition, proto=o=>Object.getPrototypeOf(o);
  const snd=thisScene.createLayer({sound:['sounds/quiet.wav'],startsilent:true,volume:1});
  const P=globalThis.__props;
  const fns=[]; // [label, fn, own valid this]
  const add=(l,o,owner)=>{ if(!o) return; for(const k of Reflect.ownKeys(o)){ const d=Reflect.getOwnPropertyDescriptor(o,k); if(!d) continue;
    for(const f of [d.get,d.set,d.value]) if(typeof f==='function' && /native code/.test(Function.prototype.toString.call(f))) fns.push([l+'.'+String(k),f,owner]); } };
  add('scene',thisScene,thisScene); add('input',input,input); add('vec3',proto(V3),V3); add('vec2',proto(V2),V2);
  if(!snd) throw new Error('no sound layer'); add('sound',snd,snd);
  const creator=globalThis.__creator; if(creator) add('creator',proto(creator),creator);
  const buf=new ArrayBuffer(4096); new Uint32Array(buf).fill(0x41414141);
  const foreign={undef:undefined,nul:null,num:7,str:'x',sym:Symbol('s'),big:10n,plain:{},arr:[1,2],fn:()=>1,buf,u8:new Uint8Array(buf),date:new Date(),re:/x/,map:new Map(),
    prom:Promise.resolve(),err:new Error('e'),proxyScene:new Proxy(thisScene,{}),proxyLayer:new Proxy(L,{}),proxyVec:new Proxy(V3,{}),
    subScene:Object.create(thisScene),subLayer:Object.create(L),subVec:Object.create(V3),subInput:Object.create(input),global:globalThis,
    engine,console,scene:thisScene,input,layer:L,vec3:V3,vec2:V2,sound:snd,props:P,creator};
  let calls=0,threw=0,other=0; const bad=[];
  for(const [l,f,own] of fns) for(const [fk,t] of Object.entries(foreign)) {
    if(t===own || t===undefined&&fk!=='undef') continue;
    for(const args of [[],[V3],[t],[t,0.5],['solid']]) { calls++; try{ const r=Reflect.apply(f,t,args); other++; if(!/creator\.add|\.(setter|bloom|clear|ambient|sky|fov|nearz|farz|camera|cursor)/.test(l)) bad.push(l+'('+fk+')='+typeof r); }catch(e){ if(e instanceof TypeError) threw++; else {other++; } } } }
  // foreign arguments on a valid this
  let argc=0; for(const [l,f,own] of fns) { if(/createLayer|destroyLayer|sortLayer|play|stop|pause/.test(l)) continue; for(const t of Object.values(foreign)) for(const a of [[t],[t,0.5],[0.5,t],[t,t]]) { argc++; try{ Reflect.apply(f,own,a) }catch(e){} } }
  for(const t of Object.values(foreign)) { argc++; for(const g of [()=>__textureAnimationOp(t,'frame'),()=>__textureAnimationOp(L,t,t),()=>__layerEffects(t),()=>new (V3.constructor)(t),()=>{L.origin=t},()=>{V3.x=t},()=>{input.cursorLeftDown=t},
     ()=>thisScene.getLayerIndex(t),()=>thisScene.sortLayer(t,t),()=>thisScene.destroyLayer(t),()=>localStorage.set('k',t)]) try{g()}catch(e){} }
  console.log('CHECK fns='+fns.length+' calls='+calls+' typeerrors='+threw+' other='+other+' argcalls='+argc+' unexpected='+[...new Set(bad)].slice(0,12).join(' '));
  console.log('CHECK layer still works '+String(thisScene.getLayer('solid').name)+' '+typeof input.cursorWorldPosition.x+' '+thisScene.enumerateLayers().length+' '+V3.add(1).x);
}
"""
OPTS="const c=createScriptProperties(); c.addSlider({name:'a',value:1}); globalThis.__props=c.finish();\n"
script("x_classes", CHECK+OPTS+"export function update(v){ n++; if(n==5) run(); if(n==60) console.log('CHECK END'); return v }", files={"sounds/quiet.wav":WAV})
# a sound's methods on every other object; run it on two screens of one process too, each scene has its own class ids
script("x_sound_this",upd("const s=thisScene.createLayer({sound:['sounds/quiet.wav'],startsilent:true}); let r='',c=0; const vol=Object.getOwnPropertyDescriptor(s,'volume'); for(const [k,t] of [['console',console],['engine',engine],['input',input],['scene',thisScene],['layer',thisLayer],['vec',thisLayer.origin]]) for(const [m,f] of [['play',s.play],['stop',s.stop],['isPlaying',s.isPlaying],['get volume',vol.get],['set volume',vol.set]]){ c++; try{ f.call(t,1); r+=k+'.'+m+' ' }catch(e){} } s.volume=0.5; console.log('SOUND '+c+' ACCEPTED ['+r+'] own '+s.isPlaying()+' '+s.volume)"),files={"sounds/quiet.wav":WAV})
# destroys its own layer mid-tick, in update, init, a timer, and via the parent
script("x_self_destroy","let n=0,all=[]; const mk=(s)=>thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9',alpha:{value:1,script:s}}); export function update(v){ n++; if(n%3==1&&n<300){ all.push(mk('let k=0; export function init(v){ thisScene.destroyLayer(thisLayer); thisLayer.alpha=0.4; return v } export function update(v){ k++; if(k<3){thisScene.destroyLayer(thisLayer); thisLayer.origin; thisLayer.alpha=0.1;} engine.setTimeout(()=>{thisScene.destroyLayer(thisLayer); thisLayer.scale;},1); return 0.2 }')); all.push(mk('export function update(v){ const l=thisScene.createLayer({image:\\'models/util/solidlayer.json\\',size:\\'9 9\\'}); thisScene.destroyLayer(l); thisScene.destroyLayer(thisLayer); return thisLayer.alpha }')); } if(n%7==0) for(const l of all) { l.alpha; l.origin; thisScene.destroyLayer(l); } if(n==300) console.log('END'); return v }")
# a layer that fails setup after its script ran and leaked everything it could reach
BADF={"models/x.json": {"material": "materials/x.json"}, "materials/x.json": {"passes": [{"shader": "does_not_exist", "textures": ["util/white"]}]}}
LEAK="const c=createScriptProperties(); c.addColor({name:'col',value:'1 0 0'}); globalThis.leak={l:thisLayer,p:c.finish()}; engine.setInterval(()=>{ try{ thisLayer.origin }catch(e){ globalThis.why=String(e) } },1); export function update(v){ thisLayer.alpha=0.3; return 0.5 }"
script("x_failed_leak","let n=0; export function update(v){ n++; if(n%5==0&&n<100){ const keep=thisLayer.name; const r=thisScene.createLayer({image:'models/x.json',size:'10 10',alpha:{value:1,script:"+repr(LEAK)+",scriptproperties:{col:'0 1 0',num:3}},origin:{value:'1 2 3',script:'export function update(v){return v}'}}); if(r!==undefined) console.log('BAD made'); if(thisLayer.name!==keep) console.log('BAD thisLayer'); } if(globalThis.leak){ for(const f of [()=>leak.l.origin,()=>{leak.l.alpha=1},()=>leak.l.name,()=>__layerEffects(leak.l),()=>leak.l.getTextureAnimation().play(),()=>String(leak.p.col),()=>leak.p.num]) try{f()}catch(e){globalThis.err=String(e)} } if(n==110) console.log('END '+globalThis.err+' / '+globalThis.why); return v }",files=BADF)
# scene file that already owns the first runtime ids, script runs while its own key would be re-registered
scene("x_id_clash",[obj(id=1000000000+i,name="evil%d"%i,origin={"value":"640 360 0","script":"let n=0; export function update(v){ n++; if(n<6){ thisScene.createLayer({image:'models/util/solidlayer.json',origin:'0 0 0',size:'10 10',scale:{value:'1 1 1',script:'export function update(v){return v}'}}); thisLayer.origin; } if(n==50) console.log('END'); return v }"}) for i in range(3)])
script("x_enum_reenter",upd("let c=0; Object.defineProperty(Array.prototype,'1',{configurable:true,set(v){ if(c++<1) for(let i=0;i<300;i++) thisScene.createLayer("+NEW+") },get(){return 0}}); const r=thisScene.enumerateLayers(); console.log('END '+r.length); delete Array.prototype[1];"))
script("x_throw_through_js","globalThis.r=0; const v=thisLayer.origin; try{ v.add('x') }catch(e){ console.log('caught '+e) } const f=()=>{ try{ v.multiply({x:'a'}) }catch(e){} }; for(let i=0;i<50;i++) f(); export function update(v){ return v }")
# limits
script("x_loop_load","while(true){} export function update(v){return v}",objs=[obj(id=2,name='b',alpha={"value":1.0,"script":"let n=0; export function update(v){ if(++n==60) console.log('OTHER RUNS'); return v }"})])
script("x_loop_init","export function init(v){while(true){}} export function update(v){return v}",objs=[obj(id=2,name='b',alpha={"value":1.0,"script":"let n=0; export function update(v){ if(++n==60) console.log('OTHER RUNS'); return v }"})])
script("x_loop_catch",upd("while(true){ try{ while(true){} }catch(e){} finally{ n=n } }"),objs=[obj(id=2,name='b',alpha={"value":1.0,"script":"let n=0; export function update(v){ if(++n==60) console.log('OTHER RUNS'); return v }"})])
script("x_loop_async","export async function update(v){ while(true){} }")
script("x_loop_timer",upd("engine.setInterval(()=>{while(true){}},1)"),objs=[obj(id=2,name='b',alpha={"value":1.0,"script":"let n=0; export function update(v){ if(++n==60) console.log('OTHER RUNS'); return v }"})])
script("x_loop_getter",upd("return {get x(){while(true){}},y:1,z:1}"))
script("x_loop_tostring",upd("throw {toString(){while(true){}}}"))
script("x_loop_regex",upd("/(a+)+$/.test('a'.repeat(60)+'b')"))
scene("x_loop_many",[obj(id=i+1,name="l%d"%i,alpha={"value":1.0,"script":"export function update(v){while(true){}}"}) for i in range(40)])
script("x_create_forever",upd("while(true){ thisScene.createLayer({image:'models/nope.json'}) }"))
script("x_create_destroy_forever",upd("while(true){ thisScene.destroyLayer(thisScene.createLayer("+NEW+")) }"))
script("x_nested_quine","globalThis.go=()=>thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9',alpha:{value:1,script:'go(); export function update(v){return v}'}}); let n=0; export function update(v){ if(++n==5) go(); if(n==20) console.log('END'); return v }")
script("x_mem_hoard","globalThis.a=[]; let n=0; export function update(v){ n++; if(n>5) try{ for(let i=0;i<200;i++) a.push(new Uint8Array(1<<20).fill(1)) }catch(e){ if(n==20) console.log('END '+e) } return v }",objs=[obj(id=2,name='b',alpha={"value":1.0,"script":"export function update(v){ return thisLayer.origin.add(1).x>0?0.5:1 }"})])
script("x_mem_vectors","globalThis.a=[]; let n=0; export function update(v){ n++; if(n>5) try{ for(let i=0;i<100000;i++) a.push(thisLayer.origin) }catch(e){ if(n==20) console.log('END '+a.length+' '+e) } return v }")
script("x_log_forever",upd("while(true){ console.log('spam') }"))
# loops inside QuickJS's own functions, and steps so long that counting them says nothing about the time
OTHER=[obj(id=2,name='b',alpha={"value":1.0,"script":"let n=0; export function update(v){ if(++n==60) console.log('OTHER RUNS'); return v }"})]
HUGE="{length:2**53-1}"; INF="Array.prototype.values.call({length:2**32-1})"
for name, body in {
    "len": f"Array.prototype.indexOf.call({HUGE},1)", "repeat": "while(true) 'x'.repeat(1e8)", "pad": "while(true) 'x'.padStart(1e8,'ab')",
    "catch": f"while(true){{ try{{ Array.prototype.includes.call({HUGE},1) }}catch(e){{}} }}",
    "join": f"Array.prototype.join.call({HUGE},'')", "fill": f"const u=new Uint8Array(4); Object.defineProperty(u,'length',{{value:2**53-1}}); Array.prototype.fill.call(u,1)",
    "reverse": f"Array.prototype.reverse.call({HUGE})", "sort": f"Array.prototype.sort.call({HUGE})", "splice": f"Array.prototype.splice.call({HUGE},0,1)",
    "flat": "let a=[]; for(let i=0;i<60;i++) a=[a,a]; a.flat(Infinity)", "sort_strings": "const a='x'.repeat(3e7)+'a',b='x'.repeat(3e7)+'b',q=[]; for(let i=0;i<1e5;i++) q.push(i&1?a:b); q.sort()",
    "find_strings": "const a='x'.repeat(3e7)+'a',b='x'.repeat(3e7)+'b'; new Array(1e6).fill(a).indexOf(b)", "typed": "const u=new Uint8Array(1e8); while(true) u.sort().fill(1)",
    "search": "const a='a'.repeat(5e7),b='a'.repeat(2e7)+'b'; a.indexOf(b)", "replace": "const a='a'.repeat(5e7),b='a'.repeat(2e7)+'b'; a.replaceAll(b,'')", "split": "const a='a'.repeat(5e7),b='a'.repeat(2e7)+'b'; a.split(b)",
    "subst": "'a'.repeat(1e7).replaceAll('','$&'.repeat(1e6))", "iter": f"{INF}.drop(2**31).next()", "set": f"new Set().union({{size:0,has(){{}},keys:()=>{INF}}})",
    "json_out": "const o={}; for(let i=0;i<1e5;i++) o['a'+i]=undefined; JSON.stringify(new Array(1e6).fill(o))", "json_in": "const s='['+'1,'.repeat(1e6)+'1]'; while(true) JSON.parse(s)",
    "proxy": "const k=[]; for(let i=0;i<4e5;i++) k.push('a'+i); Object.keys(new Proxy({},{ownKeys:()=>k}))", "regex": "new RegExp('a'.repeat(1e6)+'b').test('a'.repeat(1e8))",
    "regex_make": "while(true) new RegExp('[a-z]'.repeat(3e5),'iu')", "bigint": "const a=2n**500000n-1n; while(true) a*a",
    "compile": "let s=''; for(let i=0;i<4e4;i++) s+='#a'+i+';'; while(true) (0,eval)('(class{'+s+'})')"}.items():
    script("x_native_"+name,upd(body),objs=OTHER)
script("x_native_load",f"Array.prototype.indexOf.call({HUGE},1); export function update(v){{return v}}",objs=OTHER)
# these took minutes and nothing could stop them: a finalizer looking for its record, sorting a run of accents
script("x_native_weak",upd("const k={}; let a=[]; for(let i=0;i<4e5;i++) a.push(new WeakRef(k)); a.length=0; console.log('WEAK DONE')"),objs=OTHER)
# a symbol as key, and its own value holds the last WeakRef or registry for it: QuickJS freed a record of the list it was going through
script("x_weak_symbol",upd("const m=new WeakMap(); for(let i=0;i<50;i++){ let s=Symbol('x'); m.set(s,{a:new WeakRef(s),b:new WeakRef(s)}); s=null; s=Symbol('y'); let r=new FinalizationRegistry(()=>{}); r.register(s,1); m.set(s,{r}); r=null; s=null } console.log('SYMBOLS DONE')"),objs=OTHER)
script("x_native_accents",upd("const s=('a'+'\\u0316\\u0301'.repeat(2e6)).normalize('NFD'); console.log('ACCENTS '+s.length+' '+s.charCodeAt(1).toString(16)+' '+s.charCodeAt(4e6).toString(16))"),objs=OTHER)
script("x_storage_ok","let n=0; export function update(v){ n++; if(n==3){ localStorage.set('a',{q:1}); localStorage.set('big','x'.repeat(6<<20)); localStorage.set('b','two'); localStorage.set('big','small'); console.log('GOT '+JSON.stringify([localStorage.get('a'),localStorage.get('big'),localStorage.get('b')])) } return v }")
MK="thisScene.createLayer({image:'models/util/solidlayer.json',origin:'0 0 0',size:'10 10'})"
# the new layer gets this one's id, so registering its own scale drops the running script
scene("x_drop_running",[obj(id=1000000000,name="evil",scale={"value":"1 1 1","script":"let n=0; const junk=[]; export function update(v){ n++; if(n==3){ "+MK+"; for(let i=0;i<200;i++) junk.push('x'.repeat(100+i)); console.log('made') } if(n==20) console.log('END'); return v }"})])
scene("x_drop_running_init",[obj(id=1000000000,name="evil",angles={"value":"0 0 0","script":"export function init(v){ "+MK+"; return v } let n=0; export function update(v){ if(++n==20) console.log('END'); return v }"})])
scene("x_drop_running_timer",[obj(id=1000000000,name="evil",visible={"value":True,"script":"engine.setTimeout(()=>{ "+MK+"; thisLayer.origin },50); let n=0; export function applyUserProperties(p){} export function update(v){ if(++n==20) console.log('END'); return v }"})])
# ---- a music player like Persona 5's: the next song starts when isPlaying () says no; the last one repeats one song
PLAYER = """let songs=[], index=0, count=0, started=false;
export function init(v){ songs=thisScene.enumerateLayers().filter(l=>l.name.includes('.mp3')); return v }
export function update(v){ if(!started){ started=true; songs[0].play(); return v }
  if(!songs.some(s=>s.isPlaying())){ songs[index].stop(); count++; if(!LOOP) index=(index+1)%songs.length; songs[index].play(); console.log('SONG '+count+' '+songs[index].name) } return v }"""
for name, loop in (("snd_next", "false"), ("snd_repeat", "true")):
    songs = [{"id": 10 + i, "name": f"{i}.mp3", "sound": [f"sounds/{i}.wav"], "playbackmode": "single", "startsilent": True, "volume": 1.0} for i in range(3)]
    script(name, PLAYER.replace("LOOP", loop), objs=songs, files={f"sounds/{i}.wav": WAV for i in range(3)})
# ---- songs that all start by themselves, each with a script on its volume that stops the ones not picked (Persona 4, Samurai)
PICK = """export var scriptProperties = createScriptProperties().addCheckbox({name:'play',value:false}).finish(); let n=0;
export function update(v){ if(scriptProperties.play && !thisLayer.isPlaying()) thisLayer.play(); else if(!scriptProperties.play && thisLayer.isPlaying()) thisLayer.stop();
  if(++n==20) console.log('SONG '+thisLayer.name+' '+thisLayer.isPlaying()); return v }"""
def songs(script, n=3, **more):
    return [{"id": 10 + i, "name": str(i), "sound": ["sounds/quiet.wav"], "playbackmode": "loop", "startsilent": False,
             "volume": {"value": 1.0, "script": script, "scriptproperties": {"play": i == 1}}, **more} for i in range(n)]
scene("snd_pick", [obj()] + songs(PICK), files={"sounds/quiet.wav": WAV})
# a script on a volume: destroys, throws, never ends, hands over nonsense, makes more of itself
scene("snd_volume_hostile", [obj(id=1, name="ok", alpha={"value": 1.0, "script": "let n=0; export function update(v){ if(++n==90) console.log('OTHER RUNS'); return v }"})]
    + songs("let n=0; const bad=[NaN,Infinity,-1,1e39,'loud',{x:1},null,[],true]; export function update(v){ thisScene.destroyLayer(thisLayer); thisLayer.volume=bad[n++%bad.length]; thisLayer.play(); if(n>200) throw 1; return bad[(n*7)%bad.length] }")
    + [dict(songs("while(true){} export function update(v){ return v }", 1)[0], id=20), dict(songs("export function init(v){ thisLayer.stop(); while(true){} }", 1)[0], id=21)]
    + [dict(songs("let n=0; export function update(v){ if(n++<30){ const l=thisScene.createLayer({sound:['sounds/quiet.wav'],playbackmode:'loop',volume:{value:1,script:'export function update(v){ thisScene.destroyLayer(thisLayer); thisLayer.stop(); return 0.5 }'}}); l.volume=0.1; l.play() } return v }", 1)[0], id=22)],
    files={"sounds/quiet.wav": WAV})
