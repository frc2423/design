from build123d import *
from math import *


U=25.4
cheek_thickness=.25
tap_radius=.159/2  # #21 drill, 10-32 cutting tap
keeper_length=.3125
engagement=keeper_length-.055-.040
assert .19 < engagement < cheek_thickness
angle=radians(14)
span=5.5
dx=span*cos(angle)/2
shelf=37.375  # Field datum only, inches above carpet
front=shelf+8.125
rear=front-span*sin(angle)
stop=front+8
mid=(front+rear)/2
pitch=5/U
distance=18*pitch

offset=sqrt(distance**2-1.75**2)
jacks=[(s*cos(angle)+offset*sin(angle),mid-s*sin(angle)+offset*cos(angle)) for s in (-1,1)]
rollers=[(-dx,front),(dx,rear)]
mx,mz=jacks[1]
mx+=1.4/sqrt(2)
mz+=1.4/sqrt(2)
parts=[]
def add(name,shape,color="Silver"):
    shape.label=name
    shape.color=Color(color)
    assert shape.is_valid
    parts.append(shape)

def box(x,y,z,a,b,c):
    return Pos(x*U,y*U,z*U)*Box(a*U,b*U,c*U)

def disk(x,y,z,r,w):
    return Pos(x*U,y*U,z*U)*Rot(90,0,0)*Cylinder(r*U,w*U)

def hexbar(x,y,z,w):
    profile=RegularPolygon(.25*U,6,major_radius=False)
    profile=fillet(profile.vertices(),.035*U)
    return Pos(x*U,y*U,z*U)*Rot(90,0,0)*extrude(profile,amount=w*U/2,both=True)

# Inch dimensions. Threaded connections use smooth mating cylinders.
from collections import Counter
import csv
hardware=Counter()

def item(name,shape,color="Silver"):
    hardware[name]+=1
    add(name,shape,color)

def ring(name,x,z,start,end,outer,inner):
    height=abs(end-start)
    center=(start+end)/2
    item(name,disk(x,center,z,outer,height)-disk(x,center,z,inner,height+.02))

def screw(x,y,z,sign,length,minor=.095,vertical=False):
    # y is the underside of the head. sign points toward the head.
    head=disk(0,sign*.095,0,.156, .19)
    socket=RegularPolygon(.078125*U,6,major_radius=False)
    head-=Pos(0,sign*.19*U,0)*Rot(90,0,0)*extrude(socket,amount=.085*U,both=True)
    bolt=head+disk(0,-sign*length/2,0,minor,length)
    if vertical:
        bolt=Rot(90,0,0)*bolt
    item(f"10-32 x {length:g} in socket cap",Pos(x*U,y*U,z*U)*bolt,"DimGray")

def locknut(x,y,z,sign):
    shape=RegularPolygon(.15625*U,6,major_radius=False)
    nut=Pos(x*U,(y+sign*.08)*U,z*U)*Rot(90,0,0)*extrude(shape,amount=.08*U,both=True)
    nut+=disk(x,y+sign*.19,z,.148,.06)
    item("10-32 nylon locknut",nut-disk(x,y+sign*.11,z,.095,.3))

def tapped_shaft(name,x,z,lo,hi):
    length=hi-lo
    center=(lo+hi)/2
    shaft=hexbar(x,center,z,length) & disk(x,center,z,6.86/U,length+.1)
    for y,sign in [(lo,-1),(hi,1)]:
        shaft-=disk(x,y-sign*.25,z,.095,.52)
        ring("Shaft washer .625 OD x .063",x,z,y,y+sign*.063,.3125,.102)
        screw(x,y+sign*.063,z,sign,.5)
    item(f"{name} {length:.4f} in tapped both ends",shaft)

