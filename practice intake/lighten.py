from onshape import *
doc="/d/028ca8fb10baf53e1f6fce96"
if mode=="list":
    print([(x["name"],x["id"]) for x in call("/api/documents"+doc+"/w/b1250a450d0ba88f0a8b1811/elements") if "light" in x["name"].lower()])
    print([(v["name"],v["id"]) for v in call("/api/documents"+doc+"/versions")][-5:])
v=doc+"/v/821c8b51ed0953526b51926e"
eid="a8b9e45297aac9f5688c871d"
if mode=="spec":
    print([(x["type"],x["microversionId"]) for x in call("/api/documents"+v+"/elements") if x["id"]==eid])
    src=call("/api/featurestudios"+v+"/e/"+eid)["contents"]
    print(src[:3400])
    print([l.strip() for l in src.splitlines() if 'definition.' in l][30:55])
if mode=="example":
    print(call("/api/featurestudios"+v+"/e/"+eid)["contents"][3390:4850])
    for a in call("/api/partstudios"+v+"/e/ef08c3ab65c0c74bdd957fed/features")["features"]:
        m=a["message"]
        if m["featureType"]=="lighteningGen":
            print([(p["type"],p["message"]["parameterId"],p["message"].get("value"),p["message"].get("expression")) for p in m["parameters"]])
            print(str(next(p for p in m["parameters"] if p["message"]["parameterId"]=="face"))[:450]);break
def measures():
    script="""function(context is Context,queries is map){
    var out=[];
    for(var b in evaluateQuery(context,qBodyType(qEverything(EntityType.BODY),BodyType.SOLID))){
        var n=getProperty(context,{"entity":b,"propertyType":PropertyType.NAME});
        if(n=="Drive cheek | 1/4 Al" || n=="Idle cheek | 1/4 Al"){
            var faces=qOwnedByBody(b,EntityType.FACE);
            var f=evaluateQuery(context,qLargest(faces))[0];
            out=append(out,[n,evVolume(context,{"entities":b})/inch^3,size(evaluateQuery(context,faces)),f.transientId]);}}
    return out;
    }"""
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    if r["notices"]:print(str(r["notices"])[:350])
    print([[j["message"]["value"] for j in row["message"]["value"]] for row in r["result"]["message"]["value"]])
if mode=="measure":measures()
def status():
    d=call(ps+"/features")
    print([(a["message"]["name"],a["message"]["featureId"]) for a in d["features"][-4:]],[(a["key"],a["value"]["message"]["featureStatus"]) for a in d["featureStates"] if a["value"]["message"]["featureStatus"]!="OK"])
    return d
def source(t):
    old=call(fs)
    if old["contents"].strip()!=Path("intake.fs").read_text(encoding="utf-8-sig").strip():sys.exit("source changed")
    call(fs,dict(contents=t,sourceMicroversion=old["sourceMicroversion"],rejectMicroversionSkew=True))
    specs=call(fs+"/featurespecs")["featureSpecs"]
    if len(specs)<6:
        if call(fs)["contents"].strip()==t.strip():call(fs,dict(contents=old["contents"]))
        sys.exit("Compilation failed, restored previous source")
    Path("intake.fs").write_text(t,encoding="utf-8")
def add_feature(ft,ns,name,pars):
    feat=dict(type=134,typeName="BTMFeature",message=dict(featureType=ft,namespace=ns,name=name,parameters=pars))
    r=call(ps+"/features",dict(feature=feat))
    print(r["feature"]["message"]["featureId"],r.get("featureState"),flush=True)
if mode=="ribs":
    t=Path("intake.fs").read_text(encoding="utf-8-sig")
    if 'export const cheekRibs' not in t:
        t=t[:t.index('        outline(s,"window"')]+'        if(side<0)\n'+t[t.index('        {\n            outline(s,"lower"'):]
        t=re.sub(r'            outline\(s,"lower".*?;\n','',t).replace('Pocketed cheeks','Side plates')
        t+="""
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
            links=concatenateArrays([links,[[g.r,g.j],[g.f,g.h],[g.j,g.h],[g.j,pp[0]],[g.j,pp[1]],[g.h,pp[1]],[g.h,pp[2]],[g.h,pp[3]],[g.m,mp[3]],[g.m,pp[3]],[pp[3],mp[1]],[pp[0],mp[2]],[pp[2],mp[1]],[pp[1],g.r],[pp[1],g.f],[g.m,g.j]]]);
        else
            links=concatenateArrays([links,[[g.r,mp[2]],[g.r,mp[1]],[g.f,mp[3]],[g.f,mp[1]]]]);
        for(var j=0;j<size(links);j+=1)
            skLineSegment(s,"web"~j,{"start":links[j][0]*inch,"end":links[j][1]*inch});
        skSolve(s);
        setVariable(context,side<0?"driveLines":"idleLines",qCreatedBy(i+"s",EntityType.EDGE));
    }
});
"""
        source(t)
    if not any(a["message"]["featureType"]=="cheekRibs" for a in status()["features"]):
        add_feature("cheekRibs",call(fs+"/featurespecs")["featureSpecs"][0]["message"]["namespace"],"06 | Bearing and crossmember rib paths",[])
    measures()
