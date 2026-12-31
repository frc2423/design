// In a new design, set library to the permitted folder holding both vendor STEP files.
const library="Vendors/"
// 2423 Charged Up R2. Layout dimensions in inches, SolidCraft inputs in mm.
const U=25.4, c=Math.cos(41*Math.PI/180),s=Math.sin(41*Math.PI/180)
const dark='#273545',silver='#b7c6d4',blue='#2354ac', gold='#ffad28', teal='#15b7ab',red='#ec6036',black='#18212b'
const colors={}, rails=[], head=[]
let group=null
const fixed=[], vendor=[], detailed=true
const P=8.5,H=26.65,X=56.2-44*c,Z=H
const dx=2.75*Math.cos(14*Math.PI/180),dz=5.5*Math.sin(14*Math.PI/180)
const j=X-dx+1.75*dx/2.75-Math.sqrt(10000/U/U-1.75*1.75)*dz/5.5
const k=Z-dz+1.75*dz/5.5+Math.sqrt(10000/U/U-1.75*1.75)*dx/2.75
const deg=180/Math.PI
function beam(n,col,x,z,u,v,y,w,h,extra=0){
 const l=Math.sqrt((u-x)*(u-x)+(v-z)*(v-z))
 box(n,col,0,y,0,l+extra,w,h)
 solid.move({name:'Align '+n,bodies:[n],axis:[0,1,0],angle:-Math.atan2(v-z,u-x)*deg,translate:[U*(u+x)/2,0,U*(v+z)/2]})
}
function ring(n,col,x,y,z,d,t,id){cyl(n,col,x,y,z,d,t);bore(n,x,y-.02,z,id,t+.04)}
function tube(n,col,x,y,z,l,w,h,axis){
 box(n,col,x,y,z,l,w,h)
 cut(n,x,y,z,axis===0?l+.02:l-.125,axis===1?w+.02:w-.125,h-.125,'Wall 0625')
}
function rim(n,x,y,z,r){for(let i=0;i<6;i++){let a=i*Math.PI/3;bore(n,x+r*Math.cos(a),y-1,z+r*Math.sin(a),.27,2)}}
function belt(n,x,z,r,u,v,q,y,w){
 let d=Math.sqrt((x-u)*(x-u)+(z-v)*(z-v)),ang=Math.atan2(v-z,u-x)
 for(const m of [-1,1]){
 let a=ang+m*Math.acos((r-q)/d),f=Math.cos(a),g=Math.sin(a)
 beam(n+' span '+m,black,x+f*(r+.046),z+g*(r+.046),u+f*(q+.046),v+g*(q+.046),y,w,.09)
 }
}
function add(n,col){if(group)group.push(n);if(!colors[col])colors[col]=[];colors[col].push(n)}
function mm(a){return typeof a==='number'?a*U:a}
function box(n,col,x,y,z,l,w,h){
 solid.box({name:n,body_name:n,operation:'new',length:mm(l),width:mm(w),height:mm(h),center:[mm(x),mm(y),mm(z)]});add(n,col)
}
function cyl(n,col,x,y,z,d,len,axis=[0,1,0]){
 solid.cylinder({name:n,body_name:n,operation:'new',diameter:d*U,height:len*U,base:[x*U,y*U,z*U],axis});add(n,col)
}
function cut(n,x,y,z,l,w,h,label){
 solid.box({name:label+' '+n,targets:[n],operation:'cut',length:l*U,width:w*U,height:h*U,center:[x*U,y*U,z*U]})
}
function bore(n,x,y,z,d,len){
 solid.cylinder({name:'Bore '+n,operation:'cut',targets:[n],diameter:d*U,height:len*U,base:[x*U,y*U,z*U],axis:[0,1,0]})
}
const Stroke=0
const Wrist=0
box('Pan REF',silver,0,0,1.71,14.8,26,.08)
box('Battery service REF',dark,-4.4,0,5.65,5.3,7.3,7.8)
box('Battery cap REF',red,-4.4,0,9.6,5.3,7.3,.1)
box('Power distribution REF',black,2.3,-3,2.75,6.5,5,2)
box('Controller REF',teal,2.3,3,2.5,6.5,5,1.5)
box('Breaker REF',red,3.4,7,2.5,3,2,1.5)
for(const a of [-1,1]){
 const t=a<0?'Rear':'Front',side=a<0?'Right':'Left'
 tube(t+' rail',silver,a*12.5,0,2.75,1,26,2,1)
 tube(side+' rail',silver,0,a*13.5,2.75,26,1,2,0)
 box(t+' bumper',blue,a*14.6,0,4,3,34.8,4.75)
 box(side+' bumper',blue,0,a*15.9,4,26.2,3,4.75)
 for(const b of [-1,1]){
  const n=t+(b<0?' R':' L')+(a*b>0?' A':' B')
  cyl(n+' tread',black,a*10,b*11-0.75,2,4,1.5)
  bore(n+' tread',a*10,b*11-1,2,2.7,2)
  ring(n+' hub',gold,a*10,b*11-.75,2,2.7,1.5,.5)
  box('MK5n '+n+' REF',dark,a*9,b*10,5.07,6,6,2.12)
  cyl(n+' steer REF',silver,a*10,b*11,6.13,3.05,.18,[0,0,1])
  cyl(n+' motor REF',black,a*7.55,b*8.4,6.13,2.5,.28,[0,0,1])
 }
 // side truss attachment plates outside fixed rails
 box(side+' heel',dark,-11.4,a*13.76,6.7,2.3,.32,5.9)
 box(side+' tower',dark,7.5,a*13.76,14.6,1.6,.32,21.7)
 for(let i=0;i<6;i++){bore(side+' tower',7.5,a*13.76-.25,6.1+i*3.3,.88,.5)}
 beam(side+' diagonal',silver,-9.7,5.3,6.6,21,a*13.76,.25,.82)
 cut(side+' diagonal',7.8,a*13.76,21,2.2,.5,4,'Fit tower')
 cut(side+' diagonal',-9.7,a*13.76,4.3,3,.5,1.5,'Fit sill')
 box(side+' sill',dark,-1.8,a*13.76,4.4,16.9,.32,1.3)
}

