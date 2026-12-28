// How much should hitting a likely helper count against someone? Same seeds for every way. node sim/helper_test.js <players> <seconds> <bot> <seed>
const {Game,CH,ROLES}=require(process.env.ENGINE||'../play_engine_before_helper.js'),K=Object.keys(CH),n=+process.argv[2],sec=+process.argv[3],bot=process.argv[4],S0=+process.argv[5];
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},sh=(l,r)=>{for(let i=l.length;i>1;){const j=r()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l};
const seen0=Game.prototype.seen,die0=Game.prototype.die,cl=x=>Math.max(-4,Math.min(4,x));
// up: weight for hitting a likely helper (now .7). show: when a dead helper's role is shown, add this much per earlier hit to those who hit them
const V={now:[0,0],'helper 1.0':[1,0],'helper 1.4':[1.4,0],'shown .5':[0,.5],'1.0 + shown .5':[1,.5],'1.4 + shown .5':[1.4,.5],'1.0 + shown 1':[1,1]};
(async()=>{const S={};for(const k in V)S[k]={lord:0,rebel:0,spy:0,hit:0,hitL:0,hitR:0,N:0};const end=Date.now()+sec*1e3;let i=0;
 while(Date.now()<end){const seed=S0*1e6+i++;for(const k in V){const[up,show]=V[k],s=S[k];
  Game.prototype.seen=function(a,t,w=1){if(!this.roles||a===t)return;if(a.role=='lord'){if(w>=.7&&t.alive){s.hit++;s.hitL+=t.role=='loyal';s.hitR+=t.role=='rebel'}return}(this.H??=[]).push([a.i,t.i,w]);
   if(up&&t.role!='lord'&&this.ev[t.i]<-.3&&w>0){this.ev[a.i]=cl(this.ev[a.i]-up*w*Math.tanh((this.ev[t.i]-.5)/1.5));return}return seen0.call(this,a,t,w)};
  Game.prototype.die=async function(p,src){if(show&&p.role=='loyal')for(const[a,t,w]of this.H||[])if(t==p.i&&w>0&&this.p[a].alive)this.ev[a]=cl(this.ev[a]+show*w);return die0.call(this,p,src)};
  const r=rng(seed),c=sh([...K],r),g=new Game([...Array(n)].map((_,i)=>[c[2*i],c[2*i+1]]),{bot,roles:sh([...ROLES[n]],r),rnd:r});if(await g.play(800)!==null){s.N++;s[g.win.roles[0]]++}}}
 console.log(JSON.stringify({n,bot,S}))})().catch(e=>{console.error(e);process.exit(1)});
