// node play_test.js <bot> <players> <games> [person]  : same measurement as sim/pairs.py, or a random "person" at seat 0
const {Game,CH}=require('./play_engine.js'),[bot,n,N,person]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
const K=Object.keys(CH),W={},T={};let bad=0,asks={};const one=l=>l[Math.random()*l.length|0],sh=l=>{for(let i=l.length;i>1;){const j=Math.random()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l};
const ask=async s=>{asks[s.t]=(asks[s.t]||0)+1;
 if(s.t=='act')return Math.random()<.12||!s.acts.length?null:one(s.acts);
 if(s.t=='player'){if(!s.list.length)throw Error('no target '+s.title);return s.cancel&&Math.random()<.1?null:one(s.list)}
 if(s.t=='opts'){if(!s.opts.length)throw Error('no options');return s.multi?sh(s.opts.map(o=>o[1])).slice(0,s.multi):one(s.opts)[1]}
 if(s.skip&&!s.cards.length)return null;if(s.cards.length<s.min)throw Error('too few '+s.title);if(s.skip&&Math.random()<.3)return null;return sh([...s.cards]).slice(0,s.min+(Math.random()*(Math.min(s.max,s.cards.length)-s.min+1)|0))};
(async()=>{for(let m=0;m<N;m++){const c=sh([...K]),seats=[...Array(n)].map((_,i)=>[c[2*i],c[2*i+1]]),g=new Game(seats,{bot,check:m%10==0||person,human:person?0:-1,ask});const w=await g.play(person?3000:600);if(w===null){bad++;continue}
 seats.forEach((s,i)=>s.forEach(k=>{T[k]=(T[k]||0)+1;W[k]=(W[k]||0)+(i==w)}))}
console.log(JSON.stringify({bot,n,N,bad,asks:person?asks:0,w:Object.fromEntries(K.map(k=>[k,+(100*W[k]/T[k]).toFixed(1)]))}))})().catch(e=>{console.error(e);process.exit(1)});
