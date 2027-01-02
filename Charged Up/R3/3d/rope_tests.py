"""Writes the four stress tests of the rope mounts into the 3D design.

Run:  python rope_tests.py FOLDER     (FOLDER is the design's project folder, after build_3d.py)
"""
import json, os, sys
D = sys.argv[1]
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_3d.py")
exec(open(__file__).read().split("def write(")[0])                                 # the lift's slope and places
u3=lambda x,a,p:[f"{x:.4f} inch",*[f"{v:.4f} inch" for v in lift(a,p)]]
al=lambda f:[0,f"{f*c:.2f} N",f"{f*s:.2f} N"]
def w(name,d): json.dump({"format":"5.0","down":[0,0,-1],**d},open(f"{D}/{name}.test.txt","w"),indent=1)
loc=lambda x,a,p:[f"{x:.4f} inch",f"{a:.4f} inch",f"{p:.4f} inch"]
def t(name,title,body,clamps,forces,hold=None): w(name,{"title":title,"body":body,"target":2,"inputs":[body+".mass"],"clamps":clamps,"forces":forces,**({"loadDuration":hold} if hold else {})})
S="1 s"                                                                             # how long the peak pull lasts on a print
rail=lambda x,a: [{"name":"Rests on the rail","rests":True,"faces":[loc(x,a,1.0)]}]
bolts=lambda names,p,mid: [{"name":n,"faces":[loc(x,a-mid,p)]} for n,(x,a) in names]
PX_=11.6
# Pulley load 1500 N: two strands at 750 N, half on each end of the axle
for nm,a0,mid,sg,long_,foot in (("low",6.1,6.0,1,(11.7875,5.35),[(11.7875,a) for a in (3.35,4.35,7.1)]),("high",28.9,28.0,-1,(11.6,29.75),[(11.425,a) for a in (26.5,27.5)])):
    t(f"rope_mount_{nm}",f"Rope pulley mount, {nm} end",f"stage.rope_mount_{nm}_right",bolts([(f"Rail screw {k+1}",q) for k,q in enumerate(foot)]+[("Long screw",long_)],1.25,mid)+rail(11.3 if nm=="high" else 11.6,0),
      [{"name":n,"faces":[loc(PX_,a0-mid,p) for p in ps],"force":[0,f"{750*sg} N",0]} for n,ps in (("Axle, top end",(3.2,)),("Axle and its insert, bottom end",(2.37,2.1)))],S)
t("rope_arm_pull","Rope arm print, fixed rail","mast.rope_arm_right",bolts([(f"Rail screw {k+1}",(13.1,a)) for k,a in enumerate((25.25,26.25,27.25,27.75))],1.5,26.5),[{"name":"Rope","faces":[loc(12.07,27.5-26.5,2.62)],"force":[0,"750 N",0]}],S)
t("rope_lug_pull","Rope lug print, carriage","carriage.rope_lug_right",bolts([(f"Rail screw {k+1}",(10.35,a)) for k,a in enumerate((5.25,6.25,7.25,8.25))],1.25,7.5),[{"name":"Rope","faces":[loc(11.0,.6,2.95)],"force":[0,"750 N",0]}],S)
