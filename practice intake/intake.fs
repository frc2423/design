FeatureScript 3149;
import(path : "onshape/std/geometry.fs", version : "3149.0");
wheel::import(path : "8293a9c30ec90f3f3078fde2/f080f573743e308adfbe756d/8e274a735cb1225bea5338ee", version : "06cf4ddcbe6f902d82d5a77e");
motor::import(path : "15710549e439233462c28b22/d30a4e26d86f871b72651e91/a34a21b2bfa0e199c0b98c91", version : "6adf3538bca1b04a38578014");
sds::import(path : "b0e317da377b0565c96fc265/4a7c76d786b648b09dc8e6ce/0e4d5b4deb977946a961895c", version : "8f16e3724ac11e37d0e0d0a4");
// Julia V182, BeltChainGen V26, Robot Spacer 0.4.0 and Robot Shaft 3.0.1
fx::import(path : "95c00401c440b44ad8799ef5/8c57684b10a0dd810f1a0877/be51a7d601bee5eb80c431ad", version : "5a5e2e69209d5792e6d77f2c");
tube::import(path : "95c00401c440b44ad8799ef5/8c57684b10a0dd810f1a0877/7f62400703032fab9a7a3320", version : "fd1a825a7ff078f0d72ff512");
bc::import(path : "53c0b14cad92676c14e04e97/d57e760b97ca87ae9c9ce864/59c07f39dcb84652c3dbbf0f", version : "e2bb9074be8398af15f2f083");
sp::import(path : "9cffa92db8b62219498f89af/8c3369ace5712d869fafa540/50410223cd7c6fe15bb37171", version : "3c694f938272efc2e218a083");
sh::import(path : "9cffa92db8b62219498f89af/8c3369ace5712d869fafa540/2e6e4b559832eeff8391e933", version : "01695527b6eb547bd9106d60");
const axisY = vector(0,-1,0);
const blue = color(0.14,0.30,0.46);
const silver = color(0.72,0.77,0.81);
const dark = color(0.18,0.21,0.24);
const gold = color(0.94,0.54,0.13);
function xyz(p,y) {return vector(p[0],y,p[1])*inch;}
function sketch(c,i,y)
{
    return newSketchOnPlane(c,i+"s",{"sketchPlane":plane(vector(0,y,0)*inch,axisY,vector(1,0,0))});
}
function circleAt(s,k,p,r)
{
    skCircle(s,k,{"center":p*inch,"radius":r*inch});
}
function finish(c,i,s,t,n,col)
{
    skSolve(s);
    opExtrude(c,i+"e",{"entities":qSketchRegion(i+"s",true),"direction":axisY,"endBound":BoundingType.BLIND,"endDepth":t*inch});
    var q=qCreatedBy(i+"e",EntityType.BODY);
    setProperty(c,{"entities":q,"propertyType":PropertyType.NAME,"value":n});
    setProperty(c,{"entities":q,"propertyType":PropertyType.APPEARANCE,"value":col});
    opDeleteBodies(c,i+"clean",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}
function ring(c,i,p,y,t,r,b,n,col)
{
    var s=sketch(c,i,y);
    circleAt(s,"a",p,r);
    if(b>0) circleAt(s,"b",p,b);
    finish(c,i,s,t,n,col);
}
function outline(s,k,pts)
{
    for(var j=0;j<size(pts);j+=1)
        skLineSegment(s,k~"l"~j,{"start":pts[j]*inch,"end":pts[(j+1)%size(pts)]*inch});
}
function corners(c,i,r)
{
    var face=qCapEntity(i+"e",CapType.END,EntityType.FACE);
    fx::myFeature(c,i+"allEdges",{"origin":face,"radius":r*inch,"exclusions":qNothing()});
}
annotation { "Feature Type Name" : "Shelf intake layout" }
export const intakeLayout = defineFeature(function(context is Context, id is Id, definition is map)
precondition
{
    annotation { "Name" : "Roller spacing" }
    isLength(definition.spacing, { (inch) : [5.4, 5.5, 5.6] } as LengthBoundSpec);
    annotation { "Name" : "Rise angle" }
    isAngle(definition.rise, { (degree) : [13,14,15] } as AngleBoundSpec);
    annotation { "Name" : "Front center over shelf" }
    isLength(definition.height, { (inch) : [7,8.125,10] } as LengthBoundSpec);
    annotation { "Name" : "Clearance over tread" }
    isLength(definition.clearance, { (inch) : [5.8,6,7] } as LengthBoundSpec);
}
{
    var a=definition.rise;
    var d=definition.spacing/inch;
    var e=vector(cos(a),sin(a));
    var f=vector(0.5*d*e[0],37.375+definition.height/inch);
    var r=f-d*e;
    var off=(d-2)/2;
    var span=100/25.4;
    var j=r+off*e+sqrt(span*span-off*off)*vector(-e[1],e[0]);
    var h=j+2*e;
    var m=j+vector(0,1.4);
    var stop=vector(0,f[1]+2+definition.clearance/inch+0.5);
    var brace=vector(r[0]-1,stop[1]-2);
    setVariable(context,"intake",{"r":r,"f":f,"j":j,"h":h,"m":m,"stop":stop,"brace":brace});
    var s=sketch(context,id,0);
    circleAt(s,"front",f,2);
    circleAt(s,"rear",r,2);
    circleAt(s,"gear1",j,1);
    circleAt(s,"gear2",h,1);
    circleAt(s,"pinion",m,0.4);
    skLineSegment(s,"travel",{"start":vector(0,37.375)*inch,"end":(stop-vector(0,0.5))*inch,"construction":true});
    skSolve(s);
});
annotation { "Feature Type Name" : "FRCDesignLib | AndyMark and Kraken X44" }
export const rollers = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    var inst=newInstantiator(id+"wheels");
    var rot=rotationAround(line(vector(0,0,0)*inch,vector(1,0,0)),90*degree);
    for(var p in [g.r,g.f])
        for(var y in [-4.5,-2.7,-0.9,0.9,2.7,4.5])
            addInstance(inst,wheel::build,{"transform":transform(xyz(p,y))});
    instantiate(context,inst);
    var drive=newInstantiator(id+"motor");
    addInstance(drive,motor::build,{"transform":transform(xyz(g.m,-5.9375))*rot});
    instantiate(context,drive);
});
function posts(g)
{
    return [g.j+vector(-1.4,-0.19),g.j+vector(0.95,-1.19),g.h+vector(1.5,0.78),g.h+vector(-0.43,1.63)];
}
function mounts(g)
{
    var pts=[];
    for(var p in [g.stop,g.brace])
        for(var x in [-0.5,0.5]) pts=append(pts,p+vector(x,0));
    return pts;
}
function polar(a){return vector(cos(a),sin(a));}
function keepers(p)
{
    return [p+vector(-0.79,0),p+vector(0.79,0)];
}
annotation { "Feature Type Name" : "02 | Side plates and gearbox bridge" }
export const intakeFrame = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    var r=g.r;
    var f=g.f;
    var pp=posts(g);
    for(var side in [-1,1])
    {
        var i=id+("side"~side);
        var s=sketch(context,i,side<0?-6:6.25);
        outline(s,"outer",[r+vector(-1.14,-1.12),f+vector(1.14,-1.12),f+vector(1.14,0.85),
            g.stop+vector(1.16,0.73),g.stop+vector(-1.16,0.73),g.brace+vector(-1.14,0.68),
            g.brace+vector(-1.14,-0.71),r+vector(-1.14,2.2)]);
        if(side<0)
        {
            circleAt(s,"pilot",g.m,0.38);
            for(var z=0;z<3;z+=1)circleAt(s,"bolt"~z,g.m+0.6875*polar((z*60+180)*degree),0.102);
            for(var z=0;z<4;z+=1)circleAt(s,"tie"~z,pp[z],0.102);
            circleAt(s,"jackA",g.j,0.5625);
            circleAt(s,"jackB",g.h,0.5625);
        }
        var mp=mounts(g);
        for(var z=0;z<4;z+=1)circleAt(s,"mount"~z,mp[z],0.102);
        var idx=0;
        for(var p in [r,f])
        {
            circleAt(s,"seat"~idx,p,0.5625);
            for(var k in keepers(p))
            {
                circleAt(s,"tap"~idx,k,0.0795);
                idx+=1;
            }
        }
        finish(context,i,s,0.25,side<0?"Drive cheek | 1/4 Al":"Idle cheek | 1/4 Al",blue);
        corners(context,i,0.48);
    }
    var b=id+"bridge";
    var t=sketch(context,b,-7.75);
    outline(t,"bridge",[pp[0]+vector(-0.45,-0.43),pp[1]+vector(0,-0.46),g.h+vector(0.58,-0.8),pp[2]+vector(0.49,-0.2),pp[2]+vector(0.24,0.49),pp[3]+vector(-0.18,0.51),pp[0]+vector(-0.49,0.56)]);
    for(var z=0;z<4;z+=1)circleAt(t,"post"~z,pp[z],0.102);
    circleAt(t,"a",g.j,0.5625);
    circleAt(t,"b",g.h,0.5625);
    finish(context,b,t,0.125,"Outboard bearing support | 1/8 Al",blue);
    corners(context,b,0.30);
    for(var z=0;z<2;z+=1)
    {
        var p=[g.stop,g.brace][z];
        var i=id+("rail"~z);
        var s=sketch(context,i,6);
        var v=vector(1,0.5);
        skRectangle(s,"wall0",{"firstCorner":(p-v)*inch,"secondCorner":(p+v)*inch});
        var name=z==0?"Hard stop | 2 x 1 x 1/16":"Rear tie | 2 x 1 x 1/16";
        finish(context,i,s,12,name,silver);
        tube::myFeature(context,i+"convert",{"body":qCreatedBy(i+"e",EntityType.BODY),"wall":0.0625*inch,"do_holes":false,"directionHint":qNothing(),"excRegions":qNothing(),"is_custom_name":true,"custom_name":name,"is_metric_name":false});
    }
});

