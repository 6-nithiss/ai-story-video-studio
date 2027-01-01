import React from 'react';
import {AbsoluteFill,Audio,staticFile,useCurrentFrame} from 'remotion';
import {Hero,LOOKS,basePose,KitDefs,type Expr} from '../engine';
import episode from './auto.json';
import {motionPose} from './motion';

type Scene={index:number;text:string;theme:string;action?:string;start:number;end:number};
const scenes=episode.scenes as Scene[];
const total=episode.total;
const styles:Record<string,[string,string]>={
 sun:['THE SUN','#FFD06E'],planet:['EARTH','#76CFB7'],gravity:['GRAVITY','#8ACFFF'],
 space:['SPACE','#B0ADFF'],brain:['INTELLIGENCE','#F8B1AD'],
 time:['TIME','#A8C9FF'],speed:['REACTION','#FF9A67'],
 memory:['MEMORY','#C2A8FC'],sleep:['DREAMS','#B9D2FF'],
 ice:['FREEZING','#A8E9FF'],ocean:['OCEAN','#69DDE9'],
 city:['HUMANITY','#FFD28C'],energy:['ENERGY','#FFDE6E'],
 plant:['LIFE','#B6E189'],money:['MONEY','#BFE688'],
 air:['ATMOSPHERE','#9CE6D3'],question:['WHAT IF?','#FFD18B']
};
const clamp=(x:number)=>Math.max(0,Math.min(1,x));
const stars=Array.from({length:60},(_,i)=>({x:(i*227+17)%1920,y:(i*137+43)%830,r:i%3+1}));
function wrap(sentence:string){
 const lines:string[]=[];let line='';
 for(const word of sentence.split(/\s+/)){
  if(line && (line+' '+word).length>56){lines.push(line);line=word;}
  else line+=(line?' ':'')+word;
 }
 if(line)lines.push(line);
 return lines.slice(0,3);
}
function Symbol({s,t,color}:{s:string;t:number;color:string}){
 const dash=<circle r="250" stroke={color} strokeWidth="5" strokeDasharray="10 20" fill="none" opacity=".5"/>;
 if(s==='sun')return <g><circle r="158" fill="#FFD06F"/><circle r={206+Math.sin(t)*8} fill="none" stroke="#FFE2A3" strokeWidth="20" opacity=".22"/>{dash}</g>;
 if(s==='planet'||s==='gravity')return <g><circle r="160" fill="#347EB0"/><path d="M -90 -90 Q 45 -175 100 -75 L 40 10 L -90 75 L -130 5Z" fill="#57B58D"/>{s==='gravity'&&<><ellipse rx="290" ry="105" fill="none" stroke={color} strokeWidth="8"/><circle cx={Math.cos(t)*260} cy={Math.sin(t)*95} r="25" fill="#E8DCCA"/></>}</g>;
 if(s==='space')return <g><ellipse rx="300" ry="120" fill="none" stroke="#B89FFF" strokeWidth="25" transform="rotate(-25)"/><circle r="138" fill="#080817"/><circle r="120" fill="#00010C"/></g>;
 if(s==='brain')return <g><path d="M -40 -170 C -180 -230 -245 -55 -175 10 C -240 160 -70 225 0 145 C 140 225 252 90 168 8 C 215 -145 50 -245 -40 -170Z" fill="#D898AB" stroke="#FFE3E9" strokeWidth="14"/>{[0,1,2,3].map(i=><path key={i} d="M -110 -110 Q 10 -190 90 -90 Q -25 5 60 105" transform={'rotate('+(i*90)+')'} fill="none" stroke="#A45C8D" strokeWidth="6"/>)}</g>;
 if(s==='time')return <g><circle r="220" stroke={color} strokeWidth="19" fill="#253049"/>{Array.from({length:12},(_,i)=><circle key={i} cx={Math.sin(i*Math.PI/6)*185} cy={-Math.cos(i*Math.PI/6)*185} r="7" fill="#F8F1ED"/>)}<path d="M 0 -145 L 0 0 L 95 55" stroke="#FAFAFF" strokeWidth="15" fill="none"/><path d={'M 0 0 L '+(Math.sin(t)*172)+' '+(-Math.cos(t)*172)} stroke={color} strokeWidth="9"/></g>;
 if(s==='speed'||s==='energy')return <g><path d="M 65 -245 L -110 5 L 12 5 L -70 236 L 175 -65 L 28 -65 L 104 -245Z" fill="#FFE28B" stroke="#FFF3C1" strokeWidth="7"/>{s==='speed'&&[0,1,2,3].map(i=><path key={i} d={'M -320 '+(-120+i*90)+' L -150 '+(-120+i*90)} stroke={color} strokeWidth="13" opacity=".6"/>)}</g>;
 if(s==='ice')return <g><path d="M 0 -230 L 62 -75 L 202 -145 L 140 0 L 220 112 L 62 96 L 0 237 L -60 96 L -225 110 L -140 0 L -202 -145 L -62 -75Z" fill="#B6EAF9" stroke="#F4FFFF" strokeWidth="12"/></g>;
 if(s==='ocean')return <g>{[0,1,2,3,4].map(i=><path key={i} d={'M -340 '+(-160+i*80)+' Q -260 '+(-210+i*80+Math.sin(t+i)*20)+' -180 '+(-160+i*80)+' T 20 '+(-160+i*80)+' T 220 '+(-160+i*80)+' T 420 '+(-160+i*80)} stroke={color} fill="none" strokeWidth="18" opacity={1-i*.12}/>)}</g>;
 if(s==='sleep')return <g><path d="M 80 -235 A 230 230 0 1 0 100 215 A 175 175 0 1 1 80 -235Z" fill="#FFE4A6"/><text x="135" y="-130" fontSize="80" fill={color}>Z</text></g>;
 if(s==='city')return <g>{Array.from({length:9},(_,i)=><g key={i}><rect x={-285+i*65} y={-100-(i*45)%130} width="59" height={310+(i*45)%130} fill={i%2?'#51455F':'#35425E'}/><rect x={-262+i*65} y="-35" width="13" height="27" fill="#FBD89A"/></g>)}</g>;
 if(s==='memory')return <g>{[-1,0,1].map(i=><g key={i} transform={'translate('+(i*160)+' 0)'}><rect x="-65" y="-145" width="130" height="260" rx="12" fill="#5C5270" stroke={color} strokeWidth="8"/><path d="M -35 18 L 0 -25 L 37 20" stroke="#F5F1FC" strokeWidth="10" fill="none"/></g>)}</g>;
 if(s==='plant')return <g><path d="M 0 220 Q -10 -30 0 -185" stroke="#B5E888" fill="none" strokeWidth="18"/><path d="M 0 70 Q -190 -10 -180 -140 Q -20 -150 0 70 M 0 -50 Q 88 -220 200 -160 Q 155 -45 0 -50" fill="#79C784" stroke="#D9F7AC" strokeWidth="9"/></g>;
 if(s==='money')return <g><rect x="-240" y="-154" width="480" height="305" rx="26" fill="#56926F" stroke="#BCEBA1" strokeWidth="20"/><text y="80" textAnchor="middle" fill="#D6F7C4" fontSize="205">$</text></g>;
 if(s==='air')return <g>{[[-135,-60],[130,-60],[0,140]].map(([x,y],i)=><circle key={i} cx={x} cy={y} r="90" fill={i===2?'#77D8BB':'#8CCBEE'} opacity=".9"/>)}</g>;
 return <g><circle r="230" fill="#4A3D61" stroke={color} strokeWidth="17"/><text y="110" textAnchor="middle" fontSize="300" fontWeight="bold" fill={color}>?</text></g>;
}
function Visual({s,f}:{s:Scene;f:number}){
 const local=f-s.start,sec=local/30,meta=styles[s.theme]||styles.question;
 const color=meta[1],fade=clamp(local/13)*clamp((s.end-f)/13);
 const e:Expr[]=['shock','worried','smug','happy','cool'];
 const pose={...basePose,x:492,y:853,scale:1.75,
  expr:e[(s.index+Math.floor(sec/4))%e.length],
  blink:local%101===4?1:0,
  armL:{a:-15+Math.sin(sec*1.3)*15,b:-16},
  armR:{a:20+Math.cos(sec*1.4)*23,b:-30},
  headTilt:Math.sin(sec*.9)*5,glintColor:color,glint:s.index%4===0?.45:0};
 const text=wrap(s.text);
 return <AbsoluteFill style={{backgroundColor:'#121323'}}>
  <svg width="100%" height="100%" viewBox="0 0 1920 1080">
   <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#0C1128"/><stop offset=".65" stopColor={s.index%2?'#30223F':'#1D3042'}/><stop offset="1" stopColor="#171024"/></linearGradient>
    <radialGradient id="halo"><stop offset="0" stopColor={color} stopOpacity=".23"/><stop offset="1" stopColor={color} stopOpacity="0"/></radialGradient>
   </defs>
   <KitDefs/>
   <rect width="1920" height="1080" fill="url(#bg)"/>
   {stars.map((p,i)=><circle key={i} cx={p.x} cy={p.y} r={p.r} fill="#FFFFFF" opacity={.1+(i%6)*.05}/>)}
   <circle cx="1370" cy="465" r="470" fill="url(#halo)"/>
   <g transform={'translate(1370 455) scale('+(1+.025*Math.sin(sec*.5))+')'}><Symbol s={s.theme} t={sec} color={color}/></g>
   <rect x="0" y="834" width="1920" height="246" fill="#171524" opacity=".7"/>
   <path d="M 0 830 L 1920 830" stroke="#866B72" strokeWidth="6" opacity=".5"/>
   <ellipse cx="492" cy="1050" rx="280" ry="22" fill="#060513" opacity=".7"/>
   <Hero pose={pose} look={{...LOOKS.pipInk,jacket:'#2B5B7A',jacketShade:'#1C3D58',accent:color}} rimId="rimBlue"/>
   <rect x="86" y="65" width="236" height="62" rx="31" fill="#141726" stroke={color} strokeWidth="4"/>
   <text x="204" y="105" textAnchor="middle" fontSize="28" letterSpacing="5" fontWeight="bold" fill={color}>WHAT IF?</text>
   <text x="1810" y="103" textAnchor="end" fontSize="32" letterSpacing="3" fill="#FFF6ED" fontWeight="bold">{meta[0]}</text>
   <rect x="64" y="902" width="1790" height="144" rx="15" fill="#080A15" opacity=".94"/>
   <rect x="64" y="902" width="10" height="144" fill={color}/>
   {text.map((line,i)=><text key={i} x="965" y={970+i*40-(text.length-1)*19} textAnchor="middle" fontFamily="Arial" fontWeight="bold" fontSize={text.length===3?30:37} fill="#FFF9F5">{line}</text>)}
   <rect width="1920" height="1080" fill="#000" opacity={1-fade}/>
  </svg>
 </AbsoluteFill>;
}

