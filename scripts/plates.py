"""Audit Orca CLI output. Keep summaries and visual path samples, never machine code."""
from pathlib import Path
import numpy as np,json,csv,re,hashlib
from concurrent.futures import ProcessPoolExecutor
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
def js(p):return json.loads(Path(p).read_text())
def plate(r):
    k=r['id']
    p=Path('.work/plates')/k
    result=js(p/'result.json')
    assert result['return_code']==0 and not result['warnings'] and not result['sliced_plates'][0]['warning_message'],(k,result)
    assert not (p/'log').read_text().strip(),k
    sha=hashlib.sha256(Path(r['filename']).read_bytes()).hexdigest()
    assert sha==(p/'sha').read_text(),k
    stats=js(p/'plate_1.statistics.json')
    a=stats['summary']
    layers=stats['layers']
    h=layers[-1]['z']
    data=(p/'plate_1.gcode').read_bytes()
    head=data[:data.index(b'; CONFIG_BLOCK_END')].decode()
    for f in ['printer_model = Bambu Lab P1S','nozzle_diameter = 0.4','curr_bed_type = Textured PEI Plate','filament_settings_id = "Bambu PETG HF @BBL P1S 0.4 nozzle"','bed_exclude_area = 0x0,18x0,18x28,0x28','printable_height = 250','enable_arc_fitting = disabled','wall_loops = 4','layer_height = 0.2']:
        assert f in head,(k,f)
    angle=re.search(r'^; support_threshold_angle = ([0-9.]+)',head,re.M).group(1)
    support='off' if '; enable_support = 0' in head else ('tree' if '; support_type = tree(auto)' in head else 'normal')+f' auto {angle} deg + 5 mm outer brim'
    segments=data.split(b'; CHANGE_LAYER')[1:]
    bounds=[]; selection=[]
    # Positive relative extrusion moves, excluding printer macros.
    for i,chunk in enumerate(segments):
        chunk=chunk.split(b'; FEATURE: Custom')[0]
        xy=np.fromstring(re.sub(rb'[XY]',b'',b' '.join(re.findall(rb'^G1 (X[-.\d]+ Y[-.\d]+) E[.\d]+',chunk,re.M))).decode(),sep=' ').reshape(-1,2)
        if len(xy):
            bounds.append([*xy.min(0),*xy.max(0),np.hypot(np.maximum(0,xy[:,0]-18),np.maximum(0,xy[:,1]-28)).min()])
    # Choose first bed, mid-model, and the highest model slice with meaningful area.
    samples=[0]+[min(range(len(layers)),key=lambda i:abs(layers[i]['z']-h*t) if 'Outer wall' in layers[i]['features'] else 1e5) for t in [.5,.9]]
    for i in samples:
        chunk=segments[i].split(b'; FEATURE: Custom')[0]
        paths=[[],[],[]]
        last=None; cat=0
        for line in chunk.splitlines():
            if line.startswith(b'; FEATURE:'):
                cat=1 if b'Support' in line or b'Brim' in line else 2 if b'Bridge' in line or b'Overhang' in line else 0
            if line.startswith(b'G1 X'):
                g=line.split()
                if len(g)<3 or not g[2].startswith(b'Y'):continue
                pt=(float(g[1][1:]),float(g[2][1:]))
                if last and len(g)>3 and g[3].startswith(b'E') and float(g[3][1:])>0:paths[cat].append((last,pt))
                last=pt
        selection.append((layers[i]['z'],paths))
    q=np.asarray(bounds)
    limits=[*q[:,:2].min(0),*q[:,2:4].max(0)]
    edge=min(*limits[:2],256-limits[2],256-limits[3])
    assert len(layers)==len(segments) and abs(h-r['bounds_mm'][2])<.35,(k,h,r['bounds_mm'],len(layers),len(segments))
    assert edge>0.6 and min(q[:,4])>.6 and h<=250,(k,edge,min(q[:,4]))
    vol=a['filaments'][0]
    def model(layer):return sum(d['volume'] for name,d in layer['features'].items() if name not in ('Support','Support interface','Custom','Brim','Skirt'))
    model_z=[i['z'] for i in layers if model(i)>0]
    assert max(np.diff(model_z))<.26,(k,max(np.diff(model_z)))
    r.update(sha256=sha,support=support,status='SLICED / OrcaSlicer 2.5.4 / provisional P1S',mass_g=round(a['weight'],2),seconds=round(a['time']),support_g=round(vol['support']['weight'],2))
    qa=dict(id=k,result=result,first_model_z=model_z[0],last_model_z=model_z[-1],layers_including_support=len(layers),model_layers=len(model_z),xy_extrusion_bounds=limits,edge_mm=round(edge,2),excluded_corner_mm=round(min(q[:,4]),2),estimated_first_model_contact_mm2=round(model(layers[0])/.2,1),features_g={n:round(v['weight'],3) for n,v in a['features'].items()})
    print(k,round(edge,2),round(min(q[:,4]),2),r['mass_g'],flush=True)
    return r,qa,selection
def draw(batch,num):
    fig,ax=plt.subplots(len(batch),3,figsize=(9,2.2*len(batch)+1),squeeze=False)
    fig.subplots_adjust(.13,.035,.985,.92,hspace=.3,wspace=.07)
    for i,(r,_,p) in enumerate(batch):
        for j,(z,paths) in enumerate(p):
            a=ax[i,j];a.set_aspect('equal');a.set_xlim(0,256);a.set_ylim(0,256);a.set_xticks([]);a.set_yticks([])
            for sp in a.spines.values():sp.set_color('#adb7cd')
            a.add_patch(Rectangle((0,0),18,28,color='#f9beb9'))
            for seg,col in zip(paths,['#18263b','#148d76','#e28b22']):
                a.add_collection(LineCollection(seg,colors=col,linewidths=.53))
            a.set_title(f'Z {z:g} mm',fontsize=8,pad=3,color='#486078')
            if not j:a.text(-.07,.5,r['id'],transform=a.transAxes,ha='right',fontsize=10,weight='bold')
    fig.suptitle('P1S    /    Bed, middle and upper layers',x=.08,ha='left',weight='bold')
    fig.text(.08,.948,'Navy   model      •      Teal   support / brim      •      Amber   overhang / bridge      •      Pink   excluded',fontsize=9)
    fig.savefig(f'exports/qa/layers-{num}.png',dpi=155)
    plt.close(fig)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        allrows=list(pool.map(plate,sorted(js('exports/part_manifest.json'),key=lambda r:r['id'])))
    rows=[x[0] for x in allrows]
    Path('exports/qa/slices.json').write_text(json.dumps([x[1] for x in allrows],indent=2))
    walls=js('exports/qa/assembly.json')['wall_mm']
    for r in rows:
        k=r['id']
        r['min_sampled_mm']=walls.get(k,[None])[0]
        r['mirror_family']=k.replace('-R','-L') if r['side']!='C' else ''
    Path('exports/part_manifest.json').write_text(json.dumps(rows,indent=2))
    with open('exports/part_manifest.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    for n,ix in enumerate(np.array_split(np.arange(len(rows)),6),1):draw([allrows[i] for i in ix],n)
