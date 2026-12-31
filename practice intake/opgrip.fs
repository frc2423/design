FeatureScript 3149;
import(path : "onshape/std/geometry.fs", version : "3149.0");
fx::import(path : "95c00401c440b44ad8799ef5/8c57684b10a0dd810f1a0877/be51a7d601bee5eb80c431ad", version : "5a5e2e69209d5792e6d77f2c");
bc::import(path : "53c0b14cad92676c14e04e97/d57e760b97ca87ae9c9ce864/59c07f39dcb84652c3dbbf0f", version : "e2bb9074be8398af15f2f083");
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
function finish(c,i,s,t,n,col,axis)
{
    skSolve(s);
    opExtrude(c,i+"e",{"entities":qSketchRegion(i+"s",true),"direction":axis,"endBound":BoundingType.BLIND,"endDepth":t*inch});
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
    finish(c,i,s,t,n,col,axisY);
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
// OP Robotics UPPERCUT binder pp.15-17. Fixed HF block, inches.
// X points through mouth, Z=0 midway between wheel layers.
const up=vector(0,0,1);
const pc=color(0.55,0.78,0.88,0.58);
const tread=color(0.09,0.18,0.82);
const pr=50/(PI*25.4);
function flat(c,i,z)
{
    return newSketchOnPlane(c,i+"s",{"sketchPlane":plane(vector(0,0,z)*inch,up,vector(1,0,0))});
}
function stack(c,i,p,z,t,r,b,n,col)
{
    var s=flat(c,i,z);
    circleAt(s,"rim",p,r);
    if(b>0) circleAt(s,"hole",p,b);
    finish(c,i,s,t,n,col,up);
}
function runBelt(c,i,a,b,h,vertical)
{
    var s=vertical?flat(c,i,h):sketch(c,i,h);
    circleAt(s,"a",a,pr);
    circleAt(s,"b",b,pr);
    skSolve(s);
    var guides=[];
    for(var k in ["a","b"])
        guides=append(guides,{"c":sketchEntityQuery(i+"s",EntityType.EDGE,k),"i":true,"t":true});
    bc::BeltChainGen(c,i+"belt",{"gen":bc::genType.BELT,"pitch":bc::beltType.HTD5,"d":false,"width":9*millimeter,"teeth":false,"startingOffset":false,"guides":guides,"m":false,"disableBeltValidation":false});
    opDeleteBodies(c,i+"clear",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}
annotation { "Feature Type Name" : "OP | Fixed jaw datums" }
export const opLayout = defineFeature(function(context is Context,id is Id,definition is map)
precondition
{
    annotation { "Name" : "Throat between rear treads" }
    isLength(definition.throat,{(inch):[6.5,7.5,8.5]} as LengthBoundSpec);
    annotation { "Name" : "Mouth between leading treads" }
    isLength(definition.mouth,{(inch):[10,11.5,12]} as LengthBoundSpec);
    annotation { "Name" : "Top roller axis above midplane" }
    isLength(definition.topHeight,{(inch):[6.5,7.25,9]} as LengthBoundSpec);
    annotation { "Name" : "Wheel layer centers" }
    isLength(definition.layerPitch,{(inch):[2.75,3,3.75]} as LengthBoundSpec);
}
{
    var r=definition.throat/(2*inch)+2;
    var f=definition.mouth/(2*inch)+2;
    var h=definition.topHeight/inch;
    var x=sqrt((175/25.4)^2-(r-1.5)^2);
    var nose=x+sqrt((115/25.4)^2-(f-r)^2);
    var jack=vector(1.5,4);
    var top=vector(1.5+sqrt((200/25.4)^2-(h-4)^2),h);
    setVariable(context,"opGrip",{"x":x,"r":r,"f":f,"nose":nose,"top":top,"jack":jack,"pitch":definition.layerPitch/inch});
    var s=flat(context,id+"plan",0);
    for(var j in [-1,1])
    {
        var a=vector(x,j*r);
        var b=vector(nose,j*f);
        circleAt(s,"inner"~j,a,2);
        circleAt(s,"outer"~j,b,2);
        skLineSegment(s,"drive"~j,{"start":vector(0,j*1.5)*inch,"end":a*inch,"construction":true});
        skLineSegment(s,"nose"~j,{"start":a*inch,"end":b*inch,"construction":true});
    }
    skSolve(s);
});
annotation { "Feature Type Name" : "OP | Fixed forks and wrist" }
export const opFrame = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    var g=getVariable(context,"opGrip");
    for(var j in [-1,1])
    {
        var i=id+("deck"~j);
        var z=j*0.625-0.125;
        var s=flat(context,i,z);
        var half=[vector(-3.25,3.25),vector(-2,10.25),vector(2.25,10.25),vector(2.25,6.2),vector(g.x-0.25,g.r+1.03),vector(g.nose+0.35,g.f+1.05),vector(g.nose+1.05,g.f+0.45),vector(g.nose+1.05,g.f-0.45),vector(g.nose+0.45,g.f-1),vector(g.x+0.35,g.r-1),vector(2.15,2.25)];
        var poly=half;
        for(var k=size(half)-1;k>=0;k-=1)
            poly=append(poly,vector(half[k][0],-half[k][1]));
        outline(s,"edge",poly);
        for(var side in [-1,1])
        {
            circleAt(s,"shaft"~side,vector(0,side*1.5),0.5625);
            circleAt(s,"rear"~side,vector(g.x,side*g.r),0.5625);
            circleAt(s,"front"~side,vector(g.nose,side*g.f),0.5625);
        }
        circleAt(s,"pilot",vector(-1.9,1.5),0.39);
        finish(context,i,s,0.25,"Fixed fork | 1/4 PC",pc,up);
        corners(context,i,0.23);
        var cheek=id+("cheek"~j);
        var t=sketch(context,cheek,j*10.375+0.125);
        var a=g.top;
        outline(t,"edge",[vector(-2,-0.75),vector(2.25,-0.75),vector(2.25,2.6),a+vector(0.85,-0.55),a+vector(0.85,0.6),a+vector(-0.45,1),vector(0.8,5.55),vector(-2,5.1)]);
        circleAt(t,"roller",a,0.5625);
        circleAt(t,"jack",g.jack,0.5625);
        if(j<0)circleAt(t,"pilot",vector(-0.5,4),0.39);
        finish(context,cheek,t,0.25,"Fixed arch | 1/4 PC",pc,axisY);
        corners(context,cheek,0.23);
        var root=id+("root"~j);
        var u=sketch(context,root,j*2.5+0.125);
        outline(u,"end",[vector(-3.25,-0.75),vector(-3.25,0.75),vector(-7,1.25),vector(-8.5,0.75),vector(-8.5,-0.75),vector(-7,-1.25)]);
        circleAt(u,"pivot",vector(-7.45,0),0.5625);
        finish(context,root,u,0.25,"Wrist clevis | interface",silver,axisY);
        corners(context,root,0.2);
        for(var k=0;k<4;k+=1)
        {
            var p=[vector(-1.15,9.4),vector(1.45,9.4),vector(-2.65,2.8),vector(1.8,1.08)][k];
            stack(context,id+("post"~j~"n"~k),vector(p[0],p[1]*j),-0.5,1,0.235,0.1,"Deck spacer",silver);
        }
    }
    ring(context,id+"wrist",vector(-7.45,0),2.375,4.75,0.8,0.5625,"Wrist tube",dark);
    ring(context,id+"stop",vector(2.1,0),0.75,1.5,0.5,0,"Bumper stop envelope",dark);
});

