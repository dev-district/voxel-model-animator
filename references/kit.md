# Build functions

Generated from `scripts/sqilh/`. `from zoo import *` gives everything: zoo → kit → reefkit.

## reefkit.py
Centimetre-style construction frames for studlib solids, facing -Y.

- `u(p)`
- `rot(r)`
- `bone(n, h, t, parent='body')`
- `frame(K, p=(0, 0, 0), r=(0, 0, 0), t='body')`
- `link(K, a, b, w, d, k, t='body', over=1)`
- `clips(f)`

## kit.py
Shared sculpting kit. Reefkit construction units (.023 m), Z up, nose to -Y, +X is the pet's left.
Drawing functions take b(p,d,k,rot,wedge): a local frame made by frame()/local().

- `Both()` — Draws every part twice: as given on the left (+X, bones '.L') and mirrored on the right ('.R').
- `local(b, p, r=(0, 0, 0), s=1)`
- `axes(z, up)` — Right-handed frame: Z along z, Y as close to up as possible.
- `rod(b, a, c, w, d, k, over=1, up=(0, 0, 1))`
- `limb(K, a, c, w, d, k, t, over=5)` — Leg bone whose X stays close to world X. Y faces forward for a segment that points down.
- `curve(pts, n)` — Smooth curve through pts, cut into n equal chords.
- `coil(p, head, axis, steps)` — Turtle walk: steps are (length, turn in degrees round axis).
- `chain(K, pts, t, up=(0, 0, 1))` — Frames along a curve: Z forward, Y the transported dorsal side (or up(i)). Returns [(frame, length, middle, matrix)].
- `leaf(b, p, q, r, w, d, k, tip=None, cut=0.5)` — Feather, scale, flame, tooth: a block, then two right triangles meeting on the centre ridge. r = outward normal.
- `crystal(b, p, q, r, w, ks='CKQ', cut=0.5)`
- `gem(b, p, s, ks='CKQ', flat=0.5)` — Cut diamond facing -Y: two crystals back to back.
- `hull(f, w, d, n, top, side, low, belly, over=3, hump=None)` — Rounded body section, nine slabs.
- `paw(b, k, claw, toes=3, w=18, d=16, toe=None, cl=7, h=8)` — Foot standing on z=0.
- `tooth(b, p, l, w, down=True, k='I')`
- `maw(h, j, top, side, low, brow, w=26, H=19, L=26, sw=0.8, open=22, n=4, tl=5, eye='E', lip=None, big=1.4, tongue='T', nose='X', ew=1)` — Predator head with a hinged jaw. Origin mid-cranium. L snout length, sw snout width ratio, open jaw angle, n teeth a side.
- `paddle(b, L, w0, w1, n, ks, under, edge=None, trail=None, sweep=0.35, th=7, bulge=0.12, drop=0)` — Flipper along +X: staggered two-tone slabs, optional leading trim (-Y) and glowing trailing fringe (+Y).
- `web(b, hub, tips, ks, rib, w=4, th=2.4, steps=3, point=None, reach=0.86, up=(1, 0, 0))` — Membrane fan: ribs from the hub, stepped sail panels between them.
- `tentacle(K, pts, w0, w1, ks, t, up, cup='I', hole=None, start=2, ridge=None, side=0)` — Tapering arm with suckers on the underside (-dorsal). side tilts the suckers towards the viewer.
- `greek(b, w, h, n=1, k='A', ink='X', y=0)` — Meander tile facing -Y.
- `trident(b, s=1, k='A', y=0, th=2.4)` — Facing -Y, about 20 tall.
- `laurel(b, p, q, n=3, l=9, w=5, r=(0, -1, 0), k='A', tip='L', th=2.4)` — Olive branch from p to q lying in the plane with normal r.
- `coral(b, p, s=1, k='C', tip='K', r=(0, 0, 0))`
- `weed(b, p, ls=(12, 8, 15), w=3, ks='FY')` — Hanging strands, tips down.
- `barnacles(b, ps, s=6, k='I', hole='J')` — Cubes with pits, growing along +Z of b.
- `skull(b, s=1, k='I', ink='X', bones=True)` — Jolly Roger facing -Y.
- `lantern(b, s=1, wood='R', lite='E', metal='G')` — Hangs from its origin.
- `links(b, pts, k='H', s=5, up=(0, 0, 1))`
- `rope(b, pts, w=4.4, ks='JG', up=(0, 0, 1))`
- `tricorn(b, s=1, cloth='N', trim='A', dark='X')` — Pirate hat, brim turned up in front with a dip in the middle. Origin at the crown base.
- `dors(pts)` — Dorsal side for a spine in the YZ plane that runs from tail to head.
- `standing(M, t, pts, ws, ks, foot, claw, toes=3, yaw=12, fw=None, over=7, h=9, cl=9)` — Leg down a list of joints, two-tone segments and a paw. Returns the first segment's frame.
- `blade(K, pts, w0, w1, th, ks, t, up=(1, 0, 0), tip=None, torn=0, edge=None)` — Flat fin along a curve in the YZ plane, thin in X. torn drops teeth from the trailing side.

