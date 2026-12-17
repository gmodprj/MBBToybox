(()=>{
  const root=document.getElementById("rtc-wheel")
  const el=q=>root.querySelector(q), c=el("canvas"), g=c.getContext("2d")
  const modes=Array.from(root.querySelectorAll("[data-ms]"))
  const saved=window.openai?.widgetState
  let duration=Number(root.dataset.ms||180), h=6000, target=6000, origin=6000, elapsed=0, last=0, running=0, timers=[]
  const bounded=x=>Math.min(15000,Math.max(150,x))
  const fmt=x=>(x/100).toFixed(2)
  const draw=()=>{
    const w=c.clientWidth, v=c.clientHeight
    if(!w||!v)return
    const d=Math.min(2,window.devicePixelRatio||1)
    if(c.width!==Math.round(w*d)||c.height!==Math.round(v*d)){c.width=Math.round(w*d);c.height=Math.round(v*d)}
    const style=getComputedStyle(root), ink=k=>style.getPropertyValue("--"+k).trim()
    g.setTransform(d,0,0,d,0,0)
    g.fillStyle=ink("card");g.fillRect(0,0,w,v)
    const scale=Math.min(w/540,v/280)*9000/(h+3000)
    g.save();g.translate(w/2,v*.52);g.scale(scale,scale*.83)
    g.fillStyle=ink("viz-series-1");g.globalAlpha=.085;g.fillRect(-1400,-900,2800,1800)
    const line=(x,y,ax,ay,bx,by,ex,ey,width,color,alpha)=>{
      g.beginPath();g.moveTo(x,y);g.bezierCurveTo(ax,ay,bx,by,ex,ey)
      g.lineWidth=width;g.strokeStyle=ink(color);g.globalAlpha=alpha;g.stroke()
    }
    for(let i=-10;i<=10;i++){
      line(-950,32*i-230,-100,32*i+390,60,32*i-390,990,32*i+140,1,"foreground",.09)
    }
    line(-740,-260,-170,180,60,-200,800,180,28,"viz-series-1",.35)
    line(-740,-260,-170,180,60,-200,800,180,18,"viz-series-1",.28)
    line(-460,380,25,-92,-120,160,420,-420,11,"card",.95)
    line(-460,380,25,-92,-120,160,420,-420,1.4,"foreground",.25)
    g.save();g.translate(29,-10);g.rotate(.66)
    g.fillStyle=ink("foreground");g.globalAlpha=.6;g.fillRect(-10,-22,20,44)
    g.fillStyle=ink("card");for(let i=-21;i<22;i+=5)g.fillRect(-8,i,16,4)
    g.restore()
    for(const [x,y] of [[-212,-70],[173,92],[290,-99],[-88,182],[-300,148],[36,-205],[469,130],[-393,-202]]){
      for(let i=0;i<43;i++){
        const a=x+Math.sin(i*5.69)*Math.sqrt(i)*9,b=y+Math.cos(i*5.69)*Math.sqrt(i)*6
        g.fillStyle=ink("green");g.globalAlpha=.28+(i%4)*.12;g.beginPath();g.moveTo(a,b-9);g.lineTo(a-4,b+2);g.lineTo(a+4,b+2);g.fill()
      }
    }
    const squad=(x,y,cols,rows,k,r)=>{
      g.save();g.translate(x,y);g.rotate(r)
      for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
        const a=(i-(cols-1)/2)*8,b=j*9
        g.fillStyle=ink("foreground");g.globalAlpha=.27;g.beginPath();g.ellipse(a+1,b+3,3.3,2,0,0,7);g.fill()
        g.fillStyle=ink(k);g.globalAlpha=1;g.beginPath();g.arc(a,b,h===15000?3/scale:2.6,0,7);g.fill()
      }g.restore()
    }
    squad(-60,54,16,4,"viz-series-1",.13);squad(75,55,12,3,"viz-series-2",-.19)
    squad(-9,-100,23,4,"red",-.12);squad(157,-149,10,3,"red",.33)
    squad(-202,118,12,4,"viz-series-1",.22);squad(22,192,22,4,"viz-series-2",.03)
    g.restore();g.globalAlpha=.7;g.strokeStyle=ink("foreground");g.lineWidth=1.2
    g.beginPath();g.moveTo(w/2-5,v*.52);g.lineTo(w/2+5,v*.52);g.moveTo(w/2,v*.52-5);g.lineTo(w/2,v*.52+5);g.stroke();g.globalAlpha=1
    el("[data-h]").textContent=fmt(h)
  }
  function tick(now){
    running=0
    elapsed=Math.min(duration,elapsed+Math.min(100,Math.max(0,Math.round(now-last))))
    last=now
    const left=duration-elapsed
    h=left?origin+Math.trunc((target-origin)*(duration*duration-left*left)/(duration*duration)):target
    draw()
    if(h!==target)running=requestAnimationFrame(tick)
  }
  function move(sign){
    if(duration&&(target-h)*sign>0){
      cancelAnimationFrame(running)
      tick(performance.now())
    }
    const base=(target-h)*sign<0?h:target
    const next=bounded(base+sign*(200+Math.floor(base*24/100)))
    if(next===target)return
    cancelAnimationFrame(running)
    origin=h;target=next;elapsed=0;last=performance.now()
    el("[data-target]").textContent="목표 "+fmt(target)+" m"
    if(duration&&h!==target)running=requestAnimationFrame(tick)
    else{h=target;draw()}
  }
  function stopDemo(){timers.forEach(clearTimeout);timers=[]}
  function begin(){
    stopDemo();cancelAnimationFrame(running)
    origin=target=h=6000;elapsed=0
    el("[data-target]").textContent="목표 60.00 m"
    draw()
  }
  function choose(ms){
    if(!modes.some(b=>Number(b.dataset.ms)===ms))return
    duration=ms
    modes.forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.ms)===ms)))
    begin()
  }
  modes.forEach(b=>b.onclick=()=>{
    choose(Number(b.dataset.ms))
    window.openai?.setWidgetState?.({modelContent:{previewMs:duration},privateContent:null})?.catch(()=>{})
  })
  window.addEventListener("openai:set_globals",e=>{
    const ms=e.detail?.globals?.widgetState?.modelContent?.previewMs
    if(ms!==undefined&&ms!==duration)choose(ms)
  })
  el('[data-action="play"]').onclick=()=>{
    begin();move(1)
    timers=[setTimeout(()=>move(1),90),setTimeout(()=>move(1),180)]
  }
  el('[data-action="up"]').onclick=()=>{stopDemo();move(1)}
  el('[data-action="down"]').onclick=()=>{stopDemo();move(-1)}
  c.addEventListener("wheel",e=>{
    if(e.ctrlKey||!e.deltaY)return
    e.preventDefault();stopDemo();move(e.deltaY<0?1:-1)
  },{passive:false})
  choose(saved?.modelContent?.previewMs??duration)
  new ResizeObserver(draw).observe(c)
})()
