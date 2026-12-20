"""Slice one STL per bed. Use the matching OrcaSlicer source profiles."""
import os,sys,json,subprocess,pathlib,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
bbl=Path(os.environ['BBL']).resolve()
orca=Path(os.environ['ORCA']).resolve()
work=Path('.work/plates').resolve()
work.mkdir(exist_ok=True, parents=True)
def read(kind,name):
    cfg=json.loads((bbl/kind/(name+'.json')).read_text())
    parent=cfg.pop('inherits',None)
    merged=read(kind,parent) if parent else {}
    for item in cfg.pop('include',[]):
        merged.update(read(kind,item))
    merged.update(cfg)
    return merged
def save(k,d):
    p=work/(k+'.json')
    p.write_text(json.dumps(d,indent=2))
    return str(p)
machine=read('machine','Bambu Lab P1S 0.4 nozzle')
proc=read('process',machine['default_print_profile'])
fila=read('filament','Bambu PETG HF @BBL P1S 0.4 nozzle')
mach=save('machine',machine)
fil=save('filament',fila)
def run(path):
    key=path.stem
    out=work/key
    out.mkdir(exist_ok=True)
    flags=(path.parent.name in ['torso','connectors','shoulders','inserts'] or 'FIT' in key or 'SEAM' in key or key in ('CP-SPLICE','CP-WEB'))
    settings=dict(proc,wall_loops='4',sparse_infill_density='15%',top_shell_layers='5',bottom_shell_layers='5',curr_bed_type='Textured PEI Plate',enable_support=str(int(flags)),enable_arc_fitting='disabled',support_type='tree(auto)' if (key.endswith('-U') and not key.startswith('J') and key!='BK-R-U') or key.startswith('SH-') else 'normal(auto)',support_threshold_angle='35' if key=='FR-R-U' else '32',support_on_build_plate_only='0',brim_type='outer_only' if flags else 'no_brim',brim_width='5',enable_prime_tower='0')
    pro=save(key+'/process',settings)
    cmd=[str(orca),'--load-settings',mach+';'+pro,'--load-filaments',fil,'--orient','0','--arrange','1','--slice','0','--export-statistics','--outputdir',str(out),'--export-settings',str(out/'effective.json'),str(path.resolve())]
    with (out/'log').open('w') as f:
        result=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=out)
    print(key,result.returncode,flush=True)
    if not result.returncode:
        (out/'sha').write_text(hashlib.sha256(path.read_bytes()).hexdigest())
with ThreadPoolExecutor(3) as pool:
    list(pool.map(run, map(Path,sys.argv[1:]) if sys.argv[1:] else sorted(Path('exports/stl').glob('*/*.stl'))))
