const fs=require('fs'),R=Math.PI/180,A=50,c=Math.cos(A*R),n=Math.sin(A*R),E=[21.68,0.9];
const r2=v=>Math.round(v*100)/100, P=(s,m)=>[r2(E[0]-s*c+m*n),r2(E[1]+s*n+m*c)];
const S={in:0.58,feed:12.08,shoot:24,end:28};
const parts={},C=(id,nm,k,s,m,d,w0,w1,x={})=>{const[u,v]=P(s,m);parts[id]={n:nm,k,s:'circle',pl:'side',u,v,d,w0,w1,...x}};
const Q=(id,nm,k,pts,w0,w1,x={})=>parts[id]={n:nm,k,s:'poly',pl:'side',pts,w0,w1,...x}, B=(id,nm,k,u,v,a,b,w0,w1,x={})=>parts[id]={n:nm,k,s:'box',pl:'side',u,v,a,b,w0,w1,...x};
const rect=(s0,s1,m0,m1)=>[P(s0,m0),P(s1,m0),P(s1,m1),P(s0,m1)];
const shaftIn=[23.4,3.1];
parts.in_r={n:'Intake wheels, 3 in compliant',k:'roller',s:'circle',pl:'side',g:'deck',u:23.4,v:3.1,d:3,w0:-7,w1:7};
C('feed_r','Feed wheels, 3 in compliant','roller',S.feed,3.0,3,-7,7,{g:'deck'});
C('sh_top','Top shooter wheels, 4 in','roller',S.shoot,3.75,4,-6.5,6.5,{g:'shooter'});
C('sh_bot','Bottom shooter wheels, 4 in','roller',S.shoot,-1.75,4,-6.5,6.5,{g:'shooter'});
Q('tube','Sloped rail, punched 2x1','frame',rect(1.5,26,-0.25,1.75),7.5,8.5,{g:'deck',mir:true});
Q('deck1','Deck panel 1, plywood','printed',rect(0,10.25,-0.5,-0.25).map(p=>p),-8.5,8.5,{g:'deck',c:'wood'});
Q('deck2','Deck panel 2, plywood','printed',rect(10.25,20.5,-0.5,-0.25),-8.5,8.5,{g:'deck',c:'wood'});
Q('lip','Flexible lip, 1/16 polycarbonate','poly',[P(0,-0.25),P(1,-0.25),P(1,-0.31),[22.75,0.2],[22.8,0.26]],-7.5,7.5,{g:'deck'});
const ip=[P(-0.6,1.3),P(-0.9,2.9),P(-0.1,4.1),P(1.6,4.6),P(12,4.6),P(13.6,3.6),P(13.6,-0.25),P(1,-0.25)];
Q('in_plate','Intake side plate, plywood','plate',ip,8.5,8.75,{g:'deck',mir:true});
const sp=[[2.25,15],[6.8,15],[8.4,16.5],[11.2,20.6],[11.1,22.6],[9.9,23.6],[8.2,23.6],[3.2,20],[2.25,18.2]];
Q('sh_plate','Shooter side plate, plywood','plate',sp,8.5,8.75,{g:'shooter',mir:true});
B('post_r','Side post, punched 2x1','frame',4,8.625,2,9.75,12.5,13.5,{g:'legs',mir:true});
B('beam_r','Cross beam, 2x4 lumber','printed',4,14.25,3.5,1.5,-13.5,13.5,{g:'legs',c:'wood'});
B('post_f','Front post, punched 2x1','frame',12.5,5.625,1,3.75,4,6,{g:'legs',mir:true});parts.post_f.w0=3.8;parts.post_f.w1=5.8;
B('beam_f','Front beam, 2x4 lumber','printed',12.5,8.25,3.5,1.5,-8.5,8.5,{g:'legs',c:'wood'});
parts.brace={n:'Brace, 2x2 lumber',k:'printed',s:'bar',pl:'side',g:'legs',u:3,v:12.6,u2:-4.3,v2:4.6,t:1.5,w0:10.9,w1:12.4,mir:true,c:'wood'};
Q('wedge','Printed wedge, sets the 50° angle','printed',[[10.8,9],[14.2,9],[14.2,9.42],[10.8,13.47]],7.5,8.5,{g:'legs',mir:true,c:'blue'});
const M=(id,nm,ref,d,w0,w1)=>parts[id]={n:nm,k:'motor',s:'circle',pl:'side',g:parts[ref].g,u:parts[ref].u,v:parts[ref].v,d,w0,w1,fine:true};
M('m_feed','Intake motor, Kraken X60 and 5:1','feed_r',2.4,8.8,15.5);M('m_top','Top shooter motor, Kraken X60','sh_top',2.4,8.8,12.4);M('m_bot','Bottom shooter motor, Kraken X60','sh_bot',2.4,-12.4,-8.8);
parts.chain={n:'Chain, #25',k:'belt',s:'belt',pl:'side',g:'deck',of:['spr1','spr2'],w0:-9.4,w1:-9.1,fine:true,d:0,t1:16,t2:16};
for(const[i,r]of[['spr1','feed_r'],['spr2','in_r']])parts[i]={n:'Sprocket, 16T',k:'roller',s:'circle',pl:'side',g:'deck',u:parts[r].u,v:parts[r].v,d:1.28,w0:-9.4,w1:-9.1,fine:true};
B('board','Electronics board, plywood','printed',-0.2,1.95,10.2,0.25,-9.5,9.5,{g:'elec',c:'wood',fine:true});
B('battery','Battery','elec',-8.5,5.2,3,6.6,-3.57,3.57,{g:'elec',c:'black',lb:13.35});
B('pdh','Power hub','elec',1.8,2.9,4.4,1.6,-4.45,4.45,{g:'elec',fine:true});
B('core','Systemcore','elec',-3.2,2.65,2.8,1.1,-2.7,2.7,{g:'elec',c:'dark',fine:true});
B('radio','Radio','elec',-4,3.2,1.2,2.1,-9,-4.4,{g:'elec',c:'dark',fine:true});
B('breaker','Main breaker','elec',-3.5,3.1,1.7,2,5,8,{g:'elec',c:'dark',fine:true});
const note=(id,s,pos,nm)=>{const[u,v]=P(s,1);parts[id]={n:nm||'Note',k:'piece',s:'box',pl:'side',g:'',u,v,a:14,b:2,r:-A,w0:-7,w1:7,c:'orange',in:pos}};
note('note_h',11,['hold']);note('note_s',16,['shoot'],'Note, just before the shot');
parts.note_f={n:'Note on the carpet',k:'piece',s:'box',pl:'side',g:'',u:32,v:1,a:14,b:2,w0:-7,w1:7,c:'orange',in:['intake']};
const fl=(id,pts,pos,x={})=>parts[id]={n:'Way of the note',k:'guide',s:'flow',pl:'side',g:'',w0:-1,w1:1,pts,d:2,a:14,rd:4,speed:60,count:1,in:pos,...x};
fl('way_in',[[36,1],[23.3,1.1],P(4,1),P(11,1)],['intake']);
fl('way_out',[P(11,1),P(S.shoot,1)],['shoot'],{then:'release',speed:60});
parts.release={n:'Release',k:'guide',s:'shot',pl:'side',g:'shooter',w0:-1,w1:1,of:['sh_top','sh_bot'],flip:true,d:2,wt:0.52,top:5500,rpm:3800,pct:60,pose:'shoot',goal:{n:'Speaker, 2024',gap:18.1,up:78,open:18.6,tilt:165,deep:18,room:0}};
parts.speaker={n:'Speaker and subwoofer, 2024',k:'field',s:'element',pl:'side',g:'',e:'speaker',u:-16.75,v:0,flip:true,in:['shoot']};
const s={name:'Crescendo alpha',robot:{l:26,w:27,bt:3.75,bz:[1,6],rz:1.75,swerve:'mk5n',per:120,height:48,start:48,reach:12,weight:125,src:'2024 limits from memory, not checked. This robot does not have to meet them'},
groups:{deck:{n:'Deck and intake',o:1},shooter:{n:'Shooter',o:2},legs:{n:'Legs and beams',o:3},elec:{n:'Electronics',o:4}},parts,
positions:{drive:{n:'Driving',o:1,v:{},start:true,say:'Nothing moves but rollers. The intake always sticks out over the front bumper.'},
intake:{n:'Picking up',o:2,v:{},say:'Drive at the note. The front wheels pull it over the lip, and the deck carries it up over the bumper.'},
hold:{n:'Holding a note',o:3,v:{},say:'One motor turns the intake and feed wheels. It stops here, before the note touches the shooter.'},
shoot:{n:'Shooting',o:4,v:{},say:'Back the rear bumper against the subwoofer. The feed wheels push the note into the spinning shooter wheels, and it leaves over the back at 50 degrees.'}},
dims:{w:{n:'Inside the rails, for a 14 in note',a:['tube','l'],b:['tube','l'],ax:'h',view:'front',off:2},
h:{n:'Overall height',a:['#floor'],b:['sh_top','t'],ax:'v',view:'side',off:7},
reach:{n:'Intake past the bumper',a:['#bfront'],b:['in_r','r'],ax:'h',view:'side',off:-5},
g1:{n:'Intake to feed wheels',a:['in_r','c'],b:['feed_r','c'],ax:'d',view:'side',off:4},g2:{n:'Feed to top shooter wheels',a:['feed_r','c'],b:['sh_top','c'],ax:'d',view:'side',off:4}},
ok:['@deck|@shooter','@deck|@legs','@legs|@shooter'],notes:{}};
delete s.dims.w;
fs.writeFileSync('crescendo-alpha.json',JSON.stringify(s,null,1));
// stock check: smallest rectangle round each laser part
const rectOf=pts=>{let b;for(let a=0;a<180;a++){const q=pts.map(([x,y])=>[x*Math.cos(a*R)+y*Math.sin(a*R),-x*Math.sin(a*R)+y*Math.cos(a*R)]),w=Math.max(...q.map(p=>p[0]))-Math.min(...q.map(p=>p[0])),h=Math.max(...q.map(p=>p[1]))-Math.min(...q.map(p=>p[1]));if(w<=19.25&&h<=10.5&&(!b||w*h<b[0]*b[1]))b=[w,h].map(r2)}return b||'TOO BIG'};
console.log('intake plate',rectOf(ip),'shooter plate',rectOf(sp),'deck 17 x 10.25, board 19 x 10.2');
const d=(a,b)=>r2(Math.hypot(parts[a].u-parts[b].u,parts[a].v-parts[b].v));console.log('in-feed',d('in_r','feed_r'),'chain links',d('in_r','feed_r')*8+16,'feed-sh',d('feed_r','sh_top'),'exit',P(24,1));
