"""Writes the five stress tests of the rope mounts into the 3D design.

Run:  python rope_tests.py FOLDER     (FOLDER is the design's project folder, after build_3d.py)
"""
import json, os, sys
D = sys.argv[1]
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_3d.py")
exec(open(__file__).read().split("def write(")[0])                                 # the lift's slope and places
u3=lambda x,a,p:[f"{x:.4f} inch",*[f"{v:.4f} inch" for v in lift(a,p)]]
al=lambda f:[0,f"{f*c:.2f} N",f"{f*s:.2f} N"]
def w(name,d): json.dump({"format":"5.0","down":[0,0,-1],**d},open(f"{D}/{name}.test.txt","w"),indent=1)
X=10.875
loc=lambda x,a,p:[f"{x:.4f} inch",f"{a:.4f} inch",f"{p:.4f} inch"]
def t(name,title,body,clamps,forces): w(name,{"title":title,"body":body,"target":2,"inputs":[body+".thick"] if body.split(".")[1].startswith("rope_mount") or "side" in body else [body+".mass"],"clamps":clamps,"forces":forces})
# Pulley load 1500 N: two strands at 750 N. Each pulley plate could see all of it if the other let go, so the outer plate is tested with the whole load at the pulley's middle
for nm,xs,x0,scr,a0,sg in (("low",11.7875,11.5,(3.5,4.5,7.0),6.2,1),("high",11.5,11.25,(24.0,25.5,27.0,27.5),28.9,-1)):
    t(f"rope_mount_{nm}",f"Rope pulley, {nm} end",f"stage.rope_mount_{nm}",[{"name":f"Rail screw {k+1}","faces":[u3(xs,a,1.25)]} for k,a in enumerate(scr)]+([{"name":"Bearing block screw","faces":[u3(11.6,29.25,1.25)]}] if nm=="high" else []),
      [{"name":"Both strands","faces":[u3(x0+.12,a0,2.5)],"through":u3(X,a0,2.5),"force":al(1500*sg)}])
t("rope_arm_pull","Rope arm, fixed rail","mast.rope_arm_right",[{"name":f"Rail screw {k+1}","faces":[loc(13.1,a-26.5,2.0)]} for k,a in enumerate((25.25,26.25,27.25,27.75))],[{"name":"Rope","faces":[loc(X,1.0,2.03)],"force":[0,"750 N",0]}])
t("rope_side_pull","Rope side plate, carriage","carriage.rope_side_plate",[{"name":f"Rail screw {k+1}","faces":[u3(9.66,a,q)]} for k,(a,q) in enumerate([(a,q) for a in (4.75,6.25,7.75) for q in (-.5,.5)])],[{"name":"Rope","faces":[u3(9.66,a,2.97) for a in (7.15,8.15)],"through":u3(X,8.2,2.97),"force":al(750)}])
t("rope_lug_pull","Rope lug, carriage","carriage.rope_lug_right",[{"name":f"Screw {k+1}","faces":[loc(10.1,a-7.5,2.97)]} for k,a in enumerate((7.15,8.15))],[{"name":"Rope","faces":[loc(X,0.7,2.97)],"force":[0,"750 N",0]}])