ns="d028ca8fb10baf53e1f6fce96::v821c8b51ed0953526b51926e::ea8b9e45297aac9f5688c871d::me7d7225eb0f1ed415f858f26"
def selections(side):
    script="""function(context is Context,queries is map){
    var out=[];
    for(var b in evaluateQuery(context,qBodyType(qEverything(EntityType.BODY),BodyType.SOLID))){
        if(getProperty(context,{"entity":b,"propertyType":PropertyType.NAME})=="TARGET"){
            var faces=qGeometry(qOwnedByBody(b,EntityType.FACE),GeometryType.PLANE);
            for(var f in evaluateQuery(context,faces)){
                var pl=evPlane(context,{"face":f});
                if(pl.normal[1]*SIGN>0.999)out=append(out,f.transientId);}}}
    for(var edge in evaluateQuery(context,getVariable(context,"LINES")))out=append(out,edge.transientId);
    return out;
    }""".replace("TARGET","Outboard bearing support | 1/8 Al" if side=="Bridge" else side+" cheek | 1/4 Al").replace("SIGN","(-1)" if side!="Idle" else "1").replace("LINES",side.lower()+"Lines")
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    if r["notices"]:print(str(r["notices"])[:300])
    ids=[x["message"]["value"] for x in r["result"]["message"]["value"]]
    print(side,len(ids),ids[:4])
    return ids
def params(side,wall="0.25 in",rib="0.25 in",diam="0.25 in"):
    ids=selections(side)
    if len(ids)<8:sys.exit("Missing selections")
    def param(t,name,k,**kw):
        return dict(type=t,typeName="BTMParameter"+name,message=dict(parameterId=k,**kw))
    def q(k,objs):
        return param(148,"QueryList",k,queries=[dict(type=138,typeName="BTMIndividualQuery",message=dict(geometryIds=[x])) for x in objs])
    return [param(145,"Enum","lighten",enumName="lightenType",namespace=ns,value="MANUAL"),q("face",ids[:1]),q("endBoundEntityFace",[]),q("endBoundEntityVertex",[]),q("excludeRegions",[]),q("entities",[]),q("locations",ids[1:]),param(145,"Enum","endBound",enumName="LightenBoundingType",namespace=ns,value="THROUGH")]+[param(144,"Boolean",k,value=False) for k in ["exclude","overide","multiple"]]+[param(147,"Quantity",k,expression=x) for k,x in [("thickness",wall),("ribThickness",rib),("diameter",diam)]]
if mode in ("Drive","Idle"):
    name="Part Lighten | "+mode+" cheek"
    if not any(a["message"]["name"]==name for a in status()["features"]):
        add_feature("lighteningGen",ns,name,params(mode))
    measures()

if mode=="fix":
    f=next(x for x in status()["features"] if x["message"]["featureId"]=="FVVzSYIC1ts3091_6")
    f["message"]["parameters"]=params("Idle")
    print(call(ps+"/features/featureid/"+f["message"]["featureId"],dict(feature=f)).get("featureState"))
    measures()
if mode=="check":
    status()
    script="""function(context is Context,queries is map){
    var out=[];
    for(var b in evaluateQuery(context,qBodyType(qEverything(EntityType.BODY),BodyType.SOLID))){
        var n=getProperty(context,{"entity":b,"propertyType":PropertyType.NAME});
        if(n=="Drive cheek | 1/4 Al" || n=="Idle cheek | 1/4 Al"){
            var holes=[];
            for(var f in evaluateQuery(context,qGeometry(qOwnedByBody(b,EntityType.FACE),GeometryType.CYLINDER))){
                var cyl=evSurfaceDefinition(context,{"face":f});
                if(abs(evArea(context,{"entities":f})/inch^2-2*PI*cyl.radius/inch*0.25)<0.00001)
                    holes=append(holes,round(cyl.radius/inch*20000));}
            out=append(out,[n,holes]);}}
    return out;
    }"""
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    from collections import Counter
    for row in r["result"]["message"]["value"]:
        n,h=row["message"]["value"]
        print(n["message"]["value"],Counter(x["message"]["value"]/10000 for x in h["message"]["value"]))
    print("assembly",len(call(assembly)["rootAssembly"]["instances"]))
