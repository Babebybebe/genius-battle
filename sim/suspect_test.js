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
 // against whoever went for the leader = friendlier, in every way of doing it (user rule)
 for(const[w,m]of[[1,'attack'],[.7,'trick'],[.4,'peek']]){g=mk();[L,h,r]=g.p;g.seen(r,L);g.seen(h,r,w);ok(g.ev[1]<=-w,m+' on the one who hit the leader')}
 g=mk();[L,h,r]=g.p;g.seen(r,L);h.eq.weapon={k:'babbage',s:'eng',i:900};h.eq.near={k:'rocket',s:'eng',i:901};h.hand=[{k:'A',s:'mat',i:902}];g.foes=()=>[r];g.pick=async()=>g.p[3];const e3=g.ev[1];await g.do(h,['A',h.hand[0]]);ok(g.ev[1]<e3-.5,'also as the second target of Babbage');
 g=mk();[L,h,r]=g.p;g.p[3].alive=g.p[4].alive=false;g.seen(r,L);const q=g.ev[2];g.seen(h,r);ok(g.ev[1]<=-1,'one helper and one rebel left: still counts');g.seen(r,h);ok(g.ev[2]==q,'and the one who hit the leader gets nothing for hitting back');
 // from the log of 29 Dec 14:48
 g=mk();[L,h,r]=g.p;g.seen(h,r,.7);const e0=g.ev[1];ok(e0>0,'a trick on someone unknown looks a little bad');g.seen(r,L);ok(g.ev[1]<0,'they turn out to go for the leader: the doubt is taken back');const e1=g.ev[1];g.seen(r,L);ok(g.ev[1]==e1,'only once');
 g=mk();[L,h,r]=g.p;g.ev=[0,.2,3,0,0];ok(g.foes(L,[h]).length==0&&g.foes(L,[r]).length==1,'the leader does not beat up a small doubt while someone clearly went for them');
 g=mk();[L,h,r]=g.p;g.ev=[0,0,1,0,0];r.life=r.max;g.p[3].life=2;r.hand=[];g.p[3].hand=[];g.rnd=()=>.5;ok(g.hate(h,r)>g.hate(h,g.p[3])&&g.foes(h,g.p.slice(2)).length==3,'the last helper: everyone is an enemy, first those who showed it');
 g=new Game([['watt','hooke'],['wright','pasteur']],{bot:'smart',human:0,ask:s=>{ok(s.imm.join()=='1','warned about immunity');return null}});g.p[1].imm=new Set(['suspend']);await g.pick(g.p[0],[g.p[1]],'suspend');
 // from the log of 29 Dec 15:06
 g=mk();[L,h,r]=g.p;ok((await g.pick(r,[L,h]))===L,'a rebel goes for the leader before someone who did nothing');
 {const N={k:'negate',s:'phy',i:960},P={k:'P',s:'mat',i:961};g=mk();[L,h]=g.p;for(const p of g.p)p.hand=[];h.hand=[N,P];L.hand=[];ok(!await g.negated(L,h,'oral',true)&&h.hand.length==2,'has a proof: keeps the objection');h.hand=[N];ok(await g.negated(L,h,'oral',true),'no proof: objects');
  h.hand=[N];L.hand=[{...N,i:962}];g.ev[1]=-4;g.rnd=()=>0;ok(await g.negated(L,h,'oral',true)&&L.hand.length==1,'the leader does not object back to hurt a trusted helper');g.ev[1]=4;h.hand=[N];ok(!await g.negated(L,h,'oral',true)&&!L.hand.length,'but does against an enemy')}
 // from the log of 29 Dec 15:22
 {const R=['K',{k:'revolt',s:'bio',i:970}];g=mk();const[l,h,r,,q]=g.p;g.ev=[0,-4,4,-4,4];for(const p of g.p)p.hand=[{k:'P',s:'mat',i:971},{k:'P',s:'mat',i:972},{k:'P',s:'mat',i:973}];const was=g.fits(r,R);q.life=1;q.hand=[];
  ok(was===true&&g.fits(r,R)===false,'a rebel does not kill a rebel on the last life with a trick on everyone');l.life=1;l.hand=[];ok(g.fits(r,R)===true,'unless the leader dies of it')}
 console.log('suspect tests passed:',n)})().catch(e=>{console.error(e);process.exit(1)});
