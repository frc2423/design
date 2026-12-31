FeatureScript 3149;
import(path : "onshape/std/geometry.fs", version : "3149.0");
fx::import(path : "95c00401c440b44ad8799ef5/8c57684b10a0dd810f1a0877/be51a7d601bee5eb80c431ad", version : "5a5e2e69209d5792e6d77f2c");
bc::import(path : "53c0b14cad92676c14e04e97/d57e760b97ca87ae9c9ce864/59c07f39dcb84652c3dbbf0f", version : "e2bb9074be8398af15f2f083");
sp::import(path : "9cffa92db8b62219498f89af/8c3369ace5712d869fafa540/50410223cd7c6fe15bb37171", version : "3c694f938272efc2e218a083");
motor::import(path : "15710549e439233462c28b22/d30a4e26d86f871b72651e91/a34a21b2bfa0e199c0b98c91", version : "6adf3538bca1b04a38578014");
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
// OP Robotics UPPERCUT binder pp.15-17. Fixed detail, inches.
// X points through mouth, Z=0 midway between wheel layers.
const up=vector(0,0,1);
const pc=color(0.38,0.56,0.68);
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
    bc::BeltChainGen(c,i+"belt",{"gen":bc::genType.BELT,"pitch":bc::beltType.HTD5,"d":false,"width":9*millimeter,"teeth":true,"startingOffset":false,"guides":guides,"m":false,"disableBeltValidation":false});
    opDeleteBodies(c,i+"clear",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}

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
    sp::robotSpacer(c,i+"stock",mergeMaps(d,{"endBound":SMExtrudeBoundingType.BLIND,"secondDirectionBound":SMExtrudeBoundingType.BLIND,"clearanceHolePath":{"size":"#10","fit":"Close"} as LookupTablePath,"spacerType":sp::SpacerType.ROUND,"holeDiameter":bore*inch,"customWall":true,
        "wallType":sp::WallType.OUTER_DIAMETER,"outerDiameter":od*inch,"unitSystem":sp::UnitSystem.IMPERIAL,
        "addProfileOffset":false,"snapOn":false}));
    var body=qBodyType(qCreatedBy(i+"stock",EntityType.BODY),BodyType.SOLID);
    if(size(evaluateQuery(c,body))!=1)throw regenError("Check axial stock");
    setProperty(c,{"entities":body,"propertyType":PropertyType.NAME,"value":n});
    setProperty(c,{"entities":body,"propertyType":PropertyType.APPEARANCE,"value":silver});
    opDeleteBodies(c,i+"clean",{"entities":qCreatedBy(i+"s",EntityType.BODY)});
}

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
annotation { "Feature Type Name" : "01 | Flanged bearing decks and edge threads" }
export const carrierOP = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    stock(context,id+"item1",vector(0.0,-0.727),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item2",vector(-0.0,-2.273),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item3",vector(5.422761745,-4.977),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item4",vector(5.422761745,-6.523),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item5",vector(10.257632126,-7.75),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item6",vector(8.711632126,-7.75),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item7",vector(0.0,2.273),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item8",vector(-0.0,0.727),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item9",vector(5.422761745,6.523),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item10",vector(5.422761745,4.977),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item11",vector(10.257632126,7.75),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item12",vector(8.711632126,7.75),-0.938,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    var s13=section(context,id+"item13",-0.875,true);
    outline(s13,"rim",[vector(-3.25,4.15),vector(-2,10.25),vector(2.25,10.25),vector(2.25,6.2),vector(5.172761745,6.85),vector(9.834632126,8.85),vector(10.644632126,8.25),vector(10.644632126,7.25),vector(9.934632126,6.65),vector(5.772761745,4.65),vector(2.15,2.25),vector(2.15,-2.25),vector(5.772761745,-4.65),vector(9.934632126,-6.65),vector(10.644632126,-7.25),vector(10.644632126,-8.25),vector(9.834632126,-8.85),vector(5.172761745,-6.85),vector(2.25,-6.2),vector(2.25,-10.25),vector(-2,-10.25),vector(-3.25,-4.15)]);
    circleAt(s13,"h0",vector(-1.15,-9.4),0.102);
    circleAt(s13,"h1",vector(1.45,-9.4),0.102);
    circleAt(s13,"h2",vector(-2.75,-2.85),0.102);
    circleAt(s13,"h3",vector(1.8,-1.08),0.102);
    circleAt(s13,"h4",vector(-1.15,9.4),0.102);
    circleAt(s13,"h5",vector(1.45,9.4),0.102);
    circleAt(s13,"h6",vector(-2.75,2.85),0.102);
    circleAt(s13,"h7",vector(1.8,1.08),0.102);
    circleAt(s13,"h8",vector(-2.5,-3.68),0.102);
    circleAt(s13,"h9",vector(-1.2,-3.68),0.102);
    circleAt(s13,"h10",vector(-0.1,-3.68),0.102);
    circleAt(s13,"h11",vector(-2.5,3.68),0.102);
    circleAt(s13,"h12",vector(-1.2,3.68),0.102);
    circleAt(s13,"h13",vector(-0.1,3.68),0.102);
    circleAt(s13,"h14",vector(0,-1.5),0.563);
    circleAt(s13,"h15",vector(0.0,-0.727),0.0795);
    circleAt(s13,"h16",vector(-0.0,-2.273),0.0795);
    circleAt(s13,"h17",vector(5.422761745,-5.75),0.563);
    circleAt(s13,"h18",vector(5.422761745,-4.977),0.0795);
    circleAt(s13,"h19",vector(5.422761745,-6.523),0.0795);
    circleAt(s13,"h20",vector(9.484632126,-7.75),0.563);
    circleAt(s13,"h21",vector(10.257632126,-7.75),0.0795);
    circleAt(s13,"h22",vector(8.711632126,-7.75),0.0795);
    circleAt(s13,"h23",vector(0,1.5),0.563);
    circleAt(s13,"h24",vector(0.0,2.273),0.0795);
    circleAt(s13,"h25",vector(-0.0,0.727),0.0795);
    circleAt(s13,"h26",vector(5.422761745,5.75),0.563);
    circleAt(s13,"h27",vector(5.422761745,6.523),0.0795);
    circleAt(s13,"h28",vector(5.422761745,4.977),0.0795);
    circleAt(s13,"h29",vector(9.484632126,7.75),0.563);
    circleAt(s13,"h30",vector(10.257632126,7.75),0.0795);
    circleAt(s13,"h31",vector(8.711632126,7.75),0.0795);
    circleAt(s13,"h32",vector(-1.9,1.5),0.345);
    finish(context,id+"item13",s13,0.25,"Fork lower",pc,up);
    corners(context,id+"item13",0.18);
    drill(context,id+"item14",id+"item13",vector(-1.55,-10.26,-0.75),vector(-1.55,-9.63,-0.75),0.0795);
    drill(context,id+"item15",id+"item13",vector(0,-10.26,-0.75),vector(0,-9.63,-0.75),0.0795);
    drill(context,id+"item16",id+"item13",vector(1.75,-10.26,-0.75),vector(1.75,-9.63,-0.75),0.0795);
    drill(context,id+"item17",id+"item13",vector(-1.55,10.26,-0.75),vector(-1.55,9.63,-0.75),0.0795);
    drill(context,id+"item18",id+"item13",vector(0,10.26,-0.75),vector(0,9.63,-0.75),0.0795);
    drill(context,id+"item19",id+"item13",vector(1.75,10.26,-0.75),vector(1.75,9.63,-0.75),0.0795);
    stock(context,id+"item20",vector(0.0,-0.727),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item21",vector(-0.0,-2.273),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item22",vector(5.422761745,-4.977),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item23",vector(5.422761745,-6.523),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item24",vector(10.257632126,-7.75),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item25",vector(8.711632126,-7.75),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item26",vector(0.0,2.273),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item27",vector(-0.0,0.727),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item28",vector(5.422761745,6.523),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item29",vector(5.422761745,4.977),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item30",vector(10.257632126,7.75),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item31",vector(8.711632126,7.75),0.875,0.063,true,false,0.3,0.201,"Keeper boss L0.063");
    var s32=section(context,id+"item32",0.625,true);
    outline(s32,"rim",[vector(-3.25,4.15),vector(-2,10.25),vector(2.25,10.25),vector(2.25,6.2),vector(5.172761745,6.85),vector(9.834632126,8.85),vector(10.644632126,8.25),vector(10.644632126,7.25),vector(9.934632126,6.65),vector(5.772761745,4.65),vector(2.15,2.25),vector(2.15,-2.25),vector(5.772761745,-4.65),vector(9.934632126,-6.65),vector(10.644632126,-7.25),vector(10.644632126,-8.25),vector(9.834632126,-8.85),vector(5.172761745,-6.85),vector(2.25,-6.2),vector(2.25,-10.25),vector(-2,-10.25),vector(-3.25,-4.15)]);
    circleAt(s32,"h0",vector(-1.15,-9.4),0.102);
    circleAt(s32,"h1",vector(1.45,-9.4),0.102);
    circleAt(s32,"h2",vector(-2.75,-2.85),0.102);
    circleAt(s32,"h3",vector(1.8,-1.08),0.102);
    circleAt(s32,"h4",vector(-1.15,9.4),0.102);
    circleAt(s32,"h5",vector(1.45,9.4),0.102);
    circleAt(s32,"h6",vector(-2.75,2.85),0.102);
    circleAt(s32,"h7",vector(1.8,1.08),0.102);
    circleAt(s32,"h8",vector(-2.5,-3.68),0.102);
    circleAt(s32,"h9",vector(-1.2,-3.68),0.102);
    circleAt(s32,"h10",vector(-0.1,-3.68),0.102);
    circleAt(s32,"h11",vector(-2.5,3.68),0.102);
    circleAt(s32,"h12",vector(-1.2,3.68),0.102);
    circleAt(s32,"h13",vector(-0.1,3.68),0.102);
    circleAt(s32,"h14",vector(0,-1.5),0.563);
    circleAt(s32,"h15",vector(0.0,-0.727),0.0795);
    circleAt(s32,"h16",vector(-0.0,-2.273),0.0795);
    circleAt(s32,"h17",vector(5.422761745,-5.75),0.563);
    circleAt(s32,"h18",vector(5.422761745,-4.977),0.0795);
    circleAt(s32,"h19",vector(5.422761745,-6.523),0.0795);
    circleAt(s32,"h20",vector(9.484632126,-7.75),0.563);
    circleAt(s32,"h21",vector(10.257632126,-7.75),0.0795);
    circleAt(s32,"h22",vector(8.711632126,-7.75),0.0795);
    circleAt(s32,"h23",vector(0,1.5),0.563);
    circleAt(s32,"h24",vector(0.0,2.273),0.0795);
    circleAt(s32,"h25",vector(-0.0,0.727),0.0795);
    circleAt(s32,"h26",vector(5.422761745,5.75),0.563);
    circleAt(s32,"h27",vector(5.422761745,6.523),0.0795);
    circleAt(s32,"h28",vector(5.422761745,4.977),0.0795);
    circleAt(s32,"h29",vector(9.484632126,7.75),0.563);
    circleAt(s32,"h30",vector(10.257632126,7.75),0.0795);
    circleAt(s32,"h31",vector(8.711632126,7.75),0.0795);
    circleAt(s32,"h32",vector(-1.9,1.5),0.379);
    circleAt(s32,"h33",vector(-2.24375,2.095392465),0.102);
    circleAt(s32,"h34",vector(-2.5875,1.5),0.102);
    circleAt(s32,"h35",vector(-2.24375,0.904607535),0.102);
    finish(context,id+"item32",s32,0.25,"Fork upper",pc,up);
    corners(context,id+"item32",0.18);
    drill(context,id+"item33",id+"item32",vector(-1.55,-10.26,0.75),vector(-1.55,-9.63,0.75),0.0795);
    drill(context,id+"item34",id+"item32",vector(0,-10.26,0.75),vector(0,-9.63,0.75),0.0795);
    drill(context,id+"item35",id+"item32",vector(1.75,-10.26,0.75),vector(1.75,-9.63,0.75),0.0795);
    drill(context,id+"item36",id+"item32",vector(-1.55,10.26,0.75),vector(-1.55,9.63,0.75),0.0795);
    drill(context,id+"item37",id+"item32",vector(0,10.26,0.75),vector(0,9.63,0.75),0.0795);
    drill(context,id+"item38",id+"item32",vector(1.75,10.26,0.75),vector(1.75,9.63,0.75),0.0795);
    stock(context,id+"item39",vector(-1.15,-9.4),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item40",vector(1.45,-9.4),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item41",vector(-2.75,-2.85),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item42",vector(1.8,-1.08),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item43",vector(-1.15,9.4),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item44",vector(1.45,9.4),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item45",vector(-2.75,2.85),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
    stock(context,id+"item46",vector(1.8,1.08),-0.625,1.25,true,false,0.44,0.205,"Deck tie L1.25");
});
annotation { "Feature Type Name" : "02 | Fixed arches, bridge and wrist" }
export const archesOP = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    stock(context,id+"item47",vector(9.341440426,7.6365),-10.563,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item48",vector(8.002565152,6.8635),-10.563,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    var s49=section(context,id+"item49",-10.5,false);
    outline(s49,"rim",[vector(-2,-1.12),vector(2.25,-1.12),vector(2.25,2.64),vector(9.672002789,6.72),vector(9.802002789,7.85),vector(8.222002789,8.37),vector(0.8,5.55),vector(-2,5.1)]);
    circleAt(s49,"h0",vector(-1.55,-0.75),0.102);
    circleAt(s49,"h1",vector(-1.55,0.75),0.102);
    circleAt(s49,"h2",vector(0,-0.75),0.102);
    circleAt(s49,"h3",vector(0,0.75),0.102);
    circleAt(s49,"h4",vector(1.75,-0.75),0.102);
    circleAt(s49,"h5",vector(1.75,0.75),0.102);
    circleAt(s49,"h6",vector(8.672002789,7.25),0.563);
    circleAt(s49,"h7",vector(9.341440426,7.6365),0.0795);
    circleAt(s49,"h8",vector(8.002565152,6.8635),0.0795);
    finish(context,id+"item49",s49,0.25,"Fixed arch idle",blue,axisY);
    corners(context,id+"item49",0.18);
    stock(context,id+"item50",vector(-6.677,0.0),-3.868,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item51",vector(-8.223,0.0),-3.868,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    var s52=section(context,id+"item52",-3.805,false);
    outline(s52,"rim",[vector(0.35,-0.625),vector(0.35,0.625),vector(-3.25,0.625),vector(-7,1.25),vector(-8.65,0.91),vector(-8.65,-0.91),vector(-7,-1.25),vector(-3.25,-0.625)]);
    circleAt(s52,"h0",vector(-7.45,0),0.563);
    circleAt(s52,"h1",vector(-6.677,0.0),0.0795);
    circleAt(s52,"h2",vector(-8.223,0.0),0.0795);
    finish(context,id+"item52",s52,0.25,"Wrist rail",blue,axisY);
    corners(context,id+"item52",0.112);
    drill(context,id+"item53",id+"item52",vector(-2.5,3.68,-0.635),vector(-2.5,3.68,-0.04),0.0795);
    drill(context,id+"item54",id+"item52",vector(-2.5,3.68,0.635),vector(-2.5,3.68,0.04),0.0795);
    drill(context,id+"item55",id+"item52",vector(-1.2,3.68,-0.635),vector(-1.2,3.68,-0.04),0.0795);
    drill(context,id+"item56",id+"item52",vector(-1.2,3.68,0.635),vector(-1.2,3.68,0.04),0.0795);
    drill(context,id+"item57",id+"item52",vector(-0.1,3.68,-0.635),vector(-0.1,3.68,-0.04),0.0795);
    drill(context,id+"item58",id+"item52",vector(-0.1,3.68,0.635),vector(-0.1,3.68,0.04),0.0795);
    stock(context,id+"item59",vector(9.341440426,7.6365),10.187,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item60",vector(8.002565152,6.8635),10.187,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item61",vector(1.5,4.773),10.187,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item62",vector(1.5,3.227),10.187,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    var s63=section(context,id+"item63",10.25,false);
    outline(s63,"rim",[vector(-2,-1.12),vector(2.25,-1.12),vector(2.25,2.64),vector(9.672002789,6.72),vector(9.802002789,7.85),vector(8.222002789,8.37),vector(0.8,5.55),vector(-2,5.1)]);
    circleAt(s63,"h0",vector(-1.55,-0.75),0.102);
    circleAt(s63,"h1",vector(-1.55,0.75),0.102);
    circleAt(s63,"h2",vector(0,-0.75),0.102);
    circleAt(s63,"h3",vector(0,0.75),0.102);
    circleAt(s63,"h4",vector(1.75,-0.75),0.102);
    circleAt(s63,"h5",vector(1.75,0.75),0.102);
    circleAt(s63,"h6",vector(8.672002789,7.25),0.563);
    circleAt(s63,"h7",vector(9.341440426,7.6365),0.0795);
    circleAt(s63,"h8",vector(8.002565152,6.8635),0.0795);
    circleAt(s63,"h9",vector(1.5,4),0.563);
    circleAt(s63,"h10",vector(1.5,4.773),0.0795);
    circleAt(s63,"h11",vector(1.5,3.227),0.0795);
    circleAt(s63,"h12",vector(-0.5,4),0.379);
    circleAt(s63,"h13",vector(-0.5,4.6875),0.102);
    circleAt(s63,"h14",vector(-1.1875,4.0),0.102);
    circleAt(s63,"h15",vector(-0.5,3.3125),0.102);
    circleAt(s63,"h16",vector(-1.48,4.44),0.102);
    circleAt(s63,"h17",vector(-1.35,2.65),0.102);
    circleAt(s63,"h18",vector(1.45,2.03),0.102);
    finish(context,id+"item63",s63,0.25,"Fixed arch drive",blue,axisY);
    corners(context,id+"item63",0.18);
    stock(context,id+"item64",vector(-6.677,0.0),3.805,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item65",vector(-8.223,0.0),3.805,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    var s66=section(context,id+"item66",3.555,false);
    outline(s66,"rim",[vector(0.35,-0.625),vector(0.35,0.625),vector(-3.25,0.625),vector(-7,1.25),vector(-8.65,0.91),vector(-8.65,-0.91),vector(-7,-1.25),vector(-3.25,-0.625)]);
    circleAt(s66,"h0",vector(-7.45,0),0.563);
    circleAt(s66,"h1",vector(-6.677,0.0),0.0795);
    circleAt(s66,"h2",vector(-8.223,0.0),0.0795);
    finish(context,id+"item66",s66,0.25,"Wrist rail",blue,axisY);
    corners(context,id+"item66",0.112);
    drill(context,id+"item67",id+"item66",vector(-2.5,-3.68,-0.635),vector(-2.5,-3.68,-0.04),0.0795);
    drill(context,id+"item68",id+"item66",vector(-2.5,-3.68,0.635),vector(-2.5,-3.68,0.04),0.0795);
    drill(context,id+"item69",id+"item66",vector(-1.2,-3.68,-0.635),vector(-1.2,-3.68,-0.04),0.0795);
    drill(context,id+"item70",id+"item66",vector(-1.2,-3.68,0.635),vector(-1.2,-3.68,0.04),0.0795);
    drill(context,id+"item71",id+"item66",vector(-0.1,-3.68,-0.635),vector(-0.1,-3.68,-0.04),0.0795);
    drill(context,id+"item72",id+"item66",vector(-0.1,-3.68,0.635),vector(-0.1,-3.68,0.04),0.0795);
    stock(context,id+"item73",vector(1.764381571,4.726382396),11.9,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    stock(context,id+"item74",vector(1.235618429,3.273617604),11.9,0.063,false,false,0.3,0.201,"Keeper boss L0.063");
    var s75=section(context,id+"item75",11.65,false);
    outline(s75,"rim",[vector(-1.94,2.28),vector(1.95,1.51),vector(2.55,4.65),vector(1.8,5.17),vector(-1.92,5.04)]);
    circleAt(s75,"h0",vector(-1.48,4.44),0.102);
    circleAt(s75,"h1",vector(-1.35,2.65),0.102);
    circleAt(s75,"h2",vector(1.45,2.03),0.102);
    circleAt(s75,"h3",vector(-0.5,4),0.346);
    circleAt(s75,"h4",vector(1.5,4),0.563);
    circleAt(s75,"h5",vector(1.764381571,4.726382396),0.0795);
    circleAt(s75,"h6",vector(1.235618429,3.273617604),0.0795);
    finish(context,id+"item75",s75,0.25,"Bearing bridge",blue,axisY);
    corners(context,id+"item75",0.14);
    stock(context,id+"item76",vector(-1.48,4.44),10.5,1.15,false,false,0.4,0.205,"Bridge post L1.15");
    stock(context,id+"item77",vector(-1.35,2.65),10.5,1.15,false,false,0.4,0.205,"Bridge post L1.15");
    stock(context,id+"item78",vector(1.45,2.03),10.5,1.15,false,false,0.4,0.205,"Bridge post L1.15");
    stock(context,id+"item79",vector(-7.45,0),-3.868,7.736,false,true,0.68,0.55,"1/2 RH tapped L7.736");
    stock(context,id+"item80",vector(-7.45,0),-3.993,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item81",vector(-7.45,0),3.868,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item82",vector(-7.45,0),-3.555,7.11,false,false,0.68,0.55,"Wrist sleeve L7.11");
});
annotation { "Feature Type Name" : "03 | Tapped shafts, roller and spacers" }
export const tractionOP = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    stock(context,id+"item83",vector(0,-1.5),-0.938,1.876,true,true,0.68,0.55,"1/2 RH tapped L1.876");
    stock(context,id+"item84",vector(0,-1.5),-1.063,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item85",vector(0,-1.5),0.938,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item86",vector(5.422761745,-5.75),-2.15,4.3,true,true,0.68,0.55,"1/2 RH tapped L4.3");
    stock(context,id+"item87",vector(5.422761745,-5.75),-2.275,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item88",vector(5.422761745,-5.75),2.15,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item89",vector(5.422761745,-5.75),-1.15,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item90",vector(5.422761745,-5.75),0.938,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item91",vector(5.422761745,-5.75),0.536,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item92",vector(5.422761745,-5.75),-0.625,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item93",vector(5.422761745,-5.75),-0.084,0.168,true,false,0.68,0.55,"Axle spacer L0.168");
    stock(context,id+"item94",vector(9.484632126,-7.75),-2.15,4.3,true,true,0.68,0.55,"1/2 RH tapped L4.3");
    stock(context,id+"item95",vector(9.484632126,-7.75),-2.275,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item96",vector(9.484632126,-7.75),2.15,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item97",vector(9.484632126,-7.75),-1.15,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item98",vector(9.484632126,-7.75),0.938,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item99",vector(9.484632126,-7.75),0.536,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item100",vector(9.484632126,-7.75),-0.625,0.709,true,false,0.68,0.55,"Axle spacer L0.709");
    stock(context,id+"item101",vector(0,-1.5),-0.625,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item102",vector(0,-1.5),-0.084,0.184,true,false,0.68,0.55,"Axle spacer L0.184");
    stock(context,id+"item103",vector(0,-1.5),0.46,0.165,true,false,0.68,0.55,"Axle spacer L0.165");
    stock(context,id+"item104",vector(0,1.5),-0.938,1.876,true,true,0.68,0.55,"1/2 RH tapped L1.876");
    stock(context,id+"item105",vector(0,1.5),-1.063,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item106",vector(0,1.5),0.938,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item107",vector(5.422761745,5.75),-2.15,4.3,true,true,0.68,0.55,"1/2 RH tapped L4.3");
    stock(context,id+"item108",vector(5.422761745,5.75),-2.275,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item109",vector(5.422761745,5.75),2.15,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item110",vector(5.422761745,5.75),-1.15,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item111",vector(5.422761745,5.75),0.938,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item112",vector(5.422761745,5.75),0.536,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item113",vector(5.422761745,5.75),-0.625,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item114",vector(5.422761745,5.75),-0.084,0.168,true,false,0.68,0.55,"Axle spacer L0.168");
    stock(context,id+"item115",vector(9.484632126,7.75),-2.15,4.3,true,true,0.68,0.55,"1/2 RH tapped L4.3");
    stock(context,id+"item116",vector(9.484632126,7.75),-2.275,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item117",vector(9.484632126,7.75),2.15,0.125,true,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item118",vector(9.484632126,7.75),-1.15,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item119",vector(9.484632126,7.75),0.938,0.212,true,false,0.675,0.55,"Hub spacer L0.212");
    stock(context,id+"item120",vector(9.484632126,7.75),0.536,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item121",vector(9.484632126,7.75),-0.625,0.709,true,false,0.68,0.55,"Axle spacer L0.709");
    stock(context,id+"item122",vector(0,1.5),-0.625,0.089,true,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item123",vector(0,1.5),-0.084,0.184,true,false,0.68,0.55,"Axle spacer L0.184");
    stock(context,id+"item124",vector(0,1.5),0.46,0.165,true,false,0.68,0.55,"Axle spacer L0.165");
    stock(context,id+"item125",vector(1.5,4),10.187,1.776,false,true,0.68,0.55,"1/2 RH tapped L1.776");
    stock(context,id+"item126",vector(1.5,4),10.062,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item127",vector(1.5,4),11.963,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item128",vector(8.672002789,7.25),-10.563,22.124,false,true,0.68,0.55,"1/2 RH tapped L22.124");
    stock(context,id+"item129",vector(8.672002789,7.25),-10.688,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item130",vector(8.672002789,7.25),11.561,0.125,false,false,0.69,0.201,"End cap L0.125");
    stock(context,id+"item131",vector(1.5,4),10.5,0.17,false,false,0.68,0.55,"Axle spacer L0.17");
    stock(context,id+"item132",vector(1.5,4),11.03,0.079,false,false,0.68,0.55,"Axle spacer L0.079");
    stock(context,id+"item133",vector(1.5,4),11.561,0.089,false,false,0.68,0.55,"Axle spacer L0.089");
    stock(context,id+"item134",vector(8.672002789,7.25),10.5,0.609,false,false,0.68,0.55,"Axle spacer L0.609");
    var s135=section(context,id+"item135",-9.95,false);
    circleAt(s135,"od",vector(8.672002789,7.25),0.875);
    circleAt(s135,"id",vector(8.672002789,7.25),0.8125);
    finish(context,id+"item135",s135,19.9,"1.75 x .0625 CF tube L19.90",dark,axisY);
    var s136=section(context,id+"item136",-9.93,false);
    circleAt(s136,"od",vector(8.672002789,7.25),1);
    circleAt(s136,"id",vector(8.672002789,7.25),0.875);
    finish(context,id+"item136",s136,19.86,"Silicone 1.75 ID L19.86",dark,axisY);
    var s137=section(context,id+"item137",-9.95,false);
    circleAt(s137,"od",vector(8.672002789,7.25),0.8105);
    polyHex(s137,vector(8.672002789,7.25),0.252);
    finish(context,id+"item137",s137,0.92,"Bonded hex hub",gold,axisY);
    stock(context,id+"item138",vector(8.672002789,7.25),-10.25,0.3,false,false,0.68,0.55,"Axle spacer L0.3");
    var s139=section(context,id+"item139",9.03,false);
    circleAt(s139,"od",vector(8.672002789,7.25),0.8105);
    polyHex(s139,vector(8.672002789,7.25),0.252);
    finish(context,id+"item139",s139,0.92,"Bonded hex hub",gold,axisY);
    stock(context,id+"item140",vector(8.672002789,7.25),9.95,0.3,false,false,0.68,0.55,"Axle spacer L0.3");
    stock(context,id+"item141",vector(-1.9,1.5),0.46,0.19625,true,false,0.475,0.326,"Spline spacer L0.19625");
    stock(context,id+"item142",vector(-1.9,1.5),-0.59575,0.69575,true,false,0.475,0.326,"Spline spacer L0.69575");
    stock(context,id+"item143",vector(-0.5,4),10.46875,0.20125,false,false,0.475,0.326,"Spline spacer L0.20125");
    stock(context,id+"item144",vector(-0.5,4),11.03,0.69075,false,false,0.475,0.326,"Spline spacer L0.69075");
});
annotation { "Feature Type Name" : "04 | Involute gears and SplineXS pinions" }
export const gearsOP = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    wheelDrive(context,id+"item145",vector(0,1.5),0.1,0.36,true,60,0,false,[vector(1.554924538,0.015319319),vector(1.541800039,0.021102335),vector(1.528658558,0.026537639),vector(1.515503641,0.031613425),vector(1.502338922,0.036315456),vector(1.489168161,0.040626184),vector(1.475995296,0.044523376),vector(1.462824533,0.047977816),vector(1.449660516,0.050949066),vector(1.436508682,0.053376548),vector(1.434218706,0.097071899),vector(1.447044752,0.100860824),vector(1.459826074,0.105191812),vector(1.472563599,0.110004048),vector(1.485256935,0.11525683),vector(1.497904951,0.120920662),vector(1.510506056,0.126973023),vector(1.523058346,0.133396067),vector(1.535559692,0.140175255),vector(1.548007803,0.147298474)],"60T 20DP RH W0.36");
    wheelDrive(context,id+"item146",vector(0,-1.5),0.1,0.36,true,60,3,false,[vector(1.551991817,0.096676787),vector(1.538582645,0.101764994),vector(1.525174712,0.106505077),vector(1.511772177,0.110885432),vector(1.498379415,0.114892031),vector(1.485001098,0.118507547),vector(1.471642322,0.121709984),vector(1.458308818,0.124470384),vector(1.445007339,0.126748612),vector(1.431746484,0.128484453),vector(1.427172808,0.172000073),vector(1.43978298,0.176455069),vector(1.452320119,0.181449044),vector(1.464788335,0.186921315),vector(1.477189365,0.192831217),vector(1.489523626,0.199149233),vector(1.501790706,0.20585279),vector(1.513989636,0.212923968),vector(1.526119055,0.220348135),vector(1.538177306,0.228113076)],"60T 20DP RH W0.36");
    wheelDrive(context,id+"item147",vector(-1.9,1.5),0.1,0.36,true,16,11.25,false,[vector(0.443941093,0.099706098),vector(0.434066088,0.103386221),vector(0.424236281,0.106570709),vector(0.414469443,0.109247685),vector(0.404784632,0.111401052),vector(0.395202936,0.11300808),vector(0.3857489,0.114034852),vector(0.376453626,0.114426315),vector(0.36736358,0.114078241),vector(0.358593604,0.112668464),vector(0.321981195,0.101165014),vector(0.299209554,0.156140619),vector(0.333232604,0.173895334),vector(0.340430777,0.179099781),vector(0.347104535,0.185281288),vector(0.35340048,0.192130846),vector(0.359359456,0.199541896),vector(0.364998397,0.207453519),vector(0.370323933,0.215824375),vector(0.375337223,0.22462348),vector(0.380036173,0.233825977),vector(0.384416615,0.243410899)],"16T 20DP SplineXS W0.36");
    wheelDrive(context,id+"item148",vector(1.5,4),10.67,0.36,false,64,0,false,[vector(1.654928068,0.015430178),vector(1.641808171,0.021153888),vector(1.628672506,0.026549593),vector(1.615524182,0.031606597),vector(1.602366386,0.036312126),vector(1.589202401,0.040650615),vector(1.576035654,0.044602639),vector(1.562869778,0.048143162),vector(1.54970873,0.051238483),vector(1.536557021,0.053840234),vector(1.534435345,0.097027947),vector(1.547268709,0.100906263),vector(1.560062988,0.105276687),vector(1.572818435,0.110090643),vector(1.585534414,0.115314203),vector(1.598209764,0.120922098),vector(1.61084298,0.126894658),vector(1.623432318,0.133216073),vector(1.63597586,0.139873315),vector(1.648471559,0.146855439)],"64T 20DP RH W0.36");
    wheelDrive(context,id+"item149",vector(-0.5,4),10.67,0.36,false,16,11.25,false,[vector(0.443941093,0.099706098),vector(0.434066088,0.103386221),vector(0.424236281,0.106570709),vector(0.414469443,0.109247685),vector(0.404784632,0.111401052),vector(0.395202936,0.11300808),vector(0.3857489,0.114034852),vector(0.376453626,0.114426315),vector(0.36736358,0.114078241),vector(0.358593604,0.112668464),vector(0.321981195,0.101165014),vector(0.299209554,0.156140619),vector(0.333232604,0.173895334),vector(0.340430777,0.179099781),vector(0.347104535,0.185281288),vector(0.35340048,0.192130846),vector(0.359359456,0.199541896),vector(0.364998397,0.207453519),vector(0.370323933,0.215824375),vector(0.375337223,0.22462348),vector(0.380036173,0.233825977),vector(0.384416615,0.243410899)],"16T 20DP SplineXS W0.36");
});
annotation { "Feature Type Name" : "05 | HTD 5M pulleys and 9 mm belts" }
export const beltsOP = defineFeature(function(context is Context,id is Id,definition is map)
precondition {}
{
    wheelDrive(context,id+"item150",vector(1.5,4),11.142,0.386,false,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s151=section(context,id+"item151",11.109,false);
    circleAt(s151,"od",vector(1.5,4),0.694);
    polyHex(s151,vector(1.5,4),0.252);
    finish(context,id+"item151",s151,0.033,"5M guide flange",gold,axisY);
    var s152=section(context,id+"item152",11.528,false);
    circleAt(s152,"od",vector(1.5,4),0.694);
    polyHex(s152,vector(1.5,4),0.252);
    finish(context,id+"item152",s152,0.033,"5M guide flange",gold,axisY);
    wheelDrive(context,id+"item153",vector(8.672002789,7.25),11.142,0.386,false,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s154=section(context,id+"item154",11.109,false);
    circleAt(s154,"od",vector(8.672002789,7.25),0.694);
    polyHex(s154,vector(8.672002789,7.25),0.252);
    finish(context,id+"item154",s154,0.033,"5M guide flange",gold,axisY);
    var s155=section(context,id+"item155",11.528,false);
    circleAt(s155,"od",vector(8.672002789,7.25),0.694);
    polyHex(s155,vector(8.672002789,7.25),0.252);
    finish(context,id+"item155",s155,0.033,"5M guide flange",gold,axisY);
    runBelt(context,id+"item156",vector(1.5,4),vector(8.672002789,7.25),-11.335,false);
    wheelDrive(context,id+"item157",vector(0,-1.5),-0.503,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s158=section(context,id+"item158",-0.536,true);
    circleAt(s158,"od",vector(0,-1.5),0.694);
    polyHex(s158,vector(0,-1.5),0.252);
    finish(context,id+"item158",s158,0.033,"5M guide flange",gold,up);
    var s159=section(context,id+"item159",-0.117,true);
    circleAt(s159,"od",vector(0,-1.5),0.694);
    polyHex(s159,vector(0,-1.5),0.252);
    finish(context,id+"item159",s159,0.033,"5M guide flange",gold,up);
    wheelDrive(context,id+"item160",vector(5.422761745,-5.75),-0.503,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s161=section(context,id+"item161",-0.536,true);
    circleAt(s161,"od",vector(5.422761745,-5.75),0.694);
    polyHex(s161,vector(5.422761745,-5.75),0.252);
    finish(context,id+"item161",s161,0.033,"5M guide flange",gold,up);
    var s162=section(context,id+"item162",-0.117,true);
    circleAt(s162,"od",vector(5.422761745,-5.75),0.694);
    polyHex(s162,vector(5.422761745,-5.75),0.252);
    finish(context,id+"item162",s162,0.033,"5M guide flange",gold,up);
    runBelt(context,id+"item163",vector(0,-1.5),vector(5.422761745,-5.75),-0.31,true);
    wheelDrive(context,id+"item164",vector(0,1.5),-0.503,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s165=section(context,id+"item165",-0.536,true);
    circleAt(s165,"od",vector(0,1.5),0.694);
    polyHex(s165,vector(0,1.5),0.252);
    finish(context,id+"item165",s165,0.033,"5M guide flange",gold,up);
    var s166=section(context,id+"item166",-0.117,true);
    circleAt(s166,"od",vector(0,1.5),0.694);
    polyHex(s166,vector(0,1.5),0.252);
    finish(context,id+"item166",s166,0.033,"5M guide flange",gold,up);
    wheelDrive(context,id+"item167",vector(5.422761745,5.75),-0.503,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s168=section(context,id+"item168",-0.536,true);
    circleAt(s168,"od",vector(5.422761745,5.75),0.694);
    polyHex(s168,vector(5.422761745,5.75),0.252);
    finish(context,id+"item168",s168,0.033,"5M guide flange",gold,up);
    var s169=section(context,id+"item169",-0.117,true);
    circleAt(s169,"od",vector(5.422761745,5.75),0.694);
    polyHex(s169,vector(5.422761745,5.75),0.252);
    finish(context,id+"item169",s169,0.033,"5M guide flange",gold,up);
    runBelt(context,id+"item170",vector(0,1.5),vector(5.422761745,5.75),-0.31,true);
    wheelDrive(context,id+"item171",vector(5.422761745,-5.75),0.117,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s172=section(context,id+"item172",0.084,true);
    circleAt(s172,"od",vector(5.422761745,-5.75),0.694);
    polyHex(s172,vector(5.422761745,-5.75),0.252);
    finish(context,id+"item172",s172,0.033,"5M guide flange",gold,up);
    var s173=section(context,id+"item173",0.503,true);
    circleAt(s173,"od",vector(5.422761745,-5.75),0.694);
    polyHex(s173,vector(5.422761745,-5.75),0.252);
    finish(context,id+"item173",s173,0.033,"5M guide flange",gold,up);
    wheelDrive(context,id+"item174",vector(9.484632126,-7.75),0.117,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s175=section(context,id+"item175",0.084,true);
    circleAt(s175,"od",vector(9.484632126,-7.75),0.694);
    polyHex(s175,vector(9.484632126,-7.75),0.252);
    finish(context,id+"item175",s175,0.033,"5M guide flange",gold,up);
    var s176=section(context,id+"item176",0.503,true);
    circleAt(s176,"od",vector(9.484632126,-7.75),0.694);
    polyHex(s176,vector(9.484632126,-7.75),0.252);
    finish(context,id+"item176",s176,0.033,"5M guide flange",gold,up);
    runBelt(context,id+"item177",vector(5.422761745,-5.75),vector(9.484632126,-7.75),0.31,true);
    wheelDrive(context,id+"item178",vector(5.422761745,5.75),0.117,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s179=section(context,id+"item179",0.084,true);
    circleAt(s179,"od",vector(5.422761745,5.75),0.694);
    polyHex(s179,vector(5.422761745,5.75),0.252);
    finish(context,id+"item179",s179,0.033,"5M guide flange",gold,up);
    var s180=section(context,id+"item180",0.503,true);
    circleAt(s180,"od",vector(5.422761745,5.75),0.694);
    polyHex(s180,vector(5.422761745,5.75),0.252);
    finish(context,id+"item180",s180,0.033,"5M guide flange",gold,up);
    wheelDrive(context,id+"item181",vector(9.484632126,7.75),0.117,0.386,true,20,0,true,[vector(0.625,-0.076),vector(0.592,-0.073),vector(0.548,-0.059),vector(0.533,-0.048),vector(0.522,-0.03),vector(0.517,-0.014),vector(0.517,0.014),vector(0.522,0.03),vector(0.533,0.048),vector(0.548,0.059),vector(0.592,0.073),vector(0.625,0.076)],"20T 5M RH W0.386");
    var s182=section(context,id+"item182",0.084,true);
    circleAt(s182,"od",vector(9.484632126,7.75),0.694);
    polyHex(s182,vector(9.484632126,7.75),0.252);
    finish(context,id+"item182",s182,0.033,"5M guide flange",gold,up);
    var s183=section(context,id+"item183",0.503,true);
    circleAt(s183,"od",vector(9.484632126,7.75),0.694);
    polyHex(s183,vector(9.484632126,7.75),0.252);
    finish(context,id+"item183",s183,0.033,"5M guide flange",gold,up);
    runBelt(context,id+"item184",vector(5.422761745,5.75),vector(9.484632126,7.75),0.31,true);
});