group=rails
box('Lift reducer REF',dark,5,-11.8,2.5,3.6,3.2,3)
cyl('Lift motor REF',silver,5,-10.2,2.5,2.6,4)
cyl('Cable bend REF',gold,5,-6.2,2.5,2,1.8)
for(const a of [-1,1]){
 for(const u of [2,29]){
 ring('Chain sprocket '+a+' '+u,gold,u,a*13.1-.22,-2,1.7,.44,.5)
 cyl('Sprocket pin '+a+' '+u,silver,u,a*13.1-.45,-2,.5,.9)
 }
 belt('25H '+a,2,-2,.85,29,-2,.85,13.1*a,.28)
}
function along(u,i){return (u*U)+' mm'}
for(let i=0;i<3;i++){
 const y=13.1-i*1.5,col=[dark,teal,gold][i],tag=['Base','Intermediate','Carriage'][i]
 for(const a of [-1,1]){
 const n=tag+(a<0?' R':' L')
 tube(n,col,15.5,a*y,0,31,1,2,0)
 if(i>0)solid.move({name:n+' cascade',bodies:[n],translate:[along(0,i),0,0]})
 if(i<2)for(let m=0;m<2;m++){
 const g=n+(m?' upper':' lower'),u=m?29:2
 box(g+' shoe',silver,u,a*(y-.75),0,3.75,.5,1.88)
 let parts=[g+' shoe']
 for(const d of [-1,1]){
 const pin=g+' pin '+d
 bore(g+' shoe',u+d*1.2,a*(y-.75)-.4,0,.65,.8)
 cyl(pin,dark,u+d*1.2,a*(y-.75)-.25,0,.65,.5);parts.push(pin)
 }
 solid.move({name:'Track '+g,bodies:parts,translate:[along(0,m?i:i+1),0,0]})
 }
 if(i===1){
 for(const u of [1.38,29.62]){
 let p=n+' cascade sheave '+u
 ring(p,silver,u,a*y-.3,-1.7,1.28,.6,.375)
 cyl(p+' pin',gold,u,a*y-.45,-1.7,.375,.9)
 solid.move({name:p+' travel',bodies:[p,p+' pin'],translate:[along(0,1),0,0]})
 }
 for(const m of [-1,1])box(n+' cord '+m,red,along(15.5,1),y*a,-1.7+m*.665,28.24,.045,.045)
 }
 }
 tube(tag+' tie',col,[9,13,17][i],0,1.5,2,2*y+1,1,1)
 if(i>0)solid.move({name:tag+' tie travel',bodies:[tag+' tie'],translate:[along(0,i),0,0]})
}
solid.move({name:'Mast inclination 41 deg',bodies:rails,axis:[0,1,0],angle:-41,translate:[-12.2*U,0,8*U]})
group=fixed
const R=48*5/(2*Math.PI*U),r=R/3
let L=4.6
for(let i=0;i<10;i++){
 let d=(400/U-Math.PI*(R+r)-2*(R-r)*Math.asin((R-r)/L))/2
 L=Math.sqrt(d*d+(R-r)*(R-r))
}
const A=P-L*c,B=H-L*s
for(const a of [-1,1]){
 let n='Wrist cheek '+a
 beam(n,silver,A,B,P,H,a*9.35,.5,2.9,2.6)
 bore(n,P,9.35*a-.5,H,1.375,1)
 ring('Trunnion '+a,dark,P,a*9.35-.25,H,1.375,.5,.75)
 for(const u of [1.3,2.2,3.1])bore(n,P-u*c,9.35*a-.5,H-u*s,.54,1)
 for(const u of [-.85,3.85])bore(n,P-u*c,9.35*a-.5,H-u*s,.2,1)
}
cyl('Wrist motor reserve',black,A,1.0,B,2.4,3.6)
cyl('Wrist 60 to 1 reserve',silver,A,4.6,B,2.45,2.3)
cyl('Input shaft',silver,A,6.9,B,.5,2.2)
ring('16T wrist input',gold,A,7.1,B,r*2,.65,.5)
ring('48T wrist output',gold,P,7.1,H,R*2,.65,.75)
rim('48T wrist output',P,7.42,H,1.04)
belt('80T wrist HTD5',P,H,R,A,B,r,7.425,.59)
box('Reducer saddle',dark,A,8.45,B,1.8,1.3,1.8)
bore('Reducer saddle',A,7.7,B,.65,1.6)
for(const m of [-1,1]){
 let x=A-m*.93*s,z=B+m*.93*c
 cyl('Reducer mount '+m,silver,x,6.9,z,.24,.9)
}
ring('Input bearing',teal,A,7.8,B,.65,1.3,.5)
solid.move({name:'Carriage drive travel',bodies:fixed,translate:[0,0,0]})
group=head
cyl('Cross shaft',silver,P,-9.6,H,.75,19.2)
for(const a of [-1,1]){
 const n='Swing arm '+a
 const reach=X-P, rise=8.5,t=Math.atan2(rise,reach)*deg,l=Math.sqrt(reach*reach+rise*rise)
 box(n,red,l/2,a*8.45,0,l+1.7,.25,2)
 bore(n,0,a*8.45-.4,0,.75,.8)
 for(let m=0;m<6;m++)bore(n,2.1+2.3*m,a*8.45-.4,0,1.28,.8)
 for(let m of [-1,1])bore(n,l+m*.55,a*8.45-.4,0,.21,.8)
 solid.move({name:n+' rake',bodies:[n],axis:[0,1,0],angle:-t,translate:[P*U,0,H*U]})
 ring('Pivot hub '+a,teal,P,a>0?8.575:-9.1,H,1.58,.525,.75)
 const f=a<0?6.1875:6.125
 box('Stop adapter '+a,silver,X,a*(f+8.325)/2,Z+8.5,2,8.325-f,1.25)
 for(let m of [-1,1])bore('Stop adapter '+a,X+m*.55*Math.cos(t/deg),a*7.2-1.6,Z+8.5+m*.55*Math.sin(t/deg),.21,3.2)
}

