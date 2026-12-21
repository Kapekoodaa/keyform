const paper='#f5f4ed', ink='#151616', lime='#d1ff57', grey='#626360';
const clamp=x=>Math.min(1,Math.max(0,x));
const phase=(t,a,b)=>clamp((t-a)/(b-a));
const ease=x=>x*x*x*(10+x*(6*x-15));
const motion=(t,a,b)=>ease(phase(t,a,b));
const pop=(t,a,b)=>1-Math.pow(1-phase(t,a,b),4);
const mix=(x,y,k)=>x+(y-x)*k;
function rect(x,y,w,h,r,c){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function circle(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
function line(x,y,a,b,w,c){g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.stroke()}
function text(s,x,y,size,c=ink,weight=550,align='left',space=-.025,family='Inter'){
 g.font=weight+' '+size+'px '+family;g.letterSpacing=(size*space)+'px';g.textAlign=align;g.textBaseline='alphabetic';g.fillStyle=c;g.fillText(s,x,y);return g.measureText(s).width;
}
function clip(x,y,w,h){g.beginPath();g.rect(x,y,w,h);g.clip()}
function star(x,y,r,angle,c){g.save();g.translate(x,y);g.rotate(angle);for(let n=0;n<6;n++){rect(-r,-r*.094,2*r,r*.188,r*.035,c);g.rotate(Math.PI/6)}g.restore()}
function arrow(x,y,r,c,d){
 circle(x,y,r,c);g.save();g.translate(x,y);g.scale(r/44,r/44);
 line(0,17,0,-16,4,d);line(-15,-1,0,-16,4,d);line(15,-1,0,-16,4,d);g.restore()
}
const mono=(s,x,y,sz=17,col=grey,align='left')=>text(s,x,y,sz,col,400,align,.035,'Mono');
const mid=(s,x,y,size,c=ink,w=550)=>text(s,x,y,size,c,w,'center');
const blue='#ada5ff',red='#ff7650',teal='#7adbd1',pink='#f9b9d1';
const colors=[lime,blue,red,teal,pink];
const names=['After Hours','Paper Planes','Slow Orbit','New Light','Still Water'];
const cities=['Helsinki','London','Berlin','Tokyo','Other'];
const days=[813,1035,1210,922,1324,1488,1098,1432,1398,1887,1720,1536,1114,1523,1710,1988,1420,1908,1942,2175,1775,2030,1825,2420,2160,2781,3840,3100,2638,3010];
const number=x=>Math.round(x).toLocaleString('en-US');
const sum=a=>a.reduce((x,y)=>x+y,0);
function split(total,ratios){
 const a=ratios.slice(0,-1).map(k=>Math.round(total*k));return [...a,total-sum(a)]
}
function data(day){
 const plays=day<0?sum(days.slice(-state.range)):days[day];
 const weights=day===26?[.55,.18,.13,.09,.05]:[.39,.24,.17,.12,.08];
 const tracks=day<0?names.map((_,i)=>days.slice(-state.range).reduce((a,v,j)=>a+data(30-state.range+j).tracks[i],0)):split(plays,weights);
 const total=state.track<0?plays:tracks[state.track];
 const ratios=[[.42,.24,.16,.11,.07],[.32,.29,.2,.11,.08],[.28,.25,.23,.14,.1],[.37,.28,.16,.12,.07],[.33,.25,.22,.11,.09]];
 const selected=state.track;
 const location=day<0?cities.map((_,i)=>days.slice(-state.range).reduce((a,v,j)=>a+data(30-state.range+j).location[i],0)):selected>=0?split(total,ratios[selected]):cities.map((_,i)=>tracks.reduce((a,n,k)=>a+split(n,ratios[k])[i],0));
 return {plays,tracks,total,location};
}
let state={range:7,day:-1,track:-1,view:0,changed:-10,hover:-1};
let targets=[];
function action(id,t){
 if(id==='overview'){state.view=0;state.day=-1;state.track=-1}
 if(id==='tracks'){state.view=1;state.track=-1}
 if(id==='cities'){state.view=2}
 if(id==='7'||id==='30'){state.range=Number(id);state.day=-1;state.track=-1;state.view=0}
 if(id.startsWith('bar')){state.day=Number(id.slice(3));state.track=-1;state.view=1}
 if(/^track[0-4]$/.test(id)){state.track=Number(id.slice(5));state.view=2}
 state.changed=t;state.hover=-1;
}
function target(id,x,y,w,h){targets.push({id,x,y,w,h})}
function hit(x,y){return targets.find(v=>x>=v.x&&x<=v.x+v.w&&y>=v.y&&y<=v.y+v.h)?.id}
function cover(i,x,y,s){
 g.save();g.translate(x,y);g.scale(s/100,s/100);g.beginPath();g.roundRect(0,0,100,100,8);g.clip();rect(0,0,100,100,0,colors[i]);
 if(i===0){g.translate(50,50);g.rotate(-.63);for(let k=-6;k<=6;k++)rect(k*9-3,-44+Math.abs(k)*2,6,88-Math.abs(k)*4,3,ink);circle(0,0,17,colors[i]);circle(0,0,10,ink)}
 if(i===1)for(let k=0;k<5;k++)rect(16*k-17,85-17*k,51,78,0,ink);
 if(i===2){for(let k=0;k<7;k++){g.beginPath();g.ellipse(50,50,45,13,k*.45,0,7);g.strokeStyle=ink;g.lineWidth=3;g.stroke()}}
 if(i===3)star(50,50,46,.2,ink);
 if(i===4)for(let k=0;k<7;k++){circle(50,90,81-k*11,k%2?pink:ink)}
 g.restore()
}
function dashboard(t){
 targets=[];
 const age=t-state.changed, p=pop(age,0,.68);
 const d=data(state.day);
 rect(0,0,1600,900,0,'#fbfbf7');
 for(let i=0;i<5;i++){const h=[17,31,43,27,15][i];rect(59+i*8,57-h/2,5,h,2.5,ink)}
 text('Tempo',110,69,34,ink,710);
 ['Overview','Tracks','Cities'].forEach((label,i)=>{
   const x=[439,633,805][i];const active=state.view===i;
   if(active)rect(x,30,170,54,27,ink);
   mid(label,x+85,65,23,active?paper:grey,560);target(label.toLowerCase(),x,30,170,54)
 });
 mono('DEMO DATA',1542,64,16,grey,'right');
 line(0,112,1600,112,1.3,'#dedfd8');
 const name=state.day<0?'June '+(31-state.range)+' – 30':'June '+(state.day+1);
 const context=state.track>=0?names[state.track]+'  /  '+name:name;
 mono(context.toUpperCase(),61,173,19,grey);
 text(['Plays','Top tracks','Plays by city'][state.view],58,250+14*(1-p),66,ink,650);
 if(state.view===0){
   rect(1246,181,292,62,31,'#ebece6');
   [7,30].forEach((n,i)=>{
    const x=1250+i*143;
    if(state.range===n)rect(x,185,141,54,27,'white');
    mid(n+' days',x+70,221,22,state.range===n?ink:grey,570);
    target(String(n),x,181,142,62)
   });
   rect(60,295,1480,540,36,ink);
   text(number(d.plays*pop(age,0,.65)),109,414,82,paper,595);
   mono('TOTAL PLAYS',114,456,17,'#bfc1b6');
   const start=30-state.range,step=1374/state.range;
   for(let j=start;j<30;j++){
    const i=j-start,x=113+i*step, w=step*(state.range===7?.81:.72);
    const h=days[j]/3840*311*pop(age,.012*i,.69+.012*i);
    const active=state.hover===j;
    const bx=x+(step-w)/2;
    rect(bx,751-h,w,Math.max(.1,h),Math.min(w/2,h/2,12),active?paper:j===26?lime:'#85847f');
    target('bar'+j,x,751-h,step,h+7);
    if(state.range===7||i%5===0||i===29)mid(String(j+1),x+step/2,793,20,'#c7c7c1',450)
   }
   if(state.hover>=start&&state.hover<30){
    const j=state.hover,x=Math.max(254,Math.min(1347,113+(j-start+.5)*step));
    const y=751-days[j]/3840*311-88;
    rect(x-137,y,274,62,18,lime);
    mid('Jun '+(j+1)+'   /   '+number(days[j])+' plays',x,y+40,22,ink,620)
   }
 }else if(state.view===1){
   text(number(d.plays)+' plays',1536,238,34,grey,520,'right');
   for(let i=0;i<5;i++){
    const q=pop(age,.055*i,.055*i+.58),y=298+109*i+20*(1-q);
    g.save();g.globalAlpha=q;
    line(60,y,1540,y,1.3,'#d7d9d3');
    mono('0'+(i+1),66,y+62,20);
    cover(i,137,y+17,74);
    text(names[i],241,y+67,34,ink,570);
    rect(683,y+46,483,15,7,'#e7e8e1');
    rect(683,y+46,Math.max(1,483*d.tracks[i]/d.tracks[0]*q),15,7,i===0?'#99c617':ink);
    text(number(d.tracks[i]),1414,y+65,30,ink,540,'right');
    text('↗',1491,y+66,31,grey);g.restore();
    target('track'+i,60,y,1480,108)
   }
 }else{
   rect(60,292,1480,550,36,ink);
   let a=-Math.PI/2;
   for(let i=0;i<5;i++){
    const amount=d.location[i]/d.total, span=amount*2*Math.PI;
    const q=pop(age,.1*i,.1*i+.67);
    g.beginPath();g.arc(422,565,194,a,a+Math.max(0,(span-.028)*q));g.strokeStyle=colors[i];g.lineWidth=57;g.lineCap='butt';g.stroke();a+=span;
    const y=413+i*80;
    g.save();g.globalAlpha=q;
    circle(837,y-9,9,colors[i]);text(cities[i],869,y,31,paper,510);
    text(number(d.location[i]*q),1300,y,30,paper,540,'right');mono(Math.round(amount*100)+'%',1463,y,23,'#bdbeb5','right');
    if(i<4)line(828,y+29,1464,y+29,1,'#383938');g.restore()
   }
   mid(number(d.total*p),422,582,66,paper,600);mono('PLAYS',422,624,16,'#c6c7bc','center')
 }
}
