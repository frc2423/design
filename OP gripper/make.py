from pathlib import Path
import sys,os,json,math
root=Path.cwd()
sys.path.insert(0,str(root.parent/'practice intake'))
from onshape import *
os.chdir(root)
orig_response=http.client.HTTPSConnection.getresponse
def counted_response(self,*a,**kw):
    r=orig_response(self,*a,**kw)
    print(r.status,[(k,v) for k,v in r.getheaders() if 'ratelimit' in k.lower() or 'retry-after' in k.lower() or 'quota' in k.lower()],flush=True)
    return r
http.client.HTTPSConnection.getresponse=counted_response
def req(p,*args):
    print('POST' if args else 'GET',p[:100],flush=True)
    with open('cache/calls.log','a') as h:print(mode,'POST' if args else 'GET',p[:100],file=h)
    return call(p,*args)
def save(k,x):Path('cache/'+k+'.json').write_text(json.dumps(x))
def get(k):return json.loads(Path('cache/'+k+'.json').read_text())
def cache(k,p):
    if not Path('cache/'+k+'.json').exists():save(k,req(p))
    return get(k)
if mode=='schema':
    d=cache('schema','/api/openapi')
    print([p for p in d['paths'] if 'assemblies' in p and ('instance' in p or 'transform' in p or 'bulk' in p)])
    for k in ['wheel','x44']:
        print([(p['name'],p['partId']) for p in cache(k,'/api/parts'+lib[k])])
    print([(i['name'],i['id']) for i in req('/api/documents'+w+'/elements')])
bd='/d/836cd26e60025118646fa104'
if mode=='catalog':
    v=cache('bvers','/api/documents'+bd+'/versions')
    print([(x['name'],x['id']) for x in v[-3:]])
    a=cache('std','/api/standardcontent/list')
    print(str(a)[:600])
    for k in ['wheel','x44']:
        b=cache(k+'body','/api/partstudios'+lib[k]+'/bodydetails')['bodies'][0]
        print(k,b.get('box'))
        for f in b['faces']:
            s=f['surface']
            if k=='x44' and s.get('type')=='cylinder' and .0019<s['radius']<.0026 and abs(s['origin'][2])<.01:print(s['origin'],s['radius'])
            if k=='wheel' and s.get('type')=='plane' and abs(s['normal'][1])<0.01 and max(abs(t) for t in s['origin'])<.015:print(s['normal'])
fd='/d/'+get('f')['documentId']
if mode=='ids':
    print([(x['name'],x['id']) for x in cache('fvers','/api/documents'+fd+'/versions')[-3:]])
def lp(k):
    a=k=='bearing'
    return (bd if a else fd)+'/v/'+get('bvers' if a else 'fvers')[-1]['id']+'/e/'+get('b' if a else 'f')['elements'][k]
if mode=='ids':
    for k in ['bearing','nut','washer','screw']:
        cfg=cache(k+'cfg','/api/elements'+lp(k)+'/configuration')
        print(k,[(m['parameterId'],m.get('defaultValue'),len(m.get('options',[]))) for m in [i['message'] for i in cfg['configurationParameters']]][:20])
def info(k):
    b=get(k+'body')['bodies'][0]
    print(k,list(b.keys()),b.get('id'),b.get('name'))
    print(str(b['faces'][0])[:340])
    print(sorted(set(tuple(round(float(v)/.0254,5) for v in (s['origin'][2],s.get('radius',0))) for s in [f['surface'] for f in b['faces']] if s.get('type') in ('cylinder','plane') and abs(s.get('normal',s.get('axis'))[2])>.99))[:45])
if mode=='dimsOP':
    for k in ['bearing','nut','washer','screw']:
        cache(k+'body','/api/partstudios'+lp(k)+'/bodydetails')
        info(k)
    info('x44')
    for k in ['washer','screw']:
        print([[v['message']['option'] for v in p['message']['options']] for p in get(k+'cfg')['configurationParameters']][2:])
