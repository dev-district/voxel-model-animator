# Make — Sqilh method (English)

Work in a copy of the skill, keeping `scripts/ assets/ examples/` as neighbours.
PowerShell from the copy root:

```powershell
$B = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { 'blender' }
& $B -b --factory-startup --python-exit-code 1 --python scripts/sqilh/review.py -- examples/sqilh-recipes/dolphin.py test
& $B -b --factory-startup --python-exit-code 1 --python scripts/sqilh/review.py -- examples/sqilh-recipes/dolphin.py full
python scripts/sqilh/contact.py examples/models --motion
```

macOS/Linux: replace `& $B` with your Blender command. CPU render if no OptiX GPU: slower, works.

Modes: `draft [Clip:frames ...]` quick posed stills, use this while iterating · `check` geometry and export only · `test` fast portrait in `pets/checks/<pet>/` · `full` everything in `pets/models/<pet>/` (Portrait/Front/Side/Back PNG, `.blend`, `geometry.json`, `<pet>.json`, `<Pet>Data.luau`, `<Pet>Clips.luau`).

## Recipe shape (see examples/sqilh-recipes/cave_lion.py)

```python
"""Cave Lion. One line of character."""
from zoo import *
NAME='CaveLion'; STUDS=7
PALETTE=base|dict(F='cf8848', L='df9f60', D='b5703a')  # colour letter -> hex
GLOW=glows; NOSTUD=plain; ANGLE=(-62,8)                 # glow set; smooth set; portrait angle
BONES=rig(...)                                          # root first, parent before child
def build(K): ...                                       # the form
CLIPS=clips(gait(17,2,8))                               # Idle 120f + Walk 24f @30fps
```

Z up, nose −Y, +X pet's left (`.L`). Unit 0.023 m; `frame`/`bone` convert.
`frame(K,centre,rot,bone)` → block fn `b(centre,size,colour,rot,wedge)`; wedge high edge +Y, point −Y.
`Both(K)` draws left + mirrored right — legs, ears, eyes, wings.
Body plans: `trunk` body on a curve, `tube` tails/necks, `coat` layered fur, `maw` predator head + hinged jaw, `wing` feathered wing, `standing` leg to ground. Full list: kit.md.
Theme files (frost/atlantis/mines/fossil) hold a shared palette for a whole stage set.

Examples: dolphin (start here, sections + colour blends) · cave_lion (quadruped predator) · yeti (heavy knuckle beast) · t_rex (biped, huge maw) · dawn_pegasus (winged hoofed) · express_eagle (bird) · tidecaller_serpent (curve body) · amethyst_axolotl (crystals, cute) · singularity_spider (many legs, glow) · titan_automaton (robot, straight forms).

## Order of work

1. Silhouette: 5–9 big overlapping masses (pelvis, chest, neck, head, legs, tail). Check small. Not reading? Change pose, don't add detail.
2. Colour layers: dark top, mid side, warm light underside; 2–3 close tones, never one flat fill.
3. Head/eyes bigger than life: dark socket, colour iris, highlight; brow gives character, never covers pupil; pale teeth on dark maw.
4. Fur/feathers/scales: many overlapping wedges one direction, slight tone scatter (`leaf`, `coat`, `plume`, `scales`).
5. Signature details from the reference: 2–3 recognisable marks; glow only eyes + main accents.
6. Feet flat on ground, toes/claws separate.
7. Every iteration: render beside reference, find the worst spot, fix that.

## Checks

- `geometry.json` passed=true; build stops on asymmetry/damage. Curved parts: `ASYMMETRIC={'tail1','tail2'}`.
- `contact.py`: checks every frame on several cores; works on `pets/checks` after a draft too. One group, Idle+Walk OK. Extra group = floating part; fix recipe (quick bridge: `python scripts/sqilh/bridge.py pets/models <pet>`, redo after each full build). Intentional floaters (shards, planets, rings) exempt.
- Z-fighting: two faces that look the same way, overlap and lie under 0.02 studs apart flicker in game. The export lifts the upper one to 0.025 studs (the later part wins when level) and fails if any pair is left; drafts skip it. Still offset layers 0.3–0.5 units yourself: deep stacks of level faces grow the top part more.
- `python scripts/sqilh/zfight.py <pet>.json <Pet>Data.luau rig.json` reports, `--fix` repairs in place (same result in every format). Run it on any rig.json made by hand. It checks the rest pose, so look at each clip in viewer.py for joints that slide face to face, then in Studio from near, 80+ studs away and at a low angle.
- 200–600 parts; 880 only the most complex.
