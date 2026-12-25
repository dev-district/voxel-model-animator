# Bone contract — Sqilh build → Voxel Boss animation → viewer/Roblox

The bridge layer. Animation code must target THIS contract, not invent its own rig.

## Authoring (Blender, metres, Z up, nose −Y, +X = pet's left)

Recipe defines `BONES = [(name, head, tail, parent), ...]` via `zoo.rig(...)` / `reefkit.bone(n,h,t,parent='body')`.
Units in recipes are centimetre-style: `u(p)=p*0.023` m. Bone head = pivot; tail only sets bone direction/length in Blender, export keeps head only.

Standard hierarchy from `rig(body, head, jaw=None, legs={}, tail=(), extra=())`:

```
root (0,0,0)->(0,0,10), parent None      <- only bone with translation (root_loc)
└─ body                                  <- torso, sway/bob channel
   ├─ head
   │  └─ jaw (optional)
   ├─ tail1 -> tail2 -> ... (chain, parent = previous, first parent body)
   ├─ leg.L / leg.R, hind.L / hind.R     <- legs dict = left side only, auto-mirrored
   ├─ fore/shin/arm/wing/tip .L/.R       <- extra bones ending .L auto-mirror to .R
   └─ any extra bone (default parent body)
```

Rules:
- Root first, parent always before child. Order is load-bearing everywhere downstream.
- Mirroring: author left (+X, `.L`); `.R` generated with x negated, parent mirrored if parent ends `.L`. `Both(K)` draws parts mirrored the same way. Never author `.R` by hand.
- Serpent/spine rigs: `spine(names,joints,mid)` roots the middle segment to `root`, chains run rear→front, segment −Z points at tail.
- Wings: `wbones()` → `wing.L` (parent body) → `tip.L`; mirrored pair via extra.
- Optional chibi `HEAD=dict(scale,pivot,bones,offset)`: listed bones' heads/tails/boxes scale about pivot then offset, applied before rig creation. Animation sees final pivots only.

## Ownership / weights (rigid, no blending)

- Every primitive (box/wedge/cyl) is owned by exactly ONE bone: `box(c,s,k,bone,rot)`. All its vertices get weight 1.0 in that bone's vertex group; no partial weights, no weight painting.
- Consequence for animation: joints are hard hinges. Overlap geometry across a joint (over= in kit functions) or a hole opens mid-bend. Voxel Boss "blend weights near bend" translates to: overlap + intermediate segment, never skinning.
- Vertex groups = bone names, one per bone, created for all bones even if empty. Mesh object parented to armature with Armature modifier.
- Colour/glow are vertex colours + palette keys, not materials per part. Eye/glow keys never studded.

## Pose / clips (authoring)

Pose fn returns `{bone: (rx,ry,rz) world-axis degrees, 'root_loc': (x,y,z) metres}`.
studlib converts world-axis Euler XYZ → bone-local quaternion `(B^-1 R B)`. Missing bone = identity. Only root translates.
`clips(f)`: Idle = 120 frames, Walk = 24 frames, 30 fps, f(phase 0..2π, magnitude 0.38 idle / 1 walk). Keyed every 2 frames, linear interpolation.
Channel names gait/flight/biped/slither expect: `body, head, jaw, tail1..N, leg.L/R, hind.L/R, fore.L/R, shin.L/R, arm.L/R, wing.L/R, tip.L/R, root_loc`. `moves(f,B)` drops channels for bones the rig lacks — use it for nonstandard rigs instead of renaming bones.
Signs: leg pitch rx negative-forward swing for left, mirrored right opposite phase (diagonal: leg.L with hind.R). Wing flap is ry, sign flips per side. Jaw rx positive opens.

## Export (Roblox axes: Y up, −Z forward, studs)

Transform M: Blender (x,y,z) → Roblox (−x, z, y) × STUDS. Note x negated: pet's left (+X Blender) becomes −X Roblox; `.L` bones sit on Roblox −X. Do not "fix" names.
`<pet>.json`: `{name, fps:30, colors, glow[], bones:[[name,parent,[x,y,z] head]], boxes:[[bone,colourKey,size,pos,xAxis,yAxis,zAxis,shape?]], order:[bone names], clips:{Name:{length, keys:[[frame,[qx,qy,qz,qw per bone in order..., rootX,rootY,rootZ]]]}}}`.
Clip quaternions are LOCAL (parent-relative) in Roblox axes; root translation appended after all quats, in studs. Keys every 2 frames.
Luau mirrors it: Data `Bones={{name,parent|nil,Vector3 head}}`, `Boxes={{bone,key,size,pos,xv,yv,zv,shape?}}`; Clips `Bones={order}`, `Clips.Name={Length, Keys={{frame,{...}}}}` (+ optional per-bone scale table ModelAnimator supports, studlib does not emit).

## Roblox runtime

ModelBuild: invisible Root part (PrimaryPart, anchored) + one invisible `B_<bone>` part per bone at its head, Motor6D named = bone, Part0 = parent bone part (or Root), C0 = head − parent head. Each box = one Part/WedgePart/Cylinder welded (Weld) to its bone part. ModelAnimator writes Motor6D.Transform from clip quats (root gets translation × rotation), lerps keys, optional fade + inherited scale.
So in Studio, animating = setting Motor6D.Transform per bone name; bone names/order must match Clips.Bones exactly.

## Bridge to viewer rig.json

`python scripts/bridge_sqilh.py pets/models/<pet>/<pet>.json rig.json`
Maps: bones→{name,parent,pivot=head}, boxes→parts{bone,size,pos,color=palette hex,axes}, clips→keyframes{t=frame/30, rootOffset, quats{bone:[x,y,z,w]}}. Viewer applies parent-first local quats about pivots — same math as ModelAnimator, so preview = Studio motion. Hand-authored rig.json may use Euler `bones:{name:[rx,ry,rz]}` instead of quats; don't mix in one keyframe.