from urllib.parse import quote
if mode=='partsOP':
    for k in ['bearing','nut','washer','screw']:
        print(k,[(p['name'],p['partId']) for p in cache(k+'parts','/api/parts'+lp(k))])
    for k,t in [('screw','length=IN_2'),('washer','type=OD_5_8_X_0_063')]:
        print(k,[(p['name'],p['partId']) for p in cache(k+'alt','/api/parts'+lp(k)+'?configuration='+quote(t,safe=''))])
    print(get('wheel')[0].keys())
if mode=='newOP':
    for k,title in [('featurestudios','OP | Production tooling'),('partstudios','OP | Fabricated parts'),('assemblies','OP | Fixed gripper - X44')]:
        if not Path('cache/'+k+'.json').exists():
            r=req('/api/'+k+w,dict(name=title));print(r['id']);save(k,r)
def path(k):return '/api/'+k+w+'/e/'+get(k)['id']
if mode=='newOP':
    for k in ['featurestudios','partstudios']:
        save('start'+k,req(path(k)+('/features' if k=='partstudios' else '')))
if mode not in ['catalog','ids','schema','newOP','partsOP','dimsOP']:
    tool=path('featurestudios');part=path('partstudios');ass=path('assemblies')
    src=Path('production.fs').read_text(encoding='utf-8-sig').strip()
if mode in ['publish','buildOP']:
    live=req(tool)
    if live['contents'].strip()!=src:
        assert live['contents'].strip()==get('published' if Path('cache/published.json').exists() else 'startfeaturestudios')['contents'].strip()
        r=req(tool,dict(contents=src,sourceMicroversion=live['sourceMicroversion'],rejectMicroversionSkew=True));save('published',r);assert r['contents'].strip()==src
    specs=req(tool+'/featurespecs')['featureSpecs']
    print([i['message']['featureType'] for i in specs])
    save('specs',specs)
def state(d):
    print([(f['message']['featureType'],f['message']['featureId']) for f in d['features']],[(a['key'],a['value']['message']['featureStatus']) for a in d['featureStates'] if a['value']['message']['featureStatus']!='OK'])
    return all(a['value']['message']['featureStatus']=='OK' for a in d['featureStates'])
if mode in ['buildOP','continueOP','readOP']:
    specs=get('specs')
    for i in range(7):
        d=req(part+'/features');save('current',d)
        if not state(d) or mode=='readOP' or len(d['features'])>=len(specs):break
        spec=specs[len(d['features'])]['message']
        typ=spec['featureType']
        feat=dict(type=134,typeName='BTMFeature',message=dict(featureType=typ,namespace=spec['namespace'],name=spec.get('featureTypeName',typ),parameters=[]))
        r=req(part+'/features',dict(feature=feat,sourceMicroversion=d['sourceMicroversion'],rejectMicroversionSkew=True))
        print(typ,r['featureState'],flush=True)
        if r['featureState']['message']['featureStatus']!='OK':break
if mode=='checkOP':
    script="""function(context is Context,queries is map){
    var q=qBodyType(qEverything(EntityType.BODY),BodyType.SOLID);
    var out=[size(evaluateQuery(context,q))];
    for(var hit in evCollision(context,{"tools":q,"targets":q}))
        if(hit["type"]==ClashType.INTERFERE && hit.toolBody!=hit.targetBody)
            out=append(out,getProperty(context,{"entity":hit.toolBody,"propertyType":PropertyType.NAME})~" / "~getProperty(context,{"entity":hit.targetBody,"propertyType":PropertyType.NAME}));
    return out;}"""
    r=req(part+'/featurescript',dict(script=script,queries=[]));save('check',r)
    print([(a['message']['level'],a['message']['message'][:200]) for a in r['notices'] if a['message']['level']!='INFO'][:6])
    from collections import Counter
    print(Counter(x['message']['value'] for x in r['result']['message']['value']).most_common(25))

