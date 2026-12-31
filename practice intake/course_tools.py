from onshape import *
if mode=="axialcheck":
    sc="""function(context is Context,queries is map){
    var out=[];
    for(var b in evaluateQuery(context,qBodyType(qEverything(EntityType.BODY),BodyType.SOLID))){
        var n=getProperty(context,{"entity":b,"propertyType":PropertyType.NAME});
        var bb=evBox3d(context,{"topology":b,"tight":true});
        var d=(bb.maxCorner-bb.minCorner)/inch;
        out=append(out,[n,d[0],d[1],d[2],bb.maxCorner[1]/inch]);}
    return out;}"""
    r=call(ps+"/featurescript",dict(script=sc,queries=[]))
    print(str(r["notices"])[:600]);rows=[[x["message"]["value"] for x in row["message"]["value"]] for row in r["result"]["message"]["value"]]
    print(len(rows))
    from collections import Counter
    for k,n in Counter((a,*[round(f,5) for f in v]) for a,*v in rows if re.search(r'spacer|standoff|hex |5M|stop|tie|belt|HTD|rounded',a,re.I)).items():print(n,k)

