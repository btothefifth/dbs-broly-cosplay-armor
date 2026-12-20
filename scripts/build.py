"""Parametric millimetre shell, using a developed (circumference, meridian) chart."""
from pathlib import Path
import json, pickle, math, csv
import numpy as np
from numpy import sin,cos,exp,pi,clip
from scipy.interpolate import CubicSpline, PchipInterpolator
from shapely.geometry import Polygon,LineString,Point,box
from shapely.geometry.polygon import orient
import shapely as sh
import triangle, trimesh as tm
P=Path
config=json.load(open('config/form.json'))
b=config['proxy']
s=config['shell']
zcut=s['split_z']
R=230
top=470
end=R*(pi/2-s['closure_half_gap_angle'])
wall=s['wall']
gap=s['bond_gap']
parts={}
masters={}
guides={}
seats={}
def spline(points,n=80):
    a=np.array(points)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    return CubicSpline(t,a,bc_type='natural')(np.linspace(0,t[-1],n))
def ramp(x):
    k=clip(x,0,1)
    return k*k*(3-2*k)
def dist(geom,u,v):return sh.distance(geom,sh.points(u,v))
def capsule(a,b,r):return LineString([a,b]).buffer(r,quad_segs=10)
def rounded(x,y,w,h,r=5):return box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r,quad_segs=8)
def tri(poly,step,lines=()):
    # Use constrained boundaries for every opening and for the enamel mask.
    poly=orient(poly.simplify(.012),1)
    assert poly.is_valid
    verts=[]; edges=[]; holes=[]
    def loop(ring,closed=True):
        pts=np.asarray(sh.segmentize(ring,step).coords)
        if closed:pts=pts[:-1]
        idx=np.arange(len(pts))+len(verts)
        verts.extend(pts)
        edges.extend(np.array([idx,np.roll(idx,-1)]).T[:len(idx) if closed else -1])
    loop(poly.exterior)
    for h in poly.interiors:
        loop(h)
        holes.append(Polygon(h).representative_point().coords[0])
    for l in lines:
        if not l.is_empty:
            for g in sh.get_parts(l):
                if g.geom_type=='LineString' and g.length>0.2:loop(g,g.is_ring)
    verts,inv=np.unique(np.round(verts,5),axis=0,return_inverse=True)
    edges=inv[np.array(edges)]
    edges=edges[edges[:,0]!=edges[:,1]]
    d=dict(vertices=verts,segments=edges)
    if holes:d['holes']=holes
    d=triangle.triangulate(d,f'pq25a{step*step/2:.5f}Q')
    return d['vertices'],d['triangles'].astype(int),d['segments'].astype(int)
def shell(poly,fn,step=2.75,lines=()):
    uv,f,edges=tri(poly,step,lines)
    used,f=np.unique(f,return_inverse=True)
    uv=uv[used]; f=f.reshape(-1,3)
    u,v=uv.T
    inside,outside,colors=fn(u,v)
    n=len(uv)
    # Derive oriented boundary edges from the triangulation, ignoring mask curves.
    e=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
    _,ix,c=np.unique(np.sort(e,axis=1),axis=0,return_index=True,return_counts=True)
    a,d=e[ix[c==1]].T
    faces=np.vstack([f+n,f[:,::-1],np.c_[a,d,d+n],np.c_[a,d+n,a+n]])
    m=tm.Trimesh(np.vstack([inside,outside]),faces,process=False)
    if m.volume<0:m.invert()
    if not m.is_volume or m.body_count!=1:print(m.is_watertight,m.is_winding_consistent,m.volume,m.body_count,m.area_faces.min(),len(np.unique(f)),len(uv))
    assert m.is_volume and m.body_count==1
    cls=np.r_[np.median(colors[f],axis=1),np.zeros(len(f)),colors[a],colors[d]].astype(int)
    if hasattr(fn,'face_color'):
        cls[:len(f)]=fn.face_color(*uv[f].mean(1).T)
    m.metadata.update(mat=cls,uv=uv)
    return m
