// node sim/pair_win.js <players> <seconds> <out.json> : random pairs, wins of every pair in every role. pair_win.py makes win.js from the files
const {Game,CH,ROLES}=require('../play_engine.js'),n=+process.argv[2],S=+process.argv[3],K=Object.keys(CH),N=K.length,sh=a=>{for(let i=a.length;i>1;){const j=Math.random()*i--|0;[a[i],a[j]]=[a[j],a[i]]}return a};
(async()=>{const end=Date.now()+S*1e3,T={};for(const r of new Set(ROLES[n]))T[r]={w:Array(N*N).fill(0),n:Array(N*N).fill(0)};let G=0;
 while(Date.now()<end){const k=sh(K.map((_,i)=>i)),r=sh([...ROLES[n]]),s=r.map((_,i)=>[k[2*i],k[2*i+1]].sort((a,b)=>a-b)),g=new Game(s.map(c=>c.map(i=>K[i])),{bot:'smart',roles:r});await g.play(500);G++;if(!g.win)continue;
  s.forEach(([a,b],i)=>{const t=T[r[i]];t.n[a*N+b]++;if(g.win.seats.includes(i))t.w[a*N+b]++})}
 require('fs').writeFileSync(process.argv[4],JSON.stringify({n,G,K,T}));console.log(n,'games',G)})();
