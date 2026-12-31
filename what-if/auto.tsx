import React from 'react';
import {AbsoluteFill,Audio,staticFile,useCurrentFrame} from 'remotion';
import {Hero,LOOKS,basePose,KitDefs,type Expr} from '../engine';
import episode from './auto.json';

type Scene={index:number;text:string;theme:string;start:number;end:number};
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
const Main=()=>{const f=useCurrentFrame();const s=scenes.find(x=>f>=x.start&&f<x.end)||scenes[scenes.length-1];return <AbsoluteFill><Visual s={s} f={f}/><Audio src={staticFile('auto/voice.mp3')}/></AbsoluteFill>};
const Board=()=>{const f=useCurrentFrame();const s=scenes[Math.min(f,scenes.length-1)];return <Visual s={s} f={Math.floor((s.start+s.end)/2)}/>};
export const automatic={id:'Auto',total,shotCount:scenes.length,Main,Board};
