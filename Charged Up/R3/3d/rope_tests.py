"""Writes the eight stress tests of the rope mounts into the 3D design.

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
# Pulley load 1500 N: two strands at 750 N. Each plate is tested with two thirds of it, and the print under them with all of it
for nm,a0,mid,sg,stack,pair,flat_,foot in (("low",6.1,6.0,1,(11.7875,5.35),(11.15,5.35),(11.7875,6.6),[(11.7875,a) for a in (3.35,4.35,7.1)]),("high",28.9,28.0,-1,(11.6,29.75),(12.05,29.75),(11.425,28.5),[(11.425,a) for a in (26.5,27.5)])):
    t(f"rope_plate_{nm}",f"Rope pulley bottom plate, {nm} end",f"stage.rope_plate_{nm}_right",bolts([("Long screw",stack),("Flat head screw",flat_)],1.9,mid)[:2],[{"name":"Pulley","faces":[loc(PX_,a0-mid,2.0)],"force":[0,f"{1000*sg} N",0]}])
    t(f"rope_cover_{nm}",f"Rope pulley top plate, {nm} end",f"stage.rope_cover_{nm}_right",bolts([("Long screw",stack),("Short bolt",pair)],2.78,mid),[{"name":"Pulley","faces":[loc(PX_,a0-mid,2.78)],"force":[0,f"{1000*sg} N",0]}])
    t(f"rope_block_{nm}",f"Rope pulley block print, {nm} end",f"stage.rope_block_{nm}_right",bolts([(f"Rail screw {k+1}",q) for k,q in enumerate(foot)]+[("Long screw",stack),("Flat head screw",flat_)],1.25,mid)+rail(11.3 if nm=="high" else 11.6,0,),[{"name":"Both strands","faces":[loc(11.6,6.1-mid,1.8)],"through":loc(PX_,a0-mid,2.3625),"force":[0,"1500 N",0]}] if nm=="low" else
      # The long screw runs from the top plate into the bearing block, so it takes the lift at the back and the print only the press at the front: 1500 N x 1.36 in / .95 in
      [{"name":"Both strands","faces":[loc(11.1,29.1-mid,1.8)],"force":[0,"-1500 N",0]},{"name":"Plate pressing down","faces":[loc(11.1,29.1-mid,1.8)],"through":loc(11.4,28.8-mid,1.8),"force":[0,0,"-2160 N"]}],S)
t("rope_arm_pull","Rope arm print, fixed rail","mast.rope_arm_right",bolts([(f"Rail screw {k+1}",(13.1,a)) for k,a in enumerate((25.25,26.25,27.25,27.75))],1.5,26.5),[{"name":"Rope","faces":[loc(12.07,27.5-26.5,2.26)],"force":[0,"750 N",0]}],S)
t("rope_lug_pull","Rope lug print, carriage","carriage.rope_lug_right",bolts([(f"Rail screw {k+1}",(10.35,a)) for k,a in enumerate((5.25,6.25,7.25,8.25))],1.25,7.5),[{"name":"Rope","faces":[loc(11.0,.6,2.6)],"force":[0,"750 N",0]}],S)
