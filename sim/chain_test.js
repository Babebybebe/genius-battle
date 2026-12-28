// the printing press has no limit on attacks (user rule); Kepler and Copernicus draw from attacks once a turn
const {Game,CH}=require('../play_engine.js'),K=Object.keys(CH),sh=l=>{for(let i=l.length;i>1;){const j=Math.random()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l};
(async()=>{let mx={press:0,other:0},gk=0,gc=0,bad=0,W=[0,0];for(let m=0;m<600;m++){const o=sh(K.filter(k=>k!='kepler'&&k!='copernicus')),n=m%2?5:2,s=[['kepler','copernicus'],...[...Array(n-1)].map((_,i)=>[o[2*i],o[2*i+1]])],g=new Game(s,{bot:'smart',check:true});let a={},t=-1;
 const G=g.gain.bind(g),D=g.do.bind(g);g.gain=async(p,k,w)=>{if(g.turns!=t){t=g.turns;a={}}if(w=='กฎข้อที่ 3')gk=Math.max(gk,a.k=(a.k||0)+1);if(w=='ร่างแรกของระบบสุริยะ')gc=Math.max(gc,a.c=(a.c||0)+1);return G(p,k,w)};
 g.do=async(p,x)=>{const w=p.weapon,r=await D(p,x);if(['A','two','lever'].includes(x[0]))mx[w=='press'?'press':'other']=Math.max(mx[w=='press'?'press':'other'],p.shots);return r};
 const w=await g.play(600);if(w===null)bad++}
console.log('most attacks in a turn',mx,'kepler draws/turn',gk,'copernicus',gc,'unfinished',bad)})().catch(e=>{console.error(e);process.exit(1)});
