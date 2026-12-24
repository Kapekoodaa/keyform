// All positions depend on time and index alone. Scrubbing needs no simulation history.
function fieldNoise(i, seed) {
  let n = Math.imul(i + 1, 0x9e3779b1) ^ seed;
  n = Math.imul(n ^ (n >>> 16), 0x7feb352d);
  n = Math.imul(n ^ (n >>> 15), 0x846ca68b);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}

function drawField(o, t) {
  const tau = 2 * Math.PI, { sin, cos } = Math;
  const dust = o.form === "dust", count = o.count ?? (dust ? 380 : 52);
  const a = clamp(o.amount ?? .45), spread = clamp(o.spread ?? .72);
  const phase = o.phase ?? (t - o.start) * .16, twist = o.twist ?? 1;
  const seed = o.seed ?? 1, width = o.stroke ?? (dust ? 3 : 1.6);
  const steps = 160, limit = clamp(o.progress ?? 1);
  if (!limit || width <= 0) return;
  c.save();
  c.strokeStyle = c.fillStyle;
  const alpha = c.globalAlpha;
  for (let j = 0; j < count; ++j) {
    const u = (j+.5)/count, v = u*2-1;
    const r = fieldNoise(3*j,seed), q = fieldNoise(3*j+1,seed);
    const p = fieldNoise(3*j+2,seed);
    const angle = tau*(phase + .065*r + v*twist*.18);
    c.globalAlpha = alpha*(.12+.88*p*p);
    if (dust) {
      if (u > limit) break;
      const travel = q+phase*(.25+.75*p);
      const f = travel-Math.floor(travel);
      const x = (r-.5)*spread*.82 + .09*a*sin(tau*(f*twist+q));
      c.globalAlpha *= sin(Math.PI*f);
      c.beginPath();
      c.arc(x*o.w,(.5-f)*o.h,width*(.15+p*p),0,tau);
      c.fill();
      continue;
    }
    c.lineWidth = width*(.36+.84*r);
    c.beginPath();
    for (let i=0; i<=Math.ceil(steps*limit); ++i) {
      const f = Math.min(limit,i/steps), theta = tau*f;
      let x, y;
      if (o.form === "threads") {
        x = f*2-1;
        const bend = sin(theta*1.25 + angle) + .29*cos(theta*3 - angle*1.4+v);
        y = .43*spread*v + .43*a*bend;
      } else if (o.form === "rings") {
        const radius = (.77 - .7*spread*(1-u)) *
          (1+a*(.2*sin(3*theta+angle)+.09*cos(7*theta-angle)));
        x = radius*cos(theta);
        y = radius*sin(theta);
      } else {
        const lat = v*spread*Math.PI/2;
        const d = .83+.11*a*sin(theta*5+angle)+.05*a*cos(3*theta-angle);
        const turn = phase*tau+.48*twist*v;
        const z = d*cos(lat)*sin(theta);
        x = d*cos(lat)*cos(theta);
        y = d*sin(lat)*cos(turn) + z*sin(turn);
      }
      c.lineTo(x*o.w/2,y*o.h/2);
    }
    if (o.form!=="threads" && limit===1) c.closePath();
    c.stroke();
  }
  c.restore();
}

// Composite only this layer's emission. The parent's mask and opacity apply once.
let sourceBuffer, haloBuffer;
function isolateLight() {
  if (!sourceBuffer || sourceBuffer.width!==canvas.width || sourceBuffer.height!==canvas.height) {
    sourceBuffer = document.createElement("canvas");
    haloBuffer = document.createElement("canvas");
    sourceBuffer.width = canvas.width;
    sourceBuffer.height = canvas.height;
    haloBuffer.width = Math.ceil(canvas.width/4);
    haloBuffer.height = Math.ceil(canvas.height/4);
  }
  const main = c;
  c = sourceBuffer.getContext("2d");
  c.reset();
  c.setTransform(main.getTransform());
  return main;
}
function emitLight(main, amount) {
  c = main;
  c.save();
  c.resetTransform();
  c.drawImage(sourceBuffer,0,0);
  c.filter = "none";
  c.shadowColor = "transparent";
  c.globalCompositeOperation = "screen";
  const alpha = c.globalAlpha;
  const halo = haloBuffer.getContext("2d");
  halo.reset();
  halo.drawImage(sourceBuffer,0,0,haloBuffer.width,haloBuffer.height);
  for (const [radius, gain] of [[10,.92],[54,.62]]) {
    c.filter = "blur("+Math.max(.5,radius*scale)+"px)";
    c.globalAlpha = clamp(alpha*gain*Math.min(2,amount));
    c.drawImage(haloBuffer,0,0,canvas.width,canvas.height);
  }
  c.restore();
}
