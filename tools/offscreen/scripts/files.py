#!/usr/bin/env python3
"""Broken wallpaper files for check.sh. usage: files.py <output dir>; each case becomes <output dir>/<name>/"""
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
def upd(body): return "'use strict';\nlet n=0;\nexport function update(value){ n++; if(n==5){" + body + "} return value; }"
I = lambda *a: struct.pack("<%dI" % len(a), *a)
def tex(w, h, fmt=0, flags=2, imgs=None, ver=3, fif=0xFFFFFFFF, count=None, tail=b"", tw=None, th=None, mips=None):
    """imgs: list of (width,height,compression,uncompressedSize,data[,compressedSize])"""
    imgs = imgs if imgs is not None else [(w, h, 0, 0, b"\xff" * (w*h*4))]
    b = b"TEXV0005\0TEXI0001\0" + I(fmt, flags, tw or w, th or h, w, h, 0) + b"TEXB000%d\0" % ver + I(len(imgs) if count is None else count)
    if ver >= 3: b += I(fif)
    for i in imgs:
        b += I(1 if mips is None else mips) + I(i[0], i[1]) + (I(i[2], i[3] & 0xFFFFFFFF) if ver >= 2 else b"") + I((i[5] if len(i) > 5 else len(i[4])) & 0xFFFFFFFF) + i[4]
    return b + tail
def image(name, texture, shader="genericimage2", extra={}, passes=None, **k):
    scene(name, [obj(image="models/x.json")], files={"models/x.json": {"material": "materials/x.json"},
        "materials/x.json": {"passes": [{"shader": shader, "blending": "translucent", "depthtest": "disabled", "depthwrite": "disabled", "cullmode": "nocull", "textures": ["x"]}] if passes is None else passes},
        "materials/x.tex": texture, **extra}, **k)
def particle(name, p, **k):
    d = {"material": "materials/p.json", "maxcount": 50, "starttime": 0, "emitter": [{"id": 1, "name": "boxrandom", "rate": 50, "distancemax": "100 100 0", "origin": "0 0 0", "directions": "1 1 0"}],
         "initializer": [{"id": 2, "name": "lifetimerandom", "min": 1, "max": 2}, {"id": 3, "name": "sizerandom", "min": 10, "max": 20}], "operator": [{"id": 4, "name": "movement", "gravity": "0 0 0"}],
         "renderer": [{"id": 5, "name": "sprite"}]}
    d.update(p)
    scene(name, [{"id": 1, "name": "p", "particle": "particles/p.json", "origin": "640 360 0", "visible": True}], files={"particles/p.json": d,
        "materials/p.json": {"passes": [{"shader": "genericparticle", "blending": "additive", "cullmode": "nocull", "depthtest": "disabled", "depthwrite": "disabled", "textures": ["util/white"]}]}}, **k)