def store(id,group,m,side='C',joins=(),color='graphite',t=wall,rotation=(0,0,0)):
    mat=m.metadata.get('mat',np.zeros(len(m.faces),int))
    if color=='green':mat=np.ones(len(m.faces),int)
    if group=='shoulders':mat[mat==0]=1
    if group=='connectors':mat[:]=3
    parts[id]=(m,mat)
    rot=tm.transformations.euler_matrix(*np.radians(rotation))
    q=m.copy().apply_transform(rot)
    rot[:3,3]=-q.bounds[0]
    q.apply_translation(rot[:3,3])
    path=P('exports/stl')/group/(id+'.stl')
    path.parent.mkdir(parents=True,exist_ok=True)
    if id!='CP-20':q.export(path)
    rows.append(dict(id=id,filename=str(path),group=group,side=side,quantity=1,color=color,filament='Bambu PETG HF',join_ids=list(joins),assembly_to_bed=rot.round(8).tolist(),bed_to_assembly=np.linalg.inv(rot).round(8).tolist(),rotation_xyz_deg=list(rotation),bounds_mm=q.extents.round(3).tolist(),nominal_mm=t,nozzle_mm=.4,support='normal auto 32 deg + 5 mm outer brim' if group!='coupons' or 'FIT' in id or 'SEAM' in id or id in ('CP-SPLICE','CP-WEB') else 'off',status='UNSLICED'))
    print(id,q.extents.round(2),len(q.faces),flush=True)
rows=[]
cube=tm.load('exports/stl/coupons/CP-20.stl')
assert np.allclose(cube.extents,20)
store('CP-20','coupons',cube,t=20)
# Anthropometric stations remain independent controls.
stations=[0,b['rib_z'],b['chest_z'],300,380,top]
axes=np.array([b['hem_width_depth'],b['lower_rib_width_depth'],b['chest_width_depth'],[b['chest_width_depth'][0]-8,b['chest_width_depth'][1]-20],[418,294],[424,294]])/2
loft=PchipInterpolator(stations,axes)
def surface(u,v,front):
    # Displacements are continuous across the midline and transverse cut.
    w=np.abs(u); t=u/R
    a,d=loft(v).T+s['ease']
    angle=np.maximum(0,v-300)*pi/340
    z=np.minimum(v,300)+s['shoulder_rise']*sin(angle)
    x=a*sin(t)
    y=(d*cos(t)-8)*cos(angle)+8
    if front:
        # Pectoral fan: clavicular arc, short central cleft and swept costal fold.
        line=179+68*exp(-(w/88)**2)+52*exp(-((w-238)/59)**2)
        high=271-24*exp(-((w-114)/77)**2)+.22*(w-115)
        lobe=(27+25*exp(-((w-112)/92)**2))*exp(-((v-high)/87)**2)
        lobe*=1-.68*exp(-(w/23)**2)
        lobe*=1-.71*ramp((w-146)/75)
        pec=lobe*ramp((v-line+12)/43)
        pec-=4.0*exp(-((v-line+4)/13)**2)*ramp((w-60)/40)*ramp((218-w)/45)
        # Three interdigitating serratus slips sweep from the lower ribs towards
        # the axillary fold. A broad oblique pad carries their tapered ends.
        ribs=9*exp(-((w-182)/87)**2-((v-116)/75)**2)
        for i in range(3):
            start=89+14*i
            span=151-10*i
            q=clip((w-start)/span,0,1)
            axis=128-36*i+(69-9*i)*(1-(1-q)**1.55)
            width=10.5+9*q
            taper=ramp(q/.27)*ramp((1-q)/.31)
            ribs+=taper*(15-2.2*i)*exp(-((v-axis)/width)**2)
        flank=15*exp(-((w-241)/60)**2-((v-151)/66)**2)
        chest_pad=3.8*exp(-((w-99)/68)**2-((v-195)/46)**2)
        clavicle=(6.8*exp(-((v-285-.32*(w-80))/26)**2)
                  -3.1*exp(-((v-266-.32*(w-80))/14)**2))
        clavicle*=ramp((w-18)/56)*ramp((202-w)/44)
        bulge=pec+flank+ribs+chest_pad+clavicle
    else:
        # Paired scapular domes roll into the lats above an oblique lower edge.
        line=70+104*exp(-(w/118)**2)+28*exp(-((w-249)/50)**2)
        bulge=(16+22*exp(-((w-151)/80)**2))*ramp((v-line+13)/45)*exp(-((v-211)/130)**2)
        bulge*=1-.61*exp(-(w/20)**2)
        bulge-=4*exp(-((v-line)/13)**2)*ramp(w/90)
        bulge+=10*exp(-((w-113)/63)**2-((v-293)/53)**2)
    bulge*=ramp((end-w)/70)*ramp((440-v)/75)
    x+=.71*sin(t)*bulge
    y+=cos(t)*bulge
    return np.c_[x,(-1 if front else 1)*y,z]
