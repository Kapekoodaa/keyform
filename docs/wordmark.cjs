// Run from the repository root after installing the example dependencies.
// node docs/wordmark.cjs | ffmpeg -y -v error -f rawvideo -pix_fmt rgba -s 1080x300 -r 30 -i - -vf "split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none" -loop 0 docs/keyform.gif
const {createCanvas,GlobalFonts}=require('../example/node_modules/@napi-rs/canvas');
GlobalFonts.registerFromPath('example/fonts/Inter.ttf','Inter');
const canvas=createCanvas(1080,300), g=canvas.getContext('2d');
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*x*(10+x*(6*x-15))};
for(let i=0;i<150;i++){
  const t=i/30;
  g.fillStyle='#d1ff57';
  g.fillRect(0,0,1080,300);
  g.fillStyle='#131514';
  g.font='720 142px Inter';
  g.letterSpacing='0px';
  const word='Keyform', w=[...word].reduce((a,c)=>a+g.measureText(c).width,0);
  g.save();
  g.translate(540-w/2-22,145);
  const twist=ease((t-1.42)/1.12);
  g.rotate(twist*Math.PI);
  for(let n=0;n<6;n++){
    g.rotate(Math.PI/6);
    const reach=59-24*Math.sin(twist*Math.PI)**2*(n%2);
    g.fillRect(-reach,-8,2*reach,16);
  }
  g.restore();
  let x=540-w/2+81;
  for(let n=0;n<word.length;n++){
    const u=t-1.65-n*.065;
    const dy=155*ease(u/.76);
    g.save();g.beginPath();g.rect(0,76,1080,155);g.clip();
    for(const offset of [0,155])g.fillText(word[n],x,195+offset-dy);
    x+=g.measureText(word[n]).width;
    g.restore();
  }
  process.stdout.write(canvas.data());
}
