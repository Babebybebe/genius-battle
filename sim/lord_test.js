// The leader alone against rebels and a hidden spy: how the ways to treat the likely spy change the result.
// Every way replays the very same game (same seed) up to the moment the last helper dies. node sim/lord_test.js <players> <seconds> <bot> <seed>
const {Game,CH,ROLES}=require('../play_engine.js'),K=Object.keys(CH),n=+process.argv[2],sec=+process.argv[3],bot=process.argv[4]||'smart',S0=+process.argv[5]||1;
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const sh=(l,r)=>{for(let i=l.length;i>1;){const j=r()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l},H=Game.prototype.hate;
const alone=(g,a)=>{let r=0,s=0;for(const x of g.p)if(x.alive){if(x.role=='loyal')return 0;if(x.role=='rebel')r++;if(x.role=='spy')s++}return a.role=='lord'&&s?r:0};
const V={},add=(k,many,one)=>V[k]=function(a,t){const r=alone(this,a);if(!r)return H.call(this,a,t);const l=this.others(a).sort((x,y)=>this.ev[x.i]-this.ev[y.i]);
 return t===l[0]&&this.ev[l[1].i]-this.ev[l[0].i]>=.3&&this.ev[t.i]<=.3?(r>1?many:one):1};
add('attack everyone (old)',1,1);add('spare always',-.3,-.3);add('spare while 2+ rebels',-.3,1);add('spare 2+, then rebel first',-.3,.3);add('help 2+, then rebel first',-.8,.3);add('rebel first',.3,.3);add('engine now',0,0);V['engine now']=H;
(async()=>{const S={};for(const k in V)S[k]={lord:0,rebel:0,spy:0,bad:0};let N=0,A=0;const end=Date.now()+sec*1e3;
 while(Date.now()<end){const seed=S0*1e6+N++;let hit=false;
  for(const k in V){const r=rng(seed),c=sh([...K],r),g=new Game([...Array(n)].map((_,i)=>[c[2*i],c[2*i+1]]),{bot,roles:sh([...ROLES[n]],r),rnd:r}),L=g.p.find(x=>x.role=='lord');Game.prototype.hate=V[k];
   if(!hit){const d=g.die.bind(g);g.die=async(p,s)=>{try{return await d(p,s)}finally{if(L.alive&&alone(g,L))hit=true}}}
   const w=await g.play(800);if(!hit)break;if(w===null)S[k].bad++;else S[k][g.win.roles[0]]++}A+=hit}
 console.log(JSON.stringify({n,bot,N,A,S}))})().catch(e=>{console.error(e);process.exit(1)});