def unit(x):return x/np.linalg.norm(x,axis=1)[:,None]
def normal(u,v,front):
    d=.05
    n=(1 if front else -1)*unit(np.cross(surface(u+d,v,front)-surface(u-d,v,front),surface(u,v+d,front)-surface(u,v-d,front)))
    # Intersect the offset skins with a common flat bed at the splice.
    # Compensate for projecting that normal onto the horizontal plane.
    adjusted=n.copy()
    adjusted[:,2]*=ramp(abs(v-zcut)/24)
    scale=(adjusted*n).sum(1)
    return adjusted/scale[:,None]
def offset(u,v,front,h):
    return surface(u,v,front)+normal(u,v,front)*np.asarray(h).reshape(-1,1)
def symmetric(coords):
    return np.vstack([coords,coords[-2:0:-1]*[-1,1]])
def shield(points):
    outline=symmetric(np.array(points))
    t=np.arange(len(outline)+1)
    return Polygon(CubicSpline(t,np.vstack([outline,outline[0]]),bc_type='periodic')(np.linspace(0,t[-1],181)[:-1]))
# The two indexing positions are staggered so an inverted badge will not seat.
panels={
'IN-F':(True,shield([(0,234),(32,227),(64,211),(81,195),(80,168),(68,130),(50,106),(24,100),(0,99)]),[(-41,170),(39,185)]),
'IN-BU':(False,shield([(0,353),(43,355),(82,360),(90,350),(76,311),(55,266),(36,241),(17,233),(0,231)]),[(-40,306),(39,318)]),
'IN-BD':(False,shield([(0,163),(36,161),(60,147),(92,117),(95,99),(79,69),(54,47),(29,43),(0,42)]),[(-44,110),(41,95)])}
def badges(id,front,poly,pins):
    holes=[Point(x,y).buffer(4.7,quad_segs=12) for x,y in pins]
    def fn(u,v):
        r=np.minimum(*[np.hypot(u-x,v-y) for x,y in pins])
        depth=3.35*ramp((4.7-r)/1.15)
        l=dist(poly.boundary,u,v)
        lip=2.95+1.9*ramp(l/5)+3.6*ramp(l/50)
        return offset(u,v,front,wall+gap-depth),offset(u,v,front,wall+gap+lip),np.ones(len(u))
    m=shell(poly,fn,2.1,[a.boundary for h in holes for a in (h,h.buffer(-1.15))])
    targets=[('FR' if front else 'BK')+'-'+side+'-'+level for side in 'RL' for level in (['U','D'] if id=='IN-F' else ['U' if id=='IN-BU' else 'D'])]
    store(id,'inserts',m,joins=targets,color='green',t=4.85,rotation=(180 if id=="IN-BU" else 0,0,0))
    masters[id]=m
