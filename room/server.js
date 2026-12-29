// อัจฉริยะเดือด, office room: one table on this computer, people join from a browser on the same network.
// node room/server.js [port] [bind address]. No packages needed. The server runs the game and sends each person only what they may see.
const http=require('http'),fs=require('fs'),os=require('os'),zlib=require('zlib'),crypto=require('crypto'),path=require('path');
const {Game,CH,ROLES,RN,pickPair,pickSolo}=require('../play_engine.js'),{R,skills}=JSON.parse(fs.readFileSync(path.join(__dirname,'data.json'),'utf8'));
const PORT=+process.argv[2]||8080,BIND=process.argv[3]||'0.0.0.0',FAST=+process.env.ROOM_TICK||0,MAX=7,THINK=+process.env.ROOM_THINK||90e3,GONE=+process.env.ROOM_GONE||25e3,PICK=120e3;
const raw=fs.readFileSync(path.join(__dirname,'page.html'),'utf8'),VER=crypto.createHash('sha1').update(raw).digest('hex').slice(0,12),page=zlib.gzipSync(raw.replace('</body>',()=>`<script>window.VER='${VER}'</script></body>`)),tag=`"${VER}"`;   // open pages compare VER and reload themselves after an update
const clean=t=>String(t||'').replace(/[<>&"'`\p{C}]/gu,'').trim().slice(0,14),shuffle=l=>{for(let i=l.length;i>1;){const j=crypto.randomInt(i--);[l[i],l[j]]=[l[j],l[i]]}return l};
let people=[],ph='lobby',set={bots:2,mode:'r',lv:'smart',sp:1800},seats=[],roles=null,g=null,pend=null,askId=0,shown=null,result=null,pickEnd=0,pickT=null,lead=-1,picker=null;
// every game is written to room/logs (this computer only, never on GitHub): what was played, what each person could choose, how long they took
const LOGS=process.env.ROOM_LOGS||path.join(__dirname,'logs');let logF=null;
const c_=c=>c&&c.k?c.k+':'+c.s:c??null,rec=(e,o={})=>{if(!logF)return;try{fs.appendFileSync(logF,JSON.stringify({at:new Date().toLocaleTimeString('en-GB'),e,...o})+'\n')}catch(x){console.log('log: '+x.message);logF=null}};
const table=()=>g?.table()||[];
const pickd=(s,r)=>r==null?null:Array.isArray(r)?s.t=='act'?[r[0],c_(r[1])]:r.map(c_):r.hand?g?.o.names[r.i]:c_(r);
const host=()=>people.find(p=>p.on)||people[0],size=()=>Math.min(MAX,people.length+set.bots),at=i=>people.find(p=>p.seat===i);
const count=l=>['lord','loyal','rebel','spy'].map(k=>[k,l.filter(x=>x==k).length]).filter(x=>x[1]).map(([k,n])=>`${RN[k]} ${n}`).join(' · ');
const auto=s=>s.t=='act'?-1:s.t=='cards'?(s.use&&s.cards.length?[s.cards[0].i]:s.skip||!s.max?null:[...s.cards].slice(0,s.min).map(c=>c.i)):s.t=='player'?(s.cancel?null:s.list[0].i):s.multi?[...Array(s.multi).keys()]:s.take?0:s.opts.length-1;
// turns what a browser sent into the engine's value; undefined = not allowed
function value(s,v){
 if(s.t=='act')return v===-1?null:s.acts[v];
 if(s.t=='player')return v===null?(s.cancel?null:undefined):s.list.find(p=>p.i===v);
 if(s.t=='opts'){if(!s.multi)return Number.isInteger(v)&&s.opts[v]?s.opts[v][1]:undefined;return Array.isArray(v)&&v.length==s.multi&&new Set(v).size==v.length&&v.every(i=>s.opts[i])?v.map(i=>s.opts[i][1]):undefined}
 if(v===null)return s.skip||!s.max?null:undefined;
 if(!Array.isArray(v)||v.length<s.min||v.length>s.max||new Set(v).size!=v.length)return undefined;const c=v.map(i=>s.cards.find(c=>c.i===i));return c.every(Boolean)?c:undefined}
function answer(v){const q=pend,r=value(q.s,v);if(r===undefined&&!(q.s.t=='opts'&&q.s.opts[v]))return false;clearTimeout(q.to);pend=null;q.done(r);return true}
const spec=q=>{const s=q.s,o={id:q.id,left:q.end-Date.now(),t:s.t,title:s.title,help:s.help,ok:s.ok,skip:s.skip,no:s.no,min:s.min,max:s.max,pool:s.pool,cancel:s.cancel,multi:s.multi,imm:s.imm};
 if(s.cards)o.cards=s.cards;if(s.show)o.show=s.show;if(s.who)o.who=s.who.i;if(s.take)o.take=s.take.i;if(s.list)o.list=s.list.map(p=>p.i);if(s.acts)o.acts=s.acts.map(([k,c])=>[k,c?.i]);if(s.opts)o.opts=s.opts.map(x=>[x[0],s.take?x[1]:null]);return o};
function view(me){const v=me.seat;if(!g||v==null)return null;const end=ph=='end';
 return{me:v,said:g.p.map(p=>g.said?.[p.i]?.r||null),now:g.now,roles:!!g.roles,left:g.roles?count(g.p.filter(p=>p.alive).map(p=>p.role)):null,dn:g.d.length,xn:g.dis.length,xt:g.dis.at(-1)||null,names:g.o.names,shown,log:me.log.slice(-40),
  p:g.p.map(p=>({ch:p.ch,life:p.life,max:p.max,alive:p.alive,eq:p.eq,judge:p.judge,shots:p.shots,tn:p.tn,hand:p.i==v?p.hand:p.hand.length,down:p.i==v?p.down:p.down.length,role:g.roles&&(p.i==v||p.role=='lord'||!p.alive||end)?p.role:null,bot:!g.human.has(p.i)}))}}
function snap(me,say){const h=host(),o={ph,v:VER,you:me.id,host:h?.id,people:people.map(p=>({id:p.id,n:p.n,on:p.on,ok:!!p.pick,seat:p.seat})),set,size:size(),urls:urls()};
 if(ph=='deal'&&me.deal)Object.assign(o,{deal:me.deal,pick:me.pick,role:roles?.[me.seat]||null,roles:roles&&count(roles),first:picker?.id,lead:lead<0?null:{n:at(lead)?.n||seats[lead]?.n,me:me.seat===lead,ch:at(lead)?at(lead).pick:seats[lead]?.ch},left:pickEnd-Date.now()});
 if((ph=='game'||ph=='end')&&me.seat!=null){o.g=view(me);if(say)o.say=say;if(pend&&pend.i==me.seat)o.ask=spec(pend);else if(pend)o.wait=/คัดค้าน|ชีวิตหมด/.test(pend.s.title||'')?'รอคนอื่นตัดสินใจ':`รอ ${g.o.names[pend.i]}`;if(result)o.end={won:result.seats.includes(me.seat),side:result.roles}}
 return o}
const send=(p,say)=>{for(const r of p.sse)r.write('data: '+JSON.stringify(snap(p,say))+'\n\n')},all=()=>people.forEach(p=>send(p));
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function tick(t,m){t=t.replace(/ +/g,' ').trim();if(m.card)shown=m.card;if(m.turn)shown=null;rec('say',{t,fx:m.fx,own:m.own?.t.replace(/ +/g,' ').trim(),...(m.turn?{table:table()}:{})});
 for(const p of people){if(p.seat==null||m.only&&!m.only.includes(p.seat))continue;const own=m.own?.to.includes(p.seat),s={t:own?m.own.t.replace(/ +/g,' ').trim():t,m:{...m,own:undefined,only:undefined,card:own?m.own.card:m.card,got:p.seat===m.a?m.got:null}};p.log.push(s.t+(m.fx?'\n'+m.fx:''));p.log=p.log.slice(-40);send(p,s)}
 const big=!m.turn&&(m.card||m.cards||m.kit||m.b!=null&&m.b!=m.a||m.hit!=null||skills.some(k=>t.includes(k)));await wait(FAST||(big?set.sp:set.sp*.35))}
function ask(s,p){return new Promise(done_=>{const who=at(p.i),ms=who?.afk?20e3:THINK,t0=Date.now(),real=g.human.has(p.i),n=g.o.names[p.i],done=r=>{if(real)rec('choose',{n,title:s.title,t:s.t,from:s.t=='act'?s.acts.map(a=>[a[0],c_(a[1])]):s.t=='player'?s.list.map(x=>g?.o.names[x.i]):s.t=='opts'?s.opts.map(o=>o[0]):s.cards.map(c_),got:pickd(s,r),sec:Math.round((Date.now()-t0)/100)/10,timeout:Date.now()-t0>=ms-50||undefined});done_(r)};pend={id:++askId,i:p.i,s,done,end:Date.now()+ms};
 if(!g.human.has(p.i)||g.stop)return answer(auto(s));pend.to=setTimeout(()=>{if(who)who.afk=1;answer(auto(s))},ms);all()})}
function start(){const n=size();if(n<2)return 'ต้องมีอย่างน้อย 2 ที่นั่ง เพิ่มบอทหรือรอเพื่อน';const order=shuffle([...Array(n).keys()]),deck=shuffle(Object.keys(CH));roles=n>=4&&set.mode=='r'?shuffle([...ROLES[n]]):null;
 seats=Array(n).fill(null);people.forEach((p,i)=>{Object.assign(p,{seat:order[i],deal:deck.splice(0,4),pick:null,log:[],afk:0})});let b=0;
 for(let i=0;i<n;i++)if(!at(i)){const h=deck.splice(0,4);seats[i]={n:`บอท ${++b}`,ch:!roles?pickSolo(h,set.lv=='smart'):pickPair(h,set.lv=='smart'?roles?.[i]:null,(x,y)=>{const r=R[x+'+'+y];return set.lv=='smart'?r[1]+r[3]:Math.random()})}}
 ph='deal';lead=roles?roles.indexOf('lord'):-1;if(lead>=0&&at(lead))stage(at(lead));else stage(null)}
// the leader picks first; the others may pick only when that pair is on everyone's screen
const need=()=>roles?2:1;   // free for all: one character each
function stage(l){picker=l;pickEnd=Date.now()+PICK;clearTimeout(pickT);pickT=setTimeout(()=>{people.forEach(p=>{if(p.deal&&!p.pick&&(!l||p===l))p.pick=p.deal.slice(0,need())});ready()},PICK);ready()}
function ready(){if(ph!='deal')return;for(const p of people)if(p.deal&&!p.pick&&!p.on&&Date.now()-p.off>GONE)p.pick=p.deal.slice(0,need());if(picker){if(people.includes(picker)&&!picker.pick)return all();return stage(null)}if(people.some(p=>p.deal&&!p.pick))return all();clearTimeout(pickT);
 for(const p of people)if(p.deal)seats[p.seat]={n:p.n,ch:p.pick};ph='game';shown=null;result=null;try{fs.mkdirSync(LOGS,{recursive:true});const d=new Date(),z=x=>String(x).padStart(2,'0');logF=path.join(LOGS,`${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())}_${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}.jsonl`)}catch(x){logF=null;console.log('log: '+x.message)}rec('start',{day:new Date().toLocaleDateString('sv'),from:'room',ver:VER,set,seats:seats.map((s,i)=>({n:s.n,ch:s.ch,role:roles?.[i],bot:!at(i),deal:at(i)?.deal}))});
 const me=g=new Game(seats.map(s=>s.ch),{names:seats.map(s=>s.n),human:new Set(people.filter(p=>p.seat!=null&&(p.on||Date.now()-p.off<GONE)).map(p=>p.seat)),bot:set.lv,roles,ask:(s,p)=>me!==g?Promise.reject(Error('game closed')):ask(s,p),log:(e,o)=>me===g&&rec(e,o),tick,rnd:()=>crypto.randomInt(2**40)/2**40,check:!!FAST});all();
 me.play(1e9).then(w=>{if(me!==g||w==null)return;result=me.win||{seats:[w],roles:null};ph='end';const t=me.win?`ฝั่ง${me.win.roles.map(k=>RN[k]).join('กับ')}ชนะ`:`${seats[w].n} ชนะ`;people.forEach(p=>p.log?.push(t));rec('end',{t,win:me.win?me.win.seats:[w],turns:me.turns,table:table()});if(process.env.ROOM_LOG)console.log('END',t,me.turns);all()}).catch(e=>{if(me!==g)return;console.error(e);rec('error',{t:String(e.stack||e).slice(0,1500)});lobby()})}
function lobby(){const old=g;if(old&&ph=='game')rec('stopped');logF=null;g=null;if(old){old.stop=true}if(pend){const q=pend;pend=null;clearTimeout(q.to);if(old)q.done(value(q.s,auto(q.s))??null)}clearTimeout(pickT);ph='lobby';result=null;people.forEach(p=>Object.assign(p,{seat:null,deal:null,pick:null}));people=people.filter(p=>p.on||Date.now()-p.off<GONE);all()}
function gone(p){if(p.on)return;if(g&&p.seat!=null&&ph=='game'){g.human.delete(p.seat);if(pend?.i==p.seat)answer(auto(pend.s))}else if(ph=='deal')ready();else if(ph=='lobby')people=people.filter(x=>x!==p);all()}
function leave(p){for(const r of p.sse)r.end();p.sse.clear();clearTimeout(p.t);p.on=false;p.off=0;gone(p);people=people.filter(x=>x!==p);if(!people.length&&ph!='lobby')lobby();else if(ph=='deal')ready();all()}
const DO={
 ping(){},
 pick(p,b){if(picker&&picker!==p)return 'รอผู้นำเลือกก่อน';if(ph!='deal'||!p.deal||p.pick||!Array.isArray(b.v)||b.v.length!=need()||b.v[0]===b.v[1]||!b.v.every(k=>p.deal.includes(k)))return need()==2?'เลือก 2 ตัว':'เลือก 1 ตัว';p.pick=b.v;ready()},
 answer(p,b){if(!pend||pend.i!==p.seat||pend.id!==b.id)return;p.afk=0;if(!answer(b.v)){send(p);return 'เลือกแบบนี้ไม่ได้'}},
 set(p,b){if(p!==host()||ph!='lobby')return;const v=b.v||{};if([0,1,2,3,4,5,6].includes(v.bots))set.bots=v.bots;if(['r','f'].includes(v.mode))set.mode=v.mode;if(['smart','rand'].includes(v.lv))set.lv=v.lv;if([2800,1800,700].includes(v.sp))set.sp=v.sp;all()},
 start(p){if(p!==host())return 'รอเจ้าของห้องกดเริ่ม';if(ph=='lobby')return start()},
 claim(p,b){if(ph!='game'||!g||p.seat==null)return;const l=g.claim(p.seat,b.v);if(!l)return;for(let t of l){t=t.replace(/ +/g,' ').trim();rec('say',{t,claim:b.v});people.forEach(q=>{if(q.seat!=null)q.log.push(t)})}all()},
 lobby(p){if(p!==host())return 'รอเจ้าของห้อง';lobby()},
 bug(p,b){rec('page',{n:p.n,t:String(b.v||'').slice(0,400)})},
 leave};
let urlC=null,urlT=0;
function urls(){if(urlC&&Date.now()-urlT<2e4)return urlC;const o=[];for(const l of Object.values(os.networkInterfaces()))for(const a of l)if(a.family=='IPv4'&&!a.internal&&/^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(a.address))o.push(`http://${a.address}:${PORT}`);urlT=Date.now();return urlC=o.sort((a,b)=>b.includes('192.168.')-a.includes('192.168.'))}
const json=(r,o,c=200)=>{r.writeHead(c,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'});r.end(JSON.stringify(o))};
const srv=http.createServer((q,r)=>{const u=new URL(q.url,'http://x');
 if(q.method=='GET'&&u.pathname=='/'){if(q.headers['if-none-match']==tag){r.writeHead(304);return r.end()}r.writeHead(200,{'content-type':'text/html; charset=utf-8','content-encoding':'gzip',etag:tag,'cache-control':'no-cache'});return r.end(page)}
 if(q.method=='GET'&&u.pathname=='/events'){const p=people.find(p=>p.token===u.searchParams.get('t'));if(!p){r.writeHead(204);return r.end()}   // 204 stops the browser from retrying
  r.writeHead(200,{'content-type':'text/event-stream','cache-control':'no-store','x-accel-buffering':'no'});r.write('retry: 1500\n\n');p.sse.add(r);clearTimeout(p.t);p.on=true;if(g&&p.seat!=null&&ph=='game')g.human.add(p.seat);all();
  r.on('close',()=>{p.sse.delete(r);if(p.sse.size||!people.includes(p))return;p.on=false;p.off=Date.now();p.t=setTimeout(()=>gone(p),GONE+50);all()});return}
 if(q.method=='POST'&&u.pathname=='/api'){if(!/^application\/json/.test(q.headers['content-type']||''))return json(r,{err:'bad'},415);let s='';q.on('data',d=>{s+=d;if(s.length>4000)q.destroy()});q.on('end',()=>{let b;try{b=JSON.parse(s)}catch{return json(r,{err:'bad'},400)}if(!b||typeof b!='object')return json(r,{err:'bad'},400);
  if(b.do=='join'){let n=clean(b.name);if(!n)return json(r,{err:'พิมพ์ชื่อก่อน'});if(people.length>=MAX)return json(r,{err:'ห้องเต็มแล้ว (7 คน)'});if(/^บอท/.test(n)||people.some(p=>p.n==n)||seats.some(s=>g&&s?.n==n))return json(r,{err:'ชื่อนี้มีคนใช้แล้ว ลองชื่ออื่น'});
   const p={id:crypto.randomUUID().slice(0,8),token:crypto.randomUUID(),n,on:false,off:Date.now(),sse:new Set(),seat:null,log:[]};people.push(p);p.t=setTimeout(()=>gone(p),GONE);all();return json(r,{t:p.token})}
  const p=people.find(p=>p.token===b.t);if(!p)return json(r,{err:'หลุดจากห้องแล้ว',out:1,v:VER});const f=Object.hasOwn(DO,b.do)&&DO[b.do];if(!f)return json(r,{err:'bad'},400);json(r,{err:f(p,b)||undefined})});return}
 r.writeHead(404);r.end()});
setInterval(()=>people.forEach(p=>{for(const r of p.sse)r.write(': \n\n')}),15e3);
srv.on('error',e=>{console.log(e.code=='EADDRINUSE'?`พอร์ต ${PORT} มีโปรแกรมอื่นใช้อยู่ (อาจเปิดห้องไว้แล้ว)`:e.message);process.exit(1)});
srv.listen(PORT,BIND,()=>{console.log('\n  เปิดห้องอัจฉริยะเดือดแล้ว\n');console.log('  คุณเปิด:     http://localhost:'+PORT);urls().forEach(u=>console.log('  ส่งให้เพื่อน: '+u));console.log('\n  ปิดหน้าต่างนี้ = ปิดห้อง  อย่าให้เครื่องพักหน้าจอระหว่างเล่น\n')});
