// Rebels all dead, a helper and the spy still hidden: how should the leader judge? Same game (same seed) up to that moment for every way.
// node sim/endgame_test.js <players> <seconds> <bot> <seed>
const {Game,CH,ROLES}=require(process.env.ENGINE||'../play_engine_before_endgame.js'),K=Object.keys(CH),n=+process.argv[2],sec=+process.argv[3],bot=process.argv[4],S0=+process.argv[5];
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},sh=(l,r)=>{for(let i=l.length;i>1;){const j=r()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l};
const P=Game.prototype,seen0=P.seen,trick0=P.trick,hate0=P.hate,late=g=>{const h=r=>g.p.some(x=>x.alive&&x.role==r);return !h('rebel')&&h('spy')&&h('loyal')&&h('lord')};
// freeze: hits between the hidden ones say nothing. group: a trick on the whole table that also hits the leader looks bad. need: how much worse than the best looking one before the leader attacks (99 = never)
const V={now:[0,0,0],freeze:[1,0,0],'freeze+group':[1,.7,0],'freeze+group, sure .5':[1,.7,.5],'freeze+group, sure 1':[1,.7,1],'freeze+group, sure 2':[1,.7,2],'leader waits':[1,.7,99]};
(async()=>{const S={};for(const k in V)S[k]={lord:0,spy:0,rebel:0,own:0,N:0};let i=0,A=0;const end=Date.now()+sec*1e3;
 while(Date.now()<end){const seed=S0*1e6+i++;let hit=false;for(const k in V){const[fr,gr,need]=V[k],s=S[k];let own=0;
  P.seen=function(a,t,w=1){if(fr&&t.role!='lord'&&late(this))return;return seen0.call(this,a,t,w)};
  P.trick=async function(a,kind,t){if(gr&&(kind=='revolt'||kind=='oral')&&a.role!='lord'&&late(this)&&this.hits(a,kind).some(x=>x.role=='lord'))this.suspect(a.i,gr);return trick0.call(this,a,kind,t)};
  P.hate=function(a,t){if(need&&a.role=='lord'&&late(this)){const m=Math.min(...this.others(a).map(x=>this.ev[x.i]));return this.ev[t.i]-m>=need?1:-.3}return hate0.call(this,a,t)};
  const r=rng(seed),c=sh([...K],r),g=new Game([...Array(n)].map((_,i)=>[c[2*i],c[2*i+1]]),{bot,roles:sh([...ROLES[n]],r),rnd:r}),d=g.die.bind(g);
  g.die=async(p,src)=>{if(p.role=='loyal'&&src?.role=='lord'&&late(g))own=1;try{return await d(p,src)}finally{if(late(g))hit=true}};
  const w=await g.play(800);if(!hit)break;if(w!==null){s.N++;s[g.win.roles[0]]++;s.own+=own}}A+=hit}
 console.log(JSON.stringify({n,bot,i,A,S}))})().catch(e=>{console.error(e);process.exit(1)});
