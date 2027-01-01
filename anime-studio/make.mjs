// Distinct animation pipeline: animeStudio skeletal character, not the old SVG/Remotion rig.
// Input: script.txt, measured narration duration. Every [verb] line becomes a timed beat.
import {readFileSync,writeFileSync} from 'node:fs';
import {cartoonCharacter} from '@anime-studio/kit';
const raw=readFileSync('script.txt','utf8').trim();
const lines=raw.split(/\n+/).map(x=>x.trim()).filter(Boolean);
const actions=['walking','running','reaching','shocked','looking','pointing','jumping','thinking','falling','dodging'];
const beats=lines.map((line,i)=>{
 const m=line.match(/^\[([a-z]+)\]\s*(.+)$/i);
 const action=m?.[1]?.toLowerCase()||actions[i%actions.length];
 if(!actions.includes(action))throw Error('Unsupported scene action: '+action);
 return {action,text:m?.[2]||line};
});
if(!beats.length||beats.length>16)throw Error('Use 1-16 narrated lines');
const D=Math.min(120,Math.max(5,Number(process.env.VOICE_SECONDS||15)));
const weights=beats.map(x=>x.text.split(/\s+/).length);
const sum=weights.reduce((a,b)=>a+b,0);let elapsed=0;
const timings=beats.map((b,i)=>{const at=elapsed; elapsed+=D*weights[i]/sum;return {...b,at,until:elapsed}});
const hero=cartoonCharacter({
 name:'Ari',build:'teen',skin:'#191C28',hair:'short',hairColor:'#141521',
 top:'hoodie',topColor:'#D85861',bottom:'pants',bottomColor:'#242B43',shoes:'sneakers',shoeColor:'#F1F3F6',
 eyeColor:'#FFFFFF'
});
writeFileSync('ari.toon.json',JSON.stringify(hero));
const art='<defs><linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#111328"/><stop offset="1" stop-color="#41416C"/></linearGradient><linearGradient id="gate" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FCE6A1"/><stop offset="0.52" stop-color="#81DBFF"/><stop offset="1" stop-color="#B4A1FF"/></linearGradient></defs><rect width="1920" height="1080" fill="url(#night)"/><circle cx="1490" cy="250" r="130" fill="#D8D4F4" opacity=".11"/><path d="M0 860 L1920 860 L1920 1080 L0 1080Z" fill="#292D45"/><path d="M0 860 L1920 860" stroke="#727390" stroke-width="9"/>';
const gate='<g><ellipse rx="250" ry="30" cy="40" fill="#5CA4E1" opacity=".3"/><rect x="-180" y="-610" width="360" height="610" rx="20" fill="#182447" stroke="url(#gate)" stroke-width="32"/><path d="M-147 -579 Q30 -640 150 -450 L150 -44 Q-30 -130 -147 -40Z" fill="#7DD7F4" opacity=".45"/><rect x="-170" y="-598" width="340" height="586" rx="14" fill="none" stroke="#E7FCFF" opacity=".75" stroke-width="8"/></g>';
const caption=(t)=>'<g><rect x="-600" y="-75" width="1200" height="150" rx="24" fill="#0A101D" opacity=".9"/><text text-anchor="middle" y="18" fill="#FFF6DC" font-family="sans-serif" font-size="37" font-weight="bold">'+t.replace(/&/g,'&amp;').replace(/</g,'&lt;').slice(0,90)+'</text></g>';
const props=[{id:'gate',art:gate,x:1400,y:870,z:-15}, ...timings.map((b,i)=>({id:'cap'+i,art:caption(b.text),x:960,y:980,z:100}))];
const tracks=Object.fromEntries(timings.map((b,i)=>['props.cap'+i+'.opacity',[[0,0,'hold'],[Math.max(0,b.at),1,'hold'],[Math.max(b.at+.01,b.until),0,'hold']]]));
const script=[
 {at:0,actor:'ari',action:'play',clip:'idle',loop:true,layer:-1},
 {at:0,actor:'ari',action:'pose',control:'emotion',value:'worried',duration:0},
 {at:0,action:'camera',x:960,y:540,zoom:1},
];
for(const [i,b] of timings.entries()){
 const d=Math.max(0.5,b.until-b.at);
 const a=Math.max(0,b.at+.12);
 if(b.action==='walking'||b.action==='running'){
   script.push({at:a,actor:'ari',action:'walkTo',x:Math.min(1120,450+i*145),duration:Math.max(.5,d*.8)});
 }else if(b.action==='reaching'||b.action==='pointing'){
   script.push({at:a,actor:'ari',action:'lookAt',target:'gate'});
   script.push({at:a+.3,actor:'ari',action:'play',clip:'point',duration:Math.max(.5,d*.6)});
 }else if(b.action==='shocked'||b.action==='dodging'){
   script.push({at:a,actor:'ari',action:'pose',control:'emotion',value:'surprised',duration:.3});
   script.push({at:a+.2,actor:'ari',action:'play',clip:'jump',duration:1});
   script.push({at:a,actor:'ari',action:'fx',type:'surprise'});
 }else if(b.action==='looking'){
   script.push({at:a,actor:'ari',action:'lookAt',target:[960,500]});
   script.push({at:a+.1,actor:'ari',action:'play',clip:'turn',duration:1});
 }else if(b.action==='thinking'){
   script.push({at:a,actor:'ari',action:'pose',control:'emotion',value:'worried',duration:.4});
   script.push({at:a,actor:'ari',action:'play',clip:'think',duration:Math.max(.7,d*.7)});
 }else if(b.action==='jumping'||b.action==='falling'){
   script.push({at:a,actor:'ari',action:'play',clip:'jump',duration:1.2});
 }
 script.push({at:a,action:'camera',x:960+(i%2?85:-75),y:555,zoom:1.01+(i%3)*.09,duration:.6});
}
const scene={
 format:'toon-scene',version:1,width:1920,height:1080,fps:30,duration:D,background:'#111328',
 characters:{ari:'ari.toon.json'},actors:[{id:'ari',character:'ari',x:350,y:865,scale:1.45}],
 world:{gravity:[0,2200],ground:865},camera:{x:960,y:540,zoom:1},
 layers:[{id:'world',art,z:-100}],props,tracks,script
};
writeFileSync('story.scene.json',JSON.stringify(scene,null,2));
console.log('Scene ready:',beats.length,'beats,',D.toFixed(2),'seconds');
