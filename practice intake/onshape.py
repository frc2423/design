from check_onshape import *
import sys, os
os.chdir(Path(__file__).parent)
w=f"/d/{DOC}/w/{WORKSPACE}"
ps="/api/partstudios"+w+"/e/"+STUDIO
def call(path,obj=None,method=None,mime="application/json"):
    method=method or ("POST" if obj is not None else "GET")
    access,secret=credentials()
    date=email.utils.formatdate(usegmt=True)
    nonce=secrets.token_hex(13)[:25]
    message="\n".join([method,nonce,date,mime,*path.partition("?")[::2],""]).lower()
    sig=base64.b64encode(hmac.digest(secret.encode(),message.encode(),"sha256")).decode()
    conn=http.client.HTTPSConnection("cad.onshape.com",timeout=300)
    body=obj if isinstance(obj,bytes) or obj is None else json.dumps(obj).encode()
    conn.request(method,path,body,{"Date":date,"On-Nonce":nonce,"Content-Type":mime,"Accept":"application/json","Authorization":f"On {access}:HmacSHA256:{sig}"})
    r=conn.getresponse()
    b=r.read()
    if r.status>=300: raise SystemExit((r.status,b[:450] if access.encode() not in b and secret.encode() not in b else "error"))
    return json.loads(b or b'{}')
mode=sys.argv[1]
fid="e7ff235114995955229b001b"
fs="/api/featurestudios"+w+"/e/"+fid
if mode=="report":
    r=call(ps+"/features")
    for f in r["features"]:
        m=f["message"]
        print(m["featureType"],m["namespace"],[p["message"].get("expression") for p in m["parameters"]])
    print([(x["key"],x["value"]["message"]["featureStatus"]) for x in r["featureStates"]])
    print(call(ps+"/boundingboxes"))
assembly="/api/assemblies"+w+"/e/7e3ed05dc23c794b7a14415a"
if mode=="assembly":
    a=call(assembly)["rootAssembly"]
    print(len(a["instances"]),list(a.keys()))
if mode=="collisions":
    script="""function(context is Context, queries is map) {
    var q=qBodyType(qEverything(EntityType.BODY),BodyType.SOLID);
    var hits=evCollision(context,{"tools":q,"targets":q});
    var pairs=[];
    for(var h in hits) if(h["type"]==ClashType.INTERFERE && h.toolBody!=h.targetBody)
        pairs=append(pairs,[getProperty(context,{"entity":h.toolBody,"propertyType":PropertyType.NAME}),getProperty(context,{"entity":h.targetBody,"propertyType":PropertyType.NAME})]);
    return pairs;
    }"""
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    print(r["notices"][:1]);print(set(tuple(sorted(y["message"]["value"] for y in x["message"]["value"])) for x in r["result"]["message"]["value"]))


if mode=="audit":
    layout=call(ps+"/features")
    print([(x["key"],x["value"]["message"]["featureStatus"]) for x in layout["featureStates"]])
    print("Studio source matches:",call(fs)["contents"].strip()==Path("intake.fs").read_text(encoding="utf-8-sig").strip())
    a=call(assembly)
    print("Assembly instances",len(a["rootAssembly"]["instances"]),"occurrences",len(a.get("occurrences",[])))
    script="""function(context is Context, queries is map) {
        var g=getVariable(context,"intake");
        return [norm(g.f-g.r),atan2(g.f[1]-g.r[1],g.f[0]-g.r[0])/degree,g.f[1]-37.375,g.stop[1]-0.5-g.f[1]-2,norm(g.j-g.r),norm(g.h-g.f),norm(g.j-g.h),norm(g.m-g.j)];
    }"""
    r=call(ps+"/featurescript",dict(script=script,queries=[]))
    print("Spacing, angle, front height, clearance, belt centers, gear centers", [x["message"]["value"] for x in r["result"]["message"]["value"]])
if mode=="vendor_names":
    for e in ["821d0cc5332058c1344262fc","0a0292a87c54ab49f1b89ea1"]:
        print([p["name"] for p in call("/api/parts"+w+"/e/"+e)])
lib={"wheel":"/d/8293a9c30ec90f3f3078fde2/v/f080f573743e308adfbe756d/e/8e274a735cb1225bea5338ee","motor":"/d/1e490f667f2060acc06d66b0/v/10c0d00e492c5231f90f1b24/e/f1f0f9c5f908d4c8913aa92d","plug":"/d/b0e317da377b0565c96fc265/v/4a7c76d786b648b09dc8e6ce/e/0e4d5b4deb977946a961895c"}
if mode=="lib":
    for key,path in lib.items():
        try:
            es=call("/api/documents"+path.split("/e/")[0]+"/elements")
            print(key,[(x["name"],x["type"],x["id"],x["microversionId"]) for x in es if x["id"]==path[-24:] or (key=="motor" and "44" in x["name"])][:8])
            cfg=call("/api/elements"+path+"/configuration")
            for item in cfg["configurationParameters"]:
                m=item["message"]
                print(m["parameterId"],m.get("parameterName"),m.get("defaultValue"),[(o["message"].get("option"),o["message"].get("optionName")) for o in m.get("options",[]) if any(t in str(o) for t in ["3480","Green","35A","4\"","2 x","1/16","44"])][:6])
        except SystemExit as ex:print(ex)
