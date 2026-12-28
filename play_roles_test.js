// node play_roles_test.js <bot> <players> <games> [person] : win rate of every side (and of every character, corrected for its role)
const {Game,CH,ROLES}=require('./play_engine.js'),[bot,n,N,person]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]],K=Object.keys(CH);
const one=l=>l[Math.random()*l.length|0],sh=l=>{for(let i=l.length;i>1;){const j=Math.random()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l};
const ask=async s=>s.t=='act'?Math.random()<.12||!s.acts.length?null:one(s.acts):s.t=='player'?s.cancel&&Math.random()<.1?null:one(s.list):s.t=='opts'?s.multi?sh(s.opts.map(o=>o[1])).slice(0,s.multi):one(s.opts)[1]:s.skip&&(!s.cards.length||Math.random()<.3)?null:sh([...s.cards]).slice(0,s.min);
(async()=>{const W={},T={},S={},G=[];let bad=0,turns=0;for(let m=0;m<N;m++){const c=sh([...K]),seats=[...Array(n)].map((_,i)=>[c[2*i],c[2*i+1]]),roles=sh([...ROLES[n]]),g=new Game(seats,{bot,roles,check:m%10==0||!!person,human:person?0:-1,ask});const w=await g.play(800);turns+=g.turns;if(w===null){bad++;continue}
 S[g.win.roles[0]]=(S[g.win.roles[0]]||0)+1;seats.forEach((s,i)=>{const r=roles[i],v=g.win.seats.includes(i);T[r]=(T[r]||0)+1;W[r]=(W[r]||0)+v;s.forEach(k=>G.push([k,r,v]))})}
const rate={};for(const r in T)rate[r]=W[r]/T[r];const c={};for(const[k,r,v]of G){c[k]??=[0,0];c[k][0]+=v-rate[r];c[k][1]++}
const d=Object.entries(c).map(([k,x])=>[k,+(100*x[0]/x[1]).toFixed(1)]).sort((a,b)=>b[1]-a[1]);
console.log(bot,n,'games',N,'unfinished',bad,'turns',(turns/N).toFixed(0),'side wins',Object.entries(S).map(([k,v])=>k+' '+(100*v/N).toFixed(1)).join(' | '),'\n   character vs average, best',d.slice(0,4).join(' '),' worst',d.slice(-4).join(' '))})().catch(e=>{console.error(e);process.exit(1)});
