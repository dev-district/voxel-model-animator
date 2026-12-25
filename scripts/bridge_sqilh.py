#!/usr/bin/env python3
"""Sqilh exports (<pet>.json, or <Pet>Data.luau with its Clips) -> viewer rig. Stdlib only. viewer.py opens them directly.
Usage: python bridge_sqilh.py pets/models/fox/fox.json rig.json"""
import json, pathlib, re, sys

def read_luau(path, clips=True):
    """<Pet>Data.luau (+ sibling Clips modules) as the same dict that <pet>.json holds."""
    path = pathlib.Path(path); text = path.read_text(encoding='utf8'); name = path.stem.removesuffix('Data')
    line = lambda key: (re.search(r'^\t%s = \{(.*)\}' % key, text, re.M) or ['', ''])[1]
    keys = lambda s: re.findall(r'(\w+)"?\]? = true', s)
    vec = lambda s: [float(x) for v in re.findall(r'Vector3\.new\(([^)]*)\)', s) for x in v.split(',')]
    src = {'name': name, 'colors': dict(re.findall(r'(\w+)"?\]? = "([0-9a-fA-F]{6})"', line('Colors'))),
           'glow': keys(line('Glow')), 'plain': keys(line('NoStud')), 'bones': [], 'boxes': [], 'clips': {}}
    for a, b, rest in re.findall(r'^\t\t\{ "([^"]+)", (nil|"[^"]+"), (Vector3.*) \},?$', text, re.M):
        nums = vec(rest)
        if len(nums) == 3: src['bones'].append([a, None if b == 'nil' else b.strip('"'), nums])
        else: src['boxes'].append([a, b.strip('"'), *nums, *re.findall(r'"(\w+)"$', rest)])
    file = path.with_name(name + 'Clips.luau')
    if not clips or not file.exists(): return src
    text = file.read_text(encoding='utf8'); src['order'] = re.findall(r'"([^"]+)"', re.search(r'Bones = \{(.*?)\}', text)[1])
    blocks = re.findall(r'(\w+) = \{ Length = (\d+), Keys = \{(.*?)^\t\t\} \}', text, re.M | re.S)
    for clip, module in re.findall(r'(\w+) = require\(script\.Parent\.(\w+)\)', text):
        part = path.with_name(module + '.luau').read_text(encoding='utf8')
        blocks.append((clip, re.search(r'Length = (\d+)', part)[1], part.split('Keys = {', 1)[1]))
    for clip, length, body in blocks:
        rows = re.findall(r'\{(\d+),\{([^{}]*)\}(?:,\{([^{}]*)\})?\}', body)
        src['clips'][clip] = {'length': int(length), 'keys': [[int(f), [float(x) for x in v.split(',')]] for f, v, _ in rows],
                              'scale': [{b: float(x) for b, x in re.findall(r'(\w+)=([-\d.e]+)', z)} for *_, z in rows]}
    return src

def convert(src):
    glow = set(src.get('glow', [])); plain = glow | set(src.get('plain', []))
    rig = {
        'meta': {'name': src.get('name', 'Voxel'), 'source': 'sqilh'},
        'palette': {k: '#' + v.lstrip('#') for k, v in src.get('colors', {}).items()},
        'bones': [{'name': n, 'parent': p, 'pivot': pos} for n, p, pos in src['bones']],
        'parts': [],
        'clips': {},
    }
    for b in src['boxes']:
        bone, key = b[:2]; size, pos, xv, yv, zv = (b[i:i+3] for i in range(2, 17, 3))   # rows are flat numbers
        rig['parts'].append({'name': key, 'bone': bone, 'size': size, 'pos': pos,
                             'color': key, 'axes': [xv, yv, zv],
                             'studs': key not in plain, 'material': 'Neon' if key in glow else 'Plastic',
                             **({'shape': b[17]} if len(b) > 17 else {})})
    order = src.get('order') or [b[0] for b in src['bones']]
    fps = src.get('fps', 30)
    for name, clip in src.get('clips', {}).items():
        kfs = []
        for (frame, nums), scale in zip(clip['keys'], clip.get('scale') or [{}] * len(clip['keys'])):
            quats = {bone: nums[i*4:i*4+4] for i, bone in enumerate(order)}
            kfs.append({'t': frame / fps, 'rootOffset': nums[len(order)*4:len(order)*4+3], 'quats': quats, 'scales': scale})
        rig['clips'][name.lower()] = {'duration': clip['length'] / fps, 'loop': True, 'keyframes': kfs}
    return rig

if __name__ == '__main__':
    src = pathlib.Path(sys.argv[1])
    rig = convert(read_luau(src) if src.suffix == '.luau' else json.loads(src.read_text(encoding='utf8')))
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'rig.json')
    out.write_text(json.dumps(rig))
    print(f"{rig['meta']['name']}: {len(rig['bones'])} bones, {len(rig['parts'])} parts, clips {list(rig['clips'])} -> {out}")
