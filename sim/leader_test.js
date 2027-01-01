// the skills that only work for the leader, one in every field. node sim/leader_test.js
const {Game,CH,SY}=require('../play_engine.js'),A=require('assert');
const R=['lord','loyal','rebel','spy'],mk=(k,roles=R,o={})=>{const g=new Game([[k,'hooke'],['nobel','dalton'],['watt','galileo'],['mendel','kepler']],{bot:'smart',roles,rnd:()=>.5,...o});for(const p of g.p)p.hand=[];return g},P=(i,s='phy')=>({k:'P',s,i:900+i}),not=['loyal','lord','rebel','spy'];
(async()=>{let n=0;const ok=(a,b)=>{A.ok(a,b);n++};
 const L='newton euclid darwin mendeleev copernicus archimedes'.split(' ');ok(SY.every(s=>L.filter(k=>CH[k].includes(s)).length==1),'one in every field');
 let g=mk('newton');const d=g.dist(g.p[0],g.p[2]);ok(d==1&&mk('newton',not).dist(g.p[0],g.p[2])!=null,'Newton');g=mk('newton',not);ok(g.dist(g.p[0],g.p[2])==2,'only as leader');
 for(const[roles,yes]of[[R,1],[not,0]]){
  g=mk('darwin',roles);let a=g.p[0];a.life=1;g.acts=()=>[];await g.turn(a);ok(a.life==1+yes,'Darwin '+yes);
  g=mk('mendeleev',roles);a=g.p[0];g.acts=()=>[];let why=[];const G=g.gain;g.gain=function(p,k,w){why.push(w);return p===a&&w!='ช่องว่างในตาราง'?[]:G.call(this,p,k,w)};g.d.length=0;g.dis=[];await g.turn(a);ok(why.includes('ช่องว่างในตาราง')==!!yes,'Mendeleev '+yes);
  g=mk('copernicus',roles);a=g.p[0];g.acts=()=>[];g.p[1].hand=[P(1)];why=[];const G2=g.gain;g.gain=function(p,k,w){why.push(w);return G2.call(this,p,k,w)};await g.turn(a);ok(why.includes('วงโคจร')==!!yes,'Copernicus '+yes);
  g=mk('archimedes',roles);a=g.p[0];g.turns=1;a.hand=[{k:'rocket',s:'phy',i:910},{k:'beagle',s:'phy',i:911}];await g.do(a,['T',a.hand[0]]);const h=a.hand.length;await g.do(a,['T',a.hand.find(c=>c.i==911)]);ok(h==1+yes&&a.hand.length==yes,'Archimedes once a turn '+yes);
  g=mk('euclid',roles);a=g.p[0];g.ev=[-1,-3,2,0];g.p[1].hand=[P(2)];if(!yes)g.ev=[-3,0,0,0];const c=await g.respond(a,'P','x','');ok(!!c==!!yes&&g.p[1].hand.length==1-yes,'Euclid '+yes);if(yes){g.p[1].hand=[P(3)];ok(!await g.respond(a,'P','x',''),'once a round')}}
 // people: the leader asks, the other person answers (office room)
 {const asks=[];g=mk('euclid',R,{human:new Set([0,2]),ask:async(s,p)=>{asks.push([p.i,s.title]);return s.t=='player'?g.p[2]:p.i==2?[s.cards[0]]:null}});g.p[2].hand=[P(4)];const c=await g.respond(g.p[0],'P','โจมตี','ไม่กัน');ok(c?.i==904&&asks[1][1].startsWith('ขอบทพิสูจน์')&&asks[2][0]==2,'people')}
 {g=mk('euclid',R,{human:0,ask:async s=>null});g.p[1].hand=[P(5)];ok(!await g.respond(g.p[0],'P','โจมตี','ไม่กัน')&&!g.p[0].once.has('lend'),'may say no and keeps it')}
 console.log('leader tests passed:',n)})().catch(e=>{console.error(e);process.exitCode=1});
// Darwin: 3 discarded give 4 cards, 4 discarded give 6
(async()=>{for(const[n,want]of[[1,2],[3,4],[4,6]]){const g=new Game([['darwin','hooke'],['nobel','dalton'],['watt','galileo'],['mendel','kepler']],{human:0,roles:R,ask:async s=>s.cards.slice(0,n)}),a=g.p[0];a.hand=[1,2,3,4,5].map(i=>P(i));await g.do(a,['darwin']);A.equal(a.hand.length,5-n+want)}console.log('Darwin test passed')})().catch(e=>{console.error(e);process.exitCode=1});
