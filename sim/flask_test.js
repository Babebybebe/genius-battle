// bots do not count people behind a flask when they weigh a trick on the whole table
const {Game}=require('../play_engine.js');let n=0;const ok=(x,m)=>{if(!x)throw Error(m);n++};
const mk=(roles,ev)=>{const g=new Game([['watt','hooke'],['wright','mendel'],['cantor','leavitt'],['gauss','newton']].slice(0,roles?4:2),{bot:'smart',roles});if(ev)g.ev=ev;return g},F={k:'flask',s:'bio'};
for(const k of['revolt','oral']){const t=['K',{k,s:'bio'}];
 let g=mk(['lord','loyal','rebel','spy'],[0,-2,2,0]);const L=g.p[0];
 g.ev=[0,-1,2,0];ok(g.fits(L,t),'one clear enemy, one mild friend: use it');
 g.p[2].eq.armour=F;ok(!g.fits(L,t),'the enemy has the flask: only the friend would be hurt');
 g.p[2].eq={};g.ev=[0,-3,.8,0];ok(!g.fits(L,t),'a strong friend would be hurt');
 g.p[1].eq.armour=F;ok(g.fits(L,t),'the friend is behind the flask: use it');
 g=mk(null);ok(g.fits(g.p[0],t),'duel');g.p[1].eq.armour=F;ok(!g.fits(g.p[0],t),'duel against a flask: wasted')}
(async()=>{const P=(roles,h=-1)=>{const g=new Game([['watt','hooke'],['pasteur','mendel'],['cantor','leavitt'],['gauss','newton']].slice(0,roles?4:2),{bot:'smart',roles,human:h});g.p[1].imm=new Set(['dismantle']);return g},t=['K',{k:'dismantle',s:'bio'}];
 let g=P(['lord','rebel','loyal','spy']);ok(!g.targets(g.p[0],'dismantle').includes(g.p[1]),'bot passes over immune Pasteur');ok(g.targets(g.p[0],'debate').includes(g.p[1]),'another trick still works');
 g.ev=[0,3,-2,0];ok(!g.fits(g.p[0],t),'the only enemy is immune: keep the card');g.p[1].imm=new Set(['steal']);ok(g.fits(g.p[0],t),'immunity moved on: use it');
 g=P(null);g.p[0].hand=[t[1]];ok(!g.acts(g.p[0]).some(x=>x[1]===t[1]),'duel: not offered to the bot');g=P(null,0);g.p[0].hand=[t[1]];ok(g.acts(g.p[0]).some(x=>x[1]===t[1]),'a person may still play it');
 let used=0,wasted=0;for(let m=0;m<300;m++){const g=new Game([['pasteur','hooke'],['wright','mendel'],['cantor','newton'],['gauss','watt']],{bot:m%2?'smart':'rand',roles:['lord','loyal','rebel','spy'].sort(()=>Math.random()-.5)}),T=g.trick.bind(g);g.trick=(a,k,x)=>{if(['steal','dismantle','debate'].includes(k)){used++;if(x.has('pasteur')&&x.imm.has(k))wasted++}return T(a,k,x)};await g.play(500)}
 ok(used>500&&!wasted,'wasted '+wasted+' of '+used);
console.log('flask tests passed:',n)})().catch(e=>{console.error(e);process.exit(1)});
