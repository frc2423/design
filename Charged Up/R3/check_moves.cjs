// Steps through the moves between carry and each position. node check_moves.cjs charged-up-r3-floor.json <robot-sketch skill folder>
const M=require(require('path').resolve(process.argv[3], 'page/model.js')),fs=require('fs');const s=M.tidy(JSON.parse(fs.readFileSync(process.argv[2])));
const P=s.positions,J=['arm','slide','head'];
// floor contact counts too: nothing that moves may go under z 0
function run(a,b,held,order){let out=new Set(),top=0,past=0;const N=60;for(let i=0;i<=N*order.length;i++){const v={};const ph=Math.min(order.length-1,Math.floor(i/N)),f=Math.min(1,(i-ph*N)/N);
 J.forEach(j=>{const k=order.findIndex(o=>o.includes(j));v[j]=k<ph?b[j]:k>ph?a[j]:a[j]+(b[j]-a[j])*f});
 const W=M.place(s,v,p=>p.k!=='field'&&p.k!=='guide'&&(!p.in||s.parts[held]===p)),R=W.filter(w=>!s.parts[w.id]?.in),t=M.reach(s,R);top=Math.max(top,t.top);past=Math.max(past,t.past);
 for(const c of M.clashes(s,W))out.add(c.a+'|'+c.b);for(const w of W)if(w.box[0][2]<-0.01&&!w.id.startsWith('#'))out.add('FLOOR '+w.id)}
 return{top:+top.toFixed(1),past:+past.toFixed(1),hit:[...out]}}
const all=['arm','slide','head'],orders={together:[all],armFirst:[['arm'],['head'],['slide']],armHeadSlide:[['arm','head'],['slide']],headLast:[['arm','slide'],['head']],slideFirst:[['slide'],['arm','head']],slideHeadArm:[['slide'],['head'],['arm']],headFirst:[['head'],['arm','slide']]};
for(const k of Object.keys(P)){if(['start','carry'].includes(k))continue;const held=/cone|low|mid$|high$/.test(k)&&!/cube/.test(k)?'cone':'cube';
 const pick=/shelf|floor/.test(k);const A=pick?P[k].v:P.carry.v,B=pick?P.carry.v:P[k].v;
 for(const [lbl,a,b,h] of pick?[['go to '+k,B,A,null],['leave '+k,A,B,held]]:[['go to '+k,A,B,held],['leave '+k,B,A,null]]){
  const r=Object.entries(orders).map(([n,o])=>[n,run(a,b,h,o)]);const good=r.filter(([,x])=>!x.hit.length&&x.top<=78&&x.past<=48);
  console.log(lbl,'| ok:',good.map(([n,x])=>n+' '+x.top+'/'+x.past).join(', ')||'NONE '+r.slice(0,3).map(([n,x])=>n+':'+x.hit.join(',')+' '+x.top+'/'+x.past).join(' ; '))}}
