# Animate — Voxel Boss quality bar on Sqilh clips

> By Dev District.

Sqilh machinery: `CLIPS=clips(gait(leg,tails,sway))` gives Idle 120f + Walk 24f @30fps.
Also `flight(beat,tails)`, `drift(more)`, `biped(arm,leg)`, `slither(names,mid)`, `moves(f,B)` drops unknown channels for rigs missing standard bones. Custom channels via `more(p,m)`.

## Rig rules

- Torso bound to root; each long limb a bone chain following its centreline; blend near bends, rigid details (claws, plates, crystals) on exactly one bone.
- Keep the unmerged design saved so silhouette changes stay easy; keep cuts/moving seams distinct when meshing (greedy-merge only same plane + bone + material; atlas with gutter pixels).
- Boss/organic shapes may start as field samples (`scripts/voxel_common.py`, NumPy, studs, −Y forward +Z up in that helper): ellipsoids body/eyes, boxes plates, tapered chains limbs; label region/segment/distance-down-limb to drive colour + rigging. Recessed glow: cut into solid, light only cells that were interior and now touch the cut, walls dark. Eye: ring + iris + slit pupil + sloping lid on forward cells, iris centre clear. Then rebuild as Sqilh parts — field output is a mask, not a finished model.

## Motion rules

- Diagonal gait, legs cross 10–17°, tail/ears/antennae lag toward the tip, jaw + head secondary, body bob/sway. First frame = last frame.
- Silhouette before texture; separate overlapping limbs; three close values of main hue, lighter underside, darker tips; glow texels separate so face reads without bloom.
- Inspect looping Idle, fastest turn, widest reach at normal speed and frame by frame. Joint solid at rest can open a hole mid-curl — fix rig spacing/overlap, not just keys.
- Flying/swimming Walk = flight/swim cycle, not ground gait.
- Preview every clip in viewer.py (scrub extremes), then Studio. Report dimensions, part/triangle count, face close-up + gameplay-distance view. Local preview ≠ Studio test.

## Optional recipe settings

- `STEP={'Idle':4}`: key every 4th frame instead of every 2nd. The clip length must divide by it.
- `SPLIT={'Fire'}`: export that clip as its own module, loaded by `<Pet>Clips`. Use when the build warns about the 199k script limit.
- `SCALE={'fire':.01}`: resting size of a bone. A pose can change it with `pose['scale']={'fire':1}`; children inherit it. Good for effects that appear only in one clip. They show at full size until a clip plays.
- Create `ModelAnimator` after `ScaleTo`: it multiplies root movement by the model's scale itself.