// Story director v2: action-based shots, rather than a looping topic icon.
// Each shot is a deterministic, reusable animation keyed to the spoken beat.
type Cue={text:string;start:number;end:number};
const cues: Cue[]= ((episode as unknown) as {words?:Cue[]}).words||[];
const B={night:'#0A1226',warm:'#DDAF82',teal:'#8DDEDD',white:'#F8F5F1'};
function nudge(n:number){return Math.max(0,Math.min(1,n));}
function Atmosphere({f,mode}:{f:number;mode:string}){
 const sec=f/30;
 const indoors=['coffee','window','thinking','sleep','money','question'].includes(mode);
 const city=['city','running'].includes(mode);
 const space=['earth','dark','space'].includes(mode);
 const icy=mode==='ice';
 const top=icy?'#112843':space?'#090D27':indoors?'#1D172D':city?'#152A43':'#10213C';
 const floor=icy?'#31465D':indoors?'#30283D':'#253349';
 return <g>
  <defs>
   <linearGradient id="storySky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stopColor={top}/>
    <stop offset="1" stopColor={icy?'#7291A8':'#60445D'}/>
   </linearGradient>
   <radialGradient id="storyLamp"><stop offset="0" stopColor="#FFD29A" stopOpacity=".4"/><stop offset="1" stopColor="#FFD29A" stopOpacity="0"/></radialGradient>
   <radialGradient id="storyBlue"><stop offset="0" stopColor="#69B8FF" stopOpacity=".35"/><stop offset="1" stopColor="#69B8FF" stopOpacity="0"/></radialGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#storySky)"/>
  {space?<g>{stars.map((p,i)=><circle key={i} cx={p.x} cy={p.y} r={p.r} opacity={.22+(i%5)*.11} fill="#F4F6FF"/>)}</g>:null}
  {indoors?<g>
   <rect x="180" y="240" width="1530" height="670" rx="18" fill="#3B3044" opacity=".8"/>
   <rect x="220" y="265" width="1450" height="600" fill="#342B3F" opacity=".85"/>
   <rect x="1040" y="290" width="410" height="350" fill="#111D3B" stroke="#B6A0B5" strokeWidth="21"/>
   <line x1="1245" y1="292" x2="1245" y2="640" stroke="#B6A0B5" strokeWidth="14"/>
   <circle cx="1394" cy="350" r="33" fill="#FFF2CE" opacity=".75"/>
   <rect x="100" y="855" width="1700" height="245" fill={floor}/>
   <rect x="120" y="856" width="1650" height="14" fill="#695060"/>
   <rect x="280" y="745" width="475" height="24" rx="8" fill="#AF826F"/>
   <rect x="304" y="768" width="24" height="170" fill="#694451"/>
   <rect x="700" y="768" width="24" height="170" fill="#694451"/>
   <circle cx="700" cy="550" r="400" fill="url(#storyLamp)" opacity=".4"/>
  </g>:null}
  {city?<g>
   <circle cx="1550" cy="260" r="340" fill="url(#storyLamp)"/>
   {Array.from({length:12},(_,i)=><g key={i}>
      <rect x={i*165-40} y={320+(i*97)%240} width="150" height={690-(i*97)%240} fill={i%2?'#23344C':'#253C4D'} stroke="#324659" strokeWidth="4"/>
      {Array.from({length:3},(_,j)=><rect key={j} x={i*165+j*39-5} y={500+(i*97)%145} width="19" height="32" fill="#FFD99A" opacity={i%3===0?.88:.32}/>)}
     </g>)}
   <rect y="922" width="1920" height="158" fill="#1D2738"/>
   <path d="M 0 1000 L 1920 1000" stroke="#D3B788" strokeDasharray="90 82" strokeWidth="9" opacity=".65"/>
  </g>:null}
  {!indoors&&!city&&!space?<rect x="0" y="900" width="1920" height="180" fill={floor} opacity=".6"/>:null}
  {icy?Array.from({length:26},(_,i)=><circle key={i} cx={(i*123+f*(i%2?2:-1)+3000)%1920} cy={(i*159+f*2)%900} r={2+i%4} fill="#D8F6FF" opacity=".6"/>):null}
  {!space&&!city?<circle cx="1660" cy="290" r="510" fill="url(#storyBlue)" opacity=".35"/>:null}
 </g>;
}
function ClockGraphic({x,y,t,frozen=false}:{x:number;y:number;t:number;frozen?:boolean}){
 const angle=frozen?0.9:t*.85;
 const handX=Math.sin(angle)*138,handY=-Math.cos(angle)*138;
 return <g transform={'translate('+x+' '+y+')'}>
  <circle r="245" fill="#242943" stroke="#D6D2E2" strokeWidth="19"/>
  <circle r="208" fill="none" stroke="#A4B8D4" strokeWidth="3" opacity=".35"/>
  {Array.from({length:12},(_,i)=><path key={i} transform={'rotate('+(i*30)+')'} d="M 0 -189 L 0 -164" stroke="#FFFFFF" strokeWidth="9" strokeLinecap="round"/>)}
  <path d={'M 0 0 L '+handX+' '+handY} stroke="#F1BD80" strokeWidth="15" strokeLinecap="round"/>
  <path d="M 0 0 L 90 75" stroke="#E5EDF7" strokeWidth="12" strokeLinecap="round"/>
  <circle r="18" fill="#F6E7C9"/>
  {frozen?<text y="320" fontSize="58" textAnchor="middle" fill="#F5D3A3" fontWeight="bold">FROZEN</text>:null}
 </g>;
}
function EarthGraphic({t,dark=false}:{t:number;dark?:boolean}){
 return <g>
   <circle cx="1350" cy="490" r="270" fill="#2B7BB3" stroke="#76C1E8" strokeWidth="8"/>
   <path d="M 1220 300 Q 1480 190 1530 410 L 1425 420 L 1390 530 L 1240 565 L 1170 480 Z" fill="#62BA94" transform={'translate('+(Math.sin(t*.4)*45)+' 0)'}/>
   <path d="M 1480 560 L 1570 610 L 1500 715 L 1400 690 L 1380 610Z" fill="#6EBC8E"/>
   {dark?<path d="M 1325 225 A 270 270 0 1 0 1325 755 Q 1430 500 1325 225Z" fill="#080E1E" opacity={Math.min(.96,.65+t*.08)}/>:null}
   <ellipse cx="1350" cy="490" rx="405" ry="115" fill="none" stroke="#93D6FF" strokeWidth="5" opacity=".4" transform="rotate(-18 1350 490)"/>
   <circle cx={1350+Math.cos(t*.7)*387} cy={490+Math.sin(t*.7)*103} r="30" fill="#DFDDE4"/>
 </g>;
}
function StoryObject({s,t,shot}:{s:Scene;t:number;shot:number}){
 const mode=s.action||s.theme;
 const pulse=1+.07*Math.sin(t*2.4);
 if(mode==='time'||mode==='question')
  return <g><ClockGraphic x={1355} y={440} t={t} frozen={mode==='time'&&/stop|froze|frozen/i.test(s.text)}/>
     <text x="1355" y="835" textAnchor="middle" fontSize="47" fontWeight="bold" fill="#F6DEC1">{mode==='question'?'WHAT WOULD YOU DO?':'TIME IS CHANGING'}</text></g>;
 if(mode==='coffee'||mode==='window')
  return <g>
   {mode==='window'?<g><path d="M 1040 635 L 1450 635" stroke="#DBD3E4" strokeWidth="17"/>
    <circle cx="1370" cy="360" r="135" fill="#C6DEFF" opacity=".12"/>
    <text x="1250" y="720" textAnchor="middle" fontSize="47" fill="#DDEAFF">LOOK OUTSIDE</text></g>:null}
   <ellipse cx="1340" cy="640" rx="205" ry="30" fill="#101322" opacity=".5"/>
   <g transform={'translate(1335 '+(460+Math.sin(t*1.5)*65)+') rotate('+(Math.sin(t)*15)+')'}>
    <rect x="-105" y="-115" width="210" height="205" rx="21" fill="#F6E6D7" stroke="#D2BDAF" strokeWidth="10"/>
    <path d="M 108 -78 Q 242 -80 221 22 Q 209 74 105 53" fill="none" stroke="#F6E6D7" strokeWidth="32"/>
    <path d="M -100 -28 L 106 -28" stroke="#B96A56" strokeWidth="20"/>
    <ellipse cy="-108" rx="105" ry="22" fill="#6F4B3D"/>
   </g>
   <circle cx="1335" cy="462" r={215*pulse} fill="none" stroke="#B5F6FF" opacity=".32" strokeWidth="6"/>
  </g>;
 if(mode==='city')return <g>
   {Array.from({length:5},(_,i)=><g key={i} transform={'translate('+(1060+i*158)+' 874)'} opacity=".65">
    <circle cy="-138" r="26" fill="#A6B2CB"/>
    <path d="M 0 -105 L 0 -20 M -39 -67 L 39 -67 M 0 -20 L -28 40 M 0 -20 L 29 40" stroke="#A6B2CB" strokeWidth="12" strokeLinecap="round"/>
   </g>)}
   <text x="1320" y="325" textAnchor="middle" fontSize="73" fill="#F9D68D" fontWeight="bold">EVERYTHING STOPS</text>
 </g>;
 if(mode==='running'||mode==='speed')return <g>
   {Array.from({length:8},(_,i)=><path key={i} d={'M '+(810+i*15)+' '+(360+i*65)+' L '+(1500+i*20)+' '+(360+i*65)} stroke="#FFE3A9" opacity={.18+i*.065} strokeWidth="9" strokeLinecap="round"/>)}
   <circle cx="1500" cy="440" r="205" fill="#283B52" stroke="#B4DCF5" strokeWidth="18"/>
   <path d={'M 1500 440 L '+(1500+Math.sin(t*3)*160)+' '+(440-Math.cos(t*3)*160)} stroke="#FFCD74" strokeWidth="22" strokeLinecap="round"/>
   <text x="1380" y="752" fontSize="62" fill="#F7E7C8" fontWeight="bold">REACTION!</text>
 </g>;
 if(mode==='thinking'||mode==='brain'||mode==='memory')
  return <g>
   {Array.from({length:8},(_,i)=><g key={i} transform={'translate('+(1040+(i%4)*165)+' '+(215+Math.floor(i/4)*330)+')'}>
    <rect x="-65" y="-58" width="142" height="142" rx="25" fill="#35405F" stroke="#B6B5EE" strokeWidth="6" opacity=".7"/>
    <text x="5" y="38" textAnchor="middle" fontSize="74" fill="#F8E2BB">{i%3===0?'?':i%3===1?'+' : '✓'}</text>
   </g>)}
   <circle cx="1395" cy="503" r={125*pulse} fill="#F1A9BF" stroke="#FFE0D7" strokeWidth="13" opacity=".85"/>
   <text x="1395" y="527" textAnchor="middle" fontSize="74" fontWeight="bold" fill="#2C2436">{/500/.test(s.text)?'500 IQ':'IDEA'}</text>
  </g>;
 if(mode==='dark'||mode==='sun'||mode==='earth'||mode==='planet'||mode==='space'||mode==='gravity')return <g>
   <EarthGraphic t={t} dark={mode==='dark'||/disappear|vanish/i.test(s.text)}/>
   <circle cx="1180" cy="240" r={Math.max(0,72-t*13)} fill="#FFE6AC" opacity={mode==='dark'?Math.max(0,1-t/3):.9}/>
  </g>;
 if(mode==='sleep')return <g>
   <rect x="1000" y="550" width="670" height="235" rx="24" fill="#6F5977"/>
   <rect x="1040" y="575" width="170" height="105" rx="26" fill="#E4D4DF"/>
   <rect x="1160" y="605" width="500" height="180" rx="34" fill="#7E9FCA" stroke="#C4D7E6" strokeWidth="12"/>
   {Array.from({length:3},(_,i)=><text key={i} x={1300+i*95} y={440-i*85-Math.sin(t+i)*18} fontSize="88" fill="#D6C7FD">Z</text>)}
  </g>;
 if(mode==='ice')return <g><path d="M 940 835 L 1120 530 L 1210 660 L 1360 330 L 1660 840Z" fill="#A4D8EB" opacity=".7"/>
   <path d="M 1000 860 L 1410 720 L 1650 860" stroke="#E8F7FF" strokeWidth="18" fill="none"/></g>;
 if(mode==='water'||mode==='ocean')return <g>{Array.from({length:5},(_,i)=><path key={i} d={'M 880 '+(415+i*105)+' Q 1120 '+(365+i*105+Math.sin(t+i)*35)+' 1340 '+(415+i*105)+' T 1840 '+(415+i*105)} stroke="#78DDF6" strokeWidth="25" opacity={.8-i*.1} fill="none"/>)}</g>;
 if(mode==='money')return <g>{Array.from({length:5},(_,i)=><g key={i} transform={'translate('+(960+i*145)+' '+(380+(i%2)*190+Math.sin(t+i)*45)+') rotate('+(Math.sin(t+i)*12)+')'}>
   <rect width="195" height="113" rx="9" fill="#5A9A7D" stroke="#C3EACB" strokeWidth="8"/>
   <text x="93" y="82" textAnchor="middle" fill="#EAFBD6" fontSize="78">$</text>
  </g>)}</g>;
 if(mode==='plant')return <g>
   <path d="M 1200 860 L 1210 560" stroke="#94D68D" strokeWidth="24" fill="none"/>
   <path d="M 1210 645 Q 1070 555 1030 610 Q 1050 730 1210 645 M 1210 575 Q 1390 440 1470 520 Q 1400 630 1210 575" fill="#4CB780" stroke="#B5EBC4" strokeWidth="10"/>
   <circle cx="1220" cy="555" r="36" fill="#F5D98D"/>
   <path d="M 1070 880 Q 1350 830 1620 885" stroke="#A97F68" strokeWidth="28" fill="none"/>
  </g>;
 if(mode==='air')return <g>
   {[0,1,2].map(i=><path key={i} d={'M '+(1030+i*50)+' '+(360+i*160)+' Q 1400 '+(290+i*180)+' 1790 '+(390+i*135)}
     fill="none" stroke="#ABF1E0" strokeWidth={18-i*4} opacity={.7-i*.17} strokeLinecap="round"/>)}
   <circle cx="1375" cy="505" r="185" fill="none" stroke="#B3E2F1" strokeWidth="14" opacity=".4"/>
  </g>;
 if(mode==='energy')return <g><path d="M 1400 200 L 1180 540 L 1370 555 L 1200 880 L 1700 430 L 1460 420 L 1620 210Z" fill="#FBD46F" stroke="#FFF2BB" strokeWidth="14" transform={'scale('+pulse+')'}/></g>;
 return <g>
   <circle cx="1390" cy="490" r={225*pulse} fill="#314763" stroke="#B7DCF0" strokeWidth="8"/>
   <text x="1390" y="590" textAnchor="middle" fontSize="250" fill="#FFE2B1" fontWeight="bold">?</text>
  </g>;
}
function Doorway({t,mode}:{t:number;mode:string}){
 const flare=mode==='shocked'?Math.min(1,t*1.7):.25;
 const pulse=1+.025*Math.sin(t*3);
 return <g transform={'translate(1370 510) scale('+pulse+')'}>
  <defs><linearGradient id="portalGlow" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stopColor="#F6E9B0"/><stop offset=".5" stopColor="#8ED9F9"/><stop offset="1" stopColor="#B2A3FF"/>
  </linearGradient></defs>
  <ellipse cy="410" rx="265" ry="35" fill="#70C8FF" opacity=".28"/>
  <rect x="-180" y="-340" width="360" height="720" rx="26" fill="#070B24" stroke="url(#portalGlow)" strokeWidth="30"/>
  <rect x="-150" y="-307" width="300" height="650" rx="12" fill="#25456A"/>
  <path d="M -150 -230 Q 40 -340 150 -160 L 150 320 Q -30 240 -150 340 Z" fill="#79C8ED" opacity={.25+flare*.45}/>
  {Array.from({length:10},(_,i)=><path key={i} d={'M '+(-110+i*24)+' -290 Q '+(-180+i*34)+' 20 '+(-120+i*31)+' 315'} fill="none" stroke="#B5EFFF" strokeWidth={3+i%3} opacity={.18+.2*Math.sin(t*2+i)**2}/>)}
  <rect x="-180" y="-340" width="360" height="720" rx="26" fill="none" stroke="#D8F5FF" strokeWidth={6+flare*16} opacity=".65"/>
 </g>;
}
function ActionShot({s,f}:{s:Scene;f:number}){
 const t=Math.max(0,(f-s.start)/30);
 const mode=s.action||s.theme;
 const foreground=['running','walking','jumping','falling','dodging','time','question','pointing','thinking','brain','memory','sleep','shivering','ice','coffee','reaching','touching','window','looking','shocked','city','dark','money','energy','air','plant','water','ocean'].includes(mode);
 // For action verbs, select the backdrop by subject without suppressing the character animation.
 const isVerb=['walking','jumping','falling','dodging','pointing','reaching','touching','looking','shocked','shivering','floating'].includes(mode);
 const subject=/window|glass/i.test(s.text)?'window':/bed|asleep/i.test(s.text)?'sleep':/river|ocean|water/i.test(s.text)?'water':/street|bicycle|car|building/i.test(s.text)?'city':/earth|planet|orbit/i.test(s.text)?'earth':s.theme;
 const stageMode=isVerb?subject:mode;
 const sceneForArt={...s,action:stageMode};
 const pose=motionPose(s,f);
 const title=styles[s.theme]||styles.question;
 const duration=Math.max(1,(s.end-s.start)/30);
 const progress=Math.max(0,Math.min(1,t/duration));
 const ease=(x:number)=>{const a=Math.max(0,Math.min(1,x));return a*a*(3-2*a);};
 // Shot-dependent reframing and a small continuous dolly, never an identical camera across all scenes.
 const dolly=1.01+.045*ease(progress);
 const bias=(s.index%3-1)*28;
 const panX=(mode==='running'? -65:mode==='window'?80:mode==='thinking'?-35:0)+bias;
 const panY=mode==='jumping'?-55:mode==='sleep'?22:0;
 const fade=Math.min(1,(f-s.start+1)/4);
 const props=['space','earth','dark'].includes(stageMode);
 return <AbsoluteFill>
  <svg width="100%" height="100%" viewBox="0 0 1920 1080">
   <KitDefs/>
   <g transform={'translate('+(960-960*dolly+panX)+' '+(540-540*dolly+panY)+') scale('+dolly+')'}>
    <Atmosphere f={f} mode={stageMode}/>
    {/door|portal|doorway|rift/i.test(s.text)?<Doorway t={t} mode={mode}/>:<StoryObject s={sceneForArt} t={t} shot={s.index}/>}
    {props?<g transform="translate(440 650) scale(1.15)"><Hero
      pose={{...pose,x:0,y:0,scale:1.2}} look={{...LOOKS.pipInk,jacket:'#34566A'}}
      rimId="rimBlue"/></g>:<Hero pose={pose}
      rimId={stageMode==='ice'?'rimBlue':'rimR'}
      look={{...LOOKS.pipInk,jacket:'#34566A',jacketShade:'#243B52',accent:title[1]}}/>}
    {['running','walking','dodging'].includes(mode)?<g opacity=".65">
      {[0,1,2,3].map((i)=><path key={i}
       d={'M '+(pose.x-130-i*85)+' '+(944+i*27)+' l -'+(100+i*25)+' 0'}
       stroke="#B8D9E8" strokeWidth={9-i} strokeLinecap="round"/>)}
     </g>:null}
    {mode==='jumping'?<g opacity=".58">{[0,1,2].map(i=><circle key={i}
      cx={pose.x-40+i*40} cy={1040} r={15+i*4} fill="#B8B8D7"/>)}</g>:null}
   </g>
   <rect x="77" y="76" width="270" height="67" rx="34" fill="#11182B" opacity=".85" stroke={title[1]} strokeWidth="4"/>
   <text x="210" y="123" fontSize="36" textAnchor="middle" fill={title[1]} fontWeight="bold" letterSpacing="3">WHAT IF?</text>
   <text x="1830" y="119" textAnchor="end" fontSize="32" fontWeight="bold" fill="#E6E2E8" opacity=".8">{title[0]}</text>
   <rect x="0" y="0" width="1920" height="1080" fill="#000" opacity={1-fade} pointerEvents="none"/>
  </svg>
 </AbsoluteFill>;
}

