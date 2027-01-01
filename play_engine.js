// อัจฉริยะเดือด: the balanced rules of sim/game.py, asynchronous so seats can be people.
// opts.human = seat of the person (-1 none) or a Set of seats (network room, then opts.names names every seat); opts.ask(spec, player) -> promise; opts.tick(text, meta) -> promise
const SY=['phy','mat','bio','chem','ast','eng'];
const SYN={phy:'ฟิสิกส์',mat:'คณิต',bio:'ชีวะ',chem:'เคมี',ast:'ดาราศาสตร์',eng:'วิศวกร'};
const CH={newton:[4,'phy'],einstein:[3,'phy'],faraday:[3,'phy'],schrodinger:[3,'phy'],hooke:[4,'phy'],alhazen:[4,'phy'],euclid:[3,'mat'],gauss:[3,'mat'],noether:[3,'mat'],fibonacci:[4,'mat'],cantor:[3,'mat'],turing:[3,'mat'],darwin:[4,'bio'],pasteur:[3,'bio'],mendel:[4,'bio'],mendeleev:[3,'chem'],curie:[3,'phy','chem'],copernicus:[4,'ast'],galileo:[4,'ast'],kepler:[3,'ast'],halley:[4,'ast'],leavitt:[3,'ast'],archimedes:[3,'eng'],tesla:[3,'eng'],lovelace:[3,'eng'],watt:[4,'eng'],wright:[4,'eng'],lavoisier:[4,'chem'],dalton:[3,'chem'],nobel:[4,'chem']};
const FAR=new Set('pasteur einstein curie lovelace archimedes gauss faraday noether leavitt mendeleev schrodinger euclid dalton turing'.split(' '));
const WEAP={press:1,microscope:1,vacuum:2,compass:2,kite:2,coil:3,claw:3,babbage:3,telescope:4};
const SLOT={cage:'armour',flask:'armour',beagle:'far',rocket:'near'};for(const w in WEAP)SLOT[w]='weapon';
const TOOLS={press:2,microscope:1,vacuum:1,compass:1,kite:1,coil:1,claw:1,babbage:1,telescope:1,cage:2,flask:1,beagle:3,rocket:3};
const TRICKS={dismantle:6,steal:5,grant:4,negate:4,debate:3,revolt:3,suspend:3,oral:2,meeting:2,joint:2,prize:1,bomb:1};
const COUNT={A:32,P:16,H:9,...TOOLS,...TRICKS};
const CN={A:'หักล้าง',P:'พิสูจน์',H:'แรงบันดาลใจ',press:'แท่นพิมพ์กูเทนเบิร์ก',microscope:'กล้องจุลทรรศน์',vacuum:'ปั๊มสุญญากาศ',compass:'วงเวียนกับสันตรง',kite:'ว่าวแฟรงคลิน',coil:'ขดลวดเทสลา',claw:'กรงเล็บอาร์คิมิดีส',babbage:'เครื่องวิเคราะห์แบบเบจ',telescope:'กล้องโทรทรรศน์',cage:'กรงฟาราเดย์',flask:'ขวดคอหงส์',beagle:'เรือบีเกิล',rocket:'จรวด',dismantle:'จับผิดงานวิจัย',steal:'ขโมยสมุดบันทึก',grant:'ได้ทุนวิจัย',negate:'คัดค้าน',debate:'ดีเบต',revolt:'ปฏิวัติความคิด',suspend:'สั่งพักงาน',oral:'สอบปากเปล่า',meeting:'ประชุมวิชาการ',joint:'ร่วมวิจัย',prize:'รางวัลใหญ่',bomb:'แล็บระเบิด'};
const VAL={H:9,grant:8,P:6,A:5,steal:7,negate:6,dismantle:6,joint:6,suspend:6,debate:4,revolt:5,oral:5,meeting:4,prize:2,bomb:1};
// picking two characters for the role in hand. Points = how much more often the character wins as leader, helper, rebel, spy (sim/role_pick.js); the style that fits the role gets a bonus (user rule)
const FORR={leavitt:[9,8,8,6],mendeleev:[8,3,2,1],newton:[4,-3,-3,0],alhazen:[-5,-4,-2,0],noether:[3,2,2,3],faraday:[6,8,11,-1],turing:[3,1,1,0],lovelace:[9,2,2,4],kepler:[1,4,2,1],watt:[-7,-7,-6,-4],dalton:[5,3,2,1],galileo:[-9,-8,-6,-4],wright:[-5,-5,-3,-3],nobel:[-8,-3,-5,-3],halley:[-7,-4,-5,-2],archimedes:[7,1,1,-1],gauss:[3,2,0,1],lavoisier:[-5,-6,-5,-2],euclid:[9,1,1,1],mendel:[-6,-4,-4,-2],darwin:[6,2,0,4],copernicus:[1,3,1,0],fibonacci:[-9,-3,-3,-3],hooke:[-5,-5,-4,-2],pasteur:[9,2,3,4],schrodinger:[4,1,1,-1],tesla:[3,6,5,0],einstein:[-4,-1,-1,-3],curie:[3,4,7,-2],cantor:[0,0,-4,6]};
const STY={atk:'einstein kepler halley nobel copernicus archimedes curie schrodinger fibonacci tesla',sup:'leavitt lovelace faraday turing galileo dalton mendeleev mendel gauss alhazen darwin cantor',def:'newton euclid pasteur hooke lavoisier noether watt wright'},SN={atk:'สายบุก',sup:'สายซัพพอร์ต',def:'สายตั้งรับ'},LIKE={lord:'def',loyal:'sup',rebel:'atk',spy:'def'};
const styleOf=k=>Object.keys(STY).find(s=>STY[s].split(' ').includes(k)),fitsRole=(k,r,b=5)=>FORR[k][['lord','loyal','rebel','spy'].indexOf(r)]+(styleOf(k)==LIKE[r]?b:0);
// rate(x,y) = the pair's own strength, about 100 for a middling pair
// free for all: one character each (user rule). How often each wins alone at 5 players, bots only (sim/solo_test.js)
const SOLO={noether:31,newton:29,wright:28,darwin:26,euclid:25,alhazen:24,lovelace:24,turing:24,mendeleev:24,faraday:24,lavoisier:24,dalton:23,gauss:23,watt:22,leavitt:21,copernicus:20,hooke:20,mendel:20,pasteur:19,halley:18,fibonacci:17,galileo:16,archimedes:15,nobel:15,schrodinger:15,curie:15,einstein:12,tesla:9,cantor:9,kepler:8},pickSolo=(h,smart)=>[smart?best(h,k=>SOLO[k]):h[Math.random()*h.length|0]];
const pickPair=(h,r,rate,b)=>{let o=null;for(const x of h)for(const y of h)if(x<y){const v=rate(x,y)*(r?.3:1)+(r?fitsRole(x,r,b)+fitsRole(y,r,b):0);if(!o||v>o[0])o=[v,[x,y]]}return o[1]};
const val=c=>VAL[c.k]??5, AIM=['dismantle','steal','debate','suspend'], cn=c=>`${CN[c.k]} (${SYN[c.s]})`;
function deck(){const o=[];for(const k in COUNT)for(let n=COUNT[k];n--;)o.push(k);return o.map((k,i)=>({k,s:SY[i%6],i}))}
const best=(l,f)=>l.reduce((a,b)=>f(b)>f(a)?b:a), rm=(l,c)=>{const i=l.indexOf(c);if(i<0)throw Error('card not there '+c.k);l.splice(i,1);return c};
// hidden sides: everyone but the leader keeps the role secret until they are out
const ROLES={4:['lord','loyal','rebel','spy'],5:['lord','loyal','rebel','rebel','spy'],6:['lord','loyal','rebel','rebel','rebel','spy'],7:['lord','loyal','loyal','rebel','rebel','rebel','spy']};
const LORD={4:1,5:1,6:1,7:1};   // the leader always has one life more than the two characters give (user rule)
// what a flipped card decided: [did it work, what happens now]
const FLIP={kite:c=>c.s=='phy'?[1,'ได้ฟิสิกส์ แรงขึ้น 1']:[0,'ไม่ใช่ฟิสิกส์ เสียชีวิตตามปกติ'],cage:c=>c.s=='phy'||c.s=='eng'?[1,'กรงกันได้ ไม่เสียชีวิต']:[0,'กรงกันไม่ได้ ต้องลงพิสูจน์เอง'],bomb:c=>c.s=='chem'?[1,'ได้เคมี ระเบิด เสีย 3 ชีวิต']:[0,'ไม่ใช่เคมี ไม่ระเบิด'],suspend:(c,p)=>p.f.includes(c.s)?[2,'ตรงสายตัวเอง รอด']:[2,'ไม่ตรงสายตัวเอง']};   // 2 = not decided by this card alone
// what a card does, in a few words, for the log and the pop-up
const FX={A:'กันไม่ได้ เสีย 1 ชีวิต',H:'ฟื้น 1 ชีวิต',negate:'กลยุทธ์ใบนั้นไม่มีผล',press:'หักล้างได้ไม่จำกัดครั้งต่อตา',microscope:'ทะลุเกราะ ต้องกัน 2 ใบ',vacuum:'เป้ามีไพ่ไม่เกิน 1 ใบ แรงขึ้น 1',compass:'ไพ่ใบไหนก็ใช้เป็นหักล้างได้',kite:'เปิดได้ฟิสิกส์ แรงขึ้น 1',coil:'ตีโดน ทำลายเครื่องมือหรือไพ่ 1 ใบ',claw:'ทิ้ง 1 ใบ ให้โดนอยู่ดี',babbage:'หักล้างทีละ 2 คนได้',telescope:'ดูไพ่เป้า 1 ใบ เป็นพิสูจน์ให้ทิ้ง',cage:'เปิดได้ฟิสิกส์หรือวิศวกร กันได้',flask:'กลยุทธ์ที่โดนทั้งวงไม่มีผล',beagle:'คนอื่นตีถึงยากขึ้น ระยะ +1',rocket:'ตีไกลขึ้น ระยะ −1',dismantle:'ทิ้งไพ่ของเขา 1 ใบ',steal:'หยิบไพ่ของเขามา 1 ใบ',grant:'จั่ว 2',debate:'ผลัดกันลงหักล้าง หมดก่อนเสีย 1 ชีวิต',revolt:'คนอื่นต้องลงหักล้าง ไม่ลงเสีย 1 ชีวิต',suspend:'ต้นตาเปิด 2 ใบ ไม่มีสายตัวเอง ข้ามช่วงลงไพ่',oral:'คนอื่นต้องลงพิสูจน์ ไม่ลงเสีย 1 ชีวิต',meeting:'เลือกคนละใบ ใบสุดท้ายเป็นของคนใช้',joint:'จั่ว 2 เพื่อนสายเดียวกันจั่ว 2',prize:'ทุกคนฟื้น 1 ชีวิต',bomb:'ต้นตาเปิดได้เคมี เสีย 3 ชีวิต ไม่ได้ส่งต่อ'};
const RN={lord:'ผู้นำ',loyal:'ผู้ช่วย',rebel:'กบฏ',spy:'ไส้ศึก'};
class Over extends Error{}
class Player{constructor(i,ch){Object.assign(this,{i,ch,f:[...new Set(ch.flatMap(c=>CH[c].slice(1)))],hand:[],eq:{},judge:[],down:[],imm:new Set(),alive:true,pri:false,fa:0,shots:0,cnt:0,once:new Set()});this.max=this.life=Math.max(...ch.map(c=>CH[c][0]))}
 has(k){return this.ch.includes(k)} get weapon(){return this.eq.weapon?.k}}
