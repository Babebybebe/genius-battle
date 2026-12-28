// node sim/role_pick.js <players> <seconds> <out.json> : random pairs, wins of every character in every role. role_pick.py adds the files up
const {Game,CH,ROLES}=require('../play_engine.js'),n=+process.argv[2],S=+process.argv[3],sh=a=>{for(let i=a.length;i>1;){const j=Math.random()*i--|0;[a[i],a[j]]=[a[j],a[i]]}return a};
(async()=>{const end=Date.now()+S*1e3,T={};let G=0;while(Date.now()<end){const k=sh(Object.keys(CH)),r=sh([...ROLES[n]]),s=r.map((_,i)=>[k[2*i],k[2*i+1]]),g=new Game(s,{bot:'smart',roles:r});await g.play(600);G++;if(!g.win)continue;
 s.forEach((c,i)=>{const v=+g.win.seats.includes(i);for(const x of[...c,'*']){const q=((T[r[i]]??={})[x]??=[0,0]);q[0]+=v;q[1]++}})}
require('fs').writeFileSync(process.argv[4],JSON.stringify(T));console.log(n,'games',G)})();