# ---- controls
scene("ok_solid", [obj()]); image("ok_tex", tex(64, 64)); particle("ok_particle", {})
script("ok_script", upd("console.log('SCRIPT RAN')"))
# ---- scripts: getters and methods called on a foreign "this"
# ---- scene.json
scene("json_parent_self", [obj(parent=1)])
scene("json_parent_cycle", [obj(id=1, parent=2), obj(id=2, parent=1)])
scene("json_dep_cycle", [obj(id=1, dependencies=[2]), obj(id=2, dependencies=[1])])
scene("json_parent_missing", [obj(parent=99)])
scene("json_solid_string", [obj(solid="x")])
scene("json_parent_string", [obj(parent="x")])
scene("json_dep_string", [obj(dependencies=["x"])])
scene("json_width_string", [obj()], general={"orthogonalprojection": {"width": "x", "height": 720}})
scene("json_size_zero", [obj()], general={"orthogonalprojection": {"width": 0, "height": 0}})
scene("json_size_huge", [obj()], general={"orthogonalprojection": {"width": 2000000000, "height": 2000000000}})
scene("json_object_not_object", [1, None, "x", []])
scene("json_objects_int", 5)
D = 200000
scene("json_deep", None, raw='{"camera":%s,"general":%s,"objects":[{"id":1,"name":"a","q":%s}]}' % (json.dumps(CAM), json.dumps(GEN), "[" * D + "]" * D))
scene("json_dup_id", [obj(), obj()])
scene("json_neg_id", [obj(id=-1, name="a"), obj(id=2147483647, name="b"), obj(id=1e300, name="c")])
scene("json_workshopid_path", [obj()], project={"workshopid": "../../../s/evilpatch"})
scene("json_nested_patch_id", [obj(id="str")], project={"workshopid": "1"})
# ---- textures
image("tex_short_rgba", tex(2048, 2048, imgs=[(2048, 2048, 0, 0, b"\xff" * 16)]))
image("tex_no_images", tex(64, 64, imgs=[]))
image("tex_no_mips", tex(64, 64, imgs=[(64, 64, 0, 0, b"")], mips=0))
image("tex_neg_size", tex(64, 64, imgs=[(64, 64, 0, 0, b"abcd", -1)]))
image("tex_neg_size_lz4", tex(64, 64, imgs=[(64, 64, 1, -1, b"abcd")]))
image("tex_2gb_size", tex(64, 64, imgs=[(64, 64, 0, 0, b"abcd", 0x7FFFFFFF)]))
image("tex_imagecount_huge", tex(64, 64, count=0xFFFFFFFF))
image("tex_mipcount_huge", tex(64, 64, mips=0xFFFFFFFF))
image("tex_frames_zero", tex(64, 64, flags=6, tail=b"TEXS0002\0" + I(0)))
image("tex_framecount_huge", tex(64, 64, flags=6, tail=b"TEXS0003\0" + I(0xFFFFFFFF, 64, 64)))
image("tex_dxt_short", tex(2048, 2048, fmt=4, imgs=[(2048, 2048, 0, 0, b"\xff" * 16)]))
image("tex_r8_short", tex(4096, 4096, fmt=9, imgs=[(4096, 4096, 0, 0, b"\xff" * 16)]))
image("tex_size_lie", tex(4, 4, imgs=[(30000, 30000, 0, 0, b"\xff" * 64)]))
image("tex_png_bomb", tex(64, 64, fif=13, imgs=[(64, 64, 0, 0, b"\x89PNG\r\n\x1a\n" + b"\0" * 40)]))
image("tex_mp4_garbage", tex(64, 64, ver=4, fif=0xFFFFFFFF, imgs=[]))
image("tex_truncated", tex(64, 64)[:40])
image("mat_no_passes", tex(64, 64), passes=[])
# ---- shaders
image("sh_include_self", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "#include \"a.h\"\nattribute vec3 a_Position; void main(){gl_Position=vec4(a_Position,1.0);}", "shaders/evil.frag": "void main(){gl_FragColor=vec4(1.0);}", "shaders/a.h": "#include \"a.h\"\n"})
image("sh_include_noquote", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "attribute vec3 a_Position; void main(){gl_Position=vec4(a_Position,1.0);}\n#include", "shaders/evil.frag": "void main(){gl_FragColor=vec4(1.0);}\n#include \"x"})
image("sh_include_passwd", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "#include \"../../../../../../../../etc/passwd\"\nattribute vec3 a_Position; void main(){gl_Position=vec4(a_Position,1.0);}", "shaders/evil.frag": "void main(){gl_FragColor=vec4(1.0);}"})
image("sh_garbage", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "\0\xff\n// [COMBO] {\nuniform float x; // {\"material\":1,\"default\":[}\n", "shaders/evil.frag": "// [COMBO] {\"combo\":5}\nuniform sampler2D g_Texture0; // {\"default\":{}}\n"})
image("sh_uniform_types", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "attribute vec3 a_Position; void main(){gl_Position=vec4(a_Position,1.0);}", "shaders/evil.frag": "// [COMBO] {\"combo\":\"A\",\"default\":\"x\",\"type\":7}\nuniform vec4 u; // {\"material\":\"m\",\"default\":{\"a\":1}}\nuniform float f; // {\"material\":\"f\",\"default\":\"zz\"}\nvoid main(){gl_FragColor=u*f;}"})
# ---- particles
particle("p_maxcount_huge", {"maxcount": 4000000000}); particle("p_maxcount_neg", {"maxcount": -1}); particle("p_maxcount_zero", {"maxcount": 0})
ROPE = {"material": "materials/p.json"}
particle("p_rope_subdiv_huge", {"renderer": [{"id": 5, "name": "rope", "subdivision": 2000000000}]})
particle("p_rope_overflow", {"maxcount": 70000, "renderer": [{"id": 5, "name": "rope", "subdivision": 61357}], "emitter": [{"id": 1, "name": "boxrandom", "rate": 1000, "distancemax": "100 100 0"}]})
particle("p_rope_neg", {"renderer": [{"id": 5, "name": "rope", "subdivision": -5}]})
particle("p_trail_huge", {"renderer": [{"id": 5, "name": "ropetrail", "subdivision": 1000000, "segments": 1000000, "length": 1e30}]})
particle("p_spin_inf", {"initializer": [{"id": 2, "name": "lifetimerandom", "min": 5, "max": 5}, {"id": 3, "name": "rotationrandom", "min": "1e30 1e30 1e30", "max": "1e30 1e30 1e30"}, {"id": 9, "name": "angularvelocityrandom", "min": "0 0 1e35", "max": "0 0 1e35"}], "operator": [{"id": 4, "name": "angularmovement", "force": "0 0 1e35"}, {"id": 5, "name": "movement"}]})
particle("p_child_self", {"children": [{"id": 9, "name": "particles/p.json", "type": "static"}]})
particle("p_types", {"maxcount": "x", "starttime": {}, "emitter": [{"id": "x", "name": 5, "rate": []}], "initializer": [5, {"name": 1}], "operator": [None], "renderer": ["x"], "controlpoint": [{"id": 99999999, "flags": 1}]})
particle("p_control_neg", {"controlpoint": [{"id": -5, "flags": 1}, {"id": 1000000000, "flags": 1, "offset": "1 1 1"}], "operator": [{"id": 4, "name": "controlpointattract", "controlpoint": -3, "scale": 100, "threshold": 500}, {"id": 5, "name": "vortex", "controlpoint": 77}, {"id": 6, "name": "movement"}]})
particle("p_starttime_huge", {"starttime": 1e30}); particle("p_starttime_1e6", {"starttime": 1000000})
particle("p_mapseq_zero", {"initializer": [{"id": 2, "name": "mapsequencearoundcontrolpoint", "count": 0, "controlpoint": 0}, {"id": 3, "name": "lifetimerandom", "min": 1, "max": 2}]})
particle("p_mapseq_line_zero", {"initializer": [{"id": 2, "name": "mapsequencebetweencontrolpoints", "count": 0}, {"id": 3, "name": "lifetimerandom", "min": 1, "max": 2}]})
particle("p_audio_index", {"emitter": [{"id": 1, "name": "boxrandom", "rate": 50, "audioprocessingmode": 1, "audioprocessingfrequencystart": -50000, "audioprocessingfrequencyend": 5000000}], "operator": [{"id": 6, "name": "movement"}, {"id": 5, "name": "vortex", "audioprocessingmode": 1, "audioprocessingfrequencystart": -50000, "audioprocessingfrequencyend": 5000000, "controlpoint": 0}]})
# ---- text
T = lambda **k: {"id": 1, "name": "t", "origin": "640 360 0", "text": {"value": "Hello"}, "font": "systemfont_arial", "pointsize": 32, "visible": True, **k}
scene("txt_ok", [T()]); scene("txt_points_huge", [T(pointsize=60000)]); scene("txt_points_neg", [T(pointsize=-5)]); scene("txt_long", [T(text={"value": "W" * 300000})])
scene("txt_lines", [T(text={"value": "W\n" * 200000})]); scene("txt_utf8", [T(text={"value": "a"}, font="../../../../../../etc/passwd")]); scene("txt_types", [T(text={}, font=5, size="x", maxrows="y", padding=[])])
# ---- paths
image("path_abs_tex", tex(64, 64), passes=[{"shader": "genericimage2", "textures": ["/etc/hostname", "../../../../etc/passwd"]}])
scene("path_sound", [obj(), {"id": 3, "name": "s", "sound": ["/etc/passwd", "../../../../../../etc/passwd"], "playbackmode": "loop"}])
# ---- project.json
put("prj_empty", "project.json", "{}"); put("prj_garbage", "project.json", b"\xff\xfe{"); put("prj_types", "project.json", {"title": 5, "type": [], "file": {}}); put("prj_file_types", "project.json", {"title": "a", "type": "scene", "file": {"a": 1}})
put("prj_wid_huge", "project.json", {"title": "a", "type": "scene", "file": "scene.json", "workshopid": 1e300}); put("prj_wid_huge", "scene.json", {"camera": CAM, "general": GEN, "objects": []})
put("prj_props", "project.json", {"title": "a", "type": "scene", "file": "scene.json", "general": {"properties": {"a": 1, "b": {"type": 5}, "c": {"type": "slider", "value": "x", "min": [], "max": {}}, "d": {"type": "combo", "options": 5, "value": {}}, "e": {"type": "color", "value": "zz"}, "f": {"type": "bool", "value": "x"}}}}); put("prj_props", "scene.json", {"camera": CAM, "general": GEN, "objects": []})
# ---- packages
def pkg(name, head=b"PKGV0001", entries=(), count=None, tail=b""):
    put(name, "project.json", {"title": name, "type": "scene", "file": "scene.json"})
    b = I(len(head)) + head + I(len(entries) if count is None else count)
    for n, o, l in entries: b += I(len(n)) + n + I(o, l)
    put(name, "scene.pkg", b + tail)
