(()=>{
const root=document.getElementById('rtc-review')
const samples=Array.from(root.querySelectorAll('.rv-field'))
const states=[]
const save=()=>{if(window.openai?.setWidgetState)window.openai.setWidgetState({privateContent:{views:states.map(s=>[s.dir,s.done])}}).catch(()=>{})}
function loadState(value,i,s){
 const v=value?.privateContent?.views?.[i]
 if(Array.isArray(v)&&Number.isInteger(v[0])&&v[0]>=0&&v[0]<8&&typeof v[1]==='boolean'){s.dir=v[0];s.done=v[1]}
}
samples.forEach((box,index)=>{
 const mode=box.dataset.mode,canvas=box.querySelector('canvas'),ctx=canvas.getContext('2d')
 const state={dir:1,done:false,diameter:1}
 states.push(state)
 loadState(window.openai?.widgetState,index,state)
 let bg,w,h,d,small
 function terrain(){
  bg=document.createElement('canvas'); bg.width=canvas.width;bg.height=canvas.height
  const c=bg.getContext('2d'); c.scale(d,d)
  let seed=719
  function random(){seed=seed*16807%2147483647;return seed/2147483647}
  const sky=c.createLinearGradient(0,0,0,h)
  sky.addColorStop(0,'#48534a');sky.addColorStop(.45,'#343f2c');sky.addColorStop(1,'#222f24')
  c.fillStyle=sky;c.fillRect(0,0,w,h)
  for(let i=0;i<72;i++){
   const x=w*random(),y=h*random(),r=40+115*random(),g=c.createRadialGradient(x,y,0,x,y,r)
   g.addColorStop(0,i%3?'#a19a5a25':'#061b24a0');g.addColorStop(1,'#26311e00')
   c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
  }
  for(let i=0;i<17500;i++){
   c.fillStyle=i%3?'#0b1b1a25':'#daca9220'
   c.fillRect(random()*w,random()*h,.4+random()*2,.4+random()*1.6)
  }
  for(let j=0;j<340;j++){
   const x=random()*w,y=random()*h
   if(x>w*.05&&x<w*.93&&y>h*(.06+.055*Math.sin(x*.027))&&y<h*.95)continue
   const size=4+random()*8+y/h*4
   c.fillStyle='#0d191ab0';c.beginPath();c.ellipse(x+5,y+2,size*.91,3,-.31,0,Math.PI*2);c.fill()
   for(let t=0;t<3;t++){
    const a=size*(.44-.07*t),b=y-4*t
    c.fillStyle=['#122522','#1b3027','#294033'][t]
    c.beginPath();c.moveTo(x-a,b);c.lineTo(x,b-size*.9);c.lineTo(x+a,b);c.fill()
   }
  }
  const shade=c.createRadialGradient(w/2,h*.52,10,w/2,h*.52,w*.73)
  shade.addColorStop(0,'#131f1a00');shade.addColorStop(1,'#08172196');c.fillStyle=shade;c.fillRect(0,0,w,h)
 }
 function show(){
  w=canvas.clientWidth;h=canvas.clientHeight
  if(!w||!h)return
  d=Math.min(2,window.devicePixelRatio||1);small=w<500
  if(!bg||canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
   canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);terrain()
  }
  ctx.setTransform(1,0,0,1,0,0);ctx.drawImage(bg,0,0);ctx.scale(d,d)
  const a=state.dir*Math.PI/4,scale=Math.min(w/650,h/365),z=Math.max(.62,scale)
  const x=w*.635,y=h*.51,fx=Math.sin(a),fy=-Math.cos(a)
  const point=(r,f)=>[x+(r*Math.cos(a)+f*fx)*scale,y+(r*Math.sin(a)+f*fy)*scale*.82]
  function line(pts,col,thick,dash=[]){
   ctx.beginPath();ctx.setLineDash(dash)
   pts.forEach(([u,v],i)=>i?ctx.lineTo(u,v):ctx.moveTo(u,v))
   ctx.strokeStyle=col;ctx.lineWidth=thick;ctx.stroke();ctx.setLineDash([])
  }
  function circle(u,v,r,col){
   ctx.beginPath();ctx.arc(u,v,r,0,Math.PI*2);ctx.fillStyle=col;ctx.fill()
  }
  function tag(u,v,text,col){
   ctx.font='600 '+(small?11:14)+'px "Malgun Gothic",sans-serif'
   const bw=ctx.measureText(text).width+16
   u=Math.min(w-bw/2-4,Math.max(bw/2+4,u))
   ctx.fillStyle='#101e20ed';ctx.fillRect(u-bw/2,v-12,bw,24)
   ctx.fillStyle=col;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,u,v)
  }
  function troops(count,cols,step,origin,ink,turn=0){
   for(let i=0;i<count;i++){
    const r=(i%cols-(cols-1)/2)*step,f=-Math.floor(i/cols)*step
    const [u,v]=origin?point(r,f):[w*.18+(r*Math.cos(turn)-f*Math.sin(turn))*scale,h*.41-(r*Math.sin(turn)+f*Math.cos(turn))*scale*.82]
    const rad=Math.min(step*.40*scale,2.7*z)*state.diameter
    circle(u+.8,v+1.3,rad+1,'#121a18bb');circle(u,v,rad+.57,'#0b191b');circle(u,v,rad,ink)
   }
  }
  troops(150,15,8,false,'#a4de70',.18)
  tag(w*.18,h*.41-26*z-7,'3 기병 (150)','#e9eed8')
  const gold='#ffe4a1',mint='#8cefd9',white='#fff3cf'
  if(state.done){troops(332,28,6,true,'#68deee')}
  else {
   const left=point(-81,0),right=point(81,0)
   if(mode==='C'){
    const path=[left,right,point(81,-66),point(-81,-66),left]
    ctx.beginPath();path.forEach(([u,v],i)=>i?ctx.lineTo(u,v):ctx.moveTo(u,v));ctx.fillStyle='#4ddbb21a';ctx.fill()
    line(path,mint,1.8,[5,4])
   }
   if(mode!=='A'){
    line([left,right],'#0a211d',5);line([left,right],mint,2.5)
    for(const r of [-81,81])line([point(r,-9),point(r,7)],white,2)
   }
   const end=point(0,100)
   line([point(0,0),point(0,89)],gold,2.7,[3,4])
   ctx.beginPath();ctx.moveTo(...end);ctx.lineTo(...point(-8,78));ctx.lineTo(...point(8,78));ctx.fillStyle=gold;ctx.fill()
   circle(x,y,5,'#263427');circle(x,y,3,gold)
  }
  const ty=Math.max(27,y-99*scale-18)
  tag(x,ty,'2 궁병 (332)',mint)
  ctx.font='12px "Malgun Gothic"';ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillStyle='#f5e7c9'
  ctx.fillText(state.done?'배치 후  ·  앞줄 기준':'끌기 중  ·  정면 지정',13,h-18)
  box.querySelector('output').textContent=['↑','↗','→','↘','↓','↙','←','↖'][state.dir]+' '+state.dir*45+'°'
  const toggle=box.querySelector('[data-view]')
  toggle.textContent=state.done?'끌기 보기':'배치 결과'
  toggle.setAttribute('aria-pressed',String(state.done))
  canvas.setAttribute('aria-label',mode+'안, 궁병 332명, 정면 '+state.dir*45+'도, '+(state.done?'배치 후':'끌기 미리보기'))
 }
 box.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>{state.dir=(state.dir+8+Number(b.dataset.step))%8;show();save()})
 box.querySelector('[data-view]').onclick=()=>{state.done=!state.done;show();save()}
 new ResizeObserver(show).observe(canvas)
 window.addEventListener('openai:set_globals',e=>{loadState(e.detail?.globals?.widgetState,index,state);show()})
 show()
 if(globalThis.Tweak)new Tweak({container:box,onChange:show}).addSlider(state,'diameter',{label:'시안 색원 배율',min:.8,max:1.1,step:.1})
})
})()