def tube(x,z,name):
    tube_body=box(x,0,z,2,12,1)-box(x,0,z,1.875,13,.875)
    for side in (-1,1):
        plug=box(x,side*5.625,z,1.86,.75,.872)
        plug=fillet(plug.edges().filter_by(Axis.Y),.09*U)
        for d in (-.55,.55):
            plug-=disk(x+d,side*5.72,z,.095,.6)
            screw(x+d,side*(6+cheek_thickness),z,side,.75)
        for d in (-.25,.25):
            hole=Pos((x+d)*U,side*5.625*U,(z+.5)*U)
            tube_body-=hole*Cylinder(.102*U,.2*U)
            plug-=hole*Cylinder(.095*U,1.16*U)
            screw(x+d,side*5.625,z+.5,1,.5,vertical=True)
        item("2x1 tube plug",plug)
    add(name,tube_body)

crossmembers=[(0,stop+.5),(2.55,stop+.5)]
for point,name in zip(crossmembers,["Tip stop","Rear tie"]):
    tube(*point,name)

def rounded(points,radius):
    shape=Polygon(*[(x*U,(shelf+z)*U) for x,z in points],align=None)
    return fillet(shape.vertices(),radius*U)

# Four through-bolts clamp the bridge to the drive cheek across tubular spacers.
posts=[(-1.82,11.1),(.98,11.98),(3.2,10.02),(.45,8.68)]
bridge=rounded([(-2.35,11.43),(-.84,9.74),(.32,8.13),
                (3.65,9.69),(3.65,10.38),(1.12,12.52)],.36)
for x,h in posts:
    z=shelf+h
    bridge-=Pos(x*U,z*U)*Circle(.102*U)
    spacer=disk(x,-7,z,.1875,1.5)-disk(x,-7,z,.1,1.6)
    item("1.5 in standoff .375 OD .200 ID",spacer)
    screw(x,-7.875,z,-1,2.25)
    locknut(x,-6,z,1)

for x,z in jacks:
    bridge-=Pos(x*U,z*U)*Circle(.5625*U)
    # WCP-0785 nominal envelope, flanges face the transmission.
    for face,sign in [(-6.25,1),(-7.75,-1)]:
        center=face+sign*(.313/2-.055)
        bearing=disk(x,center,z,.5625,.313)
        bearing+=disk(x,face-sign*.0275,z,.625,.055)
        item("Jack bearing 13.75 mm flanged",bearing-disk(x,center,z,6.875/U,.4),"DimGray")
assert len(bridge.wires())==7
add("Outboard bearing plate",Pos(0,-7.8125*U,0)*Rot(90,0,0)*extrude(bridge,amount=U/16,both=True),"SlateGray")
ExportDXF().add_shape(Pos(0,-shelf*U)*bridge).write("bearing_plate.dxf")

