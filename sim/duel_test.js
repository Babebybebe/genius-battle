// the user's game of 29 Dec 10:16: the leader took the helper for a rebel, because the helper had hit a trusted player who turned out to be the spy
const {Game}=require('../play_engine.js'),assert=require('assert');
const mk=()=>new Game([['copernicus','curie'],['euclid','halley'],['darwin','noether'],['leavitt','mendel'],['newton','turing']],{bot:'smart',roles:['rebel','lord','spy','loyal','rebel']});
let ran=0;const ok=(n,x)=>{ran++;assert(x,n);console.log('ok',n)};
(async()=>{const g=mk(),p=g.p,L=p[1];p[4].alive=false;g.ev=[-.6,0,-2.3,-.8,0];
 for(let i=0;i<5;i++)g.seen(p[3],p[2]);ok('hitting a trusted player looks bad',g.ev[3]>2);
 await g.die(p[2],p[0]);ok('spy shown: the helper is cleared',g.ev[3]<-.5);
 const e=[...g.ev];g.seen(p[0],p[3]);g.seen(p[3],p[0]);ok('blows between the last two say nothing',g.ev.every((x,i)=>x==e[i]));
 g.seen(p[0],L,.7);g.seen(p[0],L,.7);ok('bomb and suspension on the leader: the leader goes for the rebel, not the helper',g.hate(L,p[0])>0&&g.hate(L,p[3])<0);
 console.log(ran,'passed')})().catch(e=>{console.error(e.message);process.exit(1)});
