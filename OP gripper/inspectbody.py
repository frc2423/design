import json
for k in ['bearing','screw','washer','nut']:
 b=json.load(open('cache/'+k+'body.json'))['bodies'][0];print(k,[(f['surface']['type'],*[round(v/.0254,5) for v in f['box']['maxCorner']]) for f in b['faces']][:26]);print(b['vertices'][:1])