function hexShape(s,k,p,r)
{
    var pts=[];
    for(var z=0;z<6;z+=1)pts=append(pts,(p+r*polar((z*60+180)*degree))*inch);
    skPolyline(s,k,{"points":append(pts,pts[0])});
}
function drivePart(c,i,p,y,t,r,b,n,col)
{
    var s=sketch(c,i,y);
    circleAt(s,"rim",p,r);
    hexShape(s,"hex",p,b);
    finish(c,i,s,t,n,col);
}
function band(c,i,a,b)
{
    var s=sketch(c,i,-7.105);
    var pitchRadius=20*5/(2*PI*25.4);
    circleAt(s,"a",a,pitchRadius);
    circleAt(s,"b",b,pitchRadius);
    skSolve(s);
    var guides=[];
    for(var k in ["a","b"])
        guides=append(guides,{"c":sketchEntityQuery(i+"s",EntityType.EDGE,k),"i":true,"t":true});
    bc::BeltChainGen(c,i+"belt",{"gen":bc::genType.BELT,"pitch":bc::beltType.HTD5,"d":false,"width":9*millimeter,"teeth":true,"startingOffset":false,"guides":guides,"m":false,"disableBeltValidation":false});
    opDeleteBodies(c,i+"clear",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}
function gearBlank(c,i,p,count,phase)
{
    var s=sketch(c,i,-6.46);
    var pts=[];
    var pitch=count/40;
    for(var z=0;z<count;z+=1)
    {
        for(var pt in [vector(-0.31,-0.062),vector(-0.215,0),vector(-0.105,0.046),vector(0.105,0.046),vector(0.215,0),vector(0.31,-0.062)])
            pts=append(pts,(p+(pitch+pt[1])*polar(phase+(z+pt[0])*360*degree/count))*inch);
    }
    skPolyline(s,"teeth",{"points":append(pts,pts[0])});
    if(count==40)
        hexShape(s,"hex",p,0.29);
    else circleAt(s,"spline",p,0.162);
    finish(c,i,s,0.25,"20 DP gear | "~count~"T envelope",silver);
}
annotation { "Feature Type Name" : "03 | Counter-rotating drive" }
export const intakeDrive = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    gearBlank(context,id+"rear",g.j,40,0*degree);
    gearBlank(context,id+"front",g.h,40,2*atan2(g.h[1]-g.j[1],g.h[0]-g.j[0])+4.5*degree);
    gearBlank(context,id+"pinion",g.m,16,11.25*degree);
    band(context,id+"a",g.r,g.j);
    band(context,id+"b",g.f,g.h);
    var z=0;
    for(var p in [g.r,g.f,g.j,g.h])
    {
        var i=id+("pulley"~z);
        drivePart(context,i+"barrel",p,-6.885,0.44,0.519,0.29,"20T HTD 5M | printed core envelope",gold);
        drivePart(context,i+"inside",p,-6.83,0.055,0.72,0.29,"Pulley flange",gold);
        drivePart(context,i+"outside",p,-7.325,0.055,0.72,0.29,"Pulley flange",gold);
        z+=1;
    }
});
function boltAt(c,i,p,y,dir,len)
{
    ring(c,i+"head",p,y+max(0,dir*0.18),0.18,0.155,0,"10-32 SHCS head",dark);
    ring(c,i+"body",p,y+max(0,-dir*len),len,0.078,0,"10-32 screw | "~len~" in",silver);
}
function axialDefinition(c,i,p,y,t)
{
    var s=sketch(c,i,y);
    skPoint(s,"axis",{"position":p*inch});
    skSolve(s);
    return {"location":qCreatedBy(i+"s",EntityType.VERTEX),"endBound":BoundingType.BLIND,"depth":t*inch,
        "oppositeDirection":false,"hasOffset":false,"startOffset":false,"symmetric":false,"hasSecondDirection":false,"secondDirectionBound":BoundingType.BLIND,"secondDirectionOppositeDirection":true,"secondDirectionDepth":t*inch,"hasSecondDirectionOffset":false};
}
function labelStock(c,i,n)
{
    var body=qBodyType(qCreatedBy(i+"stock",EntityType.BODY),BodyType.SOLID);
    if(size(evaluateQuery(c,body))!=1)throw regenError("Check axial stock");
    setProperty(c,{"entities":body,"propertyType":PropertyType.NAME,"value":n});
    setProperty(c,{"entities":body,"propertyType":PropertyType.APPEARANCE,"value":silver});
    opDeleteBodies(c,i+"clean",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}
function spacerAt(c,i,p,y,t,od,bore,n)
{
    var d=axialDefinition(c,i,p,y,t);
    sp::robotSpacer(c,i+"stock",mergeMaps(d,{"endBound":SMExtrudeBoundingType.BLIND,"secondDirectionBound":SMExtrudeBoundingType.BLIND,"clearanceHolePath":{"size":"#10","fit":"Close"} as LookupTablePath,"spacerType":sp::SpacerType.ROUND,"holeDiameter":bore*inch,"customWall":true,
        "wallType":sp::WallType.OUTER_DIAMETER,"outerDiameter":od*inch,"unitSystem":sp::UnitSystem.IMPERIAL,
        "addProfileOffset":false,"snapOn":false}));
    labelStock(c,i,n);
}
function sleeve(c,i,p,y,t)
{
    spacerAt(c,i,p,y,t,0.74,0.544,"Spacer | "~round(t*10000)/10000~" in");
}
function roundHex(c,i,p,hi,lo)
{
    var d=axialDefinition(c,i,p,hi,hi-lo);
    sh::robotShaft(c,i+"stock",mergeMaps(d,{"endBound":sh::StockBoundingType.BLIND,"secondDirectionBound":sh::StockBoundingType.BLIND,"program":sh::Program.FRC,"shaftSource":sh::ShaftSource.CUSTOM,
        "shaftType":sh::ShaftType.HEX,"hexType":sh::HexType.ROUNDED_HEX,"hexSize":sh::HexSize._1_2_IN,
        "presetShaft":false,"factoryEnd":false,"factoryGrooved":false,"flipEnds":false,"mirrorShaft":false,
        "modifyFirstEnd":false,"modifySecondEnd":false,"symmetricEnds":false}));
    fCylinder(c,i+"tap",{"bottomCenter":xyz(p,lo-0.01),"topCenter":xyz(p,hi+0.01),"radius":0.0795*inch});
    opBoolean(c,i+"drill",{"tools":qCreatedBy(i+"tap",EntityType.BODY),"targets":qBodyType(qCreatedBy(i+"stock",EntityType.BODY),BodyType.SOLID),"operationType":BooleanOperationType.SUBTRACTION});
    labelStock(c,i,"Rounded hex | 1/2 AF | "~round((hi-lo)*1000)/1000~" in");
}
annotation { "Feature Type Name" : "04 | Shafts, bearings and axial stacks" }
export const intakeShafts = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    var z=0;
    for(var p in [g.r,g.f,g.j,g.h])
    {
        var i=id+("shaft"~z);
        var roller=z<2;
        var hi=roller?6.258:-5.992;
        var lo=roller?-7.425:-8.008;
        roundHex(context,i+"stock",p,hi,lo);
        for(var dir in [-1,1])
        {
            var k=i+(dir>0?"hi":"lo");
            var endY=dir>0?hi:lo;
            var y=roller?(dir>0?6.258:-6): (dir>0?-5.992:-7.75);
            ring(context,k+"race",p,y,0.258,0.5625,6.875/25.4,"13.75 mm bearing",dark);
            ring(context,k+"flange",p,dir>0?y-0.258:y+0.055,0.055,0.625,6.875/25.4,"Bearing flange",dark);
            ring(context,k+"washer",p,endY+(dir>0?0.063:0),0.063,0.3125,0.102,"Shaft washer",silver);
            boltAt(context,k+"bolt",p,endY+dir*0.063,dir,0.375);
        }
        if(roller)
        {
            for(var a=0;a<5;a+=1)sleeve(context,i+("gap"~a),p,4-a*1.8,0.8);
            sleeve(context,i+"left",p,-5,0.945);
            sleeve(context,i+"right",p,5.945,0.945);
            sleeve(context,i+"before",p,-6.258,0.572);
            sleeve(context,i+"after",p,-7.38,0.045);
        }
        else
        {
            sleeve(context,i+"in",p,-6.305,0.155);
            sleeve(context,i+"mid",p,-6.71,0.12);
            sleeve(context,i+"out",p,-7.38,0.315);
        }
        z+=1;
    }
});
annotation { "Feature Type Name" : "05 | Plate joints and tapped keepers" }
export const intakeJoints = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    var idx=0;
    for(var p in posts(g))
    {
        var i=id+("post"~idx);
        spacerAt(context,i+"tube",p,-6.25,1.5,0.375,0.204,"Bridge standoff | 1.5 in");
        boltAt(context,i+"bolt",p,-7.875,-1,2.25);
        var s=sketch(context,i+"nut",-5.77);
        hexShape(s,"outline",p,0.2165);
        circleAt(s,"thread",p,0.08);
        finish(context,i+"nut",s,0.23,"10-32 locknut",silver);
        idx+=1;
    }
    for(var side in [-1,1])
    {
        for(var p in [g.r,g.f])
            for(var k in keepers(p))
            {
                var i=id+("keeper"~idx);
                spacerAt(context,i+"pad",k,side<0?-5.945:6,0.055,0.28,0.196,"Keeper spacer");
                ring(context,i+"tab",k,side<0?-5.895:5.945,0.05,0.235,0.098,"Bearing retainer",silver);
                boltAt(context,i+"screw",k,side*5.895,-side,0.3125);
                idx+=1;
            }
        for(var p in mounts(g))
        {
            boltAt(context,id+("railbolt"~idx),p,side*6.25,side,0.75);
            idx+=1;
        }
        for(var p in [g.stop,g.brace])
        {
            var i=id+("plug"~idx);
            var plugs=newInstantiator(i+"sds");
            var turn=rotationAround(line(vector(0,0,0)*inch,vector(1,0,0)),side*90*degree);
            addInstance(plugs,sds::build,{"transform":transform(xyz(p,side*6))*turn});
            instantiate(context,plugs);
            var start=xyz(p+vector(0,0.5),side*5.75);
            var down=vector(0,0,-1)*inch;
            fCylinder(context,i+"drill",{"bottomCenter":start-down*0.01,"topCenter":start+down*0.064,"radius":0.1*inch});
            opBoolean(context,i+"cut",{"tools":qCreatedBy(i+"drill",EntityType.BODY),"targets":qSubtraction(qBodyType(qEverything(EntityType.BODY),BodyType.SOLID),qCreatedBy(i+"drill",EntityType.BODY)),"operationType":BooleanOperationType.SUBTRACTION});
            fCylinder(context,i+"anchor",{"bottomCenter":start,"topCenter":start+down*0.5,"radius":0.078*inch});
            fCylinder(context,i+"cap",{"bottomCenter":start,"topCenter":start-down*0.18,"radius":0.155*inch});
            setProperty(context,{"entities":qUnion([qCreatedBy(i+"anchor",EntityType.BODY),qCreatedBy(i+"cap",EntityType.BODY)]),"propertyType":PropertyType.NAME,"value":"Plug anchor | 10-32"});
            idx+=1;
        }
    }
    spacerAt(context,id+"adapter",g.m,-5.9375,0.0625,1.64,0.76,"Motor pilot spacer");
    for(var z=0;z<3;z+=1)
    {
        var p=g.m+0.6875*polar((z*60+180)*degree);
        var i=id+("mount"~z);
        fCylinder(context,i+"tool",{"bottomCenter":xyz(p,-6.01),"topCenter":xyz(p,-5.92),"radius":0.102*inch});
        opBoolean(context,i+"cut",{"tools":qCreatedBy(i+"tool",EntityType.BODY),"targets":qBodyType(qCreatedBy(id+"adapter"+"stock",EntityType.BODY),BodyType.SOLID),"operationType":BooleanOperationType.SUBTRACTION});
        boltAt(context,i,p,-6.25,-1,0.5);
    }
    var tip=-5.9375-37.35705/25.4;
    spacerAt(context,id+"back",g.m,-6.15625,0.30375,0.49,0.324,"Pinion shoulder spacer");
    spacerAt(context,id+"front",g.m,-6.71,-6.71-tip,0.49,0.33,"Pinion end spacer");
    ring(context,id+"washer",g.m,tip,0.063,0.3125,0.102,"Motor shaft washer",silver);
    boltAt(context,id+"retainer",g.m,tip-0.063,-1,0.375);
});




