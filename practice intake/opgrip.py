from block import *
target="46358a6c1dc3db62ea023c20"
base=w+"/e/"+target
bp="/api/partstudios"+base
config="/api/elements"+base+"/configuration"
def req(*a):
    print("POST" if len(a)>1 else "GET",a[0].split("?")[0],flush=True)
    return call(*a)
if mode=="inspect":
    print([(a["name"],a["id"],a["type"]) for a in req("/api/documents"+w+"/elements")])
if mode=="prepare":
    d=req(bp+'/features')
    cfg=req(config)
    print(len(d['features']),len(cfg['configurationParameters']),d['sourceMicroversion'])
    assert not d['features'] and not cfg['configurationParameters']
    print(req('/api/featurestudios'+w,dict(name="OP 2056 | Fixed gripper tools")))
studio='/api/featurestudios'+w+'/e/fd7f47ba716ca290d8b7bb5a'
src=Path('opgrip.fs').read_text(encoding='utf-8-sig').strip()
settings=[('throat','',6.5,7.5,8.5),('mouth','',10,11.5,12),('topHeight','',6.5,7.25,9),('layerPitch','',2.75,3,3.75)]
names={'opLayout':'01 | Fixed grip layout','opFrame':'02 | Forks, arches and wrist','opSides':'03 | Opposed wheels - X44 / 3.75:1','opTop':'04 | Silicone roller - X44 / 4:1'}
if mode in ['upload','revise']:
    live=req(studio)
    if mode=='upload':assert len(live['contents'])<500
    else:assert live['contents'].strip()==Path('opgrip.last').read_text().strip()
    if live['contents'].strip()!=src:
        result=req(studio,dict(contents=src,sourceMicroversion=live['sourceMicroversion'],rejectMicroversionSkew=True))
        Path('opgrip.last').write_text(src)
        print(list(result))
    if mode=='revise':
        assert result['contents'].strip()==src
        sys.exit(0)
    specs=req(studio+'/featurespecs')['featureSpecs']
    print([(s['message']['featureType'],s['message']['namespace']) for s in specs])
    if specs:Path('opgrip.ns').write_text(specs[0]['message']['namespace'])
if mode=='configure':
    cfg=req(config)
    assert not cfg['configurationParameters']
    cfg['configurationParameters']=[varpar(*x) for x in settings]
    cfg["rejectMicroversionSkew"]=True
    print(list(req(config,cfg)))
if mode=='build':
    ns=Path('opgrip.ns').read_text()
    for key,name in names.items():
        existing=req(bp+'/features')
        keys=[a['message']['featureType'] for a in existing['features']]
        print(keys,[(a['key'],a['value']['message']['featureStatus']) for a in existing['featureStates']])
        assert keys==list(names)[:len(keys)]
        if key in keys:continue
        pars=[] if key!="opLayout" else [dict(type=147,typeName="BTMParameterQuantity",message=dict(parameterId=k,expression="#"+k)) for k,*_ in settings]
        feat=dict(type=134,typeName="BTMFeature",message=dict(featureType=key,namespace=ns,name=name,parameters=pars))
        r=req(bp+"/features",dict(feature=feat,sourceMicroversion=existing["sourceMicroversion"],rejectMicroversionSkew=True))
        print(key,r["featureState"],flush=True)
        if r["featureState"]["message"]["featureStatus"]=="ERROR":break
if mode in ['verify','variant','wide']:
    query={'verify':'','variant':'?configuration='+quote('throat=6.5 in;mouth=12 in;topHeight=9 in;layerPitch=3.75 in',safe=''),'wide':'?configuration='+quote('throat=8.5 in;mouth=10 in;topHeight=6.5 in;layerPitch=2.75 in',safe='')}[mode]
    script="""function(context is Context,queries is map){
    var g=getVariable(context,"opGrip");
    var q=qBodyType(qEverything(EntityType.BODY),BodyType.SOLID);
    var bounds3=evBox3d(context,{"topology":q,"tight":true});
    var out=[size(evaluateQuery(context,q)),g.r*2-4,g.f*2-4,g.top[1],g.pitch,norm(g.top-g.jack)*25.4];
    for(var v in (bounds3.maxCorner-bounds3.minCorner)/inch) out=append(out,v);
    for(var h in evCollision(context,{"tools":q,"targets":q}))
        if(h["type"]==ClashType.INTERFERE && h.toolBody!=h.targetBody)
            out=append(out,getProperty(context,{"entity":h.toolBody,"propertyType":PropertyType.NAME})~" / "~getProperty(context,{"entity":h.targetBody,"propertyType":PropertyType.NAME}));
    return out;}"""
    r=req(bp+'/featurescript'+query,dict(script=script,queries=[]))
    print(str(r['notices'])[:500])
    if r.get('result'):print([x['message']['value'] for x in r["result"]["message"]["value"]][:40])
if mode=='preview':
    import math
    a=math.radians(54);b=math.radians(27)
    ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
    mat=[ca,sa,0,-ca*.05,-sa*sb,ca*sb,cb,-.069*cb+.05*sa*sb,sa*cb,-ca*cb,sb,-.069*sb-.05*sa*cb]
    r=req(bp+'/shadedviews?viewMatrix='+','.join(str(i) for i in mat)+'&outputWidth=1120&outputHeight=850&pixelSize=0.00077&edges=show&showAllParts=true')
    Path("op-preview.png").write_bytes(base64.b64decode(r['images'][0]))


