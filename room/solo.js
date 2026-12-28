// The game against bots on this computer only. Same page as เล่นกับบอท.html, but every game is also written to room/logs without pressing anything.
// node room/solo.js [port]. Opens the browser by itself (not with SOLO_QUIET=1).
const http=require('http'),fs=require('fs'),path=require('path'),{spawn}=require('child_process'),PORT=+process.argv[2]||8090,U='http://localhost:'+PORT;
const LOGS=process.env.ROOM_LOGS||path.join(__dirname,'logs'),PAGE=path.join(__dirname,'..','เล่นกับบอท.html'),open=()=>{if(!process.env.SOLO_QUIET)spawn('cmd',['/c','start','',U],{stdio:'ignore',windowsHide:true})};
const srv=http.createServer((q,r)=>{const end=(c,t='')=>{r.writeHead(c,{'content-type':'text/plain; charset=utf-8'});r.end(t)};
 if(![`localhost:${PORT}`,`127.0.0.1:${PORT}`].includes(q.headers.host))return end(403);   // only this computer's own pages
 if(q.method=='GET'&&q.url=='/'){r.writeHead(200,{'content-type':'text/html; charset=utf-8','cache-control':'no-store'});return fs.createReadStream(PAGE).on('error',()=>r.end()).pipe(r)}
 if(q.method=='GET'&&q.url.startsWith('/latest.js')){r.writeHead(200,{'content-type':'text/javascript; charset=utf-8','cache-control':'no-store'});return fs.createReadStream(path.join(__dirname,'..','latest.js')).on('error',()=>r.end()).pipe(r)}
 if(q.method=='POST'&&/^\/log\/\d{10,16}$/.test(q.url)){if(q.headers.origin!=='http://'+q.headers.host)return end(403);const b=[];let n=0;q.on('data',d=>{n+=d.length;if(n>4e6)return q.destroy();b.push(d)});
  return q.on('end',()=>{const t=Buffer.concat(b).toString();if(!t.startsWith('{"at":'))return end(400);const f=path.join(LOGS,`solo-${q.url.slice(5)}.jsonl`);
   try{fs.mkdirSync(LOGS,{recursive:true});if(fs.existsSync(f)&&fs.statSync(f).size>Buffer.byteLength(t)+1)return end(200,'old');fs.writeFileSync(f+'.tmp',t+'\n');fs.renameSync(f+'.tmp',f);end(200,'ok')}catch(x){console.log('log: '+x.message);end(500)}})}
 end(404)});
srv.on('error',e=>{if(e.code!='EADDRINUSE'){console.log(e.message);process.exit(1)}console.log('เปิดเกมไว้อยู่แล้ว');open();setTimeout(()=>process.exit(0),1500)});
srv.listen(PORT,'127.0.0.1',()=>{console.log(`\n  เล่นกับบอท: ${U}\n  เก็บ log ทุกเกมให้เองที่ room\\logs\n\n  ปิดหน้าต่างนี้ = หยุดเก็บ log\n`);open()});
