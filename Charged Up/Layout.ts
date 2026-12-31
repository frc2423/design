// 2423 Charged Up R1. Layout dimensions in inches, SolidCraft inputs in mm.
const U=25.4, c=Math.cos(41*Math.PI/180),s=Math.sin(41*Math.PI/180)
const dark='#273545',silver='#b7c6d4',blue='#2354ac', gold='#ffad28', teal='#15b7ab',red='#ec6036',black='#18212b'
const colors={}, rails=[], head=[]
let group=null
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
parameters.change({name:'Stroke',expression:0})
parameters.change({name:'Cheek',expression:4.7625})
box('Pan REF',silver,0,0,1.71,12,26,.08)
box('Battery service REF',dark,-4.4,0,5.65,5.3,7.3,7.8)
box('Battery cap REF',red,-4.4,0,9.6,5.3,7.3,.1)
box('Power distribution REF',black,2.3,-3,2.75,6.5,5,2)
box('Controller REF',teal,2.3,3,2.5,6.5,5,1.5)
box('Breaker REF',red,3.4,7,2.5,3,2,1.5)
for(const a of [-1,1]){
 const t=a<0?'Rear':'Front',side=a<0?'Right':'Left'
 box(t+' rail',silver,a*12.5,0,2.75,1,26,2)
 box(side+' rail',silver,0,a*13.5,2.75,26,1,2)
 box(t+' bumper',blue,a*14.6,0,4,3,34.8,4.75)
 box(side+' bumper',blue,0,a*15.9,4,26.2,3,4.75)
 for(const b of [-1,1]){
  const n=t+(b<0?' R':' L')+(a*b>0?' A':' B')
  cyl(n+' tread',black,a*10,b*11-0.75,2,4,1.5)
  box('MK5n '+n+' REF',dark,a*9,b*10,5.07,6,6,2.12)
  cyl(n+' steer REF',silver,a*10,b*11,6.13,3.05,.18,[0,0,1])
  cyl(n+' motor REF',black,a*7.55,b*8.4,6.13,2.5,.28,[0,0,1])
 }
 // side truss attachment plates outside fixed rails
 box(side+' heel',dark,-11.4,a*13.76,6.7,2.3,.32,5.9)
 box(side+' tower',dark,7.5,a*13.76,14.6,1.6,.32,21.7)
 box(side+' sill',dark,-1.8,a*13.76,4.4,16.9,.32,1.3)
}
group=rails
box('Lift reducer REF',dark,5,-11.8,2.5,3.6,3.2,3)
cyl('Lift motor REF',silver,5,-10.2,2.5,2.6,4)
cyl('Cable bend REF',gold,5,-6.2,2.5,2,1.8)
for(const a of [-1,1]){
 box('Chain lane '+a,black,15,13.1*a,-1.38,28,.42,.76)
 cyl('Chain return '+a,silver,30,a*13.1-.32,-1.9,1.7,.64)
}
function along(u,i){return (u*U)+' mm + Stroke * '+i+' / 3'}
for(let i=0;i<4;i++){
 const y=13.1-i*1.5,col=[dark,teal,gold,red][i],tag=['Base','Slide A','Slide B','Carriage'][i]
 for(const a of [-1,1]){
 const n=tag+(a<0?' R':' L')
 box(n,col,along(15.5,i),a*y,0,31,1,2)
 if(i<3){
 box(n+' guide upper REF',silver,along(29.25,i),a*(y-.75),0,3.5,.5,1.9)
 box(n+' guide lower REF',silver,along(1.75,i+1),a*(y-.75),0,3.5,.5,1.9)
 }
 }
 box(tag+' tie',col,along([10,14,18,28][i],i),0,1.5,2,2*y+1,1)
}
solid.move({name:'Mast inclination 41 deg',bodies:rails,axis:[0,1,0],angle:-41,translate:[-12.2*U,0,8*U]})
group=head
const X=8.15,Z=14.25,dx=2.75*Math.cos(14*Math.PI/180),dz=5.5*Math.sin(14*Math.PI/180)
const j=X-dx+1.75*dx/2.75-Math.sqrt(10000/U/U-1.75*1.75)*dz/5.5
const k=Z-dz+1.75*dz/5.5+Math.sqrt(10000/U/U-1.75*1.75)*dx/2.75
for(const a of [-1,1]){
 const n=a<0?'Drive web':'Idle web'
 box(n,red,7.8,a<0?'-152.4 mm - Cheek / 2':6.0625,17.75,7.8,a<0?'Cheek':.125,11.4)
 cut(n,7.8,a*6.1,a<0?20.8:19.6,5.9,1,a<0?2.4:4.8,'Window')
 cut(n,8.15,a*6.1,13.7,3.4,1,4.3,'Fork')
 box(n+' mount',gold,4.95,a<0?"-179.07 mm - Cheek / 2":7.1125,22.6,1.8,a<0?"53.34 mm - Cheek":1.975,1)
}
box('Cone stop',silver,X,0,Z+8.5,2,12,1)
box('Rear stiffener',silver,X-dx-1,0,Z+6.5,2,12,1)
for(const a of [-1,1]){
 const x=X+a*dx,z=a>0?Z:Z-dz,n=a>0?'Leading':'Trailing'
 cyl(n+' axle',silver,x,-7.3,z,.54,13.683)
 for(let i=0;i<6;i++){
 const y=(i-2.5)*1.5,w=n+' wheel '+(i+1)
 cyl(w,teal,x,y-.5,z,4,1)
 bore(w,x,y-.55,z,.54,1.1)
 }
 for(const b of [-1,1])bore(b<0?'Drive web':'Idle web',x,b*6.1-.5,z,1.125,1)
 cyl(n+' pulley REF',gold,x,-7.25,z,1.32,.42);bore(n+' pulley REF',x,-7.4,z,.54,.8)
 const u=a<0?j:j+2*dx/2.75,v=a<0?k:k+2*dz/5.5
 cyl(n+' 40T pitch',gold,u,-6.75,v,2,.4)
 cyl(n+' jack pulley REF',teal,u,-7.25,v,1.32,.42)
}
cyl('X44 REF',black,j,-6,k+1.4,2.4,2.8)
cyl('16T pitch',silver,j,-6.75,k+1.4,.8,.4)
box('Bearing bridge',dark,7,-7.75,17,5,.125,4)
solid.move({name:'Coupled carriage load',bodies:head,translate:['Stroke * '+c,0,'Stroke * '+s]})
for(const col in colors)appearance.assign({bodies:colors[col],color:col})
inspect.interference({})
