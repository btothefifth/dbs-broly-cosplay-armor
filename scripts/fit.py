"""Fit and assembly study. Static proposed envelope only, with separate motion probes."""
from pathlib import Path
import trimesh as tm,numpy as np, igl, pickle, json
from scipy.special import ellipe
from scipy.interpolate import PchipInterpolator
b=json.load(open('config/form.json'))['proxy']
parts,_,guides=pickle.load(open('.work/model.pkl','rb'))
prod={k:m for k,(m,_) in parts.items() if not k.startswith('CP')}
report={}
def distance(points,V,F):
    return np.sqrt(igl.point_mesh_squared_distance(points,V,F)[0])
def body(ease):
    heights=np.array([0,b['rib_z'],b['chest_z'],300,342,b['shoulder_z']])
    spans=np.array([b['hem_width_depth'],b['lower_rib_width_depth'],b['chest_width_depth'],[408,310],[373,248],[292,148]])/2
    values=PchipInterpolator(heights,spans)
    z=np.linspace(0,heights[-1],105)
    a,d=(values(z)+ease).T
    # Elliptical proxy, capped at both planar ends.
    count=120
    t=np.arange(count)*2*np.pi/count
    x=a[:,None]*np.sin(t);y=d[:,None]*np.cos(t)
    v=np.stack([x,y,np.broadcast_to(z[:,None],x.shape)],axis=-1).reshape(-1,3)
    i=np.arange(len(v)-count)
    j=np.where(i%count==count-1,i-count+1,i+1)
    f=np.vstack([np.c_[i,i+count,j],np.c_[j,i+count,j+count]])
    k=np.arange(1,count-1)
    end=np.c_[k*0,k,k+1]
    m=tm.Trimesh(v,np.vstack([f,end,end[:,::-1]+len(v)-count]))
    m.fix_normals()
    assert m.is_volume
    return m
def oval(center,radius):
    return tm.creation.icosphere(subdivisions=3).apply_scale(radius).apply_translation(center)
proxies={'Torso':body(0),'Neck':tm.creation.cylinder(radius=b['neck_base_width']/2,height=140,sections=80).apply_translation([0,0,419])}
for sign,label in [(1,'L'),(-1,'R')]:
    proxies['Deltoid '+label]=oval([sign*b['acromion_span']/2,0,b['shoulder_z']-48],[(b['deltoid_span']-b['acromion_span'])/2,72,48])
Path('.work/proxy.pkl').write_bytes(pickle.dumps(proxies))
report['ellipse_perimeters_mm']={key:round(2*w*ellipe(1-(d/w)**2),2) for key,(w,d) in [(k,v) for k,v in b.items() if k.endswith('_depth')]}
manager=tm.collision.CollisionManager()
torso=tm.collision.CollisionManager()
for k,m in prod.items():
    manager.add_object(k,m)
    if k.startswith(('BK','FR')):torso.add_object(k,m)
pairs=sorted(manager.in_collision_internal(return_names=True)[1])
report['contacts']=pairs
report['unplanned']=[(a,c) for a,c in pairs if a[:2]!=c[:2] or a[:2] not in ('FR','BK')]
report['nearest_shell_mm']={k:round(torso.min_distance_single(m),3) for k,m in prod.items() if k.startswith(('IN','SH','J-'))}
def probe(m):
    collision,names=manager.in_collision_single(m,return_names=True)
    return dict(nearest_mm=round(manager.min_distance_single(m),2),contacts=sorted(names))
report['fit']={k:probe(m) for k,m in {**proxies,'radial +5 mm':body(5),'radial +10 mm':body(10)}.items()}
# These are deliberately crude arm sweeps, independent of the torso contact check.
for name,vec in [('rest',[36,0,-208]),('forward',[25,-195,-90]),('out',[193,0,-70]),('overhead',[79,0,186])]:
    start=np.array([b['acromion_span']/2+21,0,b['shoulder_z']-66])
    arm=tm.creation.cylinder(radius=55,segment=[start,start+vec],sections=60)
    report['fit']['L arm '+name]=probe(arm)
report['seam_sample_max_mm']={}
report['wall_mm']={}
for k,m in prod.items():
    n=len(m.vertices)//2
    inside=m.vertices[:n]
    outside=m.vertices[n:]
    top=m.faces[(m.faces>=n).all(axis=1)]-n
    bot=m.faces[(m.faces<n).all(axis=1)]
    samples=np.r_[distance(inside,outside,top),distance(outside,inside,bot)]
    report['wall_mm'][k]=np.percentile(samples,[0,1,50]).round(3).tolist()
    if k[:2] in ('FR','BK'):
        for axis,other,target in [(2,k[:-1]+('D' if k[-1]=='U' else 'U'),json.load(open('config/form.json'))['shell']['split_z']),(0,k[:3]+('R' if k[3]=='L' else 'L')+k[4:],0)]:
            pts=m.vertices[abs(m.vertices[:,axis]-target)<1e-5]
            m2=prod[other]
            report['seam_sample_max_mm'][k+' to '+other]=round(float(distance(pts,m2.vertices,m2.faces).max()),4)
report['slot_centers_mm']={k:v.round(2).tolist() for k,v in guides.items()}
report['worn_extents_mm']=np.ptp(np.vstack([m.vertices for m in prod.values()]),axis=0).round(2).tolist()
Path('exports/qa/assembly.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
