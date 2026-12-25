# Preview viewer + Roblox export

## Viewer (no Node)

```
python viewer.py                      # ./rig.json, opens http://127.0.0.1:5180
python viewer.py pets/fox/rig.json --port 5180 --no-open
python viewer.py pets/fox/rig.json --models .   # model menu lists every model under this folder
```

Python 3 stdlib only. Page polls the file; when the agent rewrites rig.json the model updates live (stud-rig contract, no npm/MCP server). Drag to orbit, wheel zoom, clip buttons, scrub slider, studs toggle, wireframe bones toggle.

The model menu (click the name) lists every rig.json, Sqilh `<pet>.json` and `<Pet>Data.luau` under `--models` (default: the opened file's folder), newest first; copies with the same name and part count show once. Click a model to switch, `+` to stand it beside the others at true size. One clip button drives all models; a model without that clip idles. All three formats also open directly, no conversion needed.

### rig.json format (Y up, −Z forward, 1 unit = 1 stud, feet y=0)

```json
{
  "meta": {"name": "Fox", "idea": "orange voxel fox"},
  "palette": {"ORANGE": "#e07b39", "CREAM": "#fff2df", "DARK": "#2b211c"},
  "bones": [
    {"name": "Body", "parent": null, "pivot": [0, 1.1, 0]},
    {"name": "Head", "parent": "Body", "pivot": [0, 1.45, -0.85]},
    {"name": "LegFR", "parent": "Body", "pivot": [0.38, 0.75, -0.55]}
  ],
  "parts": [
    {"name": "Body", "bone": "Body", "size": [1.1, 0.9, 1.7], "pos": [0, 1.1, 0], "color": "ORANGE", "studs": true},
    {"name": "EarR", "bone": "Head", "size": [0.28, 0.55, 0.12], "pos": [0.32, 2.05, -0.85], "color": "ORANGE", "rot": [0, 0, -12]}
  ],
  "clips": {
    "idle": {"duration": 2.0, "loop": true, "keyframes": [
      {"t": 0.0, "rootOffset": [0,0,0], "bones": {"Body": [0,0,0], "Head": [0,0,0]}},
      {"t": 1.0, "rootOffset": [0,0.04,0], "bones": {"Body": [2,0,0], "Head": [-3,4,0]}},
      {"t": 2.0, "rootOffset": [0,0,0], "bones": {"Body": [0,0,0], "Head": [0,0,0]}}
    ]}
  }
}
```

Bone rotations are Euler degrees [x,y,z] about the bone pivot, parent-first. Part `rot` optional Euler degrees. Colour is a palette key or `#hex`. `studs:true` draws studs on faces that are big enough; `material:"Neon"` glows.

Converting a Sqilh build: `<pet>.json` from a full build holds parts/bones/clips in Blender axes (Z up, nose −Y) — map (x, y, z) → (x, z, y) and flip bone pitch sign, or simpler: author rig.json directly for preview while the recipe is the source of truth, keeping bone names identical so clips transfer. Bone order in clips must match the model.

## Studio export (Sqilh Luau)

Files per model after full build: `<Pet>Data.luau` (parts/colours/bones), `<Pet>Clips.luau` (Idle/Walk), `<pet>.json`. Builders in `scripts/sqilh/roblox/`: `ModelBuild.luau`, `ModelAnimator.luau`.

1. Confirm the right place is open in Edit; ask if several are.
2. ModuleScripts `ModelBuild`, `<Pet>Data`, `ModelAnimator`, `<Pet>Clips` in `ReplicatedStorage.VoxelModels`.
3. Build once from Command Bar, ScaleTo taste, ground lowest visible part to y=0 (some models' lowest point isn't 0: claws, tails, floaters). Model faces −Z; Plastic + Studs, Neon glow, SmoothPlastic for NoStud colours.
4. Animate in a LocalScript: ModelAnimator.new(model, Data, Clips), Play("Idle"/"Walk"), Step(dt) on RunService.PreSimulation. Call ScaleTo first: the animator reads the model's scale and applies it to root movement, so leave the clip keys alone.
5. Screenshot in Studio: eyes visible, feet on floor, wings clear neighbours. 140–880 parts (avg ~485): dozens of copies → measure FPS, animate near-camera only, CastShadow off small parts. Real proportions via ScaleTo.
