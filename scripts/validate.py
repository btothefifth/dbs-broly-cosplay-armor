"""Fail the release on stale or broken artifacts. Run check.py first for fresh CGAL results."""
from pathlib import Path
import csv,json,hashlib,re,numpy as np,trimesh as tm
from PIL import Image
def read(name):return json.loads(Path(name).read_text())
rows=read('exports/part_manifest.json')
mesh={q['id']:q for q in read('exports/qa/mesh.json')}
plates={q['id']:q for q in read('exports/qa/slices.json')}
assembly=read('exports/qa/assembly.json')
assert not assembly['unplanned'] and max(assembly['seam_sample_max_mm'].values())<.1
assert not assembly['fit']['Torso']['contacts']
assert min(x[0] for x in assembly['wall_mm'].values())>2.2
ids={r['id'] for r in rows}
hardware={f'WEB-{s}-{j}' for s in 'LR' for j in ('SIDE','TOP','CAP')}
assert ids==set(mesh)==set(plates) and len(ids)==len(rows)==31
assert {str(p) for p in Path('exports/stl').rglob('*.stl')}=={r['filename'] for r in rows}
assert {r['id'] for r in csv.DictReader(open('exports/part_manifest.csv'))}==ids
for r in rows:
    k=r['id'];p=Path(r['filename']);m=mesh[k];q=plates[k]
    assert p.stem==k and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],k
    assert set(r['join_ids'])<=ids|hardware,k
    assert all(k in t['join_ids'] for t in rows if t['id'] in r['join_ids']),k
    assert m['closed'] and m['winding'] and m['components']==1 and m['volume_cm3']>0,k
    assert not m['intersections'] and not m['degenerate'],k
    stl=tm.load(p)
    assert stl.is_volume and stl.body_count==1 and len(stl.faces)==m['faces'],k
    assert np.allclose(stl.extents,r['bounds_mm'],atol=.001) and stl.extents.max()<=235,k
    assert abs(stl.bounds[0]).max()<.001 and np.allclose(np.array(r['assembly_to_bed'])@r['bed_to_assembly'],np.eye(4),atol=.0001),k
    assert q['result']['return_code']==0 and not q['result']['warnings'] and q['edge_mm']>1 and q['excluded_corner_mm']>1,k
    assert q['result']['sliced_plates'][0]['triangle_count']==m['faces'],k
assert mesh['CP-20']['extents']==[20]*3 and plates['CP-20']['model_layers']==100
assert read('exports/qa/blender.json')['print_frames_checked']==len(ids)
assert Path('src/broly_armor.blend').stat().st_size>1_000_000
for p in [Path('README.md'),*Path('docs').glob('*.md')]:
    for ref in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        assert ref.startswith('https://') or (p.parent/ref).exists(),ref
for p in [*Path('renders').glob('*.png'),*Path('exports/qa').glob('*.png')]:Image.open(p).verify()
assert len(list(Path('renders').glob('*.png')))==7
print('PASS: 31 checked STL and slice records, reciprocal joint IDs, assembly and document links.')
