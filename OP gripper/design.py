from math import *
from pathlib import Path
import json,csv
from collections import Counter
base=Path('../practice intake')
src=(base/'opgrip.fs').read_text(encoding='utf-8-sig')
old=(base/'intake.fs').read_text(encoding='utf-8-sig')
out=src[:src.index('annotation { "Feature Type Name"')].replace('const axisY',next(l for l in old.splitlines() if 'sp::import' in l)+'\n'+next(l for l in old.splitlines() if 'motor::import' in l)+'\nconst axisY').replace('0.55,0.78,0.88,0.58','0.38,0.56,0.68').replace('Fixed HF block','Fixed detail')
out=out.replace('"teeth":false','"teeth":true')
out+="""
function diskPoint(a,r){return vector(cos(a),sin(a))*r;}
function pos3(p,h,v){return (v?vector(p[0],p[1],h):vector(p[0],-h,p[1]))*inch;}
function section(c,i,h,v){return v?flat(c,i,h):sketch(c,i,-h);}
function faceCut(c,i,p,h,v,t,r)
{
    fCylinder(c,i,{"bottomCenter":pos3(p,h,v),"topCenter":pos3(p,h+t,v),"radius":r*inch});
}
function drill(c,i,target,a,b,r)
{
    fCylinder(c,i+"d",{"bottomCenter":a*inch,"topCenter":b*inch,"radius":r*inch});
    opBoolean(c,i+"sub",{"tools":qCreatedBy(i+"d",EntityType.BODY),"targets":qCreatedBy(target+"e",EntityType.BODY),"operationType":BooleanOperationType.SUBTRACTION});
}
function polyHex(s,p,r)
{
    var pts=[];
    for(var j=0;j<6;j+=1)pts=append(pts,p+diskPoint(j*60*degree,r/cos(30*degree)));
    outline(s,"hex",pts);
}
function stock(c,i,p,h,t,v,shaft,od,bore,n)
{
    if(shaft){
        var s=section(c,i,h,v);
        // Limit both AF and across-corners to provide slip fit in rounded hex bearings.
        var a=acos(0.2495/0.2701);
        for(var j=0;j<6;j+=1){
            var b=(30+60*j)*degree;
            skLineSegment(s,"f"~j,{"start":(p+diskPoint(b-a,0.2701))*inch,"end":(p+diskPoint(b+a,0.2701))*inch});
            skArc(s,"r"~j,{"start":(p+diskPoint(b+a,0.2701))*inch,"mid":(p+diskPoint(b+30*degree,0.2701))*inch,"end":(p+diskPoint(b+60*degree-a,0.2701))*inch});
        }
        circleAt(s,"tap",p,0.0795);
        finish(c,i,s,t,n,silver,v?up:axisY);
    }else{
        var s=section(c,i,h,v);
        skPoint(s,"axis",{"position":p*inch});skSolve(s);
        var d={"location":qCreatedBy(i+"s",EntityType.VERTEX),"endBound":BoundingType.BLIND,"depth":t*inch,
        "oppositeDirection":false,"hasOffset":false,"startOffset":false,"symmetric":false,"hasSecondDirection":false,"secondDirectionBound":BoundingType.BLIND,"secondDirectionOppositeDirection":true,"secondDirectionDepth":t*inch,"hasSecondDirectionOffset":false};
"""+old[old.index("    sp::robotSpacer"):old.index("    labelStock(c,i,n);")]+old[old.index("    var body=qBodyType(qCreatedBy(i+\"stock"):old.index("function spacerAt")]+"""
}
function wheelDrive(c,i,p,h,t,v,count,phase,pulley,points,n)
{
    var s=section(c,i,h,v);
    var outer=pulley?0.599:(count+2)/40;
    circleAt(s,"od",p,outer);
    if(count!=16)polyHex(s,p,0.252);
    if(count>=60)
        for(var j=0;j<6;j+=1)circleAt(s,"vent"~j,p+diskPoint(j*60*degree,0.91),0.349);
    finish(c,i,s,t,n,gold,v?up:axisY);
    var tool=i+"cut";
    var sk=section(c,tool,h-0.01,v);
    var profile=[];
    for(var pt in points)profile=append(profile,p+vector(pt[0],pt[1]));
    outline(sk,"tooth",profile);
    finish(c,tool,sk,t+0.02,"tool",gold,v?up:axisY);
    var transforms=[];
    var keys=[];
    for(var j=1;j<count;j+=1){
        transforms=append(transforms,rotationAround(line(pos3(p,h,v),v?up:axisY),j*360*degree/count));
        keys=append(keys,"tooth"~j);
    }
    var q=qCreatedBy(tool+"e",EntityType.BODY);
    opPattern(c,i+"pat",{"entities":q,"transforms":transforms,"instanceNames":keys});
    opBoolean(c,i+"cutSpaces",{"targets":qCreatedBy(i+"e",EntityType.BODY),"tools":qUnion([q,qCreatedBy(i+"pat",EntityType.BODY)]),"operationType":BooleanOperationType.SUBTRACTION});
    if(count==16){
        // Use the vendor spline as a transient broach, with radial fit allowance.
        var inst=newInstantiator(i+"broach");
        var rot=rotationAround(line(vector(0,0,0)*inch,vector(1,0,0)),v?180*degree:90*degree);
        var ref=addInstance(inst,motor::build,{"transform":transform(pos3(p,v?h+t+0.35:h-0.35,v))*rot*transform(1.012*identityMatrix(3),vector(0,0,0)*inch)});
        instantiate(c,inst);
        opBoolean(c,i+"spline",{"targets":qCreatedBy(i+"e",EntityType.BODY),"tools":ref,"operationType":BooleanOperationType.SUBTRACTION});
    }
}
"""
parts=[];bom=Counter();fas=[];z=True;num=0
def add(l):
    global out
    out+='    '+l+'\n'
