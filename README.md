<p align="center">
  <img src="assets/brand/logo.png" alt="Dev District" width="220">
</p>

<h1 align="center">Voxel Model Animator</h1>

<p align="center">
  An AI skill that builds, rigs, and animates voxel models for Roblox — then previews them before they reach Studio.
</p>

<p align="center"><strong>Make it. Rig it. Animate it. Preview it.</strong></p>

---

## How it works

1. **Ask for a model.** Describe the creature or character, its style, and the animations you want.
2. **Make it.** The skill builds the model from a voxel specification, keeping proportions, palette, and silhouette readable.
3. **Rig it.** Parts are grouped under named bones that follow a fixed rig contract, so the model can move cleanly.
4. **Animate it.** Keyframes are authored as data — walks, idles, attacks, roars, and more — with the preview as the judge.
5. **Preview and export.** Animation is checked in the local viewer first, then exported for use in Roblox Studio.

## Examples

<p align="center">
  <img src="assets/examples/t_rex/Portrait.webp" alt="Voxel T. rex" width="30%">
  <img src="assets/examples/dawn_pegasus/Portrait.webp" alt="Voxel dawn pegasus" width="30%">
  <img src="assets/examples/cave_lion/Portrait.webp" alt="Voxel cave lion" width="30%">
</p>

## Use it

Give this skill to your AI assistant and ask for the model you want, for example:

> Use voxel-model-animator to make a voxel cave lion, rig it, animate a walk and a roar, and preview it for Roblox Studio.

Then follow the flow: **make → rig → animate → preview**. Do not skip the preview — animation is approved by looking at it, not by reading keyframe numbers.

## What's included

- `SKILL.md` — the main skill instructions and workflow.
- `references/` — guides for making models, the building kit, the bone contract, animation, and viewer export.
- `scripts/` — the bridge, shared voxel helpers, and bridge tests.
- `viewer.py` and `rig.json` — the local preview viewer and rig data.
- `assets/` — Dev District brand assets and example portraits.
- `CREDITS.md` — credits and legal notices.

## Credit

Made by **Dev District**.

- Website: https://devdistrict.xyz
- Discord: https://discord.gg/vb6ccYmbEn
