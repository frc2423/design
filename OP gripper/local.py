import sys,os
sys.path[:0]=['../.deps','cache/lib']
import design as D
from math import *
import json,copy
from pathlib import Path
import shapely as sh
from build123d import *
from functools import lru_cache
U=25.4
parts=[]
def add(s,n,color,loc=Location()):
    s=loc*copy.copy(s)
    s.label=n;s.color=Color(color)
    parts.append(s)
def loc(p,h,V):
    return Pos(*[v*U for v in D.coord(p,h,V)])*Rot(0 if V else 90,0,0)
def cyl(r,h,z=0):
    return Solid.make_cylinder(r*U,h*U,Plane(origin=(0,0,z*U)))
def face(poly,holes=[]):
    return Face(Wire.make_polygon([(x*U,y*U,0) for x,y in poly]),holes)
def prism(f,t):
    return Solid.extrude(f,(0,0,t*U))
def hexagon(r):
    return face([(r*cos(j*pi/3)/cos(pi/6),r*sin(j*pi/3)/cos(pi/6)) for j in range(6)])
def wire(r,p=(0,0)):
    return Wire.make_circle(r*U,Plane(origin=(*[a*U for a in p],0)))
def ann(r,b,t):return prism(Face(wire(r),[wire(b)]),t)
def one(s):
    if isinstance(s,ShapeList):assert len(s)==1;return s[0]
    return s
@lru_cache(None)
def lib(k,L):
    file='cache/'+k+'.brep'
    if k in ['wheel','x44'] and Path(file).exists():return import_brep(file)
    if k=='wheel':
        w=import_step('../practice intake/am-3480.step')
        v=Rot(-90,0,0)*Rot(0,0,30)*Pos(-w.bounding_box().center())*w
        export_brep(v,file);return v
    if k=='x44':
        v=Rot(0,0,90)*import_step('../practice intake/WCP-0941.step')
        export_brep(v,file);return v
    # Translate FRCDesignLib analytical surfaces and trims from the cached Onshape B-rep.
    body=json.load(open('cache/'+k+'body.json'))['bodies'][0]
    fs=body['faces']
    def mx(i,j=2):return fs[i]['box']['maxCorner'][j]/.0254
    def mn(i,j=2):return fs[i]['box']['minCorner'][j]/.0254
    def rad(i):return fs[i]['surface']['radius']/.0254
    if k=='washer':return ann(rad(1),rad(0),mx(0))
    if k=='bearing':
        s=cyl(rad(6),-mn(6),mn(6)).fuse(cyl(rad(8),mx(8)))
        for i in [2,12]:s=s.cut(Pos(0,0,U*mn(i))*ann(rad(4),rad(2),mx(i)-mn(i)))
        hole=cyl(rad(13),.5,-.3).intersect(Pos(0,0,-.3*U)*prism(hexagon(mx(16,1)),.5))
        return s.cut(one(hole))
    if k=='screw':
        a=fs[1]['surface'];dz=mx(4)-mn(4)
        cap=Pos(0,0,a['origin'][2]*1000)*Solid.make_sphere(rad(1)*U,angle1=-90)
        cap=one(cap.intersect(cyl(rad(0)+.01,mx(1)-mx(0),mx(0))))
        rod=cyl(rad(5),L-dz,-L+dz).fuse(Solid.make_cone(mx(3,0)*U,rad(5)*U,dz*U,Plane(origin=(0,0,-L*U))))
        return rod.fuse(cyl(rad(0),mx(0)),cap).cut(Pos(0,0,mx(13)*U)*prism(hexagon(mx(9,1)),.15))
    if k=='nut':
        tor=fs[7]['surface'];R=tor['majorRadius']/.0254;rr=tor['minorRadius']/.0254
        H=tor['origin'][2]/.0254
        vertices=[v['point'] for v in body['vertices']]
        a=min(v[2] for v in vertices)/.0254
        b=max(v[2] for v in vertices)/.0254
        s=Solid.make_cone(mx(1,0)*U,mx(0,0)*U,a*U).fuse(cyl(mx(0,0),b-a,a),Solid.make_cone(mx(0,0)*U,(R+rr)*U,(H-b)*U,Plane(origin=(0,0,b*U))))
        s=one(s.intersect(prism(hexagon(mx(9,1)),H)))
        top=cyl(R+rr,rr,H)
        top=top.fillet(rr*U-.0001,[max(top.edges(),key=lambda e:e.center().Z)])
        return s.fuse(top).cut(cyl(rad(4),.35),cyl(rad(2),.04,mn(2)))
for k,L in [('nut',None),('screw',.5),('washer',None),('bearing',None),('wheel',None),('x44',None)]:
    s=lib(k,L);print(k,s.bounding_box(),len(s.solids()),flush=True)
if 'test' in sys.argv:quit()
for k,p,a,L in D.fas:
    add(lib(k,L),{'x44':'WCP-0941 Kraken X44','wheel':'AndyMark am-3480 4in 35A','bearing':'FRCDesignLib flanged 1-2 RH 1.125 OD','screw':'BHCS 10-32 x '+str(L),'washer':'Washer 10 x .4375','nut':'Nyloc 10-32'}[k],{'wheel':'LimeGreen','x44':'DarkSlateGray','screw':'DimGray'}.get(k,'Silver'),Pos(*[v*U for v in p])*Rot(a,0,0))