// Word-by-word progressive captions: only a short fragment is visible, each
// current spoken word highlighted. The initial full passage is never shown.
function Karaoke({f}:{f:number}){
 if(!cues.length)return null;
 let index=-1;
 for(let i=0;i<cues.length;i++){
   if(cues[i].start<=f)index=i;
   else break;
 }
 if(index<0)return null;
 const spoken=cues[index];
 if(f>spoken.end+12)return null;
 const first=Math.floor(index/4)*4;
 const visible=cues.slice(first,index+1);
 const color='#FFE19C';
 const chars=visible.map(w=>w.text).join(' ').length;
 const fs=chars>40?43:chars>28?51:63;
 const age=Math.max(0,f-spoken.start);
 const wordPop=1+.16*Math.max(0,1-age/6);
 const wordProgress=Math.max(0,Math.min(1,(f-spoken.start)/Math.max(1,spoken.end-spoken.start)));
 return <AbsoluteFill style={{justifyContent:'flex-end'}}>
   <svg viewBox="0 0 1920 1080" width="100%" height="100%" style={{position:'absolute',inset:0}}>
     <rect x="370" y="898" width="1180" height="118" rx="32" fill="#090F1A" opacity=".83"/>
     <text x="960" y="979" textAnchor="middle" fontFamily="Arial,sans-serif" fontWeight="900" fontSize={fs} stroke="#090D17" strokeWidth="5" paintOrder="stroke" letterSpacing=".8">
       {visible.map((w,i)=><tspan key={first+i}
         fill={first+i===index?color:'#E6E9F0'}
         fontSize={first+i===index?Math.round(fs*wordPop):fs}
         opacity={first+i===index?1:.78}>{w.text+(i<visible.length-1?' ':'')}</tspan>)}
     </text>
     <rect x="390" y="1018" width={1120*wordProgress} height="6" rx="3" fill="#FFE19C" opacity=".8"/>
   </svg>
 </AbsoluteFill>;
}
const Main=()=>{
 const f=useCurrentFrame();
 const scene=scenes.find(s=>f>=s.start&&f<s.end)||scenes[scenes.length-1];
 return <AbsoluteFill><ActionShot s={scene} f={f}/><Karaoke f={f}/><Audio src={staticFile('auto/voice.mp3')}/></AbsoluteFill>;
};
const Board=()=>{
 const f=useCurrentFrame();
 const s=scenes[Math.min(f,scenes.length-1)];
 return <ActionShot s={s} f={Math.floor((s.start+s.end)/2)}/>;
};
export const automatic={id:'Auto',total,shotCount:scenes.length,Main,Board};