if mode=="dims":
    for key in ["wheel","plug"]:
        p="/api/partstudios"+lib[key]
        print(key,call(p+"/boundingboxes"),[(x["name"],x["partId"]) for x in call("/api/parts"+lib[key])])
    a=call("/api/assemblies"+lib["motor"])
    print([(x.get("name"),x.get("elementId"),x.get("documentId"),x.get("configuration"),x.get("partId")) for x in a["rootAssembly"]["instances"]][:10])
    print(str(a.get("rootAssembly",{}).get("occurrences"))[:600])
if mode=="mref":
    a=call("/api/assemblies"+lib["motor"])["rootAssembly"]["instances"][0]
    print(a)
    print(str(call("/api/partstudios"+ps.split("partstudios")[1].replace(STUDIO,"4e52a35bc74630a68272b7c6")+"/features")["features"][0])[:500])
lib["x44"]="/d/15710549e439233462c28b22/v/d30a4e26d86f871b72651e91/e/a34a21b2bfa0e199c0b98c91"
if mode=="geometry":
    print([(e["name"],e["microversionId"]) for e in call("/api/documents"+lib["x44"].split("/e/")[0]+"/elements") if e["id"]==lib["x44"][-24:]])
    for k in ["plug","wheel","x44"]:
        p="/api/partstudios"+lib[k]
        if k=="x44":print(call(p+"/boundingboxes"),[x["name"] for x in call("/api/parts"+lib[k])])
        b=call(p+"/bodydetails")["bodies"][0]
        print(k,str(b["faces"][0]["surface"])[:300])
        for f in b["faces"]:
            s=f["surface"]
            if s.get("type")=="cylinder" and k!="wheel" and (k=="plug" or abs(s["radius"]-.0024)<.0006):
                print([round(v/.0254,4) for v in s["origin"]],s["axis"],round(s["radius"]/.0254,4))
            if k=="wheel" and s["type"]=="plane" and abs(s["normal"][1])<0.01 and max(abs(t) for t in s["origin"])<.015:print(s["normal"])
if mode=="replace":
    src=Path("intake.fs").read_text(encoding="utf-8-sig")
    live=call(fs)
    if live["contents"].strip()!=src.strip():sys.exit("Source changed")
    def linked(k,path,m):
        return k+'::import(path : "'+'/'.join(path.split('/')[2::2])+'", version : "'+m+'");'
    lines=src.splitlines()
    lines[2:4]=[linked("wheel",lib["wheel"],"06cf4ddcbe6f902d82d5a77e"),linked("motor",lib["x44"],"6adf3538bca1b04a38578014"),linked("sds",lib["plug"],"8f16e3724ac11e37d0e0d0a4")]
    t="\n".join(lines)
    t=t[:t.index("    var center=transform")]+t[t.index("    for(var p in [g.r,g.f])"):]
    t=t.replace('*rot*clock*center','').replace('Vendor wheels and motor','FRCDesignLib | AndyMark and Kraken X44')
    t=t[:t.index("    for(var body in evaluateQuery")]+t[t.index("    var drive=newInstantiator"):]
    t=t.replace('z*60*degree','(z*60+180)*degree')
    t=t[:t.index('            var s=sketch(context,i,side<0?-5:6)')]+'''            var plugs=newInstantiator(i+"sds");
            var turn=rotationAround(line(vector(0,0,0)*inch,vector(1,0,0)),side*90*degree);
            addInstance(plugs,sds::build,{"transform":transform(xyz(p,side*6))*turn});
            instantiate(context,plugs);
'''+t[t.index('            var start=xyz'):]
    t=t.replace('side*5.5','side*5.75').replace('start+down*0.55','start+down*0.064')
    if "sds::import" not in t:sys.exit("missing source")
    call(fs,dict(contents=t,sourceMicroversion=live["sourceMicroversion"],rejectMicroversionSkew=True))
    specs=call(fs+"/featurespecs")["featureSpecs"]
    print(len(specs),flush=True)
    ok=len(specs)==6
    if ok:
        d=call(ps+"/features")
        print([s["value"]["message"]["featureStatus"] for s in d["featureStates"]])
        ok=all(s["value"]["message"]["featureStatus"]=="OK" for s in d["featureStates"])
    if ok:
        Path("intake.fs").write_text(t,encoding="utf-8")
        print("Applied")
    else:
        if call(fs)["contents"].strip()==t.strip():call(fs,dict(contents=src))
        print("Library revision failed validation")
if mode=="inventory":
    from collections import Counter
    parts=call("/api/parts"+w+"/e/"+STUDIO)
    print(len(parts),Counter(x["name"] for x in parts if any(y in x["name"].lower() for y in ["kraken","plug","wheel","hub","tread","chamfer","combine"])))
    print([(x["message"]["name"],x["message"]["featureType"]) for x in call(ps+"/features")["features"]])
if mode=="label":
    d=call(ps+"/features")
    f=next(x for x in d["features"] if x["message"]["featureType"]=="rollers")
    f["message"]["name"]="FRCDesignLib | AndyMark wheels and Kraken X44"
    print(call(ps+"/features/featureid/"+f["message"]["featureId"],dict(feature=f)).get("featureState"))
