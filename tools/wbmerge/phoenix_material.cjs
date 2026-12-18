// Procedural B finish for the two local BC1 atlases. Coordinates are texel
// centres, top-left origin. Copy all unrelated blocks, including distant mips.
'use strict';
const fs = require('node:fs');
const clamp = x => Math.max(0, Math.min(1, x));
function finish(hand, x, y, rgb) {
  // Back plate widens towards the knuckles. The shin narrows at the ankle.
  const along = hand ? x : y;
  const a = hand ? 124 : 75, b = hand ? 158 : 146;
  const t = clamp((along - a) / (b - a));
  const half = hand ? 12 - 3*t : 14 - 3*t;
  const across = Math.abs(hand ? y - 36 - 1.6*t : x - (154 + 12*t));
  const inside = Math.min(along-a, b-along, half-across);
  if (inside <= 0) return rgb;
  // Steel pinstripe inside the rim. Keep wear, highlights, seams and rivets.
  const stripe = Math.abs(half-across-2.65);
  const coverage = clamp(inside*1.5) * clamp((stripe-.72)*2);
  const lum = (rgb[0]+2*rgb[1]+rgb[2])/4;
  const relief = (lum - (hand ? 113 : 72)) * (hand ? .55 : .9);
  const tone = clamp(Math.min(t*6, (1-t)*6, (inside-1)/3, (b-along-5)/4));
  const target = [50+20*tone+relief,18+5*tone+relief*.46,15+2*tone+relief*.38];
  return rgb.map((v,k)=>{
    const steel = hand ? v*.66 : v;
    return steel+(Math.max(0,target[k])-steel)*coverage;
  });
}
function unpack(n) {
  return [Math.round((n>>11)*255/31),Math.round(((n>>5)&63)*255/63),Math.round((n&31)*255/31)];
}
function pack([r,g,b]) {
  return Math.round(r*31/255)<<11 | Math.round(g*63/255)<<5 | Math.round(b*31/255);
}
function palette(a,b) {
  const x=unpack(a), y=unpack(b);
  const mix = t=>x.map((v,k)=>Math.round(v*t+y[k]*(1-t)));
  return a>b ? [x,y,mix(2/3),mix(1/3)] : [x,y,mix(.5),[0,0,0]];
}
function dist(p,q) {
  return (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2;
}
function encode(out, offset, pixels) {
  // Minimise squared colour error over the block's own RGB565 endpoint pairs.
  const candidates = [...new Set(pixels.map(pack))];
  if (candidates.length===1) candidates.push(candidates[0]^1);
  let best=Infinity;
  for(const a of candidates) for(const b of candidates) {
    if(a<=b) continue;
    const pal=palette(a,b);
    let cost=0, bits=0;
    for(let j=0;j<16;j++) {
      let delta=Infinity, index=0;
      for(let i=0;i<4;i++) {
        const e=dist(pixels[j],pal[i]);
        if(e<delta) {delta=e; index=i;}
      }
      bits |= index << (2*j);
      cost+=delta;
      if(cost>=best) break;
    }
    if(cost<best) {
      best=cost;
      out.writeUInt16LE(a,offset);
      out.writeUInt16LE(b,offset+2);
      out.writeUInt32LE(bits>>>0,offset+4);
    }
  }
}
function build(src, hand) {
  if(src.length!==43832 || src.toString('ascii',84,88)!=='DXT1' ||
     src.readUInt32LE(12)!==256 || src.readUInt32LE(16)!==256 || src.readUInt32LE(28)!==9)
    throw Error('Expected 256x256 BC1 with 9 mip levels');
  const out=Buffer.from(src);
  let offset=128;
  for(let size=1; size<=256; size*=2) {
    const width=256/size;
    for(let y=0;y<width;y+=4) for(let x=0;x<width;x+=4,offset+=8) {
      const a=src.readUInt16LE(offset), b=src.readUInt16LE(offset+2);
      const pal=palette(a,b), indices=src.readUInt32LE(offset+4);
      let changed=false;
      const pixels=[];
      for(let j=0;j<16;j++) {
        const idx=(indices>>>(2*j))&3;
        const original=pal[idx];
        const u=Math.min(width-1,x+j%4)*size, v=Math.min(width-1,y+(j>>2))*size;
        // Integrate coverage at base resolution against this level's relief.
        const sum=[0,0,0];
        for(let m=0;m<size;m++) for(let n=0;n<size;n++) {
          const c=finish(hand,u+m+.5,v+n+.5,original);
          for(let k=0;k<3;k++) sum[k]+=c[k];
        }
        const result=sum.map(z=>Math.round(z/(size*size)));
        if(dist(original,result)>0) changed=true;
        pixels.push(result);
      }
      // Preserve sub-block mip tails verbatim, including unused alpha indices.
      if(changed && width>=4) {
        if(a<=b && Array.from({length:16},(_,k)=>(indices>>>(2*k))&3).includes(3))
          throw Error('Transparent BC1 block in paint area');
        encode(out,offset,pixels);
      }
    }
  }
  if(offset!==src.length) throw Error('Mip length mismatch');
  return out;
}
const part=process.argv[2];
if(!['hand','leg'].includes(part)) throw Error('Expected hand or leg');
process.stdout.write(build(fs.readFileSync(0),part==='hand'));
