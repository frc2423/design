FeatureScript 3149;
import(path : "onshape/std/geometry.fs", version : "3149.0");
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
// High fidelity block reference. X toward front, Y along shafts, Z from floor.
// Layout dimensions in inches. Fixed 4 in tread and 1 in wheel width match FRCDesignLib.
annotation { "Feature Type Name" : "Block | Master layout" }
export const blockLayout = defineFeature(function(context is Context, id is Id, definition is map)
precondition
{
    annotation { "Name" : "Roller center distance" }
    isLength(definition.rollerSpacing, { (inch) : [5,5.5,6] } as LengthBoundSpec);
    annotation { "Name" : "Front roller rise" }
    isAngle(definition.rollerRise, { (degree) : [10,14,18] } as AngleBoundSpec);
    annotation { "Name" : "Front axle above shelf" }
    isLength(definition.frontHeight, { (inch) : [6,8.125,11] } as LengthBoundSpec);
    annotation { "Name" : "Shelf above floor" }
    isLength(definition.shelfHeight, { (inch) : [0,37.375,60] } as LengthBoundSpec);
    annotation { "Name" : "Stop above front tread" }
    isLength(definition.stopClearance, { (inch) : [5,6,9] } as LengthBoundSpec);
    annotation { "Name" : "Wheel pitch along shaft" }
    isLength(definition.wheelPitch, { (inch) : [1.2,1.8,2.2] } as LengthBoundSpec);
    annotation { "Name" : "Inside frame width" }
    isLength(definition.insideWidth, { (inch) : [11,12,16] } as LengthBoundSpec);
}
{
    var a=definition.rollerRise;
    var d=definition.rollerSpacing/inch;
    var w=definition.insideWidth/(2*inch);
    var pitch=definition.wheelPitch/inch;
    var shelf=definition.shelfHeight/inch;
    if(w-2.5*pitch-0.5<0.12)throw regenError("Increase frame width or reduce wheel pitch to clear the bearing flanges.",["wheelPitch","insideWidth"]);
    var e=vector(cos(a),sin(a));
    var f=vector(d*e[0]/2,shelf+definition.frontHeight/inch);
    var r=f-d*e;
    // Equal belt spans, 40T pair at 20 DP and 16T pinion keep their pitch distances.
    var off=(d-2)/2;
    var span=100/25.4;
    var j=r+off*e+sqrt(span*span-off*off)*vector(-e[1],e[0]);
    var h=j+2*e;
    var m=j+vector(0,1.4);
    var stop=vector(0,f[1]+2+definition.stopClearance/inch+0.5);
    var brace=vector(r[0]-1,stop[1]-2);
    setVariable(context,"block",{"r":r,"f":f,"j":j,"h":h,"m":m,"stop":stop,"brace":brace,"w":w,"pitch":pitch,"shelf":shelf});
    setVariable(context,"treadGap",(d-4)*inch);
    setVariable(context,"wheelGap",(pitch-1)*inch);
    setVariable(context,"stopElevation",(stop[1]-0.5)*inch);
    var s=sketch(context,id,0);
    circleAt(s,"front",f,2);
    circleAt(s,"rear",r,2);
    circleAt(s,"jack1",j,1);
    circleAt(s,"jack2",h,1);
    circleAt(s,"motor",m,0.4);
    skLineSegment(s,"centers",{"start":r*inch,"end":f*inch,"construction":true});
    skLineSegment(s,"travel",{"start":vector(0,shelf)*inch,"end":(stop-vector(0,0.5))*inch,"construction":true});
    skLineSegment(s,"shelf",{"start":vector(-4,shelf)*inch,"end":vector(4,shelf)*inch,"construction":true});
    skLineSegment(s,"ceiling",{"start":(stop-vector(1,0.5))*inch,"end":(stop+vector(1,-0.5))*inch,"construction":true});
    skSolve(s);
});
annotation { "Feature Type Name" : "Block | Wheel discs and motor envelope" }
export const blockRollers = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"block");
    var z=0;
    for(var p in [g.r,g.f])
        for(var y in [-2.5,-1.5,-0.5,0.5,1.5,2.5])
        {
            ring(context,id+("disc"~z),p,y*g.pitch+0.5,1,2,0.272,"REF | Wheel disc 4 x 1 in",color(0.29,0.72,0.13));
            z+=1;
        }
    // Motor face and shaft projection from the existing layout. Allow for the connector in the radial envelope.
    var face=-g.w+0.0625;
    ring(context,id+"can",g.m,face+2.9375,2.9375,0.934,0,"REF | Motor envelope",dark);
    ring(context,id+"stub",g.m,face,37.35705/25.4,4/25.4,0,"REF | Output shaft",silver);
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
annotation { "Feature Type Name" : "02 | Side plates and gearbox bridge" }
export const blockFrame = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"block");
    var r=g.r;
    var f=g.f;
    var pp=posts(g);
    for(var side in [-1,1])
    {
        var i=id+("side"~side);
        var s=sketch(context,i,side<0?-g.w:g.w+0.25);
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
            idx+=1;
        }
        finish(context,i,s,0.25,side<0?"Drive plate blank | 1/4 Al":"Idle plate blank | 1/4 Al",blue);
        corners(context,i,0.48);
    }
    var b=id+"bridge";
    var t=sketch(context,b,-g.w-1.75);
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
        var s=sketch(context,i,g.w);
        var v=vector(1,0.5);
        skRectangle(s,"wall0",{"firstCorner":(p-v)*inch,"secondCorner":(p+v)*inch});
        var name=z==0?"Hard stop | 2 x 1 x 1/16":"Rear tie | 2 x 1 x 1/16";
        finish(context,i,s,2*g.w,name,silver);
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
function band(c,i,a,b,w)
{
    var s=sketch(c,i,-w-1.105);
    var pitchRadius=20*5/(2*PI*25.4);
    circleAt(s,"a",a,pitchRadius);
    circleAt(s,"b",b,pitchRadius);
    skSolve(s);
    var guides=[];
    for(var k in ["a","b"])
        guides=append(guides,{"c":sketchEntityQuery(i+"s",EntityType.EDGE,k),"i":true,"t":true});
    bc::BeltChainGen(c,i+"belt",{"gen":bc::genType.BELT,"pitch":bc::beltType.HTD5,"d":false,"width":9*millimeter,"teeth":false,"startingOffset":false,"guides":guides,"m":false,"disableBeltValidation":false});
    opDeleteBodies(c,i+"clear",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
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
function roundHex(c,i,p,hi,lo)
{
    var d=axialDefinition(c,i,p,hi,hi-lo);
    sh::robotShaft(c,i+"stock",mergeMaps(d,{"endBound":sh::StockBoundingType.BLIND,"secondDirectionBound":sh::StockBoundingType.BLIND,"program":sh::Program.FRC,"shaftSource":sh::ShaftSource.CUSTOM,
        "shaftType":sh::ShaftType.HEX,"hexType":sh::HexType.ROUNDED_HEX,"hexSize":sh::HexSize._1_2_IN,
        "presetShaft":false,"factoryEnd":false,"factoryGrooved":false,"flipEnds":false,"mirrorShaft":false,
        "modifyFirstEnd":false,"modifySecondEnd":false,"symmetricEnds":false}));
    labelStock(c,i,"Rounded hex | 1/2 AF");
}
annotation { "Feature Type Name" : "Block | Axles and bearing supports" }
export const blockAxles = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"block");
    var w=g.w;
    var z=0;
    for(var p in [g.r,g.f,g.j,g.h])
    {
        var i=id+("axle"~z);
        var roller=z<2;
        var hi=roller?w+0.258:-w+0.008;
        var lo=roller?-w-1.425:-w-2.008;
        roundHex(context,i+"hex",p,hi,lo);
        // Plate seats and shaft ends define bearing locations. No bearing solids in the layout.
        z+=1;
    }
    for(var p in posts(g))
    {
        spacerAt(context,id+("post"~z),p,-w-0.25,1.5,0.375,0.204,"Bearing bridge standoff");
        z+=1;
    }
});
annotation { "Feature Type Name" : "Block | Transmission planes" }
export const blockDrive = defineFeature(function(context is Context, id is Id, definition is map)
precondition {}
{
    var g=getVariable(context,"block");
    var w=g.w;
    var z=0;
    for(var p in [g.r,g.f,g.j,g.h])
    {
        var i=id+("pulley"~z);
        drivePart(context,i+"core",p,-w-0.885,0.44,0.519,0.29,"20T | root envelope",gold);
        drivePart(context,i+"a",p,-w-0.83,0.055,0.72,0.29,"20T | inner flange",gold);
        drivePart(context,i+"b",p,-w-1.325,0.055,0.72,0.29,"20T | outer flange",gold);
        if(z>=2)drivePart(context,i+"gear",p,-w-0.46,0.25,1,0.29,"40T | pitch disk",silver);
        z+=1;
    }
    ring(context,id+"pinion",g.m,-w-0.46,0.25,0.4,0.162,"16T | pitch disk",silver);
    ring(context,id+"pilot",g.m,-w+0.0625,0.0625,0.82,0.38,"Motor mount offset",dark);
    band(context,id+"rear",g.r,g.j,w);
    band(context,id+"front",g.f,g.h,w);
});
