// the end of the user's game of 28 Dec 16:23: the helper hurt both rebels, then took one card from the leader. Whom does the leader go for?
const {Game}=require('../play_engine.js'),g=new Game([['curie','archimedes'],['halley','tesla'],['euclid','mendel'],['kepler','wright'],['alhazen','dalton']],{bot:'smart',roles:['loyal','rebel','rebel','lord','spy']}),p=g.p,S=(a,b,w)=>g.seen(p[a],p[b],w),show=t=>console.log(t,'ev',g.ev.map(x=>x.toFixed(1)).join(' '),'| leader wants helper',g.hate(p[3],p[0]).toFixed(2),'spy',g.hate(p[3],p[4]).toFixed(2));
S(0,2);S(0,2,.7);S(0,2);S(0,1);for(const i of[1,2,4])S(0,i,.7);S(0,3,.7);S(0,2,.7);show('after turn 3');
S(1,3,.7);S(1,3,.7);S(1,2);S(2,3,.7);S(2,3,.7);S(2,3);S(2,3);show('after turn 5');
for(const i of[2,1]){p[i].alive=false;g.thank?.(p[i],p[3])}show('rebels gone');
S(4,0,.7);S(4,0);S(0,4);S(0,4,.7);S(0,4);S(0,4);show('before the steal');S(0,3,.7);show('after the steal');