def torso(front):
    ID='FR' if front else 'BK'
    h=s['arm_sill_z']
    arm=spline([(301,h),(282,h+3),(260,h+10),(235,h+29),(209,h+59),(198,301),(210,345),(218,395),(225,440),(226,top)],135)
    neck0=s['neck_front_z'] if front else s['neck_back_station']
    neck=spline([(0,neck0),(45,neck0+1),(84,neck0+6),(110,neck0+18),(126,neck0+37),(134,neck0+62),(136,top)],110)
    hem=spline([(0,47),(32,46),(54,40),(69,23),(81,6),(95,0),(121,0)],64) if front else np.array([[0,0],[121,0]])
    hem[:,1]=np.maximum(hem[:,1],0)
    hem=np.vstack([hem,[end,0]])
    side_edge=spline([(end,72),(end-5,92),(319,113),(305,135),(301,162),(301,h)],48)
    contour=Polygon(np.vstack([hem,side_edge[:-1],arm,neck[::-1]]))
    assert contour.is_valid
    trim=[LineString(arm),LineString(neck)]
    if front:trim.append(LineString(hem))
    trim=sh.union_all(trim)
    # Side and shoulder bridge slots plus separate outboard cap ties.
    slots=[capsule((x,z-10.5),(x,z+10.5),3.3) for x,z in [(end-24,52),(279,142)]]
    slots.extend([capsule((157,448),(187,448),3.1),capsule((202,378),(202,400),3.6)])
    for o in slots:assert contour.contains(o)
    cut=contour.difference(sh.union_all(slots))
    holes=[]
    for key,(flag,p,locs) in panels.items():
        if flag!=front:continue
        for x,y in locs:
            holes.append(Point(abs(x),y).buffer(4.7+s['registration_per_side'],quad_segs=12))
    def form(u,v):
        w=abs(u)
        d=dist(trim,w,v)
        e=np.minimum.reduce([dist(o.boundary,w,v) for o in slots])
        lip=4.6*ramp((19-d)/7)*(.72+.28*ramp(d/4))
        lip+=1.6*ramp((11-e)/7)
        lip-=.8*ramp((1.5-d)/1.5)
        mask=np.where(d<15.51,2.,0.)
        start=surface(u,v,front)
        return start,offset(u,v,front,wall+lip),mask
    form.face_color=lambda u,v:np.where(dist(trim,abs(u),v)<15.5,2,0)
    def piece(region):
        # Keep trim colour changes on a constrained curve. Subdivide that curve
        # in the input polygon to share its seam vertices exactly.
        strip=trim.buffer(15.5)
        line=strip.boundary.intersection(region.buffer(-.8)).simplify(.08)
        return shell(region,form,2.55,[line])
    for side,sign in [('L',1),('R',-1)]:
        face=cut
        for key,(flag,p,locs) in panels.items():
            if front==flag:
                for x,y in locs:
                    if sign*x>0:face=face.difference(Point(abs(x),y).buffer(4.7+s['registration_per_side'],quad_segs=12))
        base=ID+'-'+side
        for level,lo,hi in [('D',-2,zcut),('U',zcut,top+1)]:
            region=face.intersection(box(0,lo,400,hi))
            m=piece(region)
            if sign<0:m.apply_scale([-1,1,1])
            other='R' if side=='L' else 'L'
            links=[ID+'-'+other+'-'+level,base+('-U' if level=='D' else '-D')]
            links+=['J-'+ID+'-'+level,'J-'+base]
            links+=[k for k,(f,p,_) in panels.items() if front==f and p.bounds[3]>lo and p.bounds[1]<hi]
            links+=['WEB-'+side+('-SIDE' if level=='D' else '-TOP')]
            if level=='U':links+=['WEB-'+side+'-CAP']
            rotation=(180 if level=='D' else 0,0,sign*(1 if front else -1)*(1 if level=='U' else -1)*7)
            if front and level=="U":rotation=(0,0,-sign*7)
            if base=='BK-R' and level=='U':rotation=(0,0,rotation[2]+180)
            store(base+'-'+level,'torso',m,side,links,'graphite / ivory',wall,rotation)
        master=piece(face)
        if sign<0:master.apply_scale([-1,1,1])
        masters[base]=master
    def plate(u,v):
        return offset(u,v,front,-gap),offset(u,v,front,-gap-2.5),np.zeros(len(u))
    for level,lo,hi in [('D',61 if front else 17,188),('U',222,neck0-30)]:
        p=rounded(0,(lo+hi)/2,36,hi-lo,7)
        m=shell(p,plate,2.2)
        store('J-'+ID+'-'+level,'connectors',m,joins=[ID+'-'+side+'-'+level for side in 'LR'],t=2.5,rotation=(0,90,0))
    for side,sign in [('L',1),('R',-1)]:
        p=rounded(sign*120,zcut,184,31,7)
        m=shell(p,plate,2.35)
        store('J-'+ID+'-'+side,'connectors',m,side,[ID+'-'+side+'-'+l for l in 'DU'],t=2.5,rotation=(0,0,0))
    if front:
        for name,p in [('CP-FIT',box(0,237,206,255)),('CP-SEAM-A',box(115,175,177,205)),('CP-SEAM-B',box(115,205,177,235)),('CP-WEB',cut.intersection(box(end-62,24,end,86)))]:
            store(name,'coupons',piece(p),t=wall,rotation=(180 if name.endswith('-A') else 0,0,0))
        store('CP-SPLICE','coupons',shell(rounded(146,205,55,31,6),plate,2.2),t=2.5,rotation=(0,0,0))
    for i,g in enumerate(slots):
        x,y=g.centroid.coords[0]
        for side,sign in [('L',1),('R',-1)]:guides[ID+'-'+side+'-'+str(i)]=surface(np.array([sign*x]),np.array([y]),front)[0]