def key():
    global num
    num+=1
    return 'id+"item'+str(num)+'"'
def start(k,n):
    global out
    if num:out+='});\n'
    out+='annotation { "Feature Type Name" : "'+n+'" }\nexport const '+k+' = defineFeature(function(context is Context,id is Id,definition is map)\nprecondition {}\n{\n'
def val(x):
    if isinstance(x,str):return x
    if isinstance(x,bool):return 'true' if x else 'false'
    if isinstance(x,tuple):return 'vector('+','.join(map(val,x))+')'
    if isinstance(x,list):return '['+','.join(map(val,x))+']'
    return str(round(x,9))
ops=[]
def emit(fn,*a):
    ops.append((fn,a))
    add(fn+'('+','.join(map(val,a))+');')
def name(n,method='Print'):
    bom[method,n]+=1
    return '"'+n+'"'
def coord(p,h,V=None):return (p[0],p[1],h) if (z if V==None else V) else (p[0],-h,p[1])
def place(kind,p,h,side=1,L=None,V=None):
    vertical=z if V==None else V
    ang=(0 if vertical else 90)+(180 if side<0 else 0)
    if kind=='wheel':ang=90
    if kind=='x44':ang=180 if vertical else 90
    fas.append([kind,coord(p,h,vertical),ang,L])
    bom['Library',kind+(' '+str(L) if L else '')]+=1
def bolt(p,h,side,L,V=None):place('screw',p,h,side,L,V)
def stock(p,a,b,od=.68,bore=.55,desc='Axle spacer',shaft=False):
    assert b-a>.001,(p,a,b)
    n=desc+' L'+str(round(b-a,5))
    emit('stock','context',key(),p,a,b-a,z,shaft,od,bore,name(n,'Cut shaft' if shaft else 'Print'))
def washer(p,h,d):place('washer',p,h,d)
def shaft(p,a,b):
    stock(p,a,b,desc='1/2 RH tapped',shaft=True)
    for h,d in [(a,-1),(b,1)]:
        stock(p,h+min(0,d*.125),h+max(0,d*.125),.69,.201,'End cap')
        washer(p,h+d*.125,d)
        bolt(p,h+d*.155,d,.5)
