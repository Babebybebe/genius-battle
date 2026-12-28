// a person is asked before every block and every rescue, card or no card; only that person is told when there is none
const {Game}=require('../play_engine.js');let n=0;const ok=(x,m)=>{if(!x)throw Error(m);n++};
const mk=(human,ans)=>{const q=[],say=[],g=new Game([['watt','hooke'],['wright','mendel'],['cantor','leavitt']],{bot:'smart',human,ask:async(s,p)=>{q.push([p.i,s]);return ans(s,p)},tick:async(t,m)=>say.push([t,m])});for(const p of g.p){g.d.push(...p.hand);p.hand=[]}
 const give=(p,k)=>{const i=g.d.findIndex(c=>c.k==k),c=g.d.splice(i,1)[0];p.hand.push(c);return c};return{g,q,say,give}};
(async()=>{let r,k;
 r=mk(new Set([0,1]),()=>null);k=await r.g.respond(r.g.p[0],'P','X โจมตีคุณ จะกันไหม','ไม่กัน');ok(k===null&&r.q.length==1&&!r.q[0][1].cards.length&&r.q[0][1].skip&&!r.say.length,'asked with no card, nothing said aloud');
 r=mk(new Set([0,1]),s=>s.cards);let c=r.give(r.g.p[0],'P');k=await r.g.respond(r.g.p[0],'P','X โจมตีคุณ จะกันไหม','ไม่กัน');ok(k===c,'block with a card');
 r=mk(new Set([0,1]),s=>s.t=='opts'?false:s.cards);r.g.p[0].life=1;r.give(r.g.p[0],'H');await r.g.hurt(r.g.p[0],1,'x');ok(r.g.p[0].alive&&r.q.length==1&&r.q[0][1].use,'own rescue asked and used');
 r=mk(new Set([0,1]),s=>s.t=='opts'?false:null);r.g.p[0].life=1;r.give(r.g.p[0],'H');await r.g.hurt(r.g.p[0],1,'x');ok(!r.g.p[0].alive&&r.q.map(x=>x[0]).join()=='0,1','may refuse; the other person is asked even without a card');
 r=mk(new Set([0,1]),(s,p)=>s.t=='opts'?s.opts[0][1]:null);r.g.p[0].life=1;r.give(r.g.p[1],'H');await r.g.hurt(r.g.p[0],1,'x');ok(r.g.p[0].alive&&r.g.p[0].life==1,'saved by another person');
 r=mk(0,()=>null);r.g.p[1].life=1;await r.g.hurt(r.g.p[1],1,'x');ok(!r.q.length,'alone with bots: no empty question about others');
 r=mk(0,()=>null);r.g.p[0].life=1;await r.g.hurt(r.g.p[0],1,'x');ok(r.q.length==1,'alone with bots: own life asked');
 console.log('ask tests passed:',n)})().catch(e=>{console.error(e);process.exit(1)});
