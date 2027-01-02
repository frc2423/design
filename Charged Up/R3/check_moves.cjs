// node check_moves.cjs <robot-sketch folder>: steps lift, claw and cube intake together, then the moves the robot makes.
const path=require('path'),fs=require('fs'),M=require(path.resolve(process.argv[2],'page/model.js'));
const s=M.tidy(JSON.parse(fs.readFileSync(path.join(__dirname,'charged-up-r3.json'))));
const T=s.groups.stage.j.max,STOW=s.groups.cuber.j.max;let seen={},top=0,past=0;
const look=(st,w,c,held)=>{const v={stage:st,head:w,cuber:c};
 const R=M.reach(s,M.place(s,v,p=>p.k!=='field'&&!p.in));top=Math.max(top,R.top);past=Math.max(past,R.past);
 const r=[];for(const h of held)for(const x of M.clashes(s,M.place(s,v,p=>p.k!=='field'&&(!p.in||h.some(k=>s.parts[k]===p)))))r.push([x.a+'|'+x.b,+x.d.toFixed(2)]);return r};
const add=(name,st,w,c,held)=>{for(const[k,d]of look(st,w,c,held)){const e=(seen[name+': '+k]??={n:0,worst:0,lift:[99,0],wrist:[99,-99],cube:[999,0]});e.n++;e.worst=Math.max(e.worst,d);for(const[q,x]of[['lift',2*st],['wrist',w],['cube',c]])e[q]=[Math.min(e[q][0],x),Math.max(e[q][1],x)]}};
// Software rule: with the intake at rest, the claw goes below 15 only with the lift up 5 in or more.
const claw=[['cone'],['cube']],fl=[['fcube']],P=s.positions,REST=P.carry_cube.v.cuber,HA=P.hand_off.v.cuber,HW=P.hand_off.v.head,HS=P.hand_off.v.stage;
const line=(name,a,b,held,n=40)=>{for(let i=0;i<=n;i++){const f=i/n;add(name,...a.map((x,j)=>x+(b[j]-x)*f),held)}};
for(let st=0;st<=T;st+=.25)for(let w=2*st<5?15:-25;w<=90;w+=5)add('claw work, intake at rest',st,w,REST,claw);
for(let c=0;c<=REST;c+=1)add('intake floor to rest, claw folded',0,90,c,[['cone'],['cube'],['fcube']]);
line('start step 1, lift up',[0,90,STOW],[HS,90,STOW],[['cone'],['cube']]);line('start step 2, intake out',[HS,90,STOW],[HS,90,REST],[['cone'],['cube']],60);
const seq=[[0,90,REST],[HS,90,REST],[HS,90,HA],[HS,HW,HA]];
seq.slice(1).forEach((b,i)=>line('handoff step '+(i+1)+' with the cube',seq[i],b,fl));
const out=[[HS,HW,HA],[HS,90,HA],[HS,90,REST],[0,90,REST]];
out.slice(1).forEach((b,i)=>line('return step '+(i+1)+' with the cube',out[i],b,[['cube']]));
console.log('highest',top.toFixed(2),'of 78, furthest',past.toFixed(2),'of 48');
for(const k in seen)console.log(k,JSON.stringify(seen[k]));if(!Object.keys(seen).length)console.log('Nothing overlaps.');