for side in (-1,1):
    y=side*(6+cheek_thickness/2)
    plate=rounded([(-3.66,7.45),(2.99,5.72),(3.66,6.1),(3.66,17.24),(-1.13,17.24),(-3.66,8.9)],.32)
    openings=[
        [(-2.43,9.58),(-.9,11.14),(.85,12.52),(-.74,15.12)],
        [(-1.47,8.99),(-.9,7.31),(1.51,6.71),(1.39,9.04),(.22,9.66)],
    ]
    if side<0:
        openings=[ [(-1.72,11.75),(.34,12.79),(-.73,15.13)],
                   [(-1.47,8.99),(-.9,7.31),(1.51,6.71),(1.34,8.05),(-.33,8.39)] ]
        for x,h in posts:
            plate-=Pos(x*U,(shelf+h)*U)*Circle(.102*U)
    for points in openings:
        plate-=rounded(points,.21)
    plate-=rounded([(-.25,15.72),(1.58,12.97),(2.99,15.72)],.14)
    plate-=rounded([(1.89,12.62),(3.25,12.46),(3.25,15.19)],.16)
    if side>0:
        plate-=rounded([(1.98,8.03),(3.22,7.84),(3.22,12.05),(2.05,12.14)],.25)
        plate-=rounded([(-1.15,9.86),(1.52,9.73),(1.52,12.37)],.18)
    else:
        plate-=Pos(mx*U,mz*U)*Circle(.377*U)
        for deg in (0,60,120):
            a=radians(deg)
            plate-=Pos((mx+.6875*cos(a))*U,(mz+.6875*sin(a))*U)*Circle(.102*U)
    for x,z in rollers+(jacks if side<0 else []):
        plate-=Pos(x*U,z*U)*Circle(.5625*U)
        if (x,z) in jacks:
            continue
        bearing=disk(x,side*6.1015,z,.5625,.313)+disk(x,side*5.9725,z,.625,.055)
        item("Roller bearing 13.75 mm flanged",bearing-disk(x,y,z,6.875/U,.55),"DimGray")
        for dx_hole in (-.76,.76):
            px=x+dx_hole
            plate-=Pos(px*U,z*U)*Circle(tap_radius*U)
            ring("Retainer stand-off .055",px,z,side*6,side*5.945,.125,.1)
            ring("Retainer washer .438 OD x .040",px,z,side*5.945,side*5.905,.219,.102)
            screw(px,side*5.905,z,-side,keeper_length,tap_radius)
    for x,z in crossmembers:
        for d in (-.55,.55):
            plate-=Pos((x+d)*U,z*U)*Circle(.102*U)
    assert len(plate.faces())==1
    assert len(plate.wires())==(25 if side<0 else 17)
    print(side,plate.area*U/8,len(plate.wires()))
    add("Laser cut cheek",Pos(0,y*U,0)*Rot(90,0,0)*extrude(plate,amount=cheek_thickness*U/2,both=True),"SlateGray")
    ExportDXF().add_shape(Pos(0,-shelf*U)*plate).write(f"cheek_{side}.dxf")

wheel=import_step("am-3480.step")
wheel=Rot(90,0,0)*Rot(0,0,30)*Pos(-wheel.bounding_box().center())*wheel
for i,(x,z) in enumerate(rollers):
    tapped_shaft("Roller",x,z,-7.425,6.258)
    ring("Roller drive spacer .700 OD .560 ID x .627",x,z,-6.885,-6.258,.35,.28)
    for y in (-3,-1.5,0,1.5,3):
        for body,color in zip(wheel.solids(),("LimeGreen","DimGray")):
            add("AndyMark am-3480",Pos(x*U,y*U,z*U)*body,color)
    for y in (-4.7225,-2.25,-.75,.75,2.25,4.7225):
        length=2.445 if abs(y)>3 else .5
        item(f"Wheel spacer .780 OD .600 ID x {length:g}",disk(x,y,z,.39,length)-disk(x,y,z,.3,length+.1),"Silver")
    j,k=jacks[i]
    tapped_shaft("Jackshaft",j,k,-8.008,-5.992)
    for start,end in [(-7.695,-7.425),(-6.885,-6.745),(-6.345,-6.305)]:
        ring(f"Jack spacer {end-start:.3f}",j,k,start,end,.34,.28)
    for a,b in ((x,z),(j,k)):
        pulley=disk(a,-7.155,b,28*pitch/(2*pi)-.025,.42)
        for y in (-7.395,-6.915):
            pulley+=disk(a,y,b,.94,.06)
        add("Printed 28T pulley envelope",pulley-hexbar(a,-7.155,b,.65),"DarkOrange")
    theta=degrees(atan2(k-z,j-x))
    r=28*pitch/(2*pi)
    belt=SlotCenterToCenter(distance*U,2*r*U)-SlotCenterToCenter(distance*U,2*(r-.022)*U)
    add("64T 5mm belt",Pos((x+j)*U/2,-7.155*U,(z+k)*U/2)*Rot(90,0,0)*Rot(0,0,theta)*extrude(belt,amount=.18*U,both=True),"Black")

