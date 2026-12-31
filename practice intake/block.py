from onshape import *
target="5086866111d5f30e028cfb00"
base=w+"/e/"+target
bp="/api/partstudios"+base
config="/api/elements"+base+"/configuration"
def elements():return call("/api/documents"+w+"/elements")
if mode=="checkblock":
    print([(a["name"],a["id"],a["type"]) for a in elements() if a["id"]==target or a["type"]=="Feature Studio"])
    print([(a['message']['name'],a['message']['featureType']) for a in call(bp+'/features')['features']])
    print(str(call(config))[:900])
if mode=="examplesblock":
    print(str(call('/api/elements/d/8293a9c30ec90f3f3078fde2/v/f080f573743e308adfbe756d/e/8e274a735cb1225bea5338ee/configuration'))[:800])
    print(str(call(ps+'/features')['features'][0])[:1300])
if mode=="newblock":
    assert not call(bp+"/features")["features"]
    assert not any(a["name"]=="Intake block tools" for a in elements())
    print(call("/api/featurestudios"+w,dict(name="Intake block tools")))
bf="/api/featurestudios"+w+"/e/5f8554553a61287ccd56b247"
if mode=="schemaBlock":
    data=call("/api/openapi")
    for k,v in data['components']['schemas'].items():
        if 'ConfigurationParameterQuantity' in k or 'QuantityRange' in k:print(k,str(v)[:1200])
if mode=="confSchema":
    data=call("/api/openapi")
    for k in ['BTMConfigurationParameter-819','GBTQuantityType']:
        print(str(data['components']['schemas'][k])[:1200])
    print(str(call(bf))[:450])
settings=[
('rollerSpacing','Roller center distance',5,5.5,6),
('rollerRise','Front roller rise',10,14,18),
('frontHeight','Front axle above shelf',6,8.125,11),
('shelfHeight','Shelf above floor',0,37.375,60),
('stopClearance','Stop above front tread',5,6,9),
('wheelPitch','Wheel pitch along shaft',1.2,1.8,2.2),
('insideWidth','Inside frame width',11,12,16)]
def varpar(k,name,low,val,high):
    a=k=='rollerRise'
    return dict(type=1826,typeName="BTMConfigurationParameterQuantity",message=dict(parameterId=k,parameterName=k,parameterType='QUANTITY',quantityType='ANGLE' if a else 'LENGTH',rangeAndDefault=dict(type=181,typeName='BTQuantityRange',message=dict(minValue=low,maxValue=high,defaultValue=val,units='degree' if a else 'inch'))))
if mode=="blockvars":
    cfg=call(config)
    assert not cfg['configurationParameters'] and not call(bp+'/features')['features']
    cfg['configurationParameters']=[varpar(*x) for x in settings]
    cfg["rejectMicroversionSkew"]=True
    call(config,cfg)
if mode in ["blockvars","readvars"]:
    c=call(config)
    print(str(c["configurationParameters"][:2])[:1250],str(c["currentConfiguration"])[:550])
blockfile=Path("intake-block.fs")
names=dict(blockLayout="01 | Layout · configurable dimensions",blockRollers="02 | Wheel discs and motor envelope",blockFrame="03 | Plate blanks, crossmembers and stop",blockAxles="04 | Shafts and bridge standoffs",blockDrive="05 | Gear pitch disks and belt runs")
if mode=="insertblock":
    specs=call(bf+'/featurespecs')['featureSpecs']
    ns=specs[0]["message"]["namespace"]
    for key,name in names.items():
        existing=call(bp+"/features")
        keys=[a["message"]["featureType"] for a in existing["features"]]
        assert keys==list(names)[:len(keys)]
        if key in keys:continue
        pars=[] if key!="blockLayout" else [dict(type=147,typeName="BTMParameterQuantity",message=dict(parameterId=k,expression="#"+k)) for k,*_ in settings]
        feat=dict(type=134,typeName="BTMFeature",message=dict(featureType=key,namespace=ns,name=name,parameters=pars))
        r=call(bp+"/features",dict(feature=feat,sourceMicroversion=existing["sourceMicroversion"],rejectMicroversionSkew=True))
        print(key,r["featureState"],flush=True)
        if r["featureState"]["message"]["featureStatus"]=="ERROR":break
from urllib.parse import quote
def verify(values):
    query="" if not values else "?configuration="+quote(";".join(k+"="+str(v)+(" deg" if k=="rollerRise" else " in") for (k,*_),v in zip(settings,values)),safe='')
    d=call(bp+"/features"+query)
    print([(f['message']['name'],f['message']['featureId']) for f in d['features']],[(a['key'],a['value']['message']['featureStatus']) for a in d['featureStates'] if a['value']['message']['featureStatus']!='OK'],flush=True)
    script="""function(context is Context,queries is map){
    var g=getVariable(context,"block");
    var q=qBodyType(qEverything(EntityType.BODY),BodyType.SOLID);
    var out=[norm(g.f-g.r),atan2(g.f[1]-g.r[1],g.f[0]-g.r[0])/degree,g.f[1]-g.shelf,g.shelf,g.stop[1]-g.f[1]-2.5,g.pitch,2*g.w,norm(g.j-g.r)*25.4,norm(g.h-g.f)*25.4,norm(g.j-g.h),norm(g.j-g.m),size(evaluateQuery(context,q))];
    for(var h in evCollision(context,{"tools":q,"targets":q}))
        if(h["type"]==ClashType.INTERFERE && h.toolBody!=h.targetBody)
            out=append(out,getProperty(context,{"entity":h.toolBody,"propertyType":PropertyType.NAME})~" / "~getProperty(context,{"entity":h.targetBody,"propertyType":PropertyType.NAME}));
    return out;}"""
    r=call(bp+"/featurescript"+query,dict(script=script,queries=[]))
    print(str(r["notices"])[:400])
    vals=[x["message"]["value"] for x in r["result"]["message"]["value"]]
    print(vals[:20])
    expected=(values or [x[3] for x in settings])+[100,100,2,1.4,45]
    assert len(vals)==12 and all(abs(a-b)<1e-6 for a,b in zip(vals,expected))
if mode=="defaultblock":verify([])
if mode=="variantblock":verify([5.75,16,8.5,36,6.5,1.9,13])
if mode=="blockparts":
    from collections import Counter
    print(Counter(p["name"] for p in call("/api/parts"+base)))
    print([(x["message"]["parameterId"],x["message"]["expression"]) for x in call(config)["currentConfiguration"]])
    print("Matches local",blockfile.read_text(encoding="utf8").strip()==call(bf)["contents"].strip())
if mode=="layoutcheck":
    d=call(bp+'/features')
    print([a["message"]["featureType"] for a in d["features"]])
    print(str(call(bp+"/featurescript",dict(script='function(context is Context,queries is map){var g=getVariable(context,"block");return [g.shelf,g.f[1],g.pitch];}',queries=[])))[:550])
if mode=="blockview":
    import math
    a=math.radians(36);b=math.radians(21)
    ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
    mat=[ca,sa,0,0,-sa*sb,ca*sb,cb,-1.24*cb,sa*cb,-ca*cb,sb,-1.24*sb]
    r=call(bp+'/shadedviews?viewMatrix='+','.join(str(i) for i in mat)+'&outputWidth=820&outputHeight=730&pixelSize=0.00072&edges=show&showAllParts=true')
    Path("block-view.png").write_bytes(base64.b64decode(r['images'][0]))