for(const a of [-1,1]){
 const n=a<0?'Drive web':'Idle web'
 box(n,red,X-.35,a<0?-6.09375:6.0625,Z+3.5,7.8,a<0?.1875:.125,11.4)
 cut(n,X-.35,a*6.1,Z+(a<0?6.55:5.35),5.9,1,a<0?2.4:4.8,'Window')
 cut(n,X,a*6.1,Z-.55,3.4,1,4.3,'Fork')
 for(let d of [-1,1]){
 const phi=Math.atan2(8.5,X-P),tx=X+d*.55*Math.cos(phi),tz=Z+8.5+d*.55*Math.sin(phi)
 bore(n,tx,a*6.1-.5,tz,.21,1)
 cyl('Clamp bolt '+a+' '+d,silver,tx,a>0?5.4:-8.575,tz,.19,3.175)
 cyl('Clamp head '+a+' '+d,dark,tx,a>0?8.575:-8.765,tz,.31,.19)
 }
}
tube('Cone stop',silver,X,0,Z+8.5,2,12,1,1)
for(const a of [-1,1]){
 let n='Thread block '+a
 box(n,dark,X,a*5.625,Z+8.5,1.86,.75,.872)
 for(let m of [-1,1]){
 let phi=Math.atan2(8.5,X-P)
 bore(n,X+m*.55*Math.cos(phi),a*5.625-.5,Z+8.5+m*.55*Math.sin(phi),.2,1)
 }
}
for(const a of [-1,1]){
 const x=X+a*dx,z=a>0?Z:Z-dz,n=a>0?'Leading':'Trailing'
 cyl(n+' axle',silver,x,-7.3,z,.496,13.683)
 for(let i=0;i<6;i++){
 const y=(i-2.5)*1.5,w=n+' wheel '+(i+1)
 if(!detailed){
 ring(w,teal,x,y-.5,z,4,1,1.65)
 ring(w+' core',dark,x,y-.5,z,1.65,1,.50)
 }
 if(i<5)ring(n+' spacer '+i,silver,x,y+.5,z,.78,.5,.56)
 }
 for(const b of [-1,1]){
 bore(b<0?'Drive web':'Idle web',x,b*6.1-.5,z,1.125,1)
 ring(n+' bearing '+b,dark,x,b<0?-6.23:5.98,z,1.125,.25,.54)
 ring(n+' keeper '+b,silver,x,b<0?-7.363:6.383,z,.625,.063,.204)
 ring(n+' shoulder '+b,silver,x,b<0?-5.98:4.25,z,.72,1.73,.56)
 }
 const rad=50/(Math.PI*U)
 ring(n+' pulley REF',gold,x,-7.25,z,rad*2,.42,.51)
 const u=a<0?j:j+2*dx/2.75,v=a<0?k:k+2*dz/5.5
 cyl(n+' jack',silver,u,-7.95,v,.495,1.95)
 bore('Drive web',u,-6.4,v,.75,.6)
 ring(n+' jack bearing',black,u,-6.1875,v,.75,.1875,.5)
 ring(n+' 40T pitch',gold,u,-6.75,v,2,.4,.5)
 ring(n+' jack pulley REF',teal,u,-7.25,v,rad*2,.42,.5)
 belt(n+' 60T',x,z,rad,u,v,rad,-7.04,.354)
}
bore('Drive web',j,-6.4,k+1.4,.77,.6)
if(!detailed)cyl('X44 REF',black,j,-6,k+1.4,1.74,2.94)
ring('16T pitch',silver,j,-6.75,k+1.4,.8,.4,.565)
box('Bearing bridge',dark,j+1,-7.795,k+.15,5.4,.125,3.8)
for(const d of [0,1]){
 let x=j+d*2*dx/2.75,z=k+d*2*dz/5.5
 bore('Bearing bridge',x,-8,z,.75,.6)
 ring('Bridge bearing '+d,silver,x,-7.8575,z,.75,.125,.5)
}
for(const a of [-1,1])for(const b of [-1,1]){
 let x=j+1+a*2.35,z=k+.15+b*1.48
 ring('Bridge post '+a+' '+b,silver,x,-7.7325,z,.375,1.545,.2)
 bore('Bearing bridge',x,-8,z,.2,.5)
}
solid.move({name:'Wrist pitch and lift',bodies:head,axis:[0,1,0],origin:[P*U,0,H*U],angle:0,translate:[0,0,0]})
for(const col in colors)appearance.assign({bodies:colors[col],color:col})
const wh=file.insert_step({path:library+"am-3480.step"})
const wheels=[wh.occurrence]
for(let i=1;i<12;i++)wheels.push(occurrence.copy({occurrence:wh.occurrence}).occurrence)
let index=0
for(const a of [-1,1])for(let i=0;i<6;i++){
 const x=X+a*dx,z=a>0?Z:Z-dz,y=(i-2.5)*1.5
 occurrence.move({move_grounded:true,occurrence:wheels[index++],space:"world",axis:[1,0,0],angle:"90 deg",translate:[x*U+16.237436103836,y*U+5.9520408540834,z*U-3.8508827036594]})
}
const motor=file.insert_step({path:library+"WCP-0941.step"})
occurrence.move({move_grounded:true,occurrence:motor.occurrence,space:"world",axis:[1,0,0],angle:"90 deg",translate:[j*U,-5.9375*U,(k+1.4)*U]})

// Run inspect.interference separately after the import.