S0 = json.dumps({"camera": CAM, "general": GEN, "objects": []}).encode()
pkg("pkg_ok", entries=[(b"scene.json", 0, len(S0))], tail=S0)
pkg("pkg_count_huge", count=0xFFFFFFFF); pkg("pkg_len_4g", entries=[(b"scene.json", 0, 0xFFFFFFFF)], tail=S0); pkg("pkg_off_4g", entries=[(b"scene.json", 0xFFFFFFF0, 100)], tail=S0)
put("pkg_head_4g", "project.json", {"title": "a", "type": "scene", "file": "scene.json"}); put("pkg_head_4g", "scene.pkg", I(0xFFFFFFFF) + b"PKGV")
put("pkg_empty", "project.json", {"title": "a", "type": "scene", "file": "scene.json"}); put("pkg_empty", "scene.pkg", b"")

# ---- related to the findings, added while fixing them
F = {"models/x.json": {"material": "materials/x.json"}}
def mdl(name, blocks):   # a small valid mesh (version 13, uv only), then whatever follows it
    v = b"".join(struct.pack("<5f", x, y, 0, u, w) for x, y, u, w in ((-50, -50, 0, 0), (50, -50, 1, 0), (0, 50, 0, 1)))
    b = b"MDLV0013\0" + I(0x8, 1, 1) + b"m\0" + I(0) + I(len(v)) + v + I(6) + struct.pack("<3H", 0, 1, 2)
    image(name, tex(64, 64), extra={"models/x.json": {"material": "materials/x.json", "puppet": "models/x.mdl"}, "models/x.mdl": b + blocks(len(b))})
