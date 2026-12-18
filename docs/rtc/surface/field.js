(()=>{
const root=document.getElementById('landform18')
const panels=Array.from(root.querySelectorAll('[data-mode]'))
const shared={zoom:150,gap:10,alpha:30,contour:true,tint:true,old:false,scene:'초지'}
const tones=[[62,123,190],[89,171,177],[164,181,116],[218,171,79],[233,126,41]]
const clamp=(v,a,b)=>Math.max(a,Math.min(v,b))
const hill=(x,y)=>Math.exp(-x*x-y*y)
function relief(x,y){
 return 39*hill((x-.75+.13*y)/.166,(y-.24)/.30)+20*hill((x-.92)/.34,(y-.74)/.21)
 +18*hill((x-.05)/.31,(y-.14)/.17)-24*hill((x-.32-.09*Math.sin(7*y))/.14,(y-.58)/.39)
 + 4.8*Math.sin(9*x+2*y)*Math.sin(9*y-1.7*x)+1.2*Math.sin(22*x+10*y)
}
const start=relief(.5,.77)
const high=(x,y)=>relief(x,y)-start
const grid=new Float32Array(25*17)
for(let j=0;j<17;j++)for(let i=0;i<25;i++)grid[j*25+i]=high(i/24,j/16)
function plane(x,y){
 const l=clamp(x*24,0,23.999),k=clamp(y*16,0,15.999),u=l%1,v=k%1,n=Math.floor(k)*25+Math.floor(l),a=grid[n],b=grid[n+1],c=grid[n+25],d=grid[n+26]
 return u+v<=1?a+u*(b-a)+v*(c-a):d+(1-u)*(c-d)+(1-v)*(b-d)
}
const seeds=new Float32Array(256*256)
let seed=59067
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
for(let i=0;i<seeds.length;i++)seeds[i]=rand()-.5
const grain=(x,y)=>seeds[(x&255)+256*(y&255)]
function noise(x,y){
 let l=Math.floor(x),k=Math.floor(y),u=x-l,v=y-k
 return (grain(l,k)*(1-u)+grain(l+1,k)*u)*(1-v)+(grain(l,k+1)*(1-u)+grain(l+1,k+1)*u)*v
}
function render(p){
 const mode=+p.dataset.mode,c=p.querySelector('canvas'),w=c.clientWidth,h=c.clientHeight
 if(!w||!h)return
 const s=shared,snow=s.scene==='설원',night=s.scene==='야간',z=150/s.zoom,has=s.zoom>=80,lines=has&&s.contour,tint=has&&s.tint
 const zoom=s.zoom,ratio=Math.min(1.6,Math.max(1,1150/w)),W=c.width=Math.round(w*ratio),H=c.height=Math.round(h*ratio)
 const ctx=c.getContext('2d'),img=ctx.createImageData(W,H),px=img.data,old=s.old,A=mode===0&&!old
 const screen=(x,y)=>[(.5+(x-.5)*z)*w,(.5+(y-.5)*z)*h]
 let field=new Float32Array(W*H)
 for(let j=0;j<H;j++){
  const y=(j/H-.5)/z+.5
  for(let i=0;i<W;i++){
   let x=(i/W-.5)/z+.5
   field[j*W+i]=A?plane(x,y):high(x,y)
  }
 }
 const mix=(a,b,u)=>a+(b-a)*u
 for(let j=0;j<H;j++){
  let y=(j/H-.5)/z+.5
  for(let i=0;i<W;i++){
   let x=(i/W-.5)/z+.5,n=j*W+i,hh=field[n],dx=field[n+(i<W-1?1:0)]-hh,dy=field[n+(j<H-1?W:0)]-hh
   let shade=clamp((dx*W*z*.00093+dy*H*z*.00078),-.32,.27)
   let dirt=noise(x*14,y*11)*36+noise(x*63,y*43)*20+noise(x*147,y*113)*14+grain(i,j)*21
   let rock=clamp((hh-14)/22+.28*noise(x*42,y*35),0,1)
   let path=Math.abs(x-.49-.055*Math.sin(y*7)-.025*Math.cos(y*19))
   if(path<.005) dirt+=(1-path/.005)*44
   let light=(night?.56:1)*(1+shade),a=s.alpha*.01*(mode===2&&!old?.78:1)
   let band=clamp(Math.floor(hh/10)+2,0,4),next=band,lerp=0
   if(!A&&!old){
    const v=clamp(hh/10+1.5,0,4)
    band=Math.floor(v);next=Math.min(4,band+1);lerp=v-band
    if(mode===2)lerp=lerp*lerp*(3-2*lerp)
   }
   if(old){
    const gx=x*24,gy=y*16
    if(Math.abs(gx%1-.5)>.28||Math.abs(gy%1-.5)>.285)a=0
    const q=Math.floor(gx)+25*Math.floor(gy)
    next=band=clamp(Math.floor((grid[q]+grid[q+1]+grid[q+25]+grid[q+26])/40)+2,0,4)
   }
   const level=Math.round(hh/s.gap),d=Math.abs(hh-s.gap*level)/Math.max(.0001,Math.hypot(dx,dy)*ratio)
   const major=level%2===0, thick=mode===2?(major?1.35:.46):mode===0?.64:(major?.94:.58)
   let line=lines?clamp(thick+.39-d,0,1):0
   if(lines&&old)line=(d<1.08&&((Math.abs(dx)>Math.abs(dy)?j:i)/ratio)%9<2.2)?1:0
   const halo=lines&&!old?clamp(thick+1-d,0,1)*.24:0
   const base=snow?[193,203,211]:night?[61,83,116]:[91,105,78]
   for(let m=0;m<3;m++){
    let v=(base[m]+dirt+rock*[28,13,23][m])*light
    if(tint)v=mix(v,mix(tones[band][m],tones[next][m],lerp)*(1+shade*.7),a*(night?.9:1))
    v=mix(v,snow?249:17,halo)
    px[4*n+m]=mix(v,snow?39:((mode===2&&major&&!old)?[255,224,144][m]:[251,244,215][m]),line*(old?.96:.87))
   }
   px[n*4+3]=255
  }
 }
 ctx.putImageData(img,0,0);ctx.scale(W/w,H/h)
 seed=134
 function polygon(pts,col){
  ctx.fillStyle=col;ctx.beginPath();for(const v of pts)ctx.lineTo(v[0],v[1]);ctx.closePath();ctx.fill()
 }
 for(let i=0;i<1850;i++){
  let u=rand(),v=rand(),r=rand(),e=noise(u*10,v*9)
  if(e<.06||Math.abs(u-.49-.055*Math.sin(v*7)-.025*Math.cos(v*19))<.025)continue
  const [x,y]=screen(u,v),l=(2.2+r*5)*Math.min(z,2)*Math.min(1,w/600)
  polygon([[x-l*.27,y],[x+l*.24,y],[x+l*1.18,y+.72*l]],'#07152450')
  for(let b=0;b<3;b++){
   let a=y-b*l*.23,f=l*(.39-.065*b)
   polygon([[x-f,a],[x+f,a],[x,a-l*.62]],night?'#15242c':snow?'#4e646c':'#21372c')
   polygon([[x-f,a],[x+.03*l,a-.15*l],[x,a-.62*l]],snow?'#e3e8ed':night?'#364a54':'#455f43')
  }
 }
 function stamp(txt,x,y,color,sz=12){
  ctx.font='600 '+sz+'px Malgun Gothic, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle'
  let len=ctx.measureText(txt).width+14
  ctx.fillStyle='#142423e6';ctx.fillRect(x-len/2,y-10,len,20);ctx.fillStyle=color;ctx.fillText(txt,x,y+.5)
 }
 function group(u,v,cols,rows,ang,ink,label,count){
  let [cx,cy]=screen(u,v),sep=Math.min(6,w/148)*Math.min(1.8,z),r=Math.max(1.1,sep*.405)
  ctx.save();ctx.translate(cx,cy);ctx.rotate(ang)
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
   if(j*cols+i>=count)break
   const x=(i-(cols-1)/2)*sep,y=(j-(rows-1)/2)*sep*1.26
   ctx.fillStyle='#101e22';ctx.fillRect(x-1.1,y,2.2,r*1.9)
   ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.strokeStyle='#0d2024';ctx.lineWidth=1.25;ctx.stroke();ctx.fillStyle=ink;ctx.fill()
  }
  ctx.restore()
  if(label&&cx>56&&cx<w-56&&cy>100&&cy<h-55)stamp(label,cx,cy-(rows*.66+cols*.5*Math.abs(Math.sin(ang)))*sep-14,'#faf4dc',w<530?11:12)
 }
 group(.46,.24,19,5,-.18,'#ff6868','',91)
 group(.70,.32,10,4,.33,'#ff6868','',40)
 group(.17,.44,10,4,.25,'#849efa','',40)
 group(.25,.65,23,8,-.33,'#ffe536',w>600?'4 기마 궁수  (166)':'',166)
 group(.49,.61,25,7,.18,'#58e2f1','2 궁병  (166)',166)
 group(.57,.80,19,8,-.15,'#9fde77',w>510&&z<1.3?'3 기병  (150)':'',150)
 group(.718,.57,13,3,-.43,'#f9bd83','',37)
 if(has&&(lines||tint)&&w>560&&z<1.5){
  for(let [u,v] of [[.34,.39],[.70,.18],[.64,.43]]){
   let [x,y]=screen(u,v),m=Math.floor((A?plane:high)(u,v))
   if(y>53&&y<h-70&&x>40&&x<w-70)stamp((m>0?'+':'')+m+' m',x,y,'#e9e2c6',11)
  }
 }
 p.querySelector('.key').style.display=lines||tint?'flex':'none'
 p.querySelector('.bands').hidden=!tint;p.querySelector('.step').hidden=!lines;p.querySelector('.step').textContent='간격 '+s.gap+' m'
 p.querySelector('.hint').textContent=!has?'80 m 미만 · 지형 표시 꺼짐':old?'B4 간격 모사':lines||tint?'지형 표시 중':'지형 표시 꺼짐'
}
function update(){
 for(const p of panels){
  for(let el of p.querySelectorAll('[name]')){if(el.type==='checkbox')el.checked=shared[el.name];else el.value=shared[el.name]}
  p.querySelector('output').textContent=shared.zoom+' m'
  if(!p.hidden)render(p)
 }
}
function restore(state){
 const v=state?.privateContent
 if(!v)return
 for(const k of ['old','contour','tint'])if(typeof v[k]==='boolean')shared[k]=v[k]
 for(const [k,vals] of Object.entries({gap:[5,10,20],scene:['초지','설원','야간'],alpha:[10,20,30,40,50]}))if(vals.includes(v[k]))shared[k]=v[k]
 if(v.zoom>=50&&v.zoom<=150&&v.zoom%10===0)shared.zoom=Number(v.zoom)
 update()
}
function save(){
 if(window.openai?.setWidgetState)window.openai.setWidgetState({modelContent:null,privateContent:{...shared}}).catch(()=>{})
}
root.addEventListener('input',e=>{
 const t=e.target
 if(!Object.hasOwn(shared,t.name))return
 shared[t.name]=t.type==='checkbox'?t.checked:t.name==='scene'?t.value:+t.value
 update();save()
})
update();restore(window.openai?.widgetState)
window.addEventListener('openai:set_globals',e=>restore(e.detail?.globals?.widgetState))
const ro=new ResizeObserver(()=>update())
for(const p of panels)ro.observe(p.querySelector('canvas'))
if(globalThis.Tweak){
 const t=new Tweak({container:root,onChange:update})
 t.addToggle(shared,'old',{label:'기존 B4 모사'})
 t.addSlider(shared,'zoom',{label:'카메라 높이',min:50,max:150,step:10,unit:'m'})
 t.addToggle(shared,'tint',{label:'고저차 색상'})
 t.addToggle(shared,'contour',{label:'등고선'})
}
})()
