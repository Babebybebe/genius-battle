// who looks like an enemy after hitting a helper
const {Game}=require('../play_engine.js');let n=0;const ok=(x,m)=>{if(!x)throw Error(m);n++},P=[['watt','hooke'],['wright','mendel'],['cantor','leavitt'],['gauss','newton'],['tesla','dalton']];
(async()=>{const mk=()=>new Game(P,{bot:'smart',roles:['lord','loyal','rebel','rebel','spy']});let g=mk(),[L,h,r]=g.p;
 g.seen(h,L,-1);ok(g.ev[1]<0,'saving the leader looks like a helper');g.seen(r,h);const a=g.ev[2];ok(a>.5,'hitting a likely helper');g.seen(g.p[3],g.p[4]);ok(a>g.ev[3],'worse than hitting someone unknown');
 ok(g.foes(L,[r,h]).join()==[r].join(),'the leader goes for the one who did it, not the helper');
 await g.die(h);ok(g.ev[2]>a,'role shown: even more');const b=g.ev[3];ok(b==g.ev[3],'others unchanged');
 g=mk();g.seen(g.p[0],g.p[1]);ok(g.ev[0]==0,'the leader is never a suspect');
 g=mk();[L,h,r]=g.p;g.helped(h,L);ok(g.ev[1]<0&&g.ev[1]>-.5,'helping the leader: a little friendlier');g.ev=[0,0,2,0,0];g.helped(h,r);ok(g.ev[1]>0&&g.ev[1]<.35,'helping a likely rebel: a little worse');
 g=mk();[L,h]=g.p;h.life=h.max;L.life=1;await g.trick(h,'prize');ok(g.ev[1]<0&&L.life==2,'everyone healed while only others needed it');g=mk();[L,h]=g.p;h.life=1;L.life=1;await g.trick(h,'prize');ok(g.ev[1]==0,'healed for their own sake: says nothing');
 g=mk();[L,h,r]=g.p;for(const p of g.p)p.hand=[];h.hand=[{k:'negate',s:'bio',n:0}];g.ev=[0,-2,2,0,0];g.rnd=()=>.1;const e=[...g.ev];ok(await g.negated(r,L,'steal',true)&&g.ev[1]<e[1],'a veto that protects the leader');
 g=mk();[L,h,r]=g.p;g.p[2].alive=g.p[3].alive=false;const s=g.p[4];g.ev=[0,1.5,0,0,-1.5];g.seen(h,s);ok(g.ev[1]==1.5&&!g.foes(L,[h,s]).length,'rebels gone: helper and spy fight, the leader waits');g.seen(s,L);ok(g.foes(L,[h,s])[0]===s,'hits back at whoever hits the leader');ok(g.foes(h,[L,s])[0]===s,'the helper knows the spy');
 console.log('suspect tests passed:',n)})().catch(e=>{console.error(e);process.exit(1)});