annotation { "Feature Type Name" : "OP | Side wheels and reversing drive" }
export const opSides = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    var g=getVariable(context,"opGrip");
    var m=vector(-1.9,1.5);
    stack(context,id+"motor",m,0.75,2.9375,0.934,0,"REF | Kraken X44 - sides",dark);
    stack(context,id+"out",m,0.75-37.35705/25.4,37.35705/25.4,4/25.4,0,"REF | Output",silver);
    stack(context,id+"pinion",m,0.06,0.38,0.4,0.16,"16T | pitch",gold);
    for(var j in [-1,1])
    {
        var i=id+("side"~j);
        var d=vector(0,1.5*j);
        var a=vector(g.x,g.r*j);
        var b=vector(g.nose,g.f*j);
        stack(context,i+"reverse",d,0.06,0.38,1.5,0.25,"60T | reversing gear pitch",gold);
        stack(context,i+"drive",d,-0.81,1.62,0.25,0,"Drive axle",silver);
        for(var k=0;k<2;k+=1)
        {
            var p=k==0?a:b;
            var u=i+("axle"~k);
            stack(context,u+"shaft",p,-g.pitch/2-0.58,g.pitch+1.16,0.25,0,"Wheel axle",silver);
            for(var v in [-1,1])
            {
                stack(context,u+("disc"~v),p,v*g.pitch/2-0.5,1,2,0.25,"REF | 4 in compliant wheel",tread);
                stack(context,u+("hub"~v),p,v>0?0.75:-g.pitch/2+0.5,g.pitch/2-1.25,0.45,0.25,"Wheel spacer",dark);
            }
            var z=k==0?-0.25:0.25;
            var start=k==0?d:a;
            stack(context,u+"driver",start,z-0.21,0.42,0.519,0.25,"20T | HTD 5M",gold);
            stack(context,u+"driven",p,z-0.21,0.42,0.519,0.25,"20T | HTD 5M",gold);
            runBelt(context,u+"run",start,p,z,true);
        }
    }
});
annotation { "Feature Type Name" : "OP | Silicone roller and drive" }
export const opTop = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    var g=getVariable(context,"opGrip");
    var a=g.top;
    var m=vector(-0.5,4);
    ring(context,id+"motor",m,-10.25+2.9375,2.9375,0.934,0,"REF | Kraken X44 - top",dark);
    ring(context,id+"out",m,-10.25,37.35705/25.4,4/25.4,0,"REF | Output",silver);
    ring(context,id+"pinion",m,-10.56,0.38,0.4,0.16,"16T | pitch",gold);
    ring(context,id+"gear",g.jack,-10.56,0.38,1.6,0.25,"64T | pitch",gold);
    ring(context,id+"jack",g.jack,10.56,22.48,0.25,0,"Transfer shaft",silver);
    ring(context,id+"axle",a,10.56,22.18,0.25,0,"Roller axis",silver);
    ring(context,id+"tube",a,10,20,0.865,0.25,"REF | Carbon roller",dark);
    ring(context,id+"skin",a,9.85,19.7,1,0.865,"Silicone sleeve",color(0.30,0.34,0.38));
    ring(context,id+"pulley",a,-11.04,0.42,0.519,0.25,"20T | HTD 5M",gold);
    ring(context,id+"pulley2",g.jack,-11.04,0.42,0.519,0.25,"20T | HTD 5M",gold);
    runBelt(context,id+"belt",g.jack,a,-11.25,false);
    var i=id+"bridge";
    var s=sketch(context,i,-11.63);
    outline(s,"cap",[vector(-1.8,2.4),vector(1.95,1.6),vector(2.38,4.52),vector(1.85,4.96),vector(-1.8,5.02)]);
    circleAt(s,"bearing",g.jack,0.5625);
    circleAt(s,"outputClearance",m,0.30);
    var posts=[vector(-1.4,4.55),vector(-1.4,2.78),vector(1.45,2.13)];
    for(var k=0;k<3;k+=1)
        circleAt(s,"bolt"~k,posts[k],0.1);
    finish(context,i,s,0.25,"Outboard bearing support",blue,axisY);
    corners(context,i,0.24);
    for(var k=0;k<3;k+=1)
        ring(context,id+("standoff"~k),posts[k],-10.5,1.13,0.2,0.1,"Bridge spacer",silver);
});



