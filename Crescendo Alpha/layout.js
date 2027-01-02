const fs=require('fs'),R=Math.PI/180,A=+process.argv[2]||52,c=Math.cos(A*R),n=Math.sin(A*R),H=8.8,T=[13+(H-2.6)/Math.tan(A*R),2.6],E=[T[0]+1.7/Math.tan(25*R),0.9];
const r2=v=>Math.round(v*100)/100, P=(s,m)=>[r2(T[0]-s*c+m*n),r2(T[1]+s*n+m*c)];
const S={feed:8,shoot:19.9};
const parts={},C=(id,nm,k,s,m,d,w0,w1,x={})=>{const[u,v]=P(s,m);parts[id]={n:nm,k,s:'circle',pl:'side',u,v,d,w0,w1,...x}};
const Q=(id,nm,k,pts,w0,w1,x={})=>parts[id]={n:nm,k,s:'poly',pl:'side',pts,w0,w1,...x}, B=(id,nm,k,u,v,a,b,w0,w1,x={})=>parts[id]={n:nm,k,s:'box',pl:'side',u,v,a,b,w0,w1,...x};
const rect=(s0,s1,m0,m1)=>[P(s0,m0),P(s1,m0),P(s1,m1),P(s0,m1)];
parts.in_r={n:'Intake wheels, 3 in compliant',k:'roller',s:'circle',pl:'side',g:'deck',u:r2(E[0]+1.65),v:3.2,d:3,w0:-7,w1:7};
// slide the feed roller to 11 in from the front shaft, which suits a 130T belt on 18T pulleys
for(S.feed=7;S.feed<9;S.feed+=0.01){const[u,v]=P(S.feed,2.75);if(Math.hypot(parts.in_r.u-u,parts.in_r.v-v)>=11)break}S.shoot=S.feed+11.9;
C('feed_r','Feed wheels, 3 in compliant','roller',S.feed,2.75,3,-7,7,{g:'deck'});
C('sh_top','Top shooter wheels, 4 in','roller',S.shoot,3.75,4,-6.5,6.5,{g:'shooter'});
C('sh_bot','Bottom shooter wheels, 4 in','roller',S.shoot,-1.75,4,-6.5,6.5,{g:'shooter'});
Q('tube','Sloped rail, punched 2x1','frame',rect(0.5,S.shoot+1.8,-0.25,1.75),7.5,8.5,{g:'deck',mir:true});
const nE=[Math.sin(25*R),Math.cos(25*R)],off=(p,m)=>[r2(p[0]+m*nE[0]),r2(p[1]+m*nE[1])];
Q('deck0','Entry panel at 25 degrees, plywood','printed',[off(E,-0.25),P(0,-0.25),P(0,0),E.map(r2)],-8.5,8.5,{g:'deck',c:'wood'});
Q('deck1','Ramp panel 1, plywood','printed',rect(0,10.25,-0.5,-0.25),-8.5,8.5,{g:'deck',c:'wood'});
Q('deck2','Ramp panel 2, plywood','printed',rect(10.25,S.shoot-1.4,-0.5,-0.25),-8.5,8.5,{g:'deck',c:'wood'});
Q('lip','Flexible lip, 1/16 polycarbonate','poly',[E.map(r2),[r2(E[0]-1),r2(E[1]+.45)],[r2(E[0]-1),r2(E[1]+.39)],[r2(E[0]+1.05),.2],[r2(E[0]+1.1),.26]],-7.5,7.5,{g:'deck'});
const I=[parts.in_r.u,3.2],f=S.feed,ip=[off(E,-0.25),[r2(I[0]+.3),2.2],[r2(I[0]+.95),2.8],[r2(I[0]+.9),3.6],[r2(I[0]+.2),4.3],P(f+.3,4.2),P(f+1.3,3.5),P(f+1.5,-0.25),P(0,-0.25)];
Q('in_plate','Intake side plate, plywood','plate',ip,8.5,8.75,{g:'deck',mir:true});
const X=P(S.shoot,1),dx=X[0]-7.19,dy=X[1]-19.93,sp=[[2.25,15],[6.9,15],[8.55,16.5],[11.35,20.6],[11.25,22.6],[10.05,23.6],[8.35,23.6],[3.35,20],[2.25,18.2]].map(([a,b])=>[r2(a+dx),r2(b+dy)]);
Q('sh_plate','Shooter side plate, plywood','plate',sp,8.5,8.75,{g:'shooter',mir:true});
const pu=Math.round((4+dx)*2)/2,bt=r2(15+dy);
B('post_r','Side post, punched 2x1','frame',pu,r2((4.75+bt-1.5)/2),2,r2(bt-1.5-4.75),12,13,{g:'legs',mir:true});
B('beam_r','Cross beam, 2x4 lumber','printed',pu,r2(bt-.75),3.5,1.5,-13,13,{g:'legs',c:'wood'});
parts.brace={n:'Brace, 1x2 lumber',k:'printed',s:'bar',pl:'side',g:'legs',u:pu-1,v:r2(bt-2.4),u2:-4.3,v2:5.65,t:1.5,w0:12.05,w1:12.8,mir:true,c:'wood'};
const und=x=>r2(T[1]+(T[0]-x)*Math.tan(A*R)-.5/c);
Q('stand','Printed stand, sets the '+A+'° angle','printed',[[12,4.75],[13,4.75],[13,und(13)],[12,und(12)]],4,7,{g:'legs',mir:true,c:'blue'});
const M=(id,nm,ref,d,w0,w1)=>parts[id]={n:nm,k:'motor',s:'circle',pl:'side',g:parts[ref].g,u:parts[ref].u,v:parts[ref].v,d,w0,w1,fine:true};
M('m_feed','Intake motor, NEO Vortex and 4:1 gears','feed_r',2.4,8.8,15.5);M('m_top','Top shooter motor, NEO Vortex','sh_top',2.4,8.8,12.4);M('m_bot','Bottom shooter motor, NEO Vortex','sh_bot',2.4,-12.4,-8.8);
parts.belt={n:'Belt, 5 mm HTD, 130T',k:'belt',s:'belt',pl:'side',g:'deck',of:['spr1','spr2'],w0:-9.4,w1:-9.1,fine:true,d:0,t1:18,t2:18};
for(const[i,r]of[['spr1','feed_r'],['spr2','in_r']])parts[i]={n:'Belt pulley, 18T',k:'roller',s:'circle',pl:'side',g:'deck',u:parts[r].u,v:parts[r].v,d:1.13,w0:-9.4,w1:-9.1,fine:true};
B('battery','Battery, where the 2025 robot has it','elec',-4.75,4.2,7.1,6.6,8.6,11.9,{g:'elec',c:'black',lb:13.35});
B('elec_room','Room for the 2025 electronics on the belly pan','space',-1.5,4.9,17,4.2,-7.4,7.4,{g:'elec',fine:true});
const note=(id,s,pos,nm)=>{const[u,v]=P(s,1);parts[id]={n:nm||'Note',k:'piece',s:'box',pl:'side',g:'',u,v,a:14,b:2,r:-A,w0:-7,w1:7,c:'orange',in:pos}};
note('note_h',S.feed-.5,['hold']);note('note_s',S.feed+4,['shoot'],'Note, just before the shot');
parts.note_f={n:'Note on the carpet',k:'piece',s:'box',pl:'side',g:'',u:32,v:1,a:14,b:2,w0:-7,w1:7,c:'orange',in:['intake']};
const fl=(id,pts,pos,x={})=>parts[id]={n:'Way of the note',k:'guide',s:'flow',pl:'side',g:'',w0:-1,w1:1,pts,d:2,a:14,rd:4,speed:60,count:1,in:pos,...x};
fl('way_in',[[36,1],[r2(E[0]+1),1.1],P(0,1),P(S.feed-.5,1)],['intake']);
fl('way_out',[P(S.feed-.5,1),P(S.shoot,1)],['shoot'],{then:'release',speed:60});
parts.release={n:'Release',k:'guide',s:'shot',pl:'side',g:'shooter',w0:-1,w1:1,of:['sh_top','sh_bot'],flip:true,d:2,wt:0.52,top:5500,rpm:3500,pct:60,pose:'shoot',goal:{n:'Speaker, 2024',gap:18.1,up:78,open:18.6,tilt:165,deep:18,room:0}};
parts.speaker={n:'Speaker and subwoofer, 2024',k:'field',s:'element',pl:'side',g:'',e:'speaker',u:-16.5,v:0,flip:true,in:['shoot']};
const s={name:'Crescendo alpha',robot:{l:26,w:26,bt:3.5,bz:[1.5,6.5],rz:0.75,swerve:'max25',per:120,height:48,start:48,reach:12,weight:125,src:'Frame measured from the 2025 robot STEP files, bumpers guessed. 2024 limits from memory, not checked. This robot does not have to meet them'},
groups:{deck:{n:'Deck and intake',o:1},shooter:{n:'Shooter',o:2},legs:{n:'Legs and beams',o:3},elec:{n:'2025 battery and electronics',o:4}},parts,
positions:{drive:{n:'Driving',o:1,v:{},start:true,say:'Nothing moves but rollers. The intake always sticks out of the end that has no bumper.'},
intake:{n:'Picking up',o:2,v:{},say:'Drive at the note. The front wheels pull it over the lip, a 25 degree entry starts the bend, and the ramp carries it up over the frame.'},
hold:{n:'Holding a note',o:3,v:{},say:'One motor turns the intake and feed wheels. It stops here, before the note touches the shooter.'},
shoot:{n:'Shooting',o:4,v:{},say:'Put the bumper on the shooting end against the subwoofer. The feed wheels push the note into the spinning shooter wheels, and it leaves at '+A+' degrees.'}},
dims:{w:{n:'Inside the rails, for a 14 in note',a:['tube','l'],b:['tube','l'],ax:'h',view:'front',off:2},
h:{n:'Overall height',a:['#floor'],b:['sh_top','t'],ax:'v',view:'side',off:7},
reach:{n:'Intake past the frame',a:['#front'],b:['in_r','r'],ax:'h',view:'side',off:-5},
g1:{n:'Intake to feed wheels',a:['in_r','c'],b:['feed_r','c'],ax:'d',view:'side',off:4},g2:{n:'Feed to top shooter wheels',a:['feed_r','c'],b:['sh_top','c'],ax:'d',view:'side',off:4}},
ok:['@deck|@shooter','@deck|@legs','@legs|@shooter','#swerve_r|battery'],notes:{}};
delete s.dims.w;
fs.writeFileSync('crescendo-alpha.json',JSON.stringify(s,null,1));
// stock check: smallest rectangle round each laser part
const rectOf=pts=>{let b;for(let a=0;a<180;a++){const q=pts.map(([x,y])=>[x*Math.cos(a*R)+y*Math.sin(a*R),-x*Math.sin(a*R)+y*Math.cos(a*R)]),w=Math.max(...q.map(p=>p[0]))-Math.min(...q.map(p=>p[0])),h=Math.max(...q.map(p=>p[1]))-Math.min(...q.map(p=>p[1]));if(w<=19.25&&h<=10.5&&(!b||w*h<b[0]*b[1]))b=[w,h].map(r2)}return b||'TOO BIG'};
console.log('intake plate',rectOf(ip),'shooter plate',rectOf(sp),'ramp panels 17 x 10.25');
const d=(a,b)=>r2(Math.hypot(parts[a].u-parts[b].u,parts[a].v-parts[b].v));console.log('in-feed',d('in_r','feed_r'),'belt teeth',r2(d('in_r','feed_r')*2*25.4/5+18),'feed-sh',d('feed_r','sh_top'),'exit',P(S.shoot,1));