if mode=="support":
    script="""function(context is Context,queries is map){
    var out=[];
    for(var b in evaluateQuery(context,qBodyType(qEverything(EntityType.BODY),BodyType.SOLID))){
        var n=getProperty(context,{"entity":b,"propertyType":PropertyType.NAME});
        if(n=="Drive cheek | 1/4 Al" || n=="Idle cheek | 1/4 Al" || n=="Outboard bearing support | 1/8 Al"){
            var face=qNthElement(qLargest(qOwnedByBody(b,EntityType.FACE)),0);
            var edges=qAdjacent(face,AdjacencyType.EDGE,EntityType.EDGE);
            var holes=[];
            var rest=[];
            var paths=[];
            for(var e in evaluateQuery(context,edges)){
                var a=evCurveDefinition(context,{"edge":e});
                if(a is Circle && abs(evLength(context,{"entities":e})/inch-2*PI*a.radius/inch)<0.000001)
                    holes=append(holes,e);
                else rest=append(rest,e);
                var xy=[];
                for(var pt in evEdgeTangentLines(context,{"edge":e,"parameters":(a is Line) ? [0,1] : range(0,1,19)}))
                    xy=append(xy,[round(pt.origin[0]/inch*1000),round(pt.origin[2]/inch*1000)]);
                paths=append(paths,xy);
            }
            var rows=[];
            for(var h in holes){
                var a=evCurveDefinition(context,{"edge":h});
                var p=a.coordSystem.origin;
                var gap=evDistance(context,{"side0":h,"side1":qUnion(rest)}).distance/inch;
                var web=evDistance(context,{"side0":h,"side1":qSubtraction(qUnion(holes),h)}).distance/inch;
                rows=append(rows,[p[0]/inch,p[2]/inch,a.radius/inch,gap,web]);}
            out=append(out,[n,evVolume(context,{"entities":b})/inch^3,rows,paths]);}}
    return out;
    }"""
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    if r["notices"]:print(str(r["notices"])[:500])
    def unwrap(x):
        val=x["message"]["value"]
        return [unwrap(i) for i in val] if isinstance(val,list) else val
    sys.path.insert(0,str(Path.cwd().parent/".deps"))
    from PIL import Image,ImageDraw
    im=Image.new("RGB",(1200,570),"white")
    for j,(n,vol,holes,paths) in enumerate(unwrap(r["result"])):
        print(n,round(vol,4),len(holes))
        d=ImageDraw.Draw(im)
        def trans(x,y):return (int(220+400*j+x*45),int(557-(y-42.5)*45))
        for path in paths:d.line([trans(x/1000,y/1000) for x,y in path],fill="black",width=2)
        for idx,row in enumerate(holes):
            x,y,rad,gap,web=row
            d.text(trans(x,y),str(idx),fill="red",anchor="mm")
            if idx==0:print("Min edge and web:",min(h[3] for h in holes),min(h[4] for h in holes))
    im.save("plate-review.png")


if mode=="brace":
    t=Path("intake.fs").read_text(encoding="utf-8-sig")
    if "bridgeLines" not in t:
        t=t.replace("[g.m,g.j]]]);","[g.m,g.j],[pp[0],g.r],[pp[2],g.f]]]);")
        t=t.rstrip()[:-3]+"""
    var support=sketch(context,id+"bridge",-7.875);
    var spans=[[g.j,g.h],[pp[0],g.j],[pp[1],g.j],[pp[1],g.h],[pp[2],g.h],[pp[3],g.h],[pp[3],g.j]];
    for(var j=0;j<size(spans);j+=1)
        skLineSegment(support,"strut"~j,{"start":spans[j][0]*inch,"end":spans[j][1]*inch});
    skSolve(support);
    setVariable(context,"bridgeLines",qCreatedBy(id+"bridge"+"s",EntityType.EDGE));
});
"""
        source(t)
    data=status()
    f=next(x for x in data["features"] if x["message"]["featureId"]=="FoMJeZQbnCBpiun_6")
    new=params("Drive","0.25 in","0.29 in")
    for p in f["message"]["parameters"]:
        if p["message"]["parameterId"] in ["locations","ribThickness"]:
            p["message"]=next(x["message"] for x in new if x["message"]["parameterId"]==p["message"]["parameterId"])
    print(call(ps+"/features/featureid/"+f["message"]["featureId"],dict(feature=f)).get("featureState"))
    if not any(a["message"]["name"]=="Part Lighten | Gearbox support" for a in data["features"]):
        add_feature("lighteningGen",ns,"Part Lighten | Gearbox support",params("Bridge","0.19 in","0.22 in","0.1875 in"))
    status()