class Game{
 constructor(seats,o={}){this.o=o;this.rnd=o.rnd||Math.random;this.d=this.shuf(deck());this.dis=[];this.p=seats.map((c,i)=>new Player(i,c));this.bots=Array.isArray(o.bot)?o.bot:seats.map(()=>o.bot||'smart');this.human=o.human??-1;this.turns=0;this.now=null;this.roles=o.roles||null;this.ev=seats.map(()=>0);if(this.roles)this.p.forEach((p,i)=>{p.role=o.roles[i];if(p.role=='lord')p.life=p.max+=LORD[seats.length]});for(const p of this.p)this.draw(p,4)}
 shuf(l){for(let i=l.length;i>1;){const j=this.rnd()*i--|0;[l[i],l[j]]=[l[j],l[i]]}return l}
 one(l){return l[this.rnd()*l.length|0]}
 me(p){const h=this.human;return h?.has?h.has(p.i):p.i===h} smart(p){return this.bots[p.i]==='smart'} yes(p,x=.85){return this.smart(p)||this.rnd()<x}
 ask(p,s){return this.o.ask(s,p)}
 async say(t,m={}){if(this.stop)throw new Over;if(m.kit&&!m.fx)m.fx=FX[m.kit];if(this.o.tick)await this.o.tick(t,m);if(this.stop)throw new Over}
 nm(p){const n=this.o.names?.[p.i];return n?` ${n} `:this.dnm(p)}
 dnm(p){return this.me(p)?'คุณ':` บอท ${this.human>=0&&p.i>this.human?p.i:p.i+1} `}
 alive(s=0){const n=this.p.length;return this.p.map((_,k)=>this.p[(s+k)%n]).filter(x=>x.alive)}
 others(a){return this.p.filter(x=>x.alive&&x!==a)}
 // ---- guessing sides. ev[i] is public evidence only: above 0 looks against the leader, below 0 looks for the leader
 // hitting someone who looks like a helper counts more (user rule; sim/helper_test.js: 1.0 costs nothing, 1.4 makes the leader hit wrong people)
 suspect(i,d){this.ev[i]=Math.max(-4,Math.min(4,this.ev[i]+d))}
 // rebels gone, helper and spy still hidden: those two must fight each other, so their blows say nothing (from a real game log; sim/endgame_test.js)
 late(){const h=r=>this.p.filter(x=>x.alive&&x.role==r).length;return !!this.roles&&!h('rebel')&&h('spy')==1&&h('loyal')==1}
 // (in duel() going against the one who hit the leader still counts, see seen())
 // spy gone, one helper and one rebel still hidden: same thing, only what they do to the leader tells them apart (sim/duel_test.js)
 duel(){const h=r=>this.p.filter(x=>x.alive&&x.role==r).length;return !h('spy')&&h('rebel')==1&&h('loyal')==1}
 seen(a,t,w=1){if(!this.roles||a===t||a.role=='lord')return;{const m=(this.felt??=this.p.map(()=>this.p.map(()=>0)))[t.i];m[a.i]=Math.max(-1.5,Math.min(1.5,m[a.i]-(w>0?.45:.8)*w))}if(this.late()){if(t.role!='lord')return;const o=this.others(a).find(x=>x!==t);if(w>=1||w>=.7&&(this.o.loose||this.ev[a.i]+w-this.ev[o.i]>=-1))(this.turned??=new Set()).add(a.i)}else if(!this.o.noDuel&&this.duel()&&t.role!='lord'){if(w>0&&this.struck?.has(t.i)&&!this.struck.has(a.i))this.suspect(a.i,-w);return}const e=this.ev[t.i],b=this.ev[a.i];this.suspect(a.i,t.role=='lord'?w:-(w>0&&e<-.3?1:.7)*w*Math.tanh((e-.5)/1.5));if(w>0)(this.hitBy??=[]).push([a.i,t.i,w,this.ev[a.i]-b])
  // going after someone who went after the leader: extra trust (user rule). Whoever went after them before that was right too: the doubt is taken back, with half the extra trust
  if(w>0){this.struck??=new Set();if(t.role=='lord'){if(!this.struck.has(a.i)&&!this.o.noBack)for(const h of this.hitBy||[])if(h[1]==a.i&&h[0]!=a.i&&!this.struck.has(h[0])&&this.p[h[0]].alive){this.suspect(h[0],-Math.max(h[3],0)-.5*h[2]);h[3]=0}this.struck.add(a.i)}else if(this.struck.has(t.i))this.suspect(a.i,-w)}}
 // a player tells everyone a side (true or not). Each bot weighs the word on its own: a small push, less for the doubtful, gone when the deeds say otherwise or the story changes (sim/claim_test.js)
 claim(i,r){const p=this.p[i],o=(this.said??={})[i];if(!this.roles||!p.alive||p.role=='lord'||!['loyal','rebel','spy'].includes(r)||o?.r==r||o?.n>2)return null;
  this.said[i]={r,n:(o?.n||0)+1,t:this.p.map(()=>.5+this.rnd()/2)};const l=this.p.find(x=>x.role=='lord'),w=l.i!=i&&l.alive&&!this.me(l)&&this.smart(l)?this.word(l,p):null;
  return[`${this.nm(p)} บอกทุกคนว่าเป็น ${RN[r]}`,...(w==null?[]:[r=='loyal'&&w<=-.2?`${this.nm(l)} เชื่อไว้ก่อน`:r=='loyal'?`${this.nm(l)} ยังไม่เชื่อ`:`${this.nm(l)} รับรู้แล้ว`])]}
 word(a,t,pool){const s=this.said?.[t.i];if(!s||a===t||!this.smart(a))return 0;const e=this.ev[t.i],k=this.o.word??1;pool??=this.hidden(a);
  if(!pool.includes(s.r))return s.r=='loyal'?.3*k:0;                                   // knows it is a lie
  if(s.r=='loyal'&&e>=.6)return .3*k;if(s.n>1)return 0;                                // said helper, then went for the leader
  const d=s.r=='loyal'?-.6:s.r=='rebel'?.6:pool.includes('rebel')?-.15:.5;return k*d*s.t[a.i]*(d*e<0?Math.max(0,1-Math.abs(e)/.6):1)}
 hidden(a){const l=[...this.roles];for(const x of this.p)if(x===a||!x.alive||x.role=='lord')l.splice(l.indexOf(x.role),1);return l}
 // how sure the rebel a is that t is a rebel too, 0-1. Only what a can know: the public evidence, what people say, how many rebels are still hidden,
 // and who hit or helped a (a knows its own side, the others do not) (sim/mate_test.js)
 mate(a,t){const O=this.others(a).filter(x=>x.role!='lord'),pool=this.hidden(a),f=this.felt?.[a.i],n={rebel:0,loyal:0,spy:0};for(const r of pool)n[r]++;
  const e=O.map(x=>this.ev[x.i]+this.word(a,x,pool)+(f?f[x.i]:0)),L={rebel:1.3,loyal:-1.3,spy:-.8};let all=0,hit=0;const k=O.indexOf(t);
  const go=(i,w,m)=>{if(i==O.length){all+=w;if(m)hit+=w;return}for(const r in n)if(n[r]){n[r]--;go(i+1,w*Math.exp(L[r]*e[i]),m||i==k&&r=='rebel');n[r]++}};go(0,1,false);return all?hit/all:0}
 // a rebel nobody suspects yet: helps where it does not show (extra cards, hitting whoever hurts the friend) and openly only when the friend is about to die
 sly(a){return a.role=='rebel'&&!this.o.noMate&&!this.o.noSly&&this.smart(a)&&this.ev[a.i]<.5}
 // how much t has hurt people the rebel a takes for friends
 hurtMate(a,t){if(a.role!='rebel'||this.o.noMate||this.o.noAvenge||t.role=='lord')return 0;let n=0;for(const[x,y,w]of this.hitBy||[])if(x==t.i&&y!=a.i&&this.p[y].alive&&this.p[y].role!='lord'&&this.hate(a,this.p[y])<-.4)n+=w;return Math.min(n,2)}
 // a rebel's feeling about t from that: 0 = no idea, 1 = surely a friend, -1 = surely not
 mated(a,t,pool){const p0=pool.filter(k=>k=='rebel').length/pool.length,p=this.mate(a,t);return p>p0?(p-p0)/(1-p0):(p-p0)/p0}
 hate(a,t){if(!this.roles)return 1;const pool=this.hidden(a);   // roles still hidden from a
  const x=Math.tanh((this.ev[t.i]+this.word(a,t,pool))/1.5),has=k=>pool.includes(k),n=this.alive().length;
  if(a.role=='spy'){if(t.role=='lord')return n==2?1:-1;return has('rebel')?x+.05:.6}
  if(a.role=='rebel'){if(t.role=='lord')return 1;return pool.every(k=>k=='rebel')?-1:!has('rebel')?.7:(this.o.noMate||!this.smart(a)?.15:this.o.care??0)-(this.o.noMate||!this.smart(a)?x:this.mated(a,t,pool))}
  if(t.role=='lord')return -1;
  // the leader waits instead of killing the helper, and only hits back at whoever hits the leader. A blow always counts; a stolen card or a trick does not undo a helper who clearly earned trust (sim/replay18.js). If their fight drags on, the leader takes the more suspicious one
  if(a.role=='lord'&&this.late()){const o=this.others(a).find(x=>x!==t);if(this.turned?.size==1)return this.turned.has(t.i)?1:-.3;return this.turns-(this.since??=this.turns)<(this.o.patience??36)||this.ev[t.i]<this.ev[o.i]||this.ev[t.i]==this.ev[o.i]&&t.i<o.i?-.3:1}   // equally trusted: still pick one, or a leader with Cantor hoards every card and the game never ends
  // the leader with no helper left: the one who clearly acts for the leader must be the spy. Leave them alone and beat the rebels together (sim/lord_test.js)
  if(a.role=='lord'&&!has('loyal')&&has('rebel')&&has('spy')){const l=this.others(a).sort((x,y)=>this.ev[x.i]-this.ev[y.i]);if(t===l[0]&&l.length>1&&this.ev[l[1].i]-this.ev[t.i]>=.3&&this.ev[t.i]<=.3)return -.3}
   // the only helper knows everyone else is an enemy, but the one who clearly acts for the leader is the spy: beat the rebels first, like the leader does
  if(a.role=='loyal'&&!has('loyal')&&has('rebel')&&has('spy')){const l=this.others(a).filter(y=>y.role!='lord').sort((x,y)=>this.ev[x.i]-this.ev[y.i]);if(t===l[0]&&l.length>1&&this.ev[l[1].i]-this.ev[t.i]>=.3&&this.ev[t.i]<=.3)return .11}
  // the leader has someone who clearly went for them: do not beat up a player over one small doubt (from a real game log)
  if(a.role=='lord'&&!this.o.noWait&&has('loyal')&&x>0&&x<.3&&this.others(a).some(y=>y!==t&&this.ev[y.i]>=1))return .05;
  // everyone left is an enemy: start with those who showed it, not with someone who did nothing yet
 return !has('loyal')?this.o.noFocus?1:.6+.4*x:!has('rebel')&&!has('spy')?-1:x}
 // who a bot would give a life to: itself first, then someone it trusts. People choose for themselves
 friend(a,t){return !!this.roles&&this.hate(a,t)<-.5}
 healT(a){if(a.life<a.max&&(!this.smart(a)||a.life<=2||a.hand.length>a.life))return a;const l=this.others(a).filter(t=>t.life<Math.min(t.max,t.role=='lord'?3:2)&&this.friend(a,t));return l.length&&(a.life>2||a.hand.filter(c=>c.k=='H').length>1)?best(l,t=>(t.role=='lord'?9:0)-t.life):null}
 foes(a,ts){return this.roles&&!this.me(a)?ts.filter(t=>this.hate(a,t)>.1):ts}
 // a trick on the whole table does nothing to a flask, or to Pasteur right after the same trick: such people count neither as enemies hit nor as friends hurt
 hits(a,k){return this.others(a).filter(x=>x.eq.armour?.k!='flask'&&!(x.has('pasteur')&&x.imm.has(k)))}
 // on the last life with hardly a card to answer with: a friend would die of a trick on the whole table, a leader the rebels want would too (a rebel killed a rebel this way in a real game)
 frail(a,x){if(this.o.noFrail||!this.smart(a)||x.life>1||x.hand.length>2)return 0;const h=this.hate(a,x);return x.role=='lord'?h>0?8:0:h<-.3?5:0}
 // cards that only draw are pointless for a bot when both piles are (nearly) empty: it would play the same card over and over
 fits(a,[k,c]){if(k=='K'&&this.d.length+this.dis.length<3&&(c.k=='grant'||c.k=='joint'||c.k=='meeting'))return false;const all=k=='K'&&(c.k=='revolt'||c.k=='oral');if(!this.roles)return k=='K'&&c.k=='prize'?a.life<a.max:!all||!this.smart(a)||this.hits(a,c.k).length>0;const O=this.others(a),f=l=>this.foes(a,l).length>0;if(k=='A')return f(a.has('copernicus')&&!a.cop?O:this.near(a));if(k=='two'||k=='nobel')return f(this.near(a));if(k=='lever')return f(O);if(k=='tesla')return f(O.filter(x=>Object.keys(x.eq).length));
  if(k=='K'&&AIM.includes(c.k))return f(this.targets(a,c.k));if(k=='K'&&c.k=='prize'){
   // it heals everyone who is hurt: only worth it when own side gains more than the enemies (a rebel healed a leader on 1 life in a real game)
   return O.filter(x=>x.life<x.max).reduce((n,x)=>n-this.hate(a,x)*(x.role=='lord'&&x.life<3?2:1),a.life<a.max?1:0)>0}if(k=='K'&&c.k=='bomb')return f([this.alive(a.i+1)[0]]);if(all)return this.hits(a,c.k).reduce((s,x)=>s+this.hate(a,x)*(this.frail(a,x)||(x.role=='lord'&&x.life<3?(this.hate(a,x)<0&&x.hand.length<=2*x.life?9:2):1)),0)>0;return true}
 pop(){if(!this.d.length){if(!this.dis.length)return null;this.d=this.shuf(this.dis);this.dis=[]}return this.d.pop()}
 draw(p,n){const o=[];while(n-->0){const c=this.pop();if(!c)break;p.hand.push(c);o.push(c)}return o}
 // o.log(event, data): what a game log needs to find bugs and unfair skills. A broken state is written down, the game goes on
 log(e,o){this.o.log?.(e,o)}
 sound(){if(!this.o.log)return;try{this.verify()}catch(x){if(this.bugT!==this.turns){this.bugT=this.turns;this.log('bug',{t:x.message,now:this.now,table:this.table()})}}}
 table(){const f=c=>c.k+':'+c.s;return this.p.map((p,i)=>({n:this.o.names?.[i]||String(i),life:p.life,max:p.max,alive:p.alive,ev:+this.ev[i].toFixed(1),hand:p.hand.map(f),eq:Object.values(p.eq).filter(Boolean).map(f),judge:p.judge.map(f)}))}
 async gain(p,n,why){const o=this.draw(p,n);this.log('draw',{p:p.i,n:o.length,why});if(o.length)await this.say(`${this.nm(p)} จั่ว ${o.length}${why?` (${why})`:''}`,{a:p.i,soft:1,got:this.me(p)?o:null});return o}
 drop(p,c){this.dis.push(rm(p.hand,c))}
 worst(p,n){const h=[...p.hand];if(h.length<n)return null;this.smart(p)?h.sort((a,b)=>val(a)-val(b)):this.shuf(h);return h.slice(0,n)}
 async flip(p,why,kit){const c=this.pop();if(c){const r=FLIP[kit]?.(c,p);await this.say(`${why}: เปิดได้ ${cn(c)}`,{a:p.i,card:c,kit,fx:r?.[1],miss:r&&(r[0]==2?2:!r[0]||undefined)})}return c}
 // skills that only work for the leader, one character of every field (user rule)
 led(p,k){return p.role=='lord'&&p.has(k)&&!this.o.noLead}
 dist(a,b){const l=this.p.filter(x=>x.alive);let k=Math.abs(l.indexOf(a)-l.indexOf(b));k=Math.min(k,l.length-k);
  return Math.max(1,k+(b.ch.some(c=>FAR.has(c))&&l.length>2?1:0)+(b.eq.far?1:0)+(b.has('wright')&&Object.keys(b.eq).length<2?1:0)-(a.eq.near?1:0)-(a.has('kepler')?1:0)-(this.led(a,'newton')?1:0))}
 rng(p){return p.weapon?WEAP[p.weapon]:1}
 near(a){return this.others(a).filter(x=>this.dist(a,x)<=this.rng(a))}
 isA(p,c){return c.k=='A'||c.k=='P'&&p.has('schrodinger')}
 isP(p,c){return c.k=='P'||c.k=='A'&&p.has('schrodinger')||c.s=='mat'&&p.has('euclid')}
 short(p){return p.life<1?`ฟื้น 1 ชีวิต ยังขาดอีก ${1-p.life}`:'ฟื้น 1 ชีวิต รอดแล้ว'}
 async hurt(p,n,why,src){if(!p.alive)return;p.life-=n;this.log('hurt',{p:p.i,n,why,by:src?.i});await this.say(`${this.nm(p)} เสีย ${n} ชีวิต`,{hit:p.i,n,by:src?.i,fx:p.life<1?`ชีวิตหมด ต้องใช้แรงบันดาลใจ ${1-p.life} ใบถึงรอด`:undefined});
  while(p.life<1){const l=p.hand.filter(c=>c.k=='H');let h=l[0];if(this.me(p))h=(await this.ask(p,{t:'cards',title:`คุณชีวิตหมด ใช้แรงบันดาลใจช่วยตัวเองไหม${p.life<0?` (ต้องใช้ ${1-p.life} ใบ)`:''}${l.length?'':' · คุณไม่มี'}`,cards:l,min:1,max:1,ok:'ใช้ใบนี้',skip:'ไม่ใช้',use:true}))?.[0];if(!h){if(await this.rescue(p))continue;return this.die(p,src)}this.drop(p,h);p.life++;await this.say(`${this.nm(p)} ใช้แรงบันดาลใจช่วยตัวเอง`,{a:p.i,card:h,fx:this.short(p)})}
  if(p.has('curie')&&why!='curie'&&!p.once.has('curie')){p.once.add('curie');await this.gain(p,2,'รถเอกซเรย์ Petites Curies')}
  if(p.has('hooke')&&why!='curie'&&!p.once.has('hooke')){p.once.add('hooke');await this.gain(p,n+(p.hand.length<2),'กฎของฮุก')}}
 // out of lives with no card of their own: the others are asked in turn order. This part is not in sim/game.py: without sides its bots never save each other
 // a person may first ask one player by name (user wish): that one answers first, and a bot that is asked helps when it only leans towards a friend
 async rescue(p){let L=this.alive(p.i+1).filter(q=>q!==p),to=null;if(this.me(p)&&this.roles&&L.length){to=await this.ask(p,{t:'player',title:'คุณชีวิตหมด ขอให้ใครช่วยไหม',list:L,cancel:true,no:'ไม่ขอ'});
   if(L.includes(to)){L=[to,...L.filter(q=>q!==to)];await this.say(`${this.nm(p)} ขอให้${this.nm(to)} ช่วยชีวิต`,{a:p.i,b:to.i})}else to=null}
  for(const q of L){while(q!==p&&p.life<1){const h=q.hand.filter(c=>c.k=='H'),need=1-p.life,hide=this.me(q)&&this.human?.size>1,won=this.roles?p.role=='lord'&&(q.role=='rebel'||q.role=='spy'&&this.alive().length==2):this.alive().length==2;if(!h.length&&!hide)break;
   const go=this.me(q)?await this.ask(q,{t:'opts',title:`${this.nm(p)} ชีวิตหมด ${q===to?'ขอให้คุณช่วย ':''}ใช้แรงบันดาลใจช่วยไหม${need>1?` (ต้องใช้ ${need} ใบ)`:''}${won?' · ถ้าไม่มีใครช่วย คุณชนะ':''}${h.length?'':' · คุณไม่มี'}`,opts:h.length?won?[['ไม่ช่วย',false],['ช่วย',true]]:[['ช่วย',true],['ไม่ช่วย',false]]:[['ไม่ช่วย',false]]}):(this.friend(q,p)||q===to&&this.smart(q)&&this.hate(q,p)<-.15)&&(p.role=='lord'&&q.role!='spy'||h.length>=need&&q.life>1)&&this.yes(q);
   if(!go)break;this.drop(q,h[0]);p.life++;this.seen(q,p,p.role=='lord'?-2.5:-1);if(p.role=='lord')this.turned?.delete(q.i);await this.say(`${this.nm(q)} ใช้แรงบันดาลใจช่วย${this.nm(p)}`,{a:q.i,b:p.i,card:h[0],lbl:'ช่วยชีวิต',to:'ช่วย',fx:this.short(p)})}if(p.life>0)return true;if(q===to)await this.say(`${this.nm(q)} ไม่ได้ช่วย`,{a:q.i,soft:1})}return false}
 // a card or skill that leaves t better off: a and t look a little more like one side (user rule: a small amount). Attacks never count, or rebels could hide behind them
 helped(a,t){this.seen(a,t,-.35)}
 // a dead rebel's role is shown: everyone who had a part in it is trusted more, by how much they did; the last blow counts extra (user rule)
 thank(p,src){const k=.8,m=new Map();for(const[a,t,w]of this.hitBy||[])if(t==p.i)m.set(a,(m.get(a)||0)+k*w);if(src&&src!==p)m.set(src.i,(m.get(src.i)||0)+k);for(const[a,d]of m)if(this.p[a].alive&&this.p[a].role!='lord')this.suspect(a,-Math.min(d,3))}
 // a dead helper's role is shown: whoever hit them before looks more like an enemy
 async die(p,src){if(this.roles&&p.role=='loyal')for(const[a,t,w]of this.hitBy||[])if(t==p.i&&this.p[a].alive)this.suspect(a,.5*w);if(this.roles&&p.role=='rebel')this.thank(p,src);
  // a dead spy was everybody's enemy: whoever got suspected for hitting them is cleared of that (sim/duel_test.js)
  if(this.roles&&p.role=='spy'&&!this.o.noClear)for(const[a,t,,d]of this.hitBy||[])if(t==p.i&&d>0&&this.p[a].alive)this.suspect(a,-d);
  p.alive=false;this.dis.push(...p.hand,...Object.values(p.eq),...p.judge,...p.down);p.hand=[];p.eq={};p.judge=[];p.down=[];const L=this.alive(),R=this.roles;
  await this.say(`${this.nm(p)} ออกจากเกม${R?' เปิดบท: '+RN[p.role]:''}`,{hit:p.i,dead:p.i});
  if(!R){if(L.length==1)throw new Over;if(src?.alive&&src!==p&&!this.o.noPrize)await this.gain(src,3,'รางวัลกำจัดคู่แข่ง');return}   // free for all: same reward as for a rebel (user rule)
  const lord=this.p.find(x=>x.role=='lord');let w=null;if(!lord.alive)w=L.length==1&&L[0].role=='spy'?['spy']:['rebel'];else if(!L.some(x=>x.role=='rebel'||x.role=='spy'))w=['lord','loyal'];
  if(w){this.win={roles:w,seats:this.p.filter(x=>w.includes(x.role)).map(x=>x.i)};throw new Over}
  if(src?.alive&&src!==p&&p.role=='rebel')await this.gain(src,3,'รางวัลปราบกบฏ');
  if(src===lord&&p.role=='loyal'){this.dis.push(...src.hand,...Object.values(src.eq));src.hand=[];src.eq={};await this.say(`${this.nm(src)} กำจัดผู้ช่วยตัวเอง เสียไพ่ในมือและเครื่องมือทั้งหมด`,{a:src.i})}}
 async respond(p,kind,title,no){const is=c=>kind=='A'?this.isA(p,c):this.isP(p,c),h=p.hand.filter(is);let c;
  if(this.me(p)){c=(await this.ask(p,{t:'cards',title:h.length?title:`${title} · คุณไม่มีไพ่${kind=='A'?'หักล้าง':'พิสูจน์'}`,cards:h,min:1,max:1,ok:'ใช้ใบนี้',skip:no}))?.[0];if(!c)return kind=='P'&&!h.length?this.lend(p):null}
  else{if(!h.length)return kind=='P'?this.lend(p):null;if(!this.yes(p))return null;c=this.smart(p)?best(h,x=>-(x.k=='H'?100:0)-val(x)):this.one(h)}
  this.drop(p,c);await this.say(`${this.nm(p)} ใช้ ${cn(c)}${kind=='A'?' สู้':' กัน'}`,{a:p.i,card:c,fx:title.startsWith('ดีเบต')?'อีกฝ่ายต้องลงหักล้างต่อ':title.includes('โจมตีคุณ')?'กันหักล้าง 1 ครั้ง':'ลงได้ ไม่เสีย 1 ชีวิต'});
  if(p.has('schrodinger')&&c.k==(kind=='P'?'A':'P'))await this.gain(p,1,'แมวของชเรอดิงเงอร์');
  if(p.has('euclid')&&kind=='P'&&c.s=='mat')await this.gain(p,3,'สัจพจน์');return c}
 // the leader with Euclid has no Proof: may ask one player to play it. A bot gives one of its real Proofs to someone it leans towards
 async lend(p){if(!this.led(p,'euclid')||p.once.has('lend'))return null;const L=this.others(p).filter(q=>q.hand.length);if(!L.length)return null;let q;
  if(this.me(p))q=await this.ask(p,{t:'player',title:'ขอบทพิสูจน์: ขอให้ใครลงพิสูจน์แทน',list:L,cancel:true,no:'ไม่ขอ'});else{q=best(L,x=>-this.hate(p,x)*9+x.hand.length);if(this.hate(p,q)>=-.15)q=null}
  if(!L.includes(q))return null;p.once.add('lend');await this.say(`${this.nm(p)} ใช้ขอบทพิสูจน์ ขอ${this.nm(q)}`,{a:p.i,b:q.i});const h=q.hand.filter(c=>this.isP(q,c));let c=null;
  if(this.me(q))c=(await this.ask(q,{t:'cards',title:`${this.nm(p)} ขอพิสูจน์จากคุณ ลงแทนไหม${h.length?'':' · คุณไม่มีไพ่พิสูจน์'}`,cards:h,min:1,max:1,ok:'ลงใบนี้แทน',skip:'ไม่ให้'}))?.[0];else if(this.friend(q,p)||this.smart(q)&&this.hate(q,p)<-.15)c=h.find(c=>c.k=='P');
  if(!c){await this.say(`${this.nm(q)} ไม่ได้ลงแทน`,{a:q.i,soft:1});return null}
  this.drop(q,c);this.seen(q,p,-1.5);await this.say(`${this.nm(q)} ลง ${cn(c)} แทน${this.nm(p)}`,{a:q.i,b:p.i,card:c,fx:'กันหักล้าง 1 ครั้ง'});return c}
 async block(a,b,ign,left){
  if(b.has('newton')&&!b.pri){b.pri=true;const c=await this.flip(b,`${this.nm(b)} ใช้ปริซึมแยกแสง`);if(c){b.hand.push(c);if(c.s=='phy'||c.s=='ast')return true}}
  if(b.eq.armour?.k=='cage'&&ign)await this.say(`กล้องจุลทรรศน์ส่องทะลุ กรงฟาราเดย์ของ${this.nm(b)}ใช้ไม่ได้`,{a:a.i,b:b.i,kit:'microscope'});
  if(b.eq.armour?.k=='cage'&&!ign){const c=await this.flip(b,`กรงฟาราเดย์ของ${this.nm(b)}`,'cage');if(c){this.dis.push(c);if(c.s=='phy'||c.s=='eng')return true}}
  return this.respond(b,'P',`${this.nm(a)} โจมตีคุณ จะกันไหม${left>1?` (ต้องกัน ${left} ใบ)`:''}`,'ไม่กัน')}
 // telescope: one card of the target is seen by the attacker, and thrown away if it is a proof
 async scope(a,b){const c=this.one(b.hand),p=c.k=='P';if(this.me(a))await this.ask(a,{t:'cards',pool:1,who:b,title:`กล้องโทรทรรศน์: ในมือ${this.nm(b)}`,help:`เขามี ${b.hand.length} ใบ สุ่มเปิดให้คุณดู 1 ใบ ${p?'เป็นพิสูจน์ เขาต้องทิ้งใบนี้':'ไม่ใช่พิสูจน์ เลยไม่ถูกทิ้ง'}`,cards:[],show:[c],min:0,max:0,ok:'ดูแล้ว ไปต่อ'});
  if(p&&b.hand.includes(c)){this.drop(b,c);await this.say(`กล้องโทรทรรศน์ของ${this.nm(a)} เห็นพิสูจน์ ${this.nm(b)} ต้องทิ้ง ${cn(c)}`,{a:a.i,b:b.i,card:c,kit:'telescope'})}}
 async attack(a,ts,cards,need=1){const w=a.weapon;let extra=0,returned=false;if(a.has('einstein')&&!a.e2){a.e2=true;extra=1}
  for(const b of ts){if(!b.alive||!a.alive)continue;let ok=true,push=0,left=Math.max(need,w=='microscope'?2:1);if(w=='telescope'&&b.hand.length)await this.scope(a,b);if(w=='microscope')await this.say(`กล้องจุลทรรศน์: ${this.nm(b)} ต้องกัน ${left} ใบ`,{a:a.i,b:b.i,kit:'microscope'});
   while(left){const k=await this.block(a,b,w=='microscope',left);if(!k){ok=false;break}left--;
    if(!left&&k!==true&&push<2){const h=a.hand.filter(c=>c.s==k.s);let c=null;
     if(h.length){if(this.me(a))c=(await this.ask(a,{t:'cards',title:`${this.nm(b)} กันด้วยไพ่${SYN[k.s]} ลงไพ่${SYN[k.s]}เพื่อดันต่อไหม`,cards:h,min:1,max:1,ok:'ดันต่อ',skip:'พอแค่นี้'}))?.[0];else if(this.yes(a,.5))c=best(h,x=>-val(x))}
     if(c){this.drop(a,c);push++;left=1;await this.say(`${this.nm(a)} ดันต่อด้วย ${cn(c)}`,{a:a.i,b:b.i,card:c,fx:'ต้องกันเพิ่มอีก 1 ใบ'})}}}
   if(ok&&w=='claw'&&a.hand.length){let cs=null;if(this.me(a))cs=await this.ask(a,{t:'cards',title:'กรงเล็บอาร์คิมิดีส: ทิ้ง 1 ใบให้โดนอยู่ดีไหม',cards:[...a.hand],min:1,max:1,ok:'ทิ้งใบนี้',skip:'ไม่ใช้'});else if(this.yes(a,.5)&&(!this.smart(a)||a.hand.length>=2||b.life==1))cs=this.worst(a,1);
    if(cs){for(const c of cs)this.drop(a,c);ok=false;await this.say(`${this.nm(a)} ใช้กรงเล็บอาร์คิมิดีส กันไม่อยู่`,{a:a.i,b:b.i,kit:'claw'})}}
   if(ok){await this.say(`${this.nm(b)} กันได้`,{a:b.i});
    if(a.has('kepler')&&!a.once.has('kepler')){a.once.add('kepler');await this.gain(a,1,'กฎข้อที่ 3')}
    if(a.has('copernicus')&&!a.once.has('copernicus')){a.once.add('copernicus');await this.gain(a,2,'ร่างแรกของระบบสุริยะ')}
    if(a.has('einstein')&&a.hand.length<3)await this.gain(a,1,'โฟโตอิเล็กทริก');
    if(a.has('halley')&&cards.length&&!returned){if(!a.once.has('halley')){a.once.add('halley');a.shots=Math.max(0,a.shots-1);await this.gain(a,1,'ดาวหางฮัลเลย์')}
     for(const c of cards){const i=this.dis.indexOf(c);if(i>=0){this.dis.splice(i,1);a.hand.push(c);returned=true}}
     if(returned)await this.say(`ดาวหางฮัลเลย์: ไพ่กลับขึ้นมือ${this.nm(a)}`,{a:a.i})}
    continue}
   let n=1+extra+(w=='vacuum'&&b.hand.length<2);if(extra)await this.say(`E = mc²: ${this.nm(a)} ตีแรงขึ้น เสียเพิ่ม 1`,{a:a.i,b:b.i});if(w=='vacuum'&&b.hand.length<2)await this.say(`ปั๊มสุญญากาศ: ${this.nm(b)} มีไพ่ไม่เกิน 1 ใบ เสียเพิ่ม 1`,{a:a.i,b:b.i,kit:'vacuum'});
   if(w=='kite'){const c=await this.flip(a,`ว่าวแฟรงคลินของ${this.nm(a)}`,'kite');if(c){this.dis.push(c);n+=c.s=='phy'}}
   const e=Object.keys(b.eq);if(w=='coil'&&e.length){const s=this.me(a)&&e.length>1?await this.ask(a,{t:'opts',title:'ขดลวดเทสลา: ทำลายชิ้นไหน',opts:e.map(s=>[CN[b.eq[s].k],s])}):this.one(e);await this.say(`ขดลวดเทสลาของ${this.nm(a)} ทำลาย${CN[b.eq[s].k]}ของ${this.nm(b)}`,{a:a.i,b:b.i,kit:'coil',card:b.eq[s]});this.dis.push(b.eq[s]);delete b.eq[s]}else if(w=='coil'&&b.hand.length){const c=this.one(b.hand);this.drop(b,c);await this.say(`ขดลวดเทสลาของ${this.nm(a)} ทำให้${this.nm(b)} ทิ้ง ${cn(c)}`,{a:a.i,b:b.i,kit:'coil',card:c})}
   await this.hurt(b,n,'attack',a);
   if(b.has('curie')){const c=await this.flip(b,'กัมมันตภาพรังสี');if(c){this.dis.push(c);if(c.s=='chem'||c.s=='phy')await this.hurt(a,1,'radiation',b)}}
   if(a.has('kepler')&&a.alive&&!a.once.has('kepler')){a.once.add('kepler');await this.gain(a,3,'กฎข้อที่ 3')}}}
 async negated(src,t,kind,bad){for(const q of this.alive(src.i+1)){const h=q.hand.find(c=>c.k=='negate');if(!h||q===src)continue;let go;
   if(this.me(q))go=(q===t||!['revolt','oral'].includes(kind))&&await this.ask(q,{t:'opts',title:`${this.nm(src)} ใช้${CN[kind]}${t===src?'':'กับ'+this.nm(t)} จะคัดค้านไหม`,opts:[['คัดค้าน',true],['ปล่อยไป',false]]});
   else if(this.roles&&q!==t)go=bad&&this.hate(q,t)<-.5&&this.rnd()<(this.sly(q)?t.life<2?.8:t.life<3?.5:.1:q.role=='rebel'&&!this.o.noMate&&t.life<3?.8:.35);else go=this.smart(q)?bad&&q===t&&!(!this.o.noKeep&&(kind=='oral'?q.hand.some(c=>c!==h&&this.isP(q,c)):kind=='revolt'&&q.hand.some(c=>c!==h&&this.isA(q,c)))):bad&&q===t?this.rnd()<.7:q!==t&&this.rnd()<.15;
   if(!go)continue;this.drop(q,h);if(bad&&t!==q){this.seen(q,src,.5);if(t!==src)this.helped(q,t)}await this.say(`${this.nm(q)} คัดค้าน${CN[kind]}`,{a:q.i,card:h,fx:FX.negate});
   const k=src.hand.find(c=>c.k=='negate');if(k&&(this.me(src)?await this.ask(src,{t:'opts',title:`${this.nm(q)} คัดค้าน${CN[kind]}ของคุณ จะคัดค้านกลับไหม`,opts:[['คัดค้านกลับ',true],['ยอม',false]]}):(this.o.noKeep||!this.roles||t===src||!bad||!this.smart(src)||this.hate(src,t)>.1)&&this.yes(src,.5))){this.drop(src,k);await this.say(`${this.nm(src)} คัดค้านกลับ`,{a:src.i,card:k,fx:'กลยุทธ์เดิมมีผลต่อ'});continue}
   return true}return false}
 async immune(t,kind){if(!t.has('pasteur'))return false;if(t.imm.has(kind)){await this.say(`วัคซีน: ${this.nm(t)} เพิ่งโดน${CN[kind]} มีภูมิอยู่`,{a:t.i});return true}t.imm=new Set([kind]);return false}
 async take(t,a,steal){let o=[...(t.hand.length?['h']:[]),...Object.keys(t.eq)];if(!o.length)return;
  let s;if(this.me(a))s=o.length>1?await this.ask(a,{t:'opts',take:t,title:`${steal?'หยิบ':'ทำลาย'}ไพ่ของ${this.nm(t)}`,help:`แตะ 1 ใบ ${steal?'ใบนั้นเข้ามือคุณ':'ใบนั้นจะถูกทิ้ง'} ไพ่ในมือเขาคว่ำอยู่ เลือกแล้วสุ่มให้ 1 ใบ`,opts:o.map(x=>[x=='h'?`ไพ่ในมือ สุ่ม 1 ใบ (มี ${t.hand.length})`:CN[t.eq[x].k],x])}):o[0];else{if(this.smart(a)&&Object.keys(t.eq).length&&this.rnd()<.5)o=o.filter(x=>x!='h');s=this.one(o)}
  let c;if(s=='h')c=t.hand.splice(this.rnd()*t.hand.length|0,1)[0];else{c=t.eq[s];delete t.eq[s]}(steal?a.hand:this.dis).push(c);
  const room=!!this.human?.has,see=!steal||s!='h'||!room&&(this.me(a)||this.me(t)),got=x=>`${this.nm(a)} ได้ ${x?cn(c):'ไพ่ในมือ 1 ใบ'} จาก${this.nm(t)}`;await this.say(steal?got(see):`${this.nm(t)} เสีย ${cn(c)}`,{a:a.i,b:t.i,card:see?c:null,lbl:steal?'ขโมยไพ่':'ทำลายไพ่',to:'ของ',got:steal&&this.me(a)?[c]:null,own:room&&!see?{to:[a.i,t.i],t:got(true),card:c}:null})}
 async trick(a,kind,t){const O=this.alive(a.i+1).filter(x=>x!==a);
  if(AIM.includes(kind)&&(await this.immune(t,kind)||await this.negated(a,t,kind,true)))return false;
  if(kind=='grant'){if(!await this.negated(a,a,kind,false))await this.gain(a,2,'ได้ทุนวิจัย')}
  else if(kind=='joint'){const f=O.filter(x=>x.f.some(y=>a.f.includes(y)));if(await this.negated(a,a,kind,false))return;await this.gain(a,2,'ร่วมวิจัย');
   if(f.length){const m=this.me(a)?f.length>1?await this.ask(a,{t:'player',title:'ให้เพื่อนสายเดียวกันคนไหนจั่ว 2',list:f}):f[0]:this.roles?best(f,x=>-this.hate(a,x)*9-x.hand.length):this.smart(a)?best(f,x=>-x.hand.length):this.one(f);if(f.length>1)this.helped(a,m);await this.gain(m,2,'ร่วมวิจัย')}}
  else if(kind=='dismantle'||kind=='steal')await this.take(t,a,kind=='steal');
  else if(kind=='debate'){let x=t,y=a;while(x.alive&&y.alive){if(!await this.respond(x,'A',`ดีเบตกับ${this.nm(y)}: ลงหักล้างสู้ต่อไหม`,'ยอมแพ้ เสีย 1 ชีวิต')){await this.hurt(x,1,'debate',y);break}[x,y]=[y,x]}}
  else if(kind=='revolt'||kind=='oral'){for(const x of O){if(!x.alive)continue;if(x.eq.armour?.k=='flask'){await this.say(`ขวดคอหงส์กัน${this.nm(x)}ไว้`,{a:x.i,kit:'flask'});continue}
    if(await this.immune(x,kind)||await this.negated(a,x,kind,true))continue;
    if(!await this.respond(x,kind=='revolt'?'A':'P',`${CN[kind]}: ต้องลง${kind=='revolt'?'หักล้าง':'พิสูจน์'} 1 ใบ`,'ไม่ลง เสีย 1 ชีวิต'))await this.hurt(x,1,kind,a)}}
  else if(kind=='meeting'){const o=[];for(let i=0;i<=O.length+1;i++){const c=this.pop();if(c)o.push(c)}await this.say(`เปิดไพ่กลางวง: ${o.map(cn).join(', ')}`,{a:a.i,cards:[...o],lbl:'เปิดไพ่กลางวง'});
   for(const x of[a,...O])if(o.length){const c=this.me(x)?o.length>1?(await this.ask(x,{t:'cards',pool:1,title:'ประชุมวิชาการ',help:'ไพ่กลางวงที่ยังเหลือ แตะใบที่อยากได้ 1 ใบ ใบนั้นเข้ามือคุณ ที่เหลือให้คนถัดไปเลือก',cards:[...o],min:1,max:1,ok:'เอาใบนี้'}))[0]:o[0]:this.smart(x)?best(o,val):this.one(o);rm(o,c);x.hand.push(c);await this.say(`${this.nm(x)} เลือก ${cn(c)}`,{a:x.i,card:c,lbl:'เลือกไพ่กลางวง',got:this.me(x)?[c]:null})}
   if(o.length){a.hand.push(...o);await this.say(`${this.nm(a)} ได้ใบที่เหลือ ${o.map(cn).join(', ')}`,{a:a.i,card:o[0],lbl:'ได้ใบที่เหลือ',got:this.me(a)?[...o]:null})}}
  else if(kind=='prize'){const l=this.p.find(x=>x.role=='lord');if(l&&l!==a&&l.life<l.max&&a.life==a.max)this.helped(a,l);for(const x of[a,...O])x.life=Math.min(x.max,x.life+1);await this.say('ทุกคนฟื้น 1 ชีวิต',{a:a.i})}}
 async usetrick(a,c,t){const k=c.k;if(a.hand.includes(c))rm(a.hand,c);
  if(k=='bomb'){const t=this.alive(a.i+1)[0];t.judge.push(c);if(!this.o.noBomb)this.seen(a,t,.7);await this.say(`${this.nm(a)} วางแล็บระเบิดไว้หน้า${this.nm(t)}`,{a:a.i,b:t.i,card:c,fx:FX.bomb});return}
  if(k!='suspend')this.dis.push(c);
  if(t)this.seen(a,t,.7);await this.say(`${this.nm(a)} ใช้ ${cn(c)}${t?' กับ'+this.nm(t):''}`,{a:a.i,b:t?.i,card:c,fx:FX[k]});
  if(k=='suspend'){if(await this.immune(t,k)||await this.negated(a,t,k,true))this.dis.push(c);else t.judge.push(c)}else await this.trick(a,k,t);
  if(a.alive&&a.has('leavitt'))await this.gain(a,1+(c.s=='ast'&&a.hand.length<4),'บัญชีดาวแปรแสง')}
 // bots pass over people the trick cannot touch (Pasteur right after the same trick); a person may still choose them. every = also those
 targets(a,k,every){const O=this.others(a).filter(x=>every||this.me(a)||!(x.has('pasteur')&&x.imm.has(k))),any=x=>x.hand.length||Object.keys(x.eq).length;
  if(k=='steal')return O.filter(x=>any(x)&&(a.has('leavitt')||this.dist(a,x)<=1));if(k=='dismantle')return O.filter(any);if(k=='suspend')return O.filter(x=>!x.judge.some(c=>c.k=='suspend'));return O}
 // a rebel wins only through the leader: go for the leader first when in reach. Less so when half the table are rebels, they win enough (sim, 29 Dec)
 async pick(a,ts,k='A',title='เลือกเป้าหมาย',cancel=true){if(this.me(a))return this.ask(a,{t:'player',title,list:ts,cancel,imm:AIM.includes(k)?ts.filter(t=>t.has('pasteur')&&t.imm.has(k)).map(t=>t.i):[]});ts=this.foes(a,ts);if(!ts.length)return null;if(!this.smart(a))return this.one(ts);if(k=='suspend')return best(ts,t=>t.hand.length+this.rnd());
  const w=new Map(ts.map(t=>[t,(this.roles?this.hate(a,t)*8+this.hurtMate(a,t)*1.5+(a.role=='rebel'&&t.role=='lord'?this.o.lordW??(this.roles.filter(r=>r=='rebel').length*2<this.roles.length?8:2):0):0)-(t.life*2+t.hand.length*.6+this.rnd()+(a.has('galileo')&&t.i==a.seen&&k=='A'?t.hand.some(c=>this.isP(t,c))?3:-3:0))]));return best(ts,t=>w.get(t))}
 acts(a){const o=[],w=a.weapon,O=this.others(a),near=this.near(a),can=a.shots<1||w=='press',ts=a.has('copernicus')&&!a.cop?O:near;
  for(const c of a.hand){const k=c.k;if(this.isA(a,c)&&can&&ts.length)o.push(['A',c]);if(k=='H'&&(this.me(a)?this.alive().some(x=>x.life<x.max):this.healT(a)))o.push(['H',c]);if(SLOT[k])o.push(['T',c]);if(TRICKS[k]&&k!='negate'&&!(AIM.includes(k)&&!this.targets(a,k).length))o.push(['K',c])}
  if(w=='compass'&&can&&near.length&&a.hand.length)o.push(['two']);
  if(a.has('archimedes')&&can&&O.length&&(Object.keys(a.eq).length||a.hand.some(c=>SLOT[c.k])))o.push(['lever']);
  if(a.has('darwin')&&!a.dar&&a.hand.length)o.push(['darwin']);
  if(a.has('pasteur')&&!a.once.has('pasteur')&&a.hand.some(c=>c.s=='bio'))o.push(['pasteur']);
  if(a.has('nobel')&&!a.once.has('nobel')&&a.hand.length&&near.length)o.push(['nobel']);
  if(a.has('curie')&&!a.cur&&a.life>a.max-1)o.push(['curie']);
  if(a.has('tesla')&&!a.tes&&O.some(x=>Object.keys(x.eq).length)&&Object.keys(a.eq).length<4)o.push(['tesla']);return o}
 // what a bot with Tesla can take: tools of those it is against, for an empty place of its own
 takes(a){return this.foes(a,this.others(a)).flatMap(x=>Object.keys(x.eq).filter(s=>!this.smart(a)||!a.eq[s]).map(s=>[x,s]))}
 // a new weapon over the old one: only when the old one reaches no enemy and the new one does, with a Refute ready (from a real game log)
 swap(a,c){if(this.o.noSwap||SLOT[c.k]!='weapon'||a.shots>0||!a.hand.some(x=>this.isA(a,x)))return false;const F=this.foes(a,this.others(a)),r=this.rng(a);return F.length>0&&!F.some(x=>this.dist(a,x)<=r)&&F.some(x=>this.dist(a,x)<=WEAP[c.k])}
 choose(a,o){o=o.filter(x=>this.fits(a,x));if(!o.length)return null;if(!this.smart(a))return this.rnd()<.1?null:this.one(o);const O=this.others(a),h=a.hand;
  const s=([k,c])=>{switch(k){case'H':return this.healT(a)?60:0;case'T':return a.eq[SLOT[c.k]]?this.swap(a,c)?68:0:80;case'curie':return a.life>=3||a.life==2&&h.some(x=>x.k=='H')?90:0;case'tesla':return this.takes(a).length?78:0;
   case'K':return{grant:92,joint:88,steal:75,dismantle:74,suspend:72,revolt:58,oral:58,meeting:85,prize:a.life<a.max||this.roles?45:0,bomb:56,debate:h.filter(x=>this.isA(a,x)).length>1?54:0}[c.k];
   case'A':return c.k=='A'?65:h.filter(x=>x.k=='P').length>=1?35:0;case'lever':return h.some(x=>SLOT[x.k])?66:0;case'two':return Math.min(...h.map(val))<=6?40:0;case'pasteur':return a.life<a.max?70:64;case'nobel':return Math.min(...h.map(val))<=6?45:0;case'darwin':return h.some(x=>val(x)<=5)?30:0}};
  const w=o.map(x=>[s(x),this.rnd(),x]).sort((x,y)=>y[0]-x[0]||y[1]-x[1])[0];return w[0]>0?w[2]:null}
 // returns false when the person backs out before anything was paid
 async do(a,[k,c]){let played=true;const H=this.me(a),O=this.others(a),near=this.near(a);
  if(k=='A'||k=='two'){let cs=[c];if(k=='two'){cs=H?await this.ask(a,{t:'cards',title:'วงเวียนกับสันตรง: เลือก 1 ใบใช้เป็นหักล้าง',cards:[...a.hand],min:1,max:1,ok:'ใช้ใบนี้',skip:'ยกเลิก'}):this.worst(a,1);if(!cs)return false}
   const t=await this.pick(a,k=='A'&&a.has('copernicus')&&!a.cop?O:near,'A','โจมตีใคร');if(!t)return false;
   this.seen(a,t);const far=!near.includes(t);if(far)a.cop=true;const cat=k=='A'&&c.k=='P';for(const q of cs)this.drop(a,q);a.shots++;
   await this.say(`${this.nm(a)} โจมตี${this.nm(t)}ด้วย ${cs.map(cn).join(' + ')}`,{a:a.i,b:t.i,card:cs[0],atk:1,fx:FX.A});
   if(far)await this.gain(a,1,'ดวงอาทิตย์เป็นศูนย์กลาง');if(cat)await this.gain(a,1,'แมวของชเรอดิงเงอร์');
   const T=[t];if(a.weapon=='babbage'){let e=near.filter(x=>x!==t);if(H){for(let i=0;i<1&&e.length;i++){const x=await this.ask(a,{t:'player',title:'เครื่องวิเคราะห์แบบเบจ: ตีเพิ่มอีก 1 คน',list:e,cancel:true,no:'ไม่ตีเพิ่ม'});if(!x)break;T.push(x);e=e.filter(y=>y!==x)}}else T.push(...this.shuf(this.foes(a,e)).slice(0,1))}
   for(const x of T.slice(1))this.seen(a,x);await this.attack(a,T,cs)}   // the second one hit with Babbage's engine counts too
  else if(k=='H'){const l=this.alive(a.i).filter(x=>x.life<x.max),t=!H?this.healT(a):l.length==1&&l[0]===a?a:await this.ask(a,{t:'player',title:'แรงบันดาลใจ: ฟื้น 1 ชีวิตให้ใคร',list:l,cancel:true});if(!t)return false;this.drop(a,c);t.life++;if(t===a)await this.say(`${this.nm(a)} ใช้แรงบันดาลใจ ฟื้น 1 ชีวิต`,{a:a.i,card:c});else{this.seen(a,t,-.7);await this.say(`${this.nm(a)} ใช้แรงบันดาลใจ ฟื้น 1 ชีวิตให้${this.nm(t)}`,{a:a.i,b:t.i,card:c,lbl:'ฟื้นชีวิต',to:'ให้'})}}
  else if(k=='T'){rm(a.hand,c);const s=SLOT[c.k];if(a.eq[s])this.dis.push(a.eq[s]);a.eq[s]=c;await this.say(`${this.nm(a)} ติดตั้ง ${cn(c)}`,{a:a.i,card:c,lbl:'ติดตั้งเครื่องมือ',put:c.i,fx:FX[c.k]});if(this.led(a,'archimedes')&&a.now_!==this.turns){a.now_=this.turns;await this.gain(a,1,'จุดหมุน')}for(const q of this.p)if(q.alive&&q.has('faraday')&&q.fa<=3){q.fa++;await this.gain(q,1,'เหนี่ยวนำแม่เหล็กไฟฟ้า')}}
  else if(k=='K'){let t=null;if(AIM.includes(c.k)){t=await this.pick(a,this.targets(a,c.k),c.k,`${CN[c.k]}: เลือกเป้าหมาย`);if(!t)return false}await this.usetrick(a,c,t)}
  else if(k=='lever'){played=false;const h=a.hand.filter(x=>SLOT[x.k]),e=Object.keys(a.eq);let q,s;
   if(H){const v=await this.ask(a,{t:'opts',title:'กฎคานงัด: ทิ้งเครื่องมือชิ้นไหน',opts:[...h.map(x=>[cn(x)+' ในมือ',x]),...e.map(x=>[CN[a.eq[x].k]+' ที่ลงแล้ว',x]),['ยกเลิก',null]]});if(!v)return false;typeof v=='string'?s=v:q=v}else if(h.length)q=this.one(h);else s=this.one(e);
   const t=await this.pick(a,O,'A','กฎคานงัด: โจมตีใคร');if(!t)return false;this.seen(a,t);if(q)this.drop(a,q);else{q=a.eq[s];this.dis.push(q);delete a.eq[s]}
   a.shots++;await this.say(`${this.nm(a)} ใช้กฎคานงัด ทิ้ง ${CN[q.k]} โจมตี${this.nm(t)} ต้องกัน 2 ใบ`,{a:a.i,b:t.i,card:q,atk:1});await this.attack(a,[t],[],2);if(a.alive&&!a.once.has('lever')){a.once.add('lever');await this.gain(a,4,'กฎคานงัด')}}
  else{played=false;
   if(k=='pasteur'){const h=a.hand.filter(c=>c.s=='bio'),q=H?(await this.ask(a,{t:'cards',title:'ทฤษฎีเชื้อโรค: ทิ้งไพ่ชีวะ 1 ใบ',cards:h,min:1,max:1,ok:'ทิ้งใบนี้',skip:'ยกเลิก'}))?.[0]:this.smart(a)?best(h,x=>-val(x)):this.one(h);if(!q)return false;
    a.once.add(k);this.drop(a,q);const up=a.life<a.max;if(up)a.life++;await this.say(`${this.nm(a)} ใช้ทฤษฎีเชื้อโรค ทิ้ง ${cn(q)}`,{a:a.i,card:q,fx:up?'ฟื้น 1 ชีวิต จั่ว 2':'จั่ว 2'});await this.gain(a,2)}
   else if(k=='nobel'){const t=await this.pick(a,near,'A','ไดนาไมต์: เลือกเป้าหมาย');if(!t)return false;const q=H?(await this.ask(a,{t:'cards',title:'ไดนาไมต์: ทิ้ง 1 ใบ',cards:[...a.hand],min:1,max:1,ok:'จุดชนวน',skip:'ยกเลิก'}))?.[0]:this.worst(a,1)[0];if(!q)return false;this.seen(a,t);a.once.add(k);this.drop(a,q);
    const f=await this.flip(a,`${this.nm(a)} ใช้ไดนาไมต์ใส่${this.nm(t)}`);if(f){this.dis.push(f);if(f.s=='chem'||f.s=='phy')await this.hurt(t,1,'nobel',a);else await this.gain(a,1,'ไดนาไมต์ด้าน')}}
   else if(k=='darwin'){let h;if(H){h=await this.ask(a,{t:'cards',title:'คัดเลือกโดยธรรมชาติ: ทิ้งได้ถึง 4 ใบ ทิ้งครบ 4 จั่วเพิ่ม 2',cards:[...a.hand],min:1,max:4,ok:'ทิ้งแล้วจั่ว',skip:'ยกเลิก'});if(!h)return false}else{h=this.smart(a)?a.hand.filter(x=>val(x)<=5):this.shuf([...a.hand]).slice(0,1+(this.rnd()*a.hand.length|0));h=h.sort((x,y)=>val(x)-val(y)).slice(0,4);if(this.smart(a)&&h.length==3&&!this.o.dar1){const x=a.hand.filter(c=>!h.includes(c)).sort((x,y)=>val(x)-val(y))[0];if(x&&val(x)<=(this.o.darv??6))h.push(x)}}
    a.dar=true;for(const q of h)this.drop(a,q);await this.say(`${this.nm(a)} คัดเลือกโดยธรรมชาติ ทิ้ง ${h.length} ใบ`,{a:a.i});await this.gain(a,h.length+(h.length>3&&!this.o.dar1?2:1))}
   else if(k=='curie'){a.cur=true;await this.say(`${this.nm(a)} ใช้เรเดียมกับพอโลเนียม`,{a:a.i});await this.hurt(a,1,'curie');if(a.alive)await this.gain(a,3)}
   else if(k=='tesla'){const L=this.foes(a,O.filter(x=>Object.keys(x.eq).length));let op;
    if(H)op=await this.ask(a,{t:'opts',title:'มอเตอร์กระแสสลับ: สลับชิ้นไหน',opts:[...L.flatMap(x=>Object.keys(x.eq).map(s=>[`${CN[x.eq[s].k]} ของ${this.nm(x)}${a.eq[s]?` แลกกับ ${CN[a.eq[s].k]}`:''}`,[x,s]])),['ยกเลิก',null]]});
    else op=this.one(this.takes(a));if(!op)return false;
    const[x,s]=op,u=x.eq[s],v=a.eq[s];a.tes=true;a.eq[s]=u;if(v)x.eq[s]=v;else delete x.eq[s];if(v&&s=='weapon'&&WEAP[v.k]>WEAP[u.k])this.helped(a,x);else this.seen(a,x,.7);await this.say(`${this.nm(a)} ใช้มอเตอร์กระแสสลับ ได้ ${CN[u.k]} จาก${this.nm(x)}`,{a:a.i,b:x.i,card:u});await this.gain(a,2)}}
  if(played&&a.alive){a.cnt++;if(a.has('fibonacci')&&a.cnt==3)await this.gain(a,1+(a.hand.length<4),'ลำดับฟีโบนัชชี')}return true}
 async turn(a){this.turns++;a.tn=(a.tn||0)+1;this.now=a.i;Object.assign(a,{shots:0,cnt:0,fa:0,cop:false,dar:false,cur:false,tes:false,e2:false,pri:false,seen:null,once:new Set()});const H=this.me(a);await this.say(`ตาของ${this.nm(a)}`,{a:a.i,turn:1});
  for(const q of this.alive(a.i+1))if(q!==a&&q.down.length&&q.alive){const c=q.down[0],aim=AIM.includes(c.k);let ts=aim?this.targets(q,c.k):[];if(aim&&!ts.length)ts=this.targets(q,c.k,true);if(aim&&!ts.length)continue;   // opening it still draws 4
   
   if(this.me(q)&&!await this.ask(q,{t:'opts',title:`โปรแกรมแรก: เปิดใช้ ${CN[c.k]} ตอนนี้ไหม (จั่ว 4)`,opts:[['เปิดใช้',true],['รอก่อน',false]]}))continue;
   const t=aim?await this.pick(q,ts,c.k,`${CN[c.k]}: เลือกเป้าหมาย`):null;if(aim&&!t)continue;q.down=[];await this.gain(q,4,'โปรแกรมแรก');await this.usetrick(q,c,t);if(!a.alive)return}
  if(a.has('galileo')){const t=this.one(this.others(a));a.seen=t.i;const h=t.hand.filter(c=>c.s=='ast'||c.s=='phy');let c=null;
   if(H)await this.ask(a,{t:'cards',pool:1,who:t,title:`ส่องกล้องดูดาว: ไพ่ในมือ${this.nm(t)}`,help:!t.hand.length?'เขาไม่มีไพ่ในมือ':h.length?`เขามี ${t.hand.length} ใบ แตะใบที่สว่าง 1 ใบ เพื่อทิ้งไพ่ของเขา ใบมืดทิ้งไม่ได้ เพราะไม่ใช่ดาราศาสตร์หรือฟิสิกส์`:`เขามี ${t.hand.length} ใบ ไม่มีดาราศาสตร์หรือฟิสิกส์ เลยทิ้งไม่ได้ ดูอย่างเดียว`,cards:h,show:[...t.hand],min:h.length?1:0,max:h.length?1:0,ok:h.length?'ทิ้งใบนี้ของเขา':'ดูแล้ว ไปต่อ'}).then(r=>c=r?.[0]);else if(h.length)c=this.smart(a)?best(h,val):this.one(h);
   if(c){this.drop(t,c);await this.say(`${this.nm(a)} ส่องกล้องดูดาว ทิ้ง ${cn(c)} ของ${this.nm(t)}`,{a:a.i,b:t.i,card:c})}else if(a.hand.length<2)await this.gain(a,1,'ส่องกล้องดูดาว')}
  // the leader's own skills at the start of the turn
  if(this.led(a,'darwin')&&a.life==1&&a.max>1){a.life++;await this.say(`${this.nm(a)} ใช้ผู้อยู่รอด ฟื้น 1 ชีวิต`,{a:a.i,fx:'ฟื้น 1 ชีวิต'})}
  if(this.led(a,'copernicus')){const l=this.alive(),i=l.indexOf(a),N=[l[(i+1)%l.length],l[(i+l.length-1)%l.length]];if(N.some(x=>x!==a&&x.hand.length>a.hand.length))await this.gain(a,1,'วงโคจร')}
  // order below follows sim/game.py
  if(a.has('turing')){const l=this.others(a).filter(x=>x.hand.length);let t=null,said=null;
   if(H&&l.length){t=l.length>1?await this.ask(a,{t:'player',title:'ถอดรหัสอีนิกมา: ถอดรหัสมือใคร',list:l}):l[0];said=await this.ask(a,{t:'opts',title:`ถอดรหัสอีนิกมา: ทาย 3 สัญลักษณ์ของไพ่ในมือ${this.nm(t)}`,multi:3,opts:SY.map(s=>[SYN[s],s])})}
   else if(!H){const f=this.foes(a,l);if(f.length){t=this.smart(a)?best(f,x=>x.hand.length):this.one(f);said=this.shuf([...SY]).slice(0,3)}}
   const c=t&&this.one(t.hand),hit=c&&said.includes(c.s);if(t)this.seen(a,t,.4);if(hit){rm(t.hand,c);a.hand.push(c)}
   if(c)await this.say(`${this.nm(a)} ถอดรหัสอีนิกมา เปิดไพ่ของ${this.nm(t)} ได้ ${cn(c)} ${hit?'ทายถูก เก็บเข้ามือ':'ทายผิด'}`,{a:a.i,b:t.i,card:c,got:hit&&this.me(a)?[c]:null});if(!hit)await this.gain(a,1,'ถอดรหัสอีนิกมา')}
  if(a.has('alhazen')){const c=await this.flip(a,'ตำราทัศนศาสตร์');if(c){const keep=c.s!='eng';(keep?a.hand:this.dis).push(c)}}
  if(a.has('mendeleev')){let said=H?await this.ask(a,{t:'opts',title:'ตารางธาตุ: ทาย 4 สัญลักษณ์',multi:4,opts:SY.map(s=>[SYN[s],s])}):this.shuf([...SY]).slice(0,4),got=0;
   for(let i=0;i<2;i++){const q=this.d.shift();if(!q)continue;const hit=said.includes(q.s);(hit?a.hand:this.dis).push(q);got+=hit;await this.say(`ตารางธาตุ: เปิดได้ ${cn(q)} ${hit?'ตรง เก็บเข้ามือ':'ไม่ตรง'}`,{a:a.i,card:q})}if(!got)await this.gain(a,2,'ตารางธาตุ')}
  if(a.has('gauss')&&this.d.length>=3){const t=[this.d.pop(),this.d.pop(),this.d.pop()],n=a.hand.length<2?2:1;let k;
   if(H)k=await this.ask(a,{t:'cards',pool:1,title:`โค้งระฆัง: เลือกเก็บ ${n} ใบ`,help:`ไพ่บนสุดของกองจั่ว 3 ใบ ที่ไม่เลือกจะถูกทิ้ง${n>1?' มือคุณน้อยกว่า 2 ใบ เลยเก็บได้ 2':''}`,cards:[...t],min:n,max:n,ok:'เก็บเข้ามือ'});
   else{this.smart(a)?t.sort((x,y)=>val(y)-val(x)):this.shuf(t);k=t.slice(0,n)}
   for(const c of[...k]){rm(t,c);a.hand.push(c)}this.dis.push(...t);await this.say(`${this.nm(a)} ใช้โค้งระฆังเก็บ ${n} ใบ`,{a:a.i,fx:'ทิ้ง '+t.map(cn).join(', ')})}
  let skip=false;for(const c of[...a.judge].reverse()){rm(a.judge,c);
   if(c.k=='suspend'){this.dis.push(c);const f=[];for(let i=0;i<2;i++){const q=await this.flip(a,`สั่งพักงาน${this.nm(a)}`,'suspend');if(q)f.push(q)}this.dis.push(...f);skip=!f.some(q=>a.f.includes(q.s));await this.say(skip?`สั่งพักงานทำงาน: ${this.nm(a)} ข้ามช่วงลงไพ่`:`สั่งพักงานไม่ทำงาน: ${this.nm(a)} เล่นต่อได้`,{a:a.i,card:c,kit:'suspend',lbl:'ผลตัดสิน',miss:!skip||undefined,fx:skip?'ไม่ตรงสายทั้ง 2 ใบ':'เปิดได้ตรงสายตัวเอง'})}
   else{const q=await this.flip(a,`แล็บระเบิดหน้า${this.nm(a)}`,'bomb');if(q)this.dis.push(q);if(q?.s=='chem'){this.dis.push(c);await this.hurt(a,3,'bomb')}else{const x=this.alive(a.i+1).find(x=>!x.judge.some(z=>z.k=='bomb'));x?x.judge.push(c):this.dis.push(c);if(x)await this.say(`แล็บระเบิดไม่ระเบิด ส่งต่อให้${this.nm(x)}`,{a:x.i})}}
   if(!a.alive)return}
  const got=await this.gain(a,2);if(a.has('mendel')&&got.length==2&&got[0].s==got[1].s)await this.gain(a,5,'ถั่วลันเตา');if(a.has('dalton'))await this.gain(a,1,'ทฤษฎีอะตอม');
  const m0=a.hand.length,no=new Set();if(!skip)for(let i=0;i<(H?1e4:60);i++){const o=this.acts(a).filter(x=>H||!no.has(x[0]+(x[1]?.i??'')));   // a bot does not try again what it could not do
   let x;if(H)x=await this.ask(a,{t:'act',acts:o});else x=o.length?this.choose(a,o):null;if(!x)break;const ok=await this.do(a,x);if(ok===false)no.add(x[0]+(x[1]?.i??''));else this.log('act',{p:a.i,k:x[0],c:x[1]?x[1].k+':'+x[1].s:undefined});this.sound();this.o.check&&this.verify();if(!a.alive)return}
  const few=n=>a.hand.length<n;
  if(a.has('lovelace')&&!a.down.length){const h=a.hand.filter(c=>TRICKS[c.k]&&c.k!='negate'&&c.k!='bomb');let c;if(h.length){if(H)c=(await this.ask(a,{t:'cards',title:'โปรแกรมแรก: คว่ำกลยุทธ์ไว้ 1 ใบ',cards:h,min:1,max:1,ok:'คว่ำใบนี้',skip:'ไม่คว่ำ'}))?.[0];else if(this.yes(a))c=this.one(h);if(c){rm(a.hand,c);a.down=[c];await this.say(`${this.nm(a)} คว่ำกลยุทธ์ไว้ 1 ใบ`,{a:a.i})}}else await this.gain(a,2,'เครื่องแต่งเพลง')}
  if(this.led(a,'mendeleev')&&few(2))await this.gain(a,2,'ช่องว่างในตาราง');
  if(a.has('watt')&&few(4))await this.gain(a,Math.min(3,4-a.hand.length),'เครื่องควบแน่นแยก');
  if(a.has('lavoisier')&&few(m0))await this.gain(a,Math.min(2,m0-a.hand.length),'กฎทรงมวล');
  if(a.has('euclid')&&few(3))await this.gain(a,2,'จำนวนเฉพาะไม่มีวันหมด');
  if(a.has('cantor')&&few(3))await this.gain(a,2,'แนวทแยง');
  if(a.has('turing')&&few(2))await this.gain(a,1,'เครื่องจักรทัวริง');
  if(a.has('archimedes')&&!Object.keys(a.eq).length)await this.gain(a,2+few(3),'แรงลอยตัว');
  if(a.has('wright')&&few(3))await this.gain(a,1+few(2),'อุโมงค์ลม');
  if(a.has('cantor')&&a.hand.length>a.life)await this.say(`เซตอนันต์: ${this.nm(a)} ไม่ต้องทิ้งไพ่`,{a:a.i});
  const x=a.has('cantor')?0:a.hand.length-a.life-(a.has('dalton')?1:0);
  if(x>0){const out=H?await this.ask(a,{t:'cards',title:`ไพ่เกินชีวิต ทิ้ง ${x} ใบ`,cards:[...a.hand],min:x,max:x,ok:'ทิ้ง'}):this.worst(a,x);for(const c of out)this.drop(a,c);await this.say(`${this.nm(a)} ทิ้งไพ่ ${x} ใบ`,{a:a.i,soft:1})}
  if(a.has('noether'))await this.gain(a,1+few(3),'ทฤษฎีบทเนอเทอร์')}
 verify(){const a=[...this.d,...this.dis,...this.p.flatMap(p=>[...p.hand,...Object.values(p.eq),...p.judge,...p.down])];if(a.length!=112||new Set(a.map(c=>c.i)).size!=112)throw Error('cards '+a.length);for(const p of this.p)if(p.life>p.max||p.alive&&p.life<1||Object.entries(p.eq).some(([s,c])=>SLOT[c.k]!=s))throw Error('state')}
 async play(cap=600){let i=this.roles?this.roles.indexOf('lord'):this.o.first??this.rnd()*this.p.length|0;try{while(this.turns<cap){if(this.p[i].alive){await this.turn(this.p[i]);this.sound();this.o.check&&this.verify()}i=(i+1)%this.p.length}}catch(e){if(!(e instanceof Over))throw e;if(this.stop)return null;this.o.check&&this.verify();return this.win?this.win.seats[0]:this.p.find(p=>p.alive).i}return null}
}
if(typeof module!='undefined')module.exports={pickPair,pickSolo,SOLO,fitsRole,styleOf,LIKE,SN,ROLES,RN,Game,CH,SY,COUNT,CN,SLOT,TRICKS,WEAP,Over};