def ring(p,a,b,r,bore,n,col='dark',method='Print',hexhole=False):
    i=key()
    ops.append(('ring',(p,a,b,r,bore,n,col,hexhole,z)))
    add('var s'+str(num)+'=section(context,'+i+','+val(a)+','+val(z)+');')
    s='s'+str(num)
    emit('circleAt',s,'"od"',p,r)
    if hexhole:emit('polyHex',s,p,bore)
    else:emit('circleAt',s,'"id"',p,bore)
    emit('finish','context',i,s,b-a,name(n,method),col,'up' if z else 'axisY')
def drive(p,h,t,N,ang=0,pulley=False):
    def xy(r,a):return (r*cos(a),r*sin(a))
    if pulley:
        pts=[(.625,-.076),(.592,-.073),(.548,-.059),(.533,-.048),(.522,-.03),(.517,-.014)]
        pts+= [(x,-y) for x,y in pts[::-1]]
    else:
        rp=N/40;rb=rp*cos(radians(20));r0=rp-.0625
        def inv(r):
            a=acos(min(rb/r,1));return tan(a)-a
        def side(r):return pi/2/N+.002/rp+inv(r)-inv(rp)
        rs=[max(rb,r0)+(rp+.055-max(rb,r0))*j/9 for j in range(10)]
        if r0<rb:rs.insert(0,r0)
        pts=[xy(r,radians(ang)+pi/N-side(r)) for r in rs[::-1]]+[xy(r,radians(ang)+pi/N+side(r)) for r in rs]
    emit('wheelDrive','context',key(),p,h,t,z,N,ang,pulley,pts,name(str(N)+'T '+('5M' if pulley else '20DP')+(' SplineXS' if N==16 else ' RH')+' W'+str(t)))
def pulley(p,h):
    drive(p,h-.193,.386,20,0,True)
    for d in [-1,1]:
        f=h+.193*d
        ring(p,min(f,f+d*.033),max(f,f+d*.033),.694,.252,'5M guide flange','gold',hexhole=True)
def belt(a,b,h):
    emit('runBelt','context',key(),a,b,h if z else -h,z)
    bom['Buy',str(round(100+2*dist(a,b)*25.4))+'-5M-9']+=1

r=5.75;f=7.75;x=sqrt((175/25.4)**2-(r-1.5)**2);front=x+sqrt((115/25.4)**2-(f-r)**2)
top=(1.5+sqrt((200/25.4)**2-3.25**2),7.25);jack=(1.5,4);motor=(-.5,4);m=(-1.9,1.5)
sg=[-1,1]
def move(p,a,r):return (p[0]+r*cos(radians(a)),p[1]+r*sin(radians(a)))
def plate(poly,holes,h,label,radius=.14,links=[]):
    i=key();s='s'+str(num)
    ops.append(('plate',(i,poly,holes,h,label,radius,links,z)))
    add('var '+s+'=section(context,'+i+','+val(h)+','+val(z)+');')
    emit('outline',s,'"rim"',poly)
    for j,(p,R) in enumerate(holes):emit('circleAt',s,'"h'+str(j)+'"',p,R)
    emit('finish','context',i,s,.25,name(label,'Laser 6061'), 'pc' if z else 'blue','up' if z else 'axisY')
    emit('corners','context',i,radius)
    if links:
        webs.append((i,links,h,z))
    return i
def cut(i,a,b):emit('drill','context',key(),i,a,b,.0795)
def seat(holes,p,h,d,angles):
    holes.append((p,.563))
    place('bearing',p,h,d)
    for a in angles:
        k=move(p,a,.773)
        holes.append((k,.0795))
        stock(k,min(h,h+d*.063),max(h,h+d*.063),.30,.201,'Keeper boss')
        washer(k,h+d*.063,d)
        bolt(k,h+d*.093,d,.3125)
def mount(holes,p,h,d,angles):
    holes.append((p,.379))
    place('x44',p,h)
    for a in angles:
        k=move(p,a,.6875)
        holes.append((k,.102))
        washer(k,h-.25*d,-d)
        bolt(k,h-.28*d,-d,.5)
