// node check_moves.cjs <robot-sketch folder>: steps lift, claw and cube intake together, then the moves the robot makes.
const path=require('path'),fs=require('fs'),M=require(path.resolve(process.argv[2],'page/model.js'));
const s=M.tidy(JSON.parse(fs.readFileSync(path.join(__dirname,'charged-up-r3.json'))));
const T=s.groups.stage.j.max,STOW=-s.groups.cuber.j.min;let seen={},top=0,past=0;
const look=(st,w,c,held)=>{const v={stage:st,head:w,cuber:-c};
 const R=M.reach(s,M.place(s,v,p=>p.k!=='field'&&!p.in));top=Math.max(top,R.top);past=Math.max(past,R.past);
 const r=[];for(const h of held)for(const x of M.clashes(s,M.place(s,v,p=>p.k!=='field'&&(!p.in||h.some(k=>s.parts[k]===p)))))r.push([x.a+'|'+x.b,+x.d.toFixed(2)]);return r};
const add=(name,st,w,c,held)=>{for(const[k,d]of look(st,w,c,held)){const e=(seen[name+': '+k]??={n:0,worst:0,lift:[99,0],wrist:[99,-99],cube:[999,0]});e.n++;e.worst=Math.max(e.worst,d);for(const[q,x]of[['lift',2*st],['wrist',w],['cube',c]])e[q]=[Math.min(e[q][0],x),Math.max(e[q][1],x)]}};
const claw=[['cone'],['cube']],fl=[['fcube']];
for(let st=0;st<=T;st+=.25)for(let w=-25;w<=90;w+=5)add('claw work, cube intake stowed',st,w,STOW,claw);
for(let c=0;c<=STOW;c+=1)add('cube intake swing, claw folded',0,90,c,[['cone'],[]]);
for(let c=0;c<=STOW;c+=1)add('cube intake with cube, claw folded',0,90,c,fl);
for(let st=0;st<=T;st+=.25)for(const c of[0,80,110])add('lift rising with a cube at '+c,st,90,c,fl);
console.log('highest',top.toFixed(2),'of 78, furthest',past.toFixed(2),'of 48');
for(const k in seen)console.log(k,JSON.stringify(seen[k]));if(!Object.keys(seen).length)console.log('Nothing overlaps.');
