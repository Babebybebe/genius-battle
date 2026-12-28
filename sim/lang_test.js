// Every sentence the game can say must have English: plays bot games plus a random "person", and translates all texts. node sim/lang_test.js [seconds]
const fs=require('fs'),h=fs.readFileSync(__dirname+'/../เล่นกับบอท.html','utf8'),S_=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]),{D,Q}=JSON.parse(h.match(/<script id="data"[^>]*>([\s\S]*?)<\/script>/)[1]);
global.document={title:'',querySelector:()=>({}),querySelectorAll:()=>[],body:{childNodes:[]},documentElement:{}};global.MutationObserver=class{observe(){}takeRecords(){return[]}};global.localStorage={getItem:()=>null,setItem(){}};
const src=S_[0]+`\nconst {D,Q}=DATA_;let g=null;const TX={};Q.forEach(([t,l],i)=>l.forEach(c=>{const k=Object.keys(CN).find(k=>CN[k]==c[0]);TX[k]={t:c[3]}}));\n`+fs.readFileSync(__dirname+'/../lang.js','utf8')+`\n;LG='en';return {Game,tr,MISS,CH,ROLES,use:x=>g=x,EN}`;
const X=new Function('DATA_',src)({D,Q}),{Game,tr,MISS,CH,ROLES}=X,shuffle=a=>{for(let i=a.length;i>1;){const j=Math.random()*i--|0;[a[i],a[j]]=[a[j],a[i]]}return a},end=Date.now()+1e3*(process.argv[2]||20),say=new Map(),T=t=>{if(typeof t=='string'&&/[ก-๙]/.test(t)){t=t.replace(/ +/g,' ').trim();if(!say.has(t))say.set(t,tr(t))}},R=l=>l[Math.random()*l.length|0];
for(const[,l]of Q)for(const c of l)c.forEach(T);Object.values(JSON.parse(h.match(/const MORE=(\{.*\});/)[1])).flat().forEach(T);for(const d of D){[d.n,d.yr].forEach(T);for(const s of d.s){T(s.t);T(s.x.join(' '));T([].concat(s.w||[]).join(' · ')+(s.y?' '+s.y:''))}}
const ans=s=>{[s.title,s.help,s.ok,s.skip,s.no].forEach(T);if(s.opts)s.opts.forEach(o=>T(o[0]));
 if(s.t=='act')return Math.random()<.12?null:R(s.acts)||null;if(s.t=='player')return R(s.list);if(s.t=='opts')return s.multi?shuffle(s.opts.map(o=>o[1])).slice(0,s.multi):R(s.opts)[1];
 const n=s.min+(Math.random()*(Math.min(s.max,s.cards.length)-s.min+1)|0),l=shuffle([...s.cards]).slice(0,n);return l.length||!s.skip?l:null};
(async()=>{let games=0;while(Date.now()<end){const n=2+games%6,k=shuffle(Object.keys(CH)),roles=n>=4&&Math.random()<.8?shuffle([...ROLES[n]]):null;
 const g=X.use(new Game([...Array(n)].map((_,i)=>[k[2*i],k[2*i+1]]),{names:games%2?['โบ๊ท']:[],human:0,bot:R(['smart','rand']),roles,ask:async s=>ans(s),tick:async(t,m)=>{T(t);T(m.fx);T(m.lbl);m.own&&T(m.own.t)}}));
 await g.play(400);games++}
 const bad=[...say].filter(([,e])=>/[ก-๙]/.test(e.replaceAll('โบ๊ท','')));console.log(games,'games,',say.size,'texts,',bad.length,'without English');
 const seen=new Set();for(const[t]of bad){const k=t.replace(/\d+/g,'0');if(!seen.has(k)&&seen.size<40){seen.add(k);console.log(' ',t)}}
 if(process.argv[3])console.log(shuffle([...say].filter(([t,e])=>!/drew \d+ \(/i.test(e))).slice(0,+process.argv[3]).map(x=>x[1]).join('\n'));process.exitCode=bad.length?1:0})();