mdl("mdl_ok", lambda n: b"")
mdl("mdl_block_loop", lambda n: b"MDLA0001\0" + I(n, 0))
mdl("mdl_bones_loop", lambda n: b"MDLS0001\0" + I(n) + struct.pack("<HH", 0, 0))
mdl("mdl_track_huge", lambda n: b"MDLA0001\0" + I(n, 1, 1, 0) + b"a\0loop\0" + struct.pack("<f", 30) + I(1, 0, 4096) + I(0, 0xFFFFFFFF))
image("mdl_vertices_huge", tex(64, 64), extra={"models/x.json": {"material": "materials/x.json", "puppet": "models/x.mdl"}, "models/x.mdl": b"MDLV0013\0" + I(0x8, 1, 1) + b"m\0" + I(0, 4294967280)})
scene("json_parent_chain", [obj(id=i, parent=i + 1, size="4 4") for i in range(1, 3000)] + [obj(id=3000, size="4 4")])
scene("json_dep_tree", [obj(id=i, image="models/gone.json", dependencies=[i + 1, i + 2]) for i in range(1, 60)] + [obj(id=99)])   # doubled for each layer that fails
scene("json_dep_tree_ok", [obj(id=i, size="4 4", dependencies=[i + 1, i + 2]) for i in range(1, 60)])
script("js_deep_layer", upd("let a=[]; for(let i=0;i<4000;i++) a=[a]; thisScene.createLayer({image:'models/util/solidlayer.json',size:'9 9',q:a}); console.log('AFTER DEEP')"))
image("mat_no_textures", tex(64, 64), passes=[{"shader": "genericimage2"}])
scene("one_bad_layer", [obj(id=7, name="bad", image="models/x.json"), obj(alpha={"value": 1.0, "script": upd("console.log('GOOD LAYER RUNS')")})], files={**F, "materials/x.json": {"passes": []}})
scene("one_bad_field", [obj(solid="x", padding=[], alpha={"value": 1.0, "script": upd("console.log('GOOD LAYER RUNS')")})])
image("tex_rg_odd", tex(63, 63, fmt=8, imgs=[(63, 63, 0, 0, b"\x80" * (63 * 63 * 2))]))   # rows of 126 bytes, not padded to 128
image("tex_lz4_bomb", tex(64, 64, imgs=[(64, 64, 1, 0x7FFFFFFF, b"abcd")]))
image("tex_lz4_short", tex(64, 64, imgs=[(64, 64, 1, 64 * 64 * 4, b"\xf0\x55" + b"a" * 100)]))   # unpacks to 100 bytes
import zlib
def png(w, h):
    c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + c(b"IDAT", zlib.compress(b"\0" * 1000)) + c(b"IEND", b"")