annotation { "Feature Type Name" : "Cheek rib centerlines" }
export const cheekRibs = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"intake");
    var mp=mounts(g);
    var pp=posts(g);
    for(var side in [-1,1])
    {
        var i=id+(side<0?"drive":"idle");
        var s=sketch(context,i,side*6.25);
        var links=[[g.r,g.f],[mp[0],mp[1]],[mp[2],mp[3]],[mp[1],mp[3]],[mp[0],mp[2]]];
        if(side<0)
            links=concatenateArrays([links,[[g.r,g.j],[g.f,g.h],[g.j,g.h],[g.j,pp[0]],[g.j,pp[1]],[g.h,pp[1]],[g.h,pp[2]],[g.h,pp[3]],[g.m,mp[3]],[g.m,pp[3]],[pp[3],mp[1]],[pp[0],mp[2]],[pp[2],mp[1]],[pp[1],g.r],[pp[1],g.f],[g.m,g.j],[pp[0],g.r],[pp[2],g.f]]]);
        else
            links=concatenateArrays([links,[[g.r,mp[2]],[g.r,mp[1]],[g.f,mp[3]],[g.f,mp[1]]]]);
        for(var j=0;j<size(links);j+=1)
            skLineSegment(s,"web"~j,{"start":links[j][0]*inch,"end":links[j][1]*inch});
        skSolve(s);
        setVariable(context,side<0?"driveLines":"idleLines",qCreatedBy(i+"s",EntityType.EDGE));
    }

    var support=sketch(context,id+"bridge",-7.875);
    var spans=[[g.j,g.h],[pp[0],g.j],[pp[1],g.j],[pp[1],g.h],[pp[2],g.h],[pp[3],g.h],[pp[3],g.j]];
    for(var j=0;j<size(spans);j+=1)
        skLineSegment(support,"strut"~j,{"start":spans[j][0]*inch,"end":spans[j][1]*inch});
    skSolve(support);
    setVariable(context,"bridgeLines",qCreatedBy(id+"bridge"+"s",EntityType.EDGE));
});
