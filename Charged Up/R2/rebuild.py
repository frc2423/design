"""Rebuild deployed R2 from SolidCraft primitive records and the team STEP library."""
from pathlib import Path
from build123d import *
from math import sin,cos,radians,sqrt
import json
home=Path(__file__).resolve().parent
lib=home/'Vendors'
b={}
def value(x):
    if isinstance(x,str):
        if x=='-Wrist' or x.startswith('Stroke'): return 0
        return float(x.split()[0])
    return x
for op,p in json.loads((home/'geometry.json').read_text()):
    if op=='move':
        v=Vector(*map(value,p.get('translate',[0,0,0])))
        a=value(p.get('angle',0))
        for name in p['bodies']:
            if a: b[name]=b[name].rotate(Axis(p.get('origin',[0,0,0]),p['axis']),a)
            b[name]=b[name].translate(v)
        continue
    if op=='box':
        d=Vector(p['length'],p['width'],p['height'])
        obj=Solid.make_box(*d).translate(Vector(*map(value,p['center']))-d*0.5)
    else:
        obj=Solid.make_cylinder(p['diameter']/2,p['height'],Plane(origin=p['base'],z_dir=p['axis']))
    if p['operation']=='new': b[p['name']]=obj
    else:
        key=p['targets'][0]
        b[key]=b[key].cut(obj)
U=25.4
X=56.2-44*cos(radians(41))
Z=26.65
dx=2.75*cos(radians(14))
dz=5.5*sin(radians(14))
j=X-dx+1.75*dx/2.75-sqrt(10000/U/U-1.75**2)*dz/5.5
k=Z-dz+1.75*dz/5.5+sqrt(10000/U/U-1.75**2)*dx/2.75
print('Base',len(b),flush=True)
target=json.loads((home/'Neutral-bounds.json').read_text())
for key,obj in b.items():
    bb=obj.bounding_box()
    assert max(abs(i-j) for i,j in zip(target[key],[*bb.min,*bb.max]))<.005,key
wheel=import_step(lib/'am-3480.step')
wheel=wheel.translate(-wheel.bounding_box().center()).rotate(Axis.X,90)
for d in [-1,1]:
    for i in range(6):
        b[f'am-3480 {d} {i}']=wheel.translate(((X+d*dx)*U,(i-2.5)*1.5*U,(Z if d>0 else Z-dz)*U))
b['WCP-0941']=import_step(lib/'WCP-0941.step').rotate(Axis.X,90).translate((j*U,-5.9375*U,(k+1.4)*U))
for name,obj in b.items():
    obj.label=name
    obj.color=Color('#17b6aa' if name.startswith('am-') else '#1e4e9a' if 'bumper' in name else '#f26935' if 'arm' in name or 'web' in name else '#efae30' if 'Carriage' in name or 'pulley' in name else '#1d303c' if 'REF' in name or 'tread' in name or 'WCP' in name else '#9baebf')
assembly=Compound(children=list(b.values()))
print('Export',len(assembly.solids()),assembly.bounding_box(),flush=True)
export_step(assembly,home/'R2-Detail.step')
bb={k:v.bounding_box() for k,v in b.items()}
collisions=[]
tests=0
for n,obj in b.items():
    if not n.startswith(('am-','WCP')): continue
    for m,t in b.items():
        if m==n:continue
        if any(min(a,b1)-max(c,d)<.001 for a,b1,c,d in zip(bb[n].max,bb[m].max,bb[n].min,bb[m].min)):continue
        tests+=1
        overlap=obj.intersect(t)
        vol=sum(x.volume for x in overlap.solids()) if overlap else 0
        if vol>0.01:collisions.append((n,m,vol))
print('Vendor pairs',tests,collisions,flush=True)