image("tex_png_claims_huge", tex(64, 64, fif=13, imgs=[(64, 64, 0, 0, png(20000, 20000))]))
particle("p_count_override", {"maxcount": 1000}); 
scene("p_override_huge", [{"id": 1, "name": "p", "particle": "particles/p.json", "origin": "640 360 0", "visible": True, "instanceoverride": {"count": 1e30}}], files={"particles/p.json": {"material": "materials/p.json", "maxcount": 1000,
    "emitter": [{"name": "boxrandom", "rate": 1e30, "instantaneous": 4000000000}], "renderer": [{"name": "sprite"}]}, "materials/p.json": {"passes": [{"shader": "genericparticle", "textures": ["util/white"]}]}})
particle("p_no_texture", {"material": "materials/q.json"}); put("p_no_texture", "materials/q.json", {"passes": [{"shader": "genericparticle"}]})
particle("p_mapseq_negative", {"initializer": [{"id": 2, "name": "mapsequencearoundcontrolpoint", "count": -3, "controlpoint": 0}, {"id": 3, "name": "lifetimerandom", "min": 1, "max": 2}]})
VERT = "attribute vec3 a_Position; void main(){gl_Position=vec4(a_Position,1.0);}\n"
image("sh_no_default", tex(64, 64), passes=[{"shader": "evil", "textures": ["x"], "constantshadervalues": {"m": "1 1 1 1", "f": 1}}], extra={"shaders/evil.vert": VERT,
    "shaders/evil.frag": "uniform vec4 u; // {\"material\":\"m\"}\nuniform float f; // {\"material\":\"f\"}\nvoid main(){gl_FragColor=u*f;}\n"})
