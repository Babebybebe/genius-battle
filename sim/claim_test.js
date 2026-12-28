// node sim/claim_test.js <players> <role> [seconds] : a smart seat with this role stays quiet, tells the truth, or lies, at the start. Same seats for every choice; prints how often that seat wins
const {Game,CH,ROLES}=require('../play_engine.js'),n=+process.argv[2]||5,role=process.argv[3]||'loyal',S=+process.argv[4]||45,sh=a=>{for(let i=a.length;i>1;){const j=Math.random()*i--|0;[a[i],a[j]]=[a[j],a[i]]}return a};
(async()=>{const V=[null,'loyal','rebel','spy'],W=V.map(()=>0),end=Date.now()+S*1e3;let G=0;while(Date.now()<end){const k=sh(Object.keys(CH)),r=sh([...ROLES[n]]),s=r.map((_,i)=>[k[2*i],k[2*i+1]]),me=r.indexOf(role);G++;
 for(let v=0;v<V.length;v++){const g=new Game(s,{bot:'smart',roles:r});if(V[v])g.claim(me,V[v]);await g.play(600);W[v]+=!!g.win?.seats.includes(me)}}
console.log(n,role,'games',G,'+-'+(50/Math.sqrt(G)).toFixed(1),V.map((v,i)=>`${v?'says '+v:'quiet'} ${(100*W[i]/G).toFixed(1)}`).join(' | '))})();
