// music and sound effects, all made in the browser (no files). SND.play(kind) | SND.of(text,meta) | SND.on = {m:music, v:speech, e:effects}
const SND=(()=>{
const on={m:true,v:true,e:true},LV={m:.5,e:.6};
try{const all=localStorage.snd!='0';for(const k in on)on[k]=localStorage['snd_'+k]!=null?localStorage['snd_'+k]!='0':all}catch{}
let cx=null,mg=null,eg=null,src=null,song=null,busy=false,last={};
const hz=n=>440*2**((n-69)/12);
let noiseB=null;
const noise=()=>{let b=noiseB;if(!b){b=new AudioBuffer({numberOfChannels:1,length:88200,sampleRate:44100});const d=b.getChannelData(0);let s=7;for(let i=0;i<d.length;i++){s=(s*16807)%2147483647;d[i]=s/1073741823.5-1}noiseB=b}return b};
// one tone: wave, pitch from f to g, length, loudness, attack
function tone(c,out,t,w,f,g,len,vol,at=.004){const o=c.createOscillator(),a=c.createGain();o.type=w;o.frequency.setValueAtTime(f,t);if(g!=f)o.frequency.exponentialRampToValueAtTime(g,t+len);a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(vol,t+at);a.gain.exponentialRampToValueAtTime(.0004,t+len);o.connect(a).connect(out);o.start(t);o.stop(t+len+.02)}
// one burst of air: filter type, frequency from f to g
function air(c,out,t,ft,f,g,q,len,vol,at=.003){const n=c.createBufferSource(),b=c.createBiquadFilter(),a=c.createGain();n.buffer=noise();b.type=ft;b.Q.value=q;b.frequency.setValueAtTime(f,t);b.frequency.exponentialRampToValueAtTime(g,t+len);a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(vol,t+at);a.gain.exponentialRampToValueAtTime(.0004,t+len);n.connect(b).connect(a).connect(out);n.start(t,(f*7%100)/100);n.stop(t+len+.02)}
const bell=(c,o,t,n,v,len=.9)=>{tone(c,o,t,'sine',hz(n),hz(n),len,v);tone(c,o,t,'sine',hz(n)*2.76,hz(n)*2.76,len*.4,v*.35)};
const FX={
 click:(c,o,t)=>{tone(c,o,t,'triangle',900,620,.05,.16)},
 card:(c,o,t)=>{air(c,o,t,'bandpass',2600,900,.8,.09,.5);tone(c,o,t+.02,'sine',190,90,.09,.4)},
 draw:(c,o,t,n=1)=>{for(let i=0;i<Math.min(n,5);i++)air(c,o,t+i*.085,'bandpass',1500+i*180,4200,1.1,.1,.42,.03)},
 atk:(c,o,t)=>{air(c,o,t,'bandpass',700,4800,1.4,.2,.75,.1);tone(c,o,t+.17,'sawtooth',220,70,.16,.24);air(c,o,t+.17,'lowpass',2600,300,.7,.14,.6)},
 block:(c,o,t)=>{for(const[f,v]of[[1180,.22],[1765,.15],[2630,.1]])tone(c,o,t,'triangle',f,f*.995,.42,v);air(c,o,t,'highpass',3000,5000,.7,.05,.35)},
 hurt:(c,o,t,n=1)=>{tone(c,o,t,'sine',170,44,.3+.1*Math.min(n,3),.85);air(c,o,t,'lowpass',1700,180,.8,.2,.8);tone(c,o,t+.02,'sawtooth',330,120,.18,.13)},
 dead:(c,o,t)=>{tone(c,o,t,'sine',120,30,1,.9);air(c,o,t,'lowpass',1200,90,.7,.8,.6);[62,58,53,50].forEach((n,i)=>tone(c,o,t+.12+i*.17,'triangle',hz(n),hz(n)*.985,.5,.24))},
 heal:(c,o,t)=>[72,76,79,84].forEach((n,i)=>bell(c,o,t+i*.075,n,.2,.6)),
 equip:(c,o,t)=>{air(c,o,t,'bandpass',3400,2200,5,.05,.8);tone(c,o,t,'square',420,300,.05,.12);air(c,o,t+.13,'bandpass',2100,1300,4,.08,1);tone(c,o,t+.13,'triangle',620,590,.25,.25)},
 trick:(c,o,t)=>{air(c,o,t,'bandpass',900,5200,3,.34,.4,.16);[74,81,86].forEach((n,i)=>bell(c,o,t+.05+i*.06,n,.11,.5))},
 skill:(c,o,t)=>[69,74,78,81].forEach((n,i)=>{tone(c,o,t+i*.055,'triangle',hz(n),hz(n),.34,.2);tone(c,o,t+i*.055,'sine',hz(n+12),hz(n+12),.26,.08)}),
 negate:(c,o,t)=>{tone(c,o,t,'square',311,293,.13,.17);tone(c,o,t+.15,'square',208,185,.26,.19)},
 steal:(c,o,t)=>{air(c,o,t,'bandpass',3800,700,1.6,.16,.6,.05);tone(c,o,t+.09,'triangle',880,440,.13,.2)},
 rip:(c,o,t)=>{for(let i=0;i<4;i++)air(c,o,t+i*.035,'highpass',1800+i*500,3200,.8,.05,.5)},
 good:(c,o,t)=>{bell(c,o,t,76,.2,.4);bell(c,o,t+.1,83,.22,.6)},
 fail:(c,o,t)=>{tone(c,o,t,'triangle',330,300,.15,.28);tone(c,o,t+.15,'triangle',247,215,.26,.28)},
 boom:(c,o,t)=>{air(c,o,t,'lowpass',3200,70,.7,1.1,1.1);tone(c,o,t,'sine',95,26,.9,.95);air(c,o,t+.03,'bandpass',900,200,.8,.4,.5)},
 turn:(c,o,t)=>{bell(c,o,t,79,.24,.9);bell(c,o,t+.14,86,.22,1.1)},
 win:(c,o,t)=>{[[0,67],[.13,72],[.26,76],[.39,79],[.65,76],[.78,84]].forEach(([d,n])=>{tone(c,o,t+d,'sawtooth',hz(n),hz(n),d>.7?1.1:.24,.11,.012);tone(c,o,t+d,'triangle',hz(n),hz(n),d>.7?1.3:.3,.2,.01)});[60,64,67].forEach(n=>tone(c,o,t+.78,'triangle',hz(n),hz(n),1.3,.12,.02))},
 lose:(c,o,t)=>[[0,67],[.24,63],[.48,60],[.8,55]].forEach(([d,n])=>{tone(c,o,t+d,'triangle',hz(n),hz(n)*.985,d>.7?1.2:.4,.27,.015);tone(c,o,t+d,'sine',hz(n-12),hz(n-12),d>.7?1.2:.4,.18,.015)})};
// which effect belongs to a line of the game
function of(t,m){const k=m.card?.k,kd=k&&TX[k]?.kind;
 if(m.turn)return m.a===0?['turn']:null;
 if(m.dead!=null)return['dead'];if(m.hit!=null)return['hurt',m.n||1];
 let q=/ จั่ว (\d+)/.exec(t);if(q&&m.soft)return['draw',+q[1]];
 if(m.soft)return/ทิ้งไพ่/.test(t)?['card']:null;
 if(/คัดค้าน/.test(t)&&k)return['negate'];
 if(m.kit){if(m.kit=='bomb')return m.miss?['good']:['boom'];if(m.miss===2)return['card'];if(m.kit=='flask')return['block'];return[m.miss?'fail':'good']}
 if(m.atk||/ สู้$| ดันต่อ/.test(t))return['atk'];if(/ กัน$|กันได้|ลง .* แทน|มีภูมิอยู่/.test(t))return['block'];
 if(/ฟื้น|แรงบันดาลใจ/.test(t))return['heal'];if(m.lbl=='ติดตั้งเครื่องมือ')return['equip'];
 if(m.lbl=='ขโมยไพ่')return['steal'];if(m.lbl=='ทำลายไพ่')return['rip'];
 if(skillIn(t,m.a))return['skill'];if(kd&&/กลยุทธ์/.test(kd))return['trick'];return k||m.cards?['card']:null}
// the song: 24 bars at 92 beats a minute in D minor, a clock ticks through it. Made once, then looped
const BPM=92,BEAT=60/BPM,BARS=24,LEN=BARS*4*BEAT;
const CH={Dm:[50,57,62,65],Bb:[46,58,62,65],F:[41,57,60,65],C:[48,55,60,64],Gm:[43,58,62,67],A:[45,57,61,64],Am:[45,57,60,64]};
const PROG='Dm Bb F C Dm Gm A A Bb C Am Dm Gm C F A Dm F Gm Bb Dm C A A'.split(' ');
// melody: bar, beat, note, beats
const MEL=[[4,0,74,1.5],[4,1.5,77,.5],[4,2,76,1],[4,3,74,1],[5,0,70,2],[5,2,74,1],[5,3,72,1],[6,0,73,3],[7,1,69,1],[7,2,73,1],[7,3,76,1],[8,0,77,1.5],[8,1.5,74,.5],[8,2,70,2],[9,0,76,1.5],[9,1.5,72,.5],[9,2,67,2],[10,0,72,1],[10,1,76,1],[10,2,69,2],[11,0,74,3],[12,0,79,1.5],[12,1.5,77,.5],[12,2,74,2],[13,0,76,1],[13,1,79,1],[13,2,72,2],[14,0,77,1],[14,1,76,1],[14,2,72,2],[15,0,73,3],[18,0,74,1],[18,1,79,1],[18,2,77,2],[19,0,74,1],[19,1,77,1],[19,2,70,2],[20,0,69,1],[20,1,74,1],[20,2,77,2],[21,0,76,1.5],[21,1.5,74,.5],[21,2,72,2],[22,0,73,2],[22,2,69,2]];
// one bar only, starting at time 0 of its own context: a graph with the whole song is ten times slower to make
function score(c,out,only){const dry=c.createGain(),wet=c.createDelay(1),fb=c.createGain(),wg=c.createGain(),lp=c.createBiquadFilter();wet.delayTime.value=BEAT*.75;fb.gain.value=.32;wg.gain.value=.25;lp.type='lowpass';lp.frequency.value=2200;dry.connect(out);dry.connect(wet);wet.connect(lp).connect(fb).connect(wet);lp.connect(wg).connect(out);
 {const b=only,n=PROG[b],[r,...u]=CH[n],t=0,full=b>=8&&b<22;
  for(const x of u)for(const d of[-4,4]){const o=c.createOscillator(),a=c.createGain(),f=c.createBiquadFilter();o.type='sawtooth';o.frequency.value=hz(x);o.detune.value=d;f.type='lowpass';f.frequency.value=full?900:620;a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(.035,t+.7);a.gain.setValueAtTime(.035,t+4*BEAT-.3);a.gain.linearRampToValueAtTime(0,t+4*BEAT+.4);o.connect(f).connect(a).connect(out);o.start(t);o.stop(t+4*BEAT+.45)}
  for(const[d,l,v]of full?[[0,1.4,.3],[1.5,.5,.2],[2,1.4,.26],[3.5,.5,.18]]:[[0,2.4,.28],[2.5,1.2,.18]])tone(c,out,t+d*BEAT,'triangle',hz(r),hz(r),l*BEAT,v,.012);
  const pat=b%2?[0,1,2,1,2,1,0,1]:[0,1,2,1,0,2,1,2];pat.forEach((i,k)=>{if(b<2&&k%2)return;const p=t+k*BEAT/2,x=u[i%3]+(b%4==3&&k>5?12:0);tone(c,dry,p,'triangle',hz(x),hz(x),.42,k%4?.085:.12);tone(c,dry,p,'square',hz(x),hz(x),.1,.018)});
  for(let k=0;k<4;k++)air(c,out,t+k*BEAT,'bandpass',k%2?2600:3400,k%2?2500:3300,9,.035,k%2?.34:.5);
  if(full)for(const[d,v]of[[0,.34],[2.5,.22]])tone(c,out,t+d*BEAT,'sine',115,46,.2,v);
  if(full)for(const d of[1,3])air(c,out,t+d*BEAT,'bandpass',1500,900,.8,.1,.12)}
 for(const[b,d,n,l]of MEL){if(b!=only)continue;const t=d*BEAT;tone(c,dry,t,'sine',hz(n),hz(n),l*BEAT+.5,.17,.02);tone(c,dry,t,'triangle',hz(n),hz(n),l*BEAT+.25,.07,.015);tone(c,dry,t,'sine',hz(n)*3,hz(n)*3,.16,.022)}}
async function render(rate=32000){const n=Math.round(LEN*rate),r=new AudioBuffer({numberOfChannels:1,length:n,sampleRate:rate}),x=r.getChannelData(0);for(let b=0;b<BARS;b++){const o=new OfflineAudioContext(1,Math.ceil((4*BEAT+3)*rate),rate);score(o,o.destination,b);const d=(await o.startRendering()).getChannelData(0),at=Math.round(b*4*BEAT*rate);for(let i=0;i<d.length;i++)x[(at+i)%n]+=d[i]}return r}
const level=()=>{if(cx&&mg)mg.gain.setTargetAtTime(on.m?LV.m*(busy?.4:1):0,cx.currentTime,busy?.06:.35)};
async function music(){if(!cx||!on.m||src||song==1)return;if(!song){song=1;try{song=await render()}catch{song=null;return}}if(!on.m||src)return;src=cx.createBufferSource();src.buffer=song;src.loop=true;src.connect(mg);src.start();level()}
function stop(){if(src){try{src.stop(cx.currentTime+.25)}catch{}src=null}}
// browsers only allow sound after a touch or a key
function wake(){if(!on.m&&!on.e)return;try{if(!cx){cx=new(window.AudioContext||webkitAudioContext)();mg=cx.createGain();mg.gain.value=0;mg.connect(cx.destination);eg=cx.createGain();eg.gain.value=LV.e;const l=cx.createDynamicsCompressor();l.threshold.value=-10;l.ratio.value=8;l.attack.value=.002;l.release.value=.12;eg.connect(l).connect(cx.destination)}
 if(cx.state=='suspended'&&!document.hidden)cx.resume();music()}catch{}}
function play(k,n){if(!on.e||!cx||cx.state!='running'||document.hidden||!FX[k])return;const now=cx.currentTime;if(now-(last[k]??-9)<.07)return;last[k]=now;API.n[k]=(API.n[k]||0)+1;FX[k](cx,eg,now+.005,n)}
function set(k,v){on[k]=v;try{localStorage['snd_'+k]=v?'1':'0'}catch{}if(k=='m'){level();v?wake():stop()}else if(v)wake()}
addEventListener('pointerdown',wake,true);addEventListener('keydown',wake,true);
document.addEventListener('visibilitychange',()=>{if(cx)document.hidden?cx.suspend():cx.resume()});
const API={on,of,play,set,n:{},FX,render,LEN,LV,duck:b=>{if(b!=busy){busy=b;level()}},line:(t,m)=>{const q=of(t,m);if(q)play(...q)},state:()=>({cx:cx?.state,music:!!src,gain:mg?.gain.value})};return API})();
