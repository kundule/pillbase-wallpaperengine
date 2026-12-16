# Puppet (MDL) format + playback notes

Written 2026-12-14 from reading waywallen/open-wallpaper-engine (commit 07621bc, 2026-12-13), files
`src/Scene/Pkg/Parse/Puppet/{MdlParser.cpp,Puppet.cpp}`. That project is **GPL-2.0-only**: these are notes on
the file format and the maths in my own words. Do not paste its code into our GPL-3.0 engine; write our own.
Check each point against our own files (`scratch/p5/x/models/*_puppet.mdl`, MDLV0019) with a hexdump.

## Strings and version tags
- Strings are NUL-terminated.
- A version tag is 9 bytes, e.g. "MDLV0019\0": 4-letter magic + 4 digits + NUL. Blocks MDLS/MDAT/MDLA/MDMP/MDLE
  carry their own tag (e.g. "MDLA0003\0") and their own version number.

## File layout
1. Header: tag MDLVnnnn, u32 mdl_flag, u32 skin_count (>= 1), u32 mesh_count.
2. mesh_count meshes, each:
   - skin_count material path strings
   - if mdlv >= 4: u32 flag_a; if (flag_a & 2) one more u32
   - if mdlv >= 17: AABB, 3 floats min + 3 floats max   (MDLV0019 has this)
   - mesh vertex flags: u32 if mdlv > 14, else the header's mdl_flag
   - u32 vertex byte size, then vertices; stride comes from the flags (below)
   - u32 index byte size, then triangles: u16 indices, or u32 if vertex count > 65535
   - if mdlv >= 21: "parts" block; if mdlv > 21: masks block (not in 0019)
3. Optional blocks, in this order, detected by peeking the 4-byte magic: MDLS (skeleton), MDAT (attachments),
   MDLA (animations), MDMP, MDLE. Then, for mdlv >= 14, one trailing NUL byte.

## Vertex flags (per field, in this order inside a vertex)
| flag        | field                         | bytes |
|-------------|-------------------------------|-------|
| always      | position f32 x3               | 12    |
| 0x00000002  | normal f32 x3                 | 12    |
| 0x00000004  | tangent f32 x4                | 16    |
| 0x00010000  | extra u8 x4                   | 4     |
| 0x00800000  | bone indices u32 x4           | 16    |
| 0x01000000  | bone weights f32 x4           | 16    |
| 0x08 or 0x20| uv f32 x2                     | 8     |
| 0x00000020  | second uv f32 x2              | 8     |
Examples: pos + idx + w + uv = 52 bytes; pos + normal + tangent + idx + w + uv = 80. Our CImage::loadPuppetMesh
assumes a fixed 80-byte stride and scans for the block: replace that with this flag-driven read.

## MDLS (skeleton)
- tag MDLSn, u32 end_offset (absolute; seek here if anything is unexpected), u16 bone count, u16 pad.
- per bone: name string, i32 simulation type, u32 parent (0xFFFFFFFF = root; a parent index >= own index is
  treated as root), u32 matrix byte size (must be 64), 16 floats local bind matrix **column-major**, JSON
  string (spring/simulation settings when sim type 1).
- MDLS version > 1 has extras after the bones: u16 extras flag, then
  - v2: u8 has_world_binds; if set, one 4x4 "animation reference" matrix per bone (column-major); 8 pad bytes.
    has_world_binds == 0 means additive animation is relative to the first frame.
  - v3+: u8 zero, u32, u32; extras flag 2 means an IK block follows: they just seek to end_offset.
- Always finish by seeking to end_offset.

## MDLA (animations)
- tag MDLAn, u32 end_offset, u32 animation count.
- per animation: i32 id (matches the scene's `animationlayers[].animation`), u32 unknown, name string (if empty,
  read a second string), play mode string ("loop" / "mirror" / "single"), f32 fps, i32 length (frames),
  u32 flags, u32 track count (track i animates bone i), then per track: i32 unknown, u32 byte size, then
  byte_size / 36 frames of 9 floats: position xyz, rotation (Euler) xyz, scale xyz.
- MDLA version >= 3 has an extra per-animation "trans" record after the tracks (u32 flag, then sized float
  tracks); read it by its sizes even if unused. Seek to end_offset at the end.

## Playback (what to implement)
- Per animation layer (scene.json `animationlayers`): animation id, rate, blend, visible, additive. Time:
  `t += dt * rate`. frame_time = 1 / fps; duration = length / fps.
- Frame pick: pos = time / frame_time; frame_a = floor(pos) % length, frame_b = next frame, alpha = fractional
  part. loop wraps, mirror ping-pongs over 2 * length, single clamps at the last frame.
- Rotation: Euler -> quaternion (order Z * Y * X), interpolate frame_a -> frame_b by normalized lerp along the
  shortest path. Position and scale: linear.
- Layer mixing per bone, starting from the bind pose:
  - normal layer: value = value * (1 - blend) + sampled * blend (rotation: slerp/nlerp by blend)
  - additive layer (or additive-from-first-frame puppets): add blend * (sample - frame 0) for position and scale,
    multiply rotation by the frame-0-relative delta scaled by blend.
- Skinning: bone world = parent world * bone local; skin matrix = bone world * inverse(bind world). Vertex =
  sum over 4 influences of weight * (skin matrix of bone index) * position. Can start on the CPU (re-upload
  the position buffer each frame, as the puppet mesh code already uploads positions), GPU later if needed.

## Where our engine stands
- CImage::loadPuppetMesh: static mesh only, MDLV0021/0023 only, fixed 80-byte stride. No bones or animation.
- Persona 5 puppets: circle-xxl (about 360 instances, one rate audio-scripted), nuvola 1-3, flare 2, rennee,
  "is the volume", plus missing models/1x1_puppet.mdl (50 errors: check where that path comes from).