def through(p,lo,hi,L):
    washer(p,lo,-1);washer(p,hi,1)
    bolt(p,lo-.03,-1,L);place('nut',p,hi+.03,1)
webs=[]
start('carrierOP','01 | Flanged bearing decks and edge threads')
posts=[(u,j*v) for j in sg for u,v in [(-1.15,9.4),(1.45,9.4),(-2.75,2.85),(1.8,1.08)]]
clevx=[-2.5,-1.2,-.1]
cx=[-1.55,0,1.75]
for d in sg:
    holes=[(p,.102) for p in posts]+[((u,j*3.68),.102) for j in sg for u in clevx]
    for j in sg:
        seat(holes,(0,j*1.5),d*.875,d,[90,270])
        seat(holes,(x,j*r),d*.875,d,[90,270])
        seat(holes,(front,j*f),d*.875,d,[0,180])
    if d>0:mount(holes,m,.875,1,[120,180,240])
    else:holes.append((m,.345))
    half=[(-3.25,4.15),(-2,10.25),(2.25,10.25),(2.25,6.2),(x-.25,r+1.1),(front+.35,f+1.1),(front+1.16,f+.5),(front+1.16,f-.5),(front+.45,f-1.1),(x+.35,r-1.1),(2.15,2.25)]
    poly=half+[(u,-v) for u,v in half[::-1]]
    links=[]
    for j in sg:
        A=(0,j*1.5);B=(x,j*r);C=(front,j*f);D=(-2.5,j*3.68);E=(1.45,j*9.4);F=(-1.15,j*9.4);G=(1.8,j*1.08)
        links.extend([(A,B),(B,C),(A,D),(D,E),(D,F),(E,F),(A,E),(A,G),(G,B),(D,(-.1,j*3.68)),((-.1,j*3.68),F)])
    links+=[((0,1.5),(0,-1.5)),(m,(0,1.5)),(m,(-2.75,-2.85))]
    i=plate(poly,holes,d*.75-.125,'Fork '+('upper' if d>0 else 'lower'),.18,links)
    for j in sg:
        for u in cx:
            cut(i,(u,j*10.26,d*.75),(u,j*9.63,d*.75))
            bolt((u,d*.75),j*10.5,j,.75,False)
    for j in sg:
        for u in clevx:bolt((u,j*3.68),d*.875,d,.75)
for p in posts:
    stock(p,-.625,.625,.44,.205,'Deck tie')
    through(p,-.875,.875,2.25)
# Replace round stop with a printed tie between the front screws
z=False
start('archesOP','02 | Fixed arches, bridge and wrist')
bridge=[(-1.48,4.44),(-1.35,2.65),(1.45,2.03)]
for j in sg:
    holes=[((u,d*.75),.102) for u in cx for d in sg]
    seat(holes,top,10.25 if j==1 else -10.5,-1,[30,210])
    if j==1:
        seat(holes,jack,10.25,-1,[90,270])
        mount(holes,motor,10.25,-1,[90,180,270])
        holes.extend((p,.102) for p in bridge)
    poly=[(-2,-1.12),(2.25,-1.12),(2.25,2.64),(top[0]+1,top[1]-.53),(top[0]+1.13,top[1]+.6),(top[0]-.45,top[1]+1.12),(.8,5.55),(-2,5.1)]
    links=[((-1.55,-.75),(1.75,.75)),((-1.55,.75),(1.75,-.75)),((-1.55,.75),jack),((1.75,.75),jack),(jack,top),((-1.55,.75),motor),(motor,jack),((1.75,.75),motor)]
    if j==1:links.extend([(p,jack) for p in bridge]+[(p,motor) for p in bridge])
    plate(poly,holes,j*10.375-.125,'Fixed arch '+('drive' if j==1 else 'idle'),.18,links)
    h=j*3.68
    holes=[]
    seat(holes,(-7.45,0),h+j*.125,j,[0,180])
    poly=[(.35,-.625),(.35,.625),(-3.25,.625),(-7,1.25),(-8.65,.91),(-8.65,-.91),(-7,-1.25),(-3.25,-.625)]
    i=plate(poly,holes,h-.125,'Wrist rail',.112)
    for u in clevx:
        for d in sg:cut(i,(u,-h,d*.635),(u,-h,d*.04))