def cap(side,sign):
    length=s['cap_length']; rad=s['cap_radius']
    breadth=rad*1.56
    outline=rounded(length/2,0,length,2*breadth,18)
    straps=[capsule((23,k*67-10),(23,k*67+10),3.1) for k in [-1,1]]
    def point(u,v,h):
        a=v/rad
        e=u/length
        x=sign*(s['cap_root']+u)
        z=s['cap_base_z']+s['cap_lift']*(1.25*e-.25*e**2)
        return np.c_[x,(rad+h)*sin(a),z+(rad+h)*cos(a)*(1-.14*e)]
    def fn(u,v):
        edge=np.minimum(length-u,breadth-abs(v))
        rim=5*ramp((19-edge)/7)*(.74+.26*ramp(edge/4))
        groove=1.9*exp(-((u-99)/3.2)**2)*ramp((edge-13)/8)
        base=1.25*sin(pi*u/length)**2
        bump=1.5*ramp((12-np.minimum(*[dist(o.boundary,u,v) for o in straps]))/7)
        return point(u,v,base),point(u,v,base+4.6+rim-groove+bump),np.where(edge<15.6,2.,np.where(abs(u-99)<2.9,4.,1.))
    p=outline.difference(sh.union_all(straps))
    lines=[LineString([(u,-breadth),(u,breadth)]).intersection(p.buffer(-1)) for u in (96,99,102,length-15.5)]
    fn.face_color=lambda u,v:np.where(np.minimum(length-u,breadth-abs(v))<15.5,2,np.where(abs(u-99)<3,4,1))
    m=shell(p,fn,2.5,lines)
    store('SH-'+side,'shoulders',m,side,['WEB-'+side+'-CAP'],'leaf / ivory',4.6,(0,-90*sign,0))
    masters['SH-'+side]=m
    for j,k in enumerate([-1,1]):guides['SH-'+side+'-'+str(j)]=point(np.array([23]),np.array([k*67]),0)[0]
def coupons():
    for i,c in enumerate([.2,.3,.4]):
        p=rounded(0,0,27,24,4).difference(Point(0,0).buffer(4.7+c,quad_segs=12))
        for j in range(i+1):p=p.difference(Point((j-i/2)*5,12).buffer(1.3))
        m=tm.creation.extrude_polygon(p,3.8,engine='triangle')
        store('CP-H'+str(i+2),'coupons',m,joins=['CP-PIN'])
    def peg(u,v):
        return np.c_[u,v,u*0],np.c_[u,v,3.2+3.35*ramp((4.7-np.hypot(u,v))/1.15)],u*0
    store('CP-PIN','coupons',shell(rounded(0,0,22,22),peg,1.2,[Point(0,0).buffer(r,quad_segs=12).boundary for r in [4.7,3.55]]),joins=['CP-H2','CP-H3','CP-H4'],t=3.2)
if __name__=='__main__':
    for front in (True,False):torso(front)
    for k,params in panels.items():badges(k,*params)
    for side,sign in [('L',1),('R',-1)]:cap(side,sign)
    coupons()
    P('.work/model.pkl').write_bytes(pickle.dumps((parts,masters,guides)))
    P('exports/part_manifest.json').write_text(json.dumps(rows,indent=2))