for x,z,n in [(*jacks[0],40),(*jacks[1],40),(mx,mz,16)]:
    gear=disk(x,-6.545,z,n/40-.057,.4)
    phase = 11.25 if n==16 else (4.5 if x==jacks[0][0] else 0)
    for t in range(n):
        profile=Polygon(*[(a*U,b*U) for a,b in [(-.038,-.067),(.038,-.067),(.029,0),(.009,.05),(-.009,.05),(-.029,0)]],align=None)
        tooth=Pos(x*U,-6.545*U,(z+n/40)*U)*Rot(90,0,0)*extrude(profile,amount=.2*U,both=True)
        gear+=tooth.rotate(Axis((x*U,0,z*U),(0,1,0)),360*t/n+phase)
    bore=hexbar(x,-6.545,z,.6) if n==40 else disk(x,-6.545,z,4.1/U,.6)
    add(f"{n}T 20DP gear envelope",gear-bore,"SteelBlue")
motor=import_step("WCP-0941.step")
stand=.0625
adapter=disk(mx,-6+stand/2,mz,.82,stand)-disk(mx,-6+stand/2,mz,.38,.3)
for deg in (0,60,120):
    a=radians(deg)
    adapter-=disk(mx+.6875*cos(a),-5.9,mz+.6875*sin(a),.102,.4)
    screw(mx+.6875*cos(a),-6.25,mz+.6875*sin(a),-1,.5,.078)
item("Motor spacer .0625",adapter)
tip=-6+stand-37.35705/U
shoulder=-6+stand-5.55625/U
ring("Pinion inboard spacer",mx,mz,-6.345,shoulder,.245,.161)
ring(f"Spline spacer .490 OD .330 ID x {-6.745-tip:.4f}",mx,mz,tip,-6.745,.245,.165)
ring("Shaft washer .625 OD x .063",mx,mz,tip,tip-.063,.3125,.102)
screw(mx,tip-.063,mz,-1,.375,.078)
spacer_profile=Circle(.82*U)-Circle(.38*U)
for deg in (0,60,120):
    a=radians(deg)
    spacer_profile-=Pos(.6875*U*cos(a),.6875*U*sin(a))*Circle(.102*U)
ExportDXF().add_shape(spacer_profile).write("motor_spacer.dxf")
for body in motor.solids():
    add("Kraken X44 WCP-0941",Pos(mx*U,(-6+stand)*U,mz*U)*Rot(90,0,0)*body,"Black")
assert isclose(dist((mx,mz),jacks[1]),1.4)
assert abs(mx-dx)<.05 and mz-rear>3
assert isclose(dist(*rollers),span) and isclose(dist(*jacks),2)
assert all(isclose(dist(a,b),distance) for a,b in zip(rollers,jacks))
assert isclose(stop-front-2,6)
print(len(parts),rollers,jacks)
assert sum(qty for name,qty in hardware.items() if "socket cap" in name)==40
assert hardware["10-32 nylon locknut"]==4
assert hardware["Shaft washer .625 OD x .063"]==9
# Read the manufactured spacer sizes back from the solid geometry.
spacer_rows=Counter()
for part in parts:
    label=part.label
    if not any(key in label.lower() for key in ("spacer","stand-off","standoff")):
        continue
    size=part.bounding_box().size
    bore=max(face.radius for face in part.faces() if face.geom_type==GeomType.CYLINDER and face.radius<size.X/2-.01)
    spacer_rows[(label,round(size.X/U,4),round(2*bore/U,4),round(size.Y/U,5))]+=1
assert sum(spacer_rows.values())==35
assert isclose(2*2.445+5+4*.5,2*5.945)
assert isclose(.04+.4+.14+.54+.27,7.695-6.305)
assert isclose(shoulder-tip,(shoulder+6.345)+.4+(-6.745-tip))
with open("spacers.csv","w",newline="") as stream:
    writer=csv.writer(stream)
    writer.writerow(["Location","OD in","ID in","Length in","Qty"])
    for row,count in sorted(spacer_rows.items()):
        writer.writerow([*row,count])
with open("hardware.csv","w",newline="") as stream:
    writer=csv.writer(stream)
    writer.writerow(["Hardware","Quantity"])
    writer.writerows(sorted(hardware.items()))
export_step(Compound(children=parts),"Intake-hardware.step")