## zoo.py
Body plans on top of kit.py. Chains run from the rear to the front, so -Z of a segment points at the tail.

- `ramp(v, n)`
- `cyc(k, i)`
- `rig(body, head, jaw=None, legs={}, tail=(), extra=())` — legs: name -> (hip, foot) for the left side. tail: joints from the base to the tip. extra: bones; a name ending in .L is mirrored.
- `Stilt()` — Raises the body by dz and stretches the legs: feet (z<12) stay, everything up to the hip grows.
- `stilts(B, dz, hip, legs=('leg', 'hind', 'shin', 'foot'))`
- `Duo()` — Mirrored pair whose right side swaps colours.
- `Turn()` — Draws through a turn about Z, a shift, a scale, a palette swap and a bone rename.
- `moves(f, B)` — clips() for rigs that lack some standard bones: unknown channels are dropped.
- `trunk(K, pts, n, W, D, t, ks, over=3, up=(0, 0, 1))` — Rounded body along a curve. ks: list of (top, side, low, belly).
- `tube(K, pts, n, W, t, ks, ratio=1, belly=None, back=None, up=(0, 0, 1), over=0.3, mirror=True)` — Slim chamfered chain: tails, necks, arms, serpents.
- `coat(segs, ks, ln=20, w=12, th=5, flare=0.3, n=4, a0=0, a1=180, tip=None, cut=0.6, lift=0.98, skip=None, drop=0)` — Overlapping tufts round trunk segments. Angles run from the back (0) to the belly (180). drop bends them towards the ground.
- `fringe(segs, k, ln=12, w=9, th=6, tip=None, every=1, start=0, back=0.8, side=1)` — Single row of spikes along the back (side=1) or the belly (-1).
- `scales(segs, ks, a=(100, 62), s=0.5, th=3.4)` — Raised plates on the flanks at the given angles.
- `tress(K, pts, n, W, th, ks, t, up=(1, 0, 0), tip=None, grow=0.35)` — Ribbon of hair, flame or tail plume from root to tip; up is the flat side's normal.
- `plume(b, p, d, ln, w, ks, n=5, spread=70, up=(1, 0, 0), th=5, tip=None)` — Fan of tufts from p round direction d in the plane with normal up.
- `hoofed(M, t, pts, ws, ks, hoof, sock=None, cleft=True, h=9, fluff=None)` — Slim leg ending in a hoof standing at the last joint (z of the pastern).
- `talons(M, t, p, k, claw, s=1, yaw=6, back=True, thigh=None)` — Bird foot with its ankle at p, claws on the ground plane below.
- `cuff(f, z, w, d, h, k, rim=None, stud=None)` — Bracelet round a limb frame.
- `fist(b, p, k, k2, s=1, r=(0, 0, 0), open=0)` — Closed hand below the wrist p: fingers curl towards -X, thumb at -Y. Turn it with r.
- `rivets(b, ps, k='Y', s=3.6, h=2.4)`
- `face(K, p, r=(0, 0, 0), s=1, head='head', jaw='jaw')`
- `ear(b, p, q, w, k, inner=None, r=(0.3, -1, 0.2), th=5)`
- `longface(h, j, hm, side, muz, top, eye='E', nose='X', w=17, H=17, L=28, open=8, lip=None, brow=None, white=None)` — Horse, deer, goat: narrow muzzle to -Y.
- `beakface(h, j, hm, side, top, bk, bk2, eye='E', w=20, H=18, L=22, open=16, brow=None, cere=None)` — Raptor head: heavy brow, hooked beak.
- `apeface(h, j, hm, skin, skin2, dark, eye='E', w=26, H=24, open=6, brow=None, teeth=0)` — Gorilla: brow shelf, sunken eyes, wide nose, heavy muzzle.
- `horn(b, pts, n, w0, w1, ks, r=(1, 0, 0), tip=None)` — Tapering horn in the frame b.
- `branch(b, pts, w, ks, tip=None, r=(0, -1, 0))` — Antler tine along straight joints.
- `along(P, q)`
- `feathers(fs, arm, n, ang, ln, w, ks, tip=None, y=0, th=3.4, cut=0.6, q=(1, 0.04), band=None, pw=1)` — Row of quills hung on the arm (x,z) from the hand to the shoulder. fs: one frame per arm piece.
- `armbones(fs, arm, w0, w1, ks, ridge=None, d=1.15, joint=None)`
- `wing(K, root, r, arm, split, rows, ks, ridge=None, w=(12, 8), joint=None, names=('wing.L', 'tip.L'), claw=None)` — Feathered wing in the XZ plane of a frame at root. rows: dicts for feathers().
- `wbones(root, r, arm, split, names=('wing', 'tip'), parent='body')`
- `ring(b, c, r, n, w, d, ks, a0=0, a1=360, over=0.25, rz=None)` — Hoop in the XZ plane of b, mirror-true for even n. w radial, d along Y, rz squashes the height.
- `ball(b, c, r, ks, n=5, spin=0)` — Faceted globe of stacked octagons.
- `spar(b, p, q, w, ks='123', cut=0.6)` — Prism with a four-sided point. ks: body, light facet, dark facet.
- `shard(b, p, q, r, w, ks='123', cut=0.45, th=0.6)`
- `star(b, p, s=8, k='I', n=4, long=1, th=2)` — Sparkle facing -Y.
- `panel(b, p, q, r, w0, w1, ks, n=3, th=4, trim=None, hem=None, cut=0.2, edge=3)` — Cloth strip from p to q with outward normal r: stepped rows, optional side trim, pointed or square hem.
- `sail(f, A, B, nv, col, th=3, gap=1.4)` — Tiled membrane between two matching curves; col(i,j) names the colour or None.
- `galaxy(b, c, r, ks='QE', bg='X', arms=2, th=2.4, turn=1)` — Spiral facing -Y of b.
- `crack(b, pts, through, w=2.4, k='E')` — Glowing seam on both flanks of a limb: bars through the frame. pts are (y,z).
- `seam(b, pts, r, w=2.6, th=2.4, k='E')` — Glowing line through 3D joints on a surface with normal r.
- `tree(b, p, s=1, leafk='FY', wood='R', kind='pine')`
- `isle(b, cells, top='FY', rock='NBD', drip=None)` — Terraces. cells: (x,y,z,w,d,h): a rock of height h with turf ending at z.
- `keep(b, p, w, h, k, k2, roof, trim=None, flag=None, s=1, hole='K')` — Round tower: battlements, or a cone roof with a pennant.
- `fall(b, pts, w, ks='UZ', th=3, foam='I')` — Waterfall ribbon through pts, foam at the end.
- `boulder(b, p, s, ks='NBD', seams='E', r=(0, 0, 0))` — Asteroid: three crossed blocks and a glowing crack.
- `planet(b, p, r, sea='UZU', land='FY', cloud=None, n=5, crack_=None, rng=0)` — Globe with patches of land on the visible sides.
- `serpent(K, P, W, t, up, ks='NBK', belly='YL', spike='YL', glow='E', sp=14, every=1, tip=None)` — Plated snake body: side, back, belly plates, back spikes, glowing side lines.
- `spine(names, joints, mid)` — Bones along a path (rear to front), rooted at bone number mid.
- `slither(names, mid, amp=2.4, rise=0, more=None, bob=0.02, jaw=True, head=1)`
- `gait(leg=17, tails=2, sway=5, jaw=True, wings=0, bob=0.03, more=None, fore=None, head=1)` — Diagonal walk. more(p,m) adds or replaces channels.
- `flight(beat=18, tails=1, jaw=True, legs=True, more=None, bob=0.08)`
- `drift(more, bob=0.05)` — Hovering or gliding creature: more(p,m) gives every other channel.
- `biped(arm=16, leg=15, fore=6, jaw=False, bob=0.03, more=None)`
