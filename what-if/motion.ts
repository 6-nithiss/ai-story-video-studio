import {basePose, type Pose} from '../engine';

// Poses are deterministic functions of the spoken shot's local time.
// Each verb gets its own body mechanics. No generic perpetual hand-waving.
type Shot={action?:string;theme:string;index:number;start:number;end:number;text:string};
const clip=(n:number)=>Math.max(0,Math.min(1,n));
const ease=(n:number)=>{const v=clip(n);return v*v*(3-2*v);};
const lerp=(a:number,b:number,t:number)=>a+(b-a)*ease(t);
const section=(p:number,a:number,b:number)=>ease((p-a)/Math.max(.001,b-a));

export function motionPose(s:Shot,f:number):Pose {
 const t=Math.max(0,(f-s.start)/30);
 const len=Math.max(.1,(s.end-s.start)/30);
 const u=clip(t/len);
 const mode=s.action||s.theme;
 const step=Math.sin(t*11);
 const blink=(f-s.start)%97===4?1:0;
 const neutral:Pose={...basePose,x:470,y:835,scale:1.88,blink,
   armL:{a:9,b:-10},armR:{a:9,b:-10},legL:{a:5,b:0},legR:{a:-5,b:0},
   expr:'neutral',headTilt:0,look:0,glint:0,glintColor:'#AEDDF7'};
 const set=(v:Partial<Pose>):Pose=>({...neutral,...v});
 // The phrase position (u) structures gestures into anticipation -> action -> hold.
 switch(mode){
  case 'running': case 'speed': return set({
   x:lerp(280,1030,section(u,.02,.95)),y:835-21*Math.abs(step),
   expr:'cool',yaw:.8,tilt:16+2*Math.sin(t*4),headTilt:-8,
   armL:{a:15+step*72,b:-35},armR:{a:15-step*72,b:-35},
   legL:{a:step*63,b:step>0?32:-12},legR:{a:-step*63,b:step<0?32:-12},
   sway:Math.sin(t*11)*12
  });
  case 'walking':return set({
   x:lerp(335,850,section(u,.1,.9)),y:835-8*Math.abs(Math.sin(t*6)),
   yaw:.65,expr:'cool',tilt:4,headTilt:-3,
   armL:{a:Math.sin(t*6)*26,b:-14},armR:{a:-Math.sin(t*6)*26,b:-14},
   legL:{a:Math.sin(t*6)*28,b:8},legR:{a:-Math.sin(t*6)*28,b:8}
  });
  case 'jumping': return set({
   x:lerp(420,720,u),y:835-155*Math.sin(Math.PI*section(u,.06,.89)),
   expr:'shock',tilt:lerp(-9,12,u),squash:u<.12?.25:u>.85?.28:-.14,
   armL:{a:135,b:-20},armR:{a:135,b:-20},
   legL:{a:30,b:35},legR:{a:-22,b:48}
  });
  case 'falling': return set({
   x:lerp(460,720,u),y:lerp(590,835,section(u,.05,.9)),
   expr:'oops',spin:lerp(-12,45,section(u,.2,.94)),squash:u>.9?.33:0,
   armL:{a:115,b:-38},armR:{a:150,b:-30},
   legL:{a:38,b:40},legR:{a:-32,b:30}
  });
  case 'dodging': return set({
   x:lerp(470,270,section(u,.15,.75)),y:835-52*Math.sin(Math.PI*u),
   expr:'shock',tilt:lerp(0,-30,section(u,.12,.52)),yaw:-.6,
   armL:{a:145,b:40},armR:{a:85,b:-50},
   legL:{a:-35,b:35},legR:{a:38,b:15}
  });
  case 'window': case 'looking': return set({
   x:lerp(385,660,section(u,.03,.58)),yaw:lerp(0,.95,section(u,.18,.64)),
   expr:'worried',look:1,headTilt:lerp(-8,7,section(u,.38,.82)),
   armL:{a:20,b:-20},
   armR:{a:lerp(12,119,section(u,.4,.76)),b:-25},
   handR:'point',legL:{a:lerp(16,0,section(u,.35,.6)),b:0},
   legR:{a:lerp(-18,0,section(u,.35,.6)),b:0}
  });
  case 'coffee':case 'reaching':case 'touching': return set({
   x:lerp(445,625,section(u,.03,.6)),yaw:.72,expr:u<.4?'worried':'shock',
   headTilt:lerp(0,-12,section(u,.2,.7)),look:1,
   armR:{a:lerp(18,113,section(u,.25,.74)),b:-12},
   armL:{a:lerp(5,70,section(u,.46,.85)),b:-35},
   handR:u>.65?'point':'open'
  });
  case 'time':case 'question':case 'pointing': return set({
   x:470,y:835,expr:u<.55?'shock':'worried',yaw:lerp(0,.55,section(u,.15,.6)),
   look:1,headTilt:lerp(-8,6,section(u,.5,.9)),
   armR:{a:lerp(8,126,section(u,.12,.45)),b:-22},
   armL:{a:lerp(6,mode==='question'?103:30,section(u,.5,.75)),b:-37},
   handR:'point',handL:mode==='question'?'open':'point'
  });
  case 'thinking':case 'brain':case 'memory':return set({
   x:505,y:835,expr:u>.72?'happy':'smug',look:lerp(-1,1,section(u,.17,.74)),
   headTilt:lerp(-14,9,section(u,.56,.81)),tilt:lerp(7,-8,section(u,.65,.87)),
   armL:{a:lerp(145,115,section(u,.65,.85)),b:-48},
   armR:{a:lerp(145,132,section(u,.67,.84)),b:-50},
   glint:u>.74?.7:0
  });
  case 'sleep':return set({
   x:500,y:842+5*Math.sin(t*.7),expr:'tired',blink:1,
   tilt:16+2*Math.sin(t*.65),headTilt:18,look:0,
   armL:{a:6,b:12},armR:{a:8,b:15},
   legL:{a:19,b:-8},legR:{a:-22,b:8}
  });
  case 'city':case 'shocked':case 'dark': return set({
   x:lerp(550,400,section(u,.18,.72)),y:835+18*Math.sin(Math.PI*u),
   expr:'shock',tilt:lerp(0,-16,section(u,.12,.63)),headTilt:-15,
   armL:{a:lerp(9,150,section(u,.16,.46)),b:-20},
   armR:{a:lerp(9,138,section(u,.22,.52)),b:-30},
   legL:{a:-14,b:15},legR:{a:20,b:13}
  });
  case 'earth':case 'space':case 'planet':case 'gravity':case 'floating':return set({
   x:485+60*Math.sin(t*.65),y:760-55*Math.sin(t*.73),
   expr:'shock',spin:9*Math.sin(t*.37),headTilt:6,
   armL:{a:115,b:-10},armR:{a:124,b:-8},
   legL:{a:17+8*Math.sin(t*.6),b:21},
   legR:{a:-18-8*Math.sin(t*.6),b:19}
  });
  case 'ice':case 'shivering':return set({
   x:480+3*Math.sin(t*22),y:847+4*Math.sin(t*20),
   expr:'worried',headTilt:-10,tilt:3*Math.sin(t*16),
   armL:{a:70,b:70},armR:{a:70,b:80},
   legL:{a:18,b:16},legR:{a:-18,b:14}
  });
  case 'water':case 'ocean':return set({
   x:lerp(480,385,section(u,.18,.55)),y:835-60*Math.sin(Math.PI*u),
   expr:'shock',tilt:-15,headTilt:-14,
   armL:{a:126,b:35},armR:{a:158,b:25},
   legL:{a:24,b:30},legR:{a:-29,b:28}
  });
  case 'energy':return set({
   x:490,y:835-100*section(u,.35,.7),expr:'shock',
   tilt:lerp(18,-12,section(u,.35,.7)),headTilt:-12,
   armL:{a:lerp(70,157,section(u,.38,.7)),b:-26},
   armR:{a:lerp(65,151,section(u,.38,.7)),b:-24},
   legL:{a:25,b:32},legR:{a:-25,b:30}
  });
  case 'money':return set({
   x:lerp(440,615,section(u,.09,.64)),expr:u>.5?'happy':'smug',
   yaw:.5,headTilt:lerp(-8,8,u),look:1,
   armR:{a:lerp(25,120,section(u,.2,.65)),b:-39},
   armL:{a:lerp(18,96,section(u,.42,.75)),b:-37},
   glint:u>.66?.5:0
  });
  case 'plant':return set({
   x:510,y:870,expr:'happy',tilt:18,headTilt:8,
   armL:{a:28,b:35},armR:{a:48,b:25},
   legL:{a:45,b:40},legR:{a:-27,b:32}
  });
  case 'air':return set({
   x:495,y:835-5*Math.sin(t*.9),expr:'worried',
   headTilt:-8,armL:{a:lerp(9,75,section(u,.3,.65)),b:34},
   armR:{a:lerp(9,75,section(u,.35,.73)),b:32},
   legL:{a:7,b:0},legR:{a:-7,b:0}
  });
  default: return set({
   x:lerp(440,510,section(u,.12,.7)),expr:u>.6?'worried':'neutral',
   yaw:lerp(0,.6,section(u,.13,.68)),look:1,
   armL:{a:18,b:-20},armR:{a:lerp(18,116,section(u,.45,.8)),b:-28},
   handR:'point',headTilt:lerp(-5,7,section(u,.5,.88))
  });
 }
}
