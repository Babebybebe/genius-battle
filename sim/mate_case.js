// node sim/mate_case.js : small situations for rebel bots looking for each other
const {Game}=require('../play_engine.js');let ok=0,bad=0;const t=(n,v)=>{v?ok++:(bad++,console.log('FAILED',n))};
const mk=(roles,ev={})=>{const g=new Game(roles.map((_,i)=>[['newton','curie'],['darwin','hooke'],['kepler','tesla'],['mendel','watt'],['euclid','galileo'],['pasteur','wright']][i]),{bot:'smart',roles,human:-1});for(const i in ev)g.ev[i]=ev[i];return g};
const R=['lord','rebel','rebel','loyal','spy'];
{const g=mk(R),a=g.p[1];t('nobody known: hits only the leader',g.foes(a,g.others(a)).map(x=>x.i).join()=='0');t('nobody known: no friend yet',!g.others(a).some(x=>g.friend(a,x)))}
{const g=mk(R),a=g.p[1];g.seen(g.p[2],g.p[0]);g.seen(g.p[2],g.p[0]);t('who hits the leader twice is a friend',g.friend(a,g.p[2]));t('and is not hit',!g.foes(a,g.others(a)).includes(g.p[2]))}
{const g=mk(R),a=g.p[1];g.seen(g.p[3],a);g.seen(g.p[3],a);t('who hits me twice is an enemy',g.foes(a,g.others(a)).includes(g.p[3]));t('hitting me makes the others likelier friends',g.mate(a,g.p[2])>1/3)}
{const g=mk(R),a=g.p[1],b=g.mate(a,g.p[2]);g.seen(g.p[2],a,-.7);t('who heals me is likelier a friend',g.mate(a,g.p[2])>b)}
{const g=mk(R,{2:2}),a=g.p[1];g.ev[3]=-.6;g.ev[4]=-.6;g.seen(g.p[3],g.p[2]);t('goes for the one who hurt the friend',g.hurtMate(a,g.p[3])>0&&!g.hurtMate(a,g.p[4]));t('quiet while nobody suspects it',g.sly(a));g.ev[1]=2;t('open once found out',!g.sly(a))}
{const g=mk(R,{2:2}),a=g.p[1];t('chances add up',Math.abs([2,3,4].reduce((s,i)=>s+g.mate(a,g.p[i]),0)-1)<1e-9);const h=()=>[2,3,4].map(i=>g.mate(a,g.p[i])).join(),b=h();[g.p[2].role,g.p[3].role]=['loyal','rebel'];t('does not peek at hidden roles',h()==b)}
{const g=mk(R),l=g.p[3],b=g.hate(l,g.p[2]);g.felt=null;t('others think as before',g.hate(l,g.p[2])==b)}
console.log(bad?bad+' FAILED':ok+' mate cases passed');process.exitCode=bad?1:0;
