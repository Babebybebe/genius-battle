// asking a friend for help when out of lives. node sim/beg_test.js
const {Game}=require('../play_engine.js'),A=require('assert');
const H=i=>({k:'H',s:'phy',i:900+i}),P=[['newton','hooke'],['nobel','dalton'],['watt','galileo'],['mendel','kepler'],['wright','fibonacci']];
(async()=>{let n=0;const run=async(roles,ev,pick,hands,o={})=>{const asks=[],said=[],g=new Game(P,{bot:'smart',human:0,roles,rnd:()=>.5,tick:t=>{said.push(t.replace(/ +/g,' ').trim())},ask:async s=>{asks.push(s);return s.t=='player'?s.list.find(p=>p.i==pick)??null:null},...o});
  for(const p of g.p)p.hand=[];for(const i of hands)g.p[i].hand=[H(i),H(i+10)];g.ev=ev;const p=g.p[0];p.life=0;const ok=await g.rescue(p);return{g,ok,asks,said}};
 const R=['loyal','lord','rebel','rebel','spy'];let r;
 r=await run(R,[-.4,0,0,0,0],1,[1]);A.ok(r.ok&&r.g.p[0].life==1);A.equal(r.asks[0].title,'คุณชีวิตหมด ขอให้ใครช่วยไหม');A.equal(r.asks[0].list.length,4);n++;   // a leaning friend helps when asked
 r=await run(R,[-.4,0,0,0,0],null,[1]);A.ok(!r.ok);n++;                                             // and does not without being asked
 r=await run(R,[2,0,0,0,0],1,[1]);A.ok(!r.ok&&r.said.at(-1).endsWith('ไม่ได้ช่วย'));n++;                 // an enemy still refuses, and says so
 r=await run(R,[-.4,0,0,0,0],1,[]);A.ok(!r.ok);n++;                                                  // nothing in hand
 r=await run(R,[-3,0,0,0,0],3,[1,3]);A.ok(r.ok&&r.said.at(-1).startsWith('บอท 1'));n++;                 // the asked one refuses, a sure friend still helps
 r=await run(['lord','rebel','loyal','rebel','spy'],[0,0,0,0,0],1,[1]);A.ok(!r.ok);n++;                 // a rebel never saves the leader
 r=await run(null,[0,0,0,0,0],1,[1]);A.ok(!r.asks.length);n++;                                       // free for all: nobody to ask
 {const asks=[],g=new Game(P,{bot:'smart',human:new Set([0,2]),roles:R,ask:async(s,p)=>{asks.push([p.i,s]);return s.t=='player'?g.p[2]:s.opts?.find(o=>o[1]===true)?.[1]??false}});for(const p of g.p)p.hand=[];g.p[2].hand=[H(2)];g.p[0].life=0;A.ok(await g.rescue(g.p[0]));A.equal(asks[1][0],2);A.ok(asks[1][1].title.includes('ขอให้คุณช่วย'));n++}   // two people in the office room
 console.log('beg tests passed:',n)})().catch(e=>{console.error(e);process.exitCode=1});
