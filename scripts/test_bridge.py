"""Self-check for the Luau reader: python scripts/test_bridge.py"""
import pathlib
from bridge_sqilh import convert, read_luau

files = sorted((pathlib.Path(__file__).parent.parent / 'assets/examples').glob('*/*Data.luau'))
assert files, 'no bundled examples found'
for f in files:
    rig = convert(read_luau(f)); names = {b['name'] for b in rig['bones']}
    assert rig['parts'] and rig['clips'], f
    for p in rig['parts']: assert p['bone'] in names and p['color'] in rig['palette'] and all(len(a) == 3 for a in p['axes']), (f, p)
    for c in rig['clips'].values():
        for k in c['keyframes']:
            assert set(k['quats']) == names and len(k['rootOffset']) == 3, f
            assert all(abs(sum(x * x for x in q) - 1) < .02 for q in k['quats'].values()), (f, k['t'])
print(len(files), 'models read correctly')