image("sh_include_pair", tex(64, 64), shader="evil", extra={"shaders/evil.vert": "#include \"a.h\"\n" + VERT, "shaders/evil.frag": "void main(){gl_FragColor=vec4(1.0);}", "shaders/a.h": "#include \"b.h\"\n#include \"b.h\"\n", "shaders/b.h": "#include \"a.h\"\n#include \"a.h\"\n"})
# a font with ready-made 1 bit per pixel glyphs (BDF, which FreeType reads): 'H' 8 pixels wide has 1 byte per row
BDF = "STARTFONT 2.1\nFONT -t-t-medium-r-normal--16-160-75-75-c-80-iso10646-1\nSIZE 16 75 75\nFONTBOUNDINGBOX 8 16 0 0\nSTARTPROPERTIES 2\nFONT_ASCENT 16\nFONT_DESCENT 0\nENDPROPERTIES\nCHARS 1\nSTARTCHAR H\nENCODING 72\nSWIDTH 500 0\nDWIDTH 8 0\nBBX 8 16 0 0\nBITMAP\n" + "81\n" * 16 + "ENDCHAR\nENDFONT\n"
scene("txt_bitmap_font", [T(text={"value": "HHH"}, font="fonts/a.bdf", pointsize=16 * 72 / 300)], files={"fonts/a.bdf": BDF})
scene("txt_lines_wrap", [T(text={"value": "word " * 60000}, limitwidth=True, maxwidth=1)])
# ---- video memory: check.sh gives these a limit of 64 MB. In a hidden screen it is ordinary memory, so without a limit they are killed
GO = obj(id=99, alpha={"value": 1.0, "script": upd("console.log('GOOD LAYER RUNS')")})
FX = {"effects": [{"id": 90, "file": "effects/e/effect.json", "visible": True}]}
FXF = {"effects/e/effect.json": {"passes": [{"material": "materials/e.json", "target": "_rt_e", "bind": [{"name": "previous", "index": 0}]}, {"material": "materials/e.json", "bind": [{"name": "_rt_e", "index": 0}]}],
    "fbos": [{"name": "_rt_e", "scale": 1, "format": "rgba8888"}]}, "materials/e.json": {"passes": [{"shader": "genericimage2", "blending": "normal", "cullmode": "nocull", "depthtest": "disabled", "depthwrite": "disabled"}]}}
scene("vram_layers", [obj(id=10 + i, name="big%d" % i, size="8000 8000", **FX) for i in range(12)] + [GO], files=FXF)
scene("vram_scene_first", [obj(size="3000 3000", **FX), GO], files=FXF, general={"orthogonalprojection": {"width": 5000, "height": 5000}})   # the scene's own 95 MB are never refused
scene("vram_textures", [obj(id=10 + i, name="t%d" % i, image="models/%d.json" % i) for i in range(12)] + [GO], files={k: v for i in range(12) for k, v in {
    "models/%d.json" % i: {"material": "materials/%d.json" % i}, "materials/%d.json" % i: {"passes": [{"shader": "genericimage2", "blending": "translucent", "textures": ["t%d" % i]}]},
    "materials/t%d.tex" % i: tex(64, 64, fif=13, imgs=[(64, 64, 0, 0, png(12000, 12000))])}.items()})
scene("vram_texts", [T(id=10 + i, name="x%d" % i, text={"value": ("word " * 200 + "\n") * 30}, pointsize=60) for i in range(12)] + [GO])
# 45 MB layers made and removed one after the other: only fits if the memory comes back
scene("vram_given_back", [obj(alpha={"value": 1.0, "script": "let n=0,made=0,l; export function update(v){ n++; if(l) thisScene.destroyLayer(l); l=undefined; if(n==45) console.log('MADE '+made); if(n<40&&n%2) { l=thisScene.createLayer({image:'models/util/solidlayer.json',size:'2000 2000',origin:'640 360 0',"
    "effects:[{id:90,file:'effects/e/effect.json',visible:true}]}); made++; } return v }"})], files=FXF)
