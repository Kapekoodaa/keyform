const {createCanvas,GlobalFonts}=require('@napi-rs/canvas');
const fs=require('fs'),{spawn}=require('child_process'),{once}=require('events');
GlobalFonts.registerFromPath('./fonts/Inter.ttf','Inter');
GlobalFonts.registerFromPath('./fonts/SpaceMono.ttf','Mono');
const canvas=createCanvas(1920,1080),g=canvas.getContext('2d');
const cursorPath=[
 [0,1580,850],[5.3,1580,850],[5.93,1585,641],[6.58,1585,641],[7.95,1426,584],[8.52,1426,584],
 [9.56,1213,730],[10.23,1213,730],[11.03,1461,211],[11.54,1461,211],[12.35,1420,410],
 [13.02,1143,649],[14.12,1328,491],[15.65,1328,491],[16.36,1310,372],[17.31,1310,372],
 [18.38,425,351],[19.1,425,351],[20.41,1004,412],[21.5,1004,412],[22.75,1217,421],
 [23.67,1217,421],[24.75,508,54],[25.29,508,54],[26.45,1128,583],[27.5,1128,583]
];
const cues=[[11.18,'30'],[15.44,'bar26'],[18.84,'track0'],[25.05,'overview']];
function at(t){
 for(let i=1;i<cursorPath.length;i++){
  const [a,x,y]=cursorPath[i-1],[b,u,v]=cursorPath[i];
  if(t<=b){let k=motion(t,a,b);return [mix(x,u,k),mix(y,v,k)-Math.sin(k*Math.PI)*Math.min(47,Math.hypot(u-x,v-y)*.09)]}
 }
 return [1128,583]
}
function pointer(t,x,y,size=1){
 const press=[6.06,8.28,...cues.map(c=>c[0])].reduce((a,v)=>Math.max(a,Math.exp(-((t-v)**2)/.004)),0);
 g.save();g.translate(x,y);g.scale(size*(1-.18*press),size*(1-.18*press));g.rotate(-.16);
 g.shadowColor='#14161450';g.shadowBlur=8;g.shadowOffsetY=4;
 g.beginPath();g.moveTo(0,0);g.lineTo(3,41);g.lineTo(13,31);g.lineTo(21,48);g.lineTo(29,44);g.lineTo(21,27);g.lineTo(36,26);g.closePath();g.fillStyle=ink;g.fill();g.shadowBlur=0;g.strokeStyle='white';g.lineWidth=2.8;g.lineJoin='round';g.stroke();g.restore()
}
const stops=[
 [8.36,.74,800,450],[9.55,1.015,800,450],[10.05,1.015,800,450],
 [11.02,1.22,824,309],[11.63,1.22,824,309],[12.61,1.06,810,450],
 [14.08,1.75,1150,578],[15.5,1.75,1150,578],[16.34,1.065,800,450],
 [17.28,1.065,800,450],[18.37,1.42,529,353],[18.86,1.42,529,353],
 [19.72,1.05,800,450],[20.75,1.05,800,450],[22.10,2.44,1143,564],[23.43,2.44,1143,564],
 [24.70,1.05,800,450],[25.7,1.05,800,450],[27.54,.87,800,450]
];
function camera(t){
 for(let j=1;j<stops.length;j++){
  const a=stops[j-1],b=stops[j];
  if(t<=b[0])return a.slice(1).map((v,i)=>mix(v,b[i+1],motion(t,a[0],b[0])))
 }
 return stops.at(-1).slice(1)
}
function titleLine(s,y,a,size,fill){
 g.save();clip(0,y-size*.85,1920,size*1.1);g.globalAlpha=a; text(s,960,y+size*(1-a),size,fill,670,'center',-.055);g.restore()
}
function chat(t){
 const intro=motion(t,1.72,2.55), sent=motion(t,6.1,6.88);
 if(t<2.55){
  g.save();g.translate(0,-intro*740);
  titleLine('Build a dashboard',477,pop(t,-.12,.64),153,ink);
  titleLine('with ChatGPT.',643,pop(t,.03,.77),153,ink);g.restore()
 }
 if(t>1.72){
  const x=mix(244,512,sent), y=409+(1-intro)*704-204*sent;
  const w=mix(1432,1164,sent), h=mix(330,214,sent);
  g.save();g.globalAlpha=intro;g.shadowColor='#13161318';g.shadowBlur=64;g.shadowOffsetY=20;
  rect(x,y,w,h,56,'white');g.shadowColor='transparent';
  const lines=['Build a music dashboard.','Let me explore plays by day, track and city.'];
  const starts=[2.5,3.54],ends=[3.39,5.31];
  for(let i=0;i<2;i++){
   const msg=lines[i],q=phase(t,starts[i],ends[i]),s=msg.slice(0,Math.floor(q*msg.length));
   const yy=y+105+76*i-13*sent;
   const width=text(s,x+63,yy,54,ink,490);
   if(t>=starts[i]&&t<ends[i]+.12)rect(x+66+width,yy-48,4,58,2,ink)
  }
  g.globalAlpha=intro*(1-sent);
  arrow(x+w-91,y+h-92,53-7*Math.exp(-((t-6.06)**2)/.006),ink,lime);
  line(x+66,y+h-78,x+98,y+h-78,4,ink);line(x+82,y+h-94,x+82,y+h-62,4,ink);g.restore();
  const reply=pop(t,6.54,7.19);
  if(reply>0){
   g.save();g.globalAlpha=reply;g.translate(0,(1-reply)*50);
   star(292,527,33,t*.23,ink);text('Here’s Tempo. Try the tallest bar.',365,548,56,ink,550);
   const card=pop(t,6.85,7.47);g.globalAlpha=card;
   rect(367,607,1154,143,31,ink);
   for(let j=0;j<5;j++){let h=[24,43,66,33,18][j]*card;rect(414+j*12,678-h/2,8,h,4,lime)}
   text('Tempo',505,695,47,paper,620);
   rect(1255,636,231,84,42,lime);mid('Open  ↗',1370,690,33,ink,620);g.restore()
  }
 }
 if(t<2.55){
  const y=mix(246,322,intro);
  circle(960,y,57,ink);star(960,y,34,t*.59,lime)
 }
 if(t>2.55&&t<6.56){g.save();g.globalAlpha=1-motion(t,5.92,6.56);circle(960,322,57,ink);star(960,322,34,t*.59,lime);g.restore()}
 if(t>5.28){
  const p=at(t);
  const a=motion(t,6.6,7.96);
  g.save();g.globalAlpha=motion(t,5.28,5.6);pointer(t,p[0]-26*a,p[1]+94*a);g.restore()
 }
}
function film(t){
 rect(0,0,1920,1080,0,paper);
 if(t<8.93)chat(t);
 if(t>=8.28&&t<27.7){
  const [z,cx,cy]=camera(t);
  const enter=motion(t,8.28,9.12);
  const exit=motion(t,26.80,27.56);
  const [mx,my]=at(t);
  state={range:7,day:-1,track:-1,view:0,changed:8.87,hover:-1};
  for(const [tm,id] of cues)if(tm<=t)action(id,tm);
  if(t>12.41&&t<15.44&&my<754&&my>423){
   const j=Math.floor((mx-113)/(1374/30));
   if(j>=0&&j<30&&my>751-days[j]/3840*311)state.hover=j
  }
  g.save();
  g.globalAlpha=t<8.69?0:1;
  rect(0,0,1920,1080,0,'#e1e2dc');
  g.translate(960,540-960*exit);g.scale(z,z);g.translate(-cx,-cy);
  g.shadowColor='#20211932';g.shadowBlur=56;g.shadowOffsetY=25;
  rect(0,0,1600,900,32,'#fbfbf7');g.shadowColor='transparent';
  g.beginPath();g.roundRect(0,0,1600,900,32);g.clip();
  dashboard(t);
  g.globalAlpha=enter*motion(t,9.15,9.6)*(1-motion(t,25.9,26.5));pointer(t,mx,my,.82);
  g.restore();
  if(t<9.13){
    const s=motion(t,8.28,8.69),r=motion(t,8.69,9.13);
    rect(1255*(1-s),636*(1-s)-1080*r,231+1689*s,84+996*s,42*(1-s),lime)
  }
 }
 if(t>=26.8){
   const wipe=motion(t,26.80,27.56);
   g.save();g.translate(0,1080*(1-wipe));rect(0,0,1920,1080,0,ink);
   const index=t<28.48?0:t<29.64?1:2;
   const start=[27.03,28.48,29.64][index];
   const q=pop(t,start,start+.39);
   const num=['3,840','2,112','887'][index];
   const label=['plays on June 27','plays of After Hours','of those in Helsinki'][index];
   titleLine(num,585,q,290,lime);
   g.save();g.globalAlpha=q;mid(label,960,702+40*(1-q),65,paper,480);g.restore();
   g.restore();
 }
 if(t>=31.05){
   const k=motion(t,31.05,31.66);g.save();g.translate(0,1080*(1-k));
   rect(0,0,1920,1080,0,lime);
   star(960,399,58,t*.45,ink);
   titleLine('What would you build?',625,pop(t,31.31,32.13),123,ink);
   g.restore()
 }
}
async function render(){
 if(process.argv[2]==='check'){
  for(const t of [1,5.45,7.94,10,11.35,14.55,16.9,18.48,20.7,22.69,26,30.38,33]){
   film(t);fs.writeFileSync('shot'+t+'.jpg',canvas.toBuffer('image/jpeg',90))
  }
  return
 }
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','60','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','15','-movflags','+faststart','tempo-silent.mp4'],{stdio:['pipe','ignore','inherit']});
 for(let i=0;i<2010;i++){film(i/60);if(!ff.stdin.write(canvas.data())) await once(ff.stdin,'drain')}
 ff.stdin.end();const [code]=await once(ff,'exit');process.exitCode=code
}
render();