holes=[(p,.102) for p in bridge]+[(motor,.346)]
seat(holes,jack,11.9,1,[70,250])
plate([(-1.94,2.28),(1.95,1.51),(2.55,4.65),(1.8,5.17),(-1.92,5.04)],holes,11.65,'Bearing bridge',.14,[(p,jack) for p in bridge]+[(bridge[0],bridge[1]),(bridge[1],bridge[2])])
for p in bridge:
    stock(p,10.5,11.65,.4,.205,'Bridge post')
    through(p,10.25,11.9,2)
shaft((-7.45,0),-3.868,3.868)
stock((-7.45,0),-3.555,3.555,.68,.55,'Wrist sleeve')

start('tractionOP','03 | Tapped shafts, roller and spacers')
z=True
for j in sg:
    shaft((0,1.5*j),-.938,.938)
    for k,p in enumerate([(x,j*r),(front,j*f)]):
        shaft(p,-2.15,2.15)
        for d in sg:
            place('wheel',p,d*1.65)
            stock(p,min(d*.938,d*1.15),max(d*.938,d*1.15),.675,.55,'Hub spacer')
        stock(p,.536,.625)
        if k==0:stock(p,-.625,-.536);stock(p,-.084,.084)
        else:stock(p,-.625,.084)
    p=(0,1.5*j)
    stock(p,-.625,-.536);stock(p,-.084,.10);stock(p,.46,.625)
z=False
shaft(jack,10.187,11.963)
shaft(top,-10.563,11.561)
stock(jack,10.5,10.67);stock(jack,11.03,11.109);stock(jack,11.561,11.65)
stock(top,10.5,11.109)
ring(top,-9.95,9.95,.875,.8125,'1.75 x .0625 CF tube L19.90','dark','Cut stock')
ring(top,-9.93,9.93,1,.875,'Silicone 1.75 ID L19.86','dark','Cut stock')
for j in sg:
    ring(top,min(j*9.95,j*9.03),max(j*9.95,j*9.03),.8105,.252,'Bonded hex hub','gold',hexhole=True)
    stock(top,min(j*9.95,j*10.25),max(j*9.95,j*10.25))
for z,p,h,d,lo,hi in [(True,m,.875,-1,.415,.775),(False,motor,10.25,1,.42,.78)]:
    for l,u in [(.21875,lo),(hi,1.47075)]:stock(p,min(h+d*l,h+d*u),max(h+d*l,h+d*u),.475,.326,'Spline spacer')
    end=h+d*1.47075
    washer(p,end,d);bolt(p,end+.03*d,d,.25)
start('gearsOP','04 | Involute gears and SplineXS pinions')
z=True
drive((0,1.5),.10,.36,60)
drive((0,-1.5),.10,.36,60,3)
drive(m,.10,.36,16,11.25)
z=False
drive(jack,10.67,.36,64)
drive(motor,10.67,.36,16,11.25)
start('beltsOP','05 | HTD 5M pulleys and 9 mm belts')
for z,a,b,h in [(False,jack,top,11.335)]+[(True,(0,j*1.5),(x,j*r),-.31) for j in sg]+[(True,(x,j*r),(front,j*f),.31) for j in sg]:
    pulley(a,h);pulley(b,h)
    belt(a,b,h)
out+='});\n'
Path('production.fs').write_text(out,encoding='utf8')
Path('cache/locations.json').write_text(json.dumps(fas))
Path('cache/webs.json').write_text(json.dumps(webs))
with open('parts.csv','w',newline='') as file:
    w=csv.writer(file);w.writerow(['Source','Part (inches)','Qty'])
    for (method,n),count in sorted(bom.items()):w.writerow([method,n,count])
print(len(fas),num,len(out),sum(bom.values()))



