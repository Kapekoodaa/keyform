const canvas=document.querySelector('canvas'),g=canvas.getContext('2d');
const now=()=>performance.now()/1000;
let raf=0;
function refresh(){
 cancelAnimationFrame(raf);
 dashboard(now());
 if(now()-state.changed<1.15)raf=requestAnimationFrame(refresh)
}
function locate(event){
 const b=canvas.getBoundingClientRect();
 return hit((event.clientX-b.left)*1600/b.width,(event.clientY-b.top)*900/b.height)
}
canvas.onpointermove=e=>{
 const id=locate(e);
 canvas.style.cursor=id?'pointer':'default';
 const hover=id?.startsWith('bar')?Number(id.slice(3)):-1;
 if(hover!==state.hover){state.hover=hover;refresh()}
};
canvas.onpointerleave=()=>{state.hover=-1;refresh()};
canvas.onclick=e=>{const id=locate(e);if(id){action(id,now());refresh()}};
document.fonts.ready.then(refresh);
refresh();
