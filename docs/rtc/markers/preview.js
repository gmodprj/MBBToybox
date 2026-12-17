// 문서용 비교 도면. 게임과 통신하지 않는다.
const el = id => document.getElementById(id)
const design = document.body.dataset.design, mixed = design === 'a', rim = design === 'b'
const raw = '8d5220 34c6e4 569619 ffe500 990099 99fe80 9deffe fecb9d b19c9c 5555ff ff0000'
const bright = 'edaa64 52ddf3 91d950 ffe500 ed70e8 99fe80 9deffe fecb9d cdbbbb 8398ff ff5858'
const color = (rim ? bright : raw).split(' ').map(v => '#'+v)
const mapColor = raw.split(' ').map(v => '#'+v)
const names = ['1 보병','2 궁병','3 기병','4 기마 궁수','5 동료','6','7','8','9','우군','적군']
const radius = mixed ? 2.5 : rim ? 3.5 : 4.5
let phase='battle',height='far',groups='five'
const field=el('field')
el('legend').innerHTML=names.map((n,i)=>'<span><i style="background:'+color[i]+'"></i>'+n+'</span>').join('')
function ctx(id,w,h){
  const c=el(id)
  c.width=w;c.height=h
  return c.getContext('2d')
}
function disc(c,x,y,r,fill){
  c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=fill;c.fill()
}
function unit(c,x,y,k){
  if(height==='near')return
  if(!mixed)disc(c,x,y,radius,rim?'#0b1420':'#fff9e9')
  disc(c,x,y,mixed?radius:radius-1.1,color[k])
}
function troops(c,deploy){
  // 좌표는 첨부 장면에서 줄의 양 끝과 중심을 눈으로 짚은 값이다.
  const labels=deploy?[[110,379,308,400],[511,378,640,397],[1114,367,1230,389],[1225,592,1267,617],[1231,676,1376,699]]:
    [[619,489,748,508],[554,552,698,574],[866,724,1012,749],[1098,585,1299,609],[1264,650,1393,672],[0,559,548,920]]
  function line(k,n,cols,x0,x1,fn,dx,dy){
    for(let i=0;i<n;i++){
      const r=Math.floor(i/cols),t=i%cols/(cols-1),x=x0+(x1-x0)*t+r*dx,y=fn(t)+dy*r
      if(x>1574&&y>470 || x<760&&y>785)continue
      if(labels.some(([l,t,r,b])=>x+radius>=l&&x-radius<=r&&y+radius>=t&&y-radius<=b))continue
      unit(c,x,y,k)
    }
  }
  if(!deploy){
    c.save();c.translate(0,-23)
    line(0,29,15,1274,1369,t=>692-25*t-4*Math.sin(t*3),3,6)
    line(1,108,36,488,787,t=>576+24*t-22*Math.sin(t*3),-3,8)
    line(2,150,30,728,1144,t=>722-33*t+19*Math.sin(t*3),3,16)
    line(3,149,50,963,1420,t=>624-27*t+14*Math.cos(t*6),2,9)
    line(4,75,25,584,783,t=>519-13*Math.sin(Math.PI*t),1,6)
    c.restore()
  }else{
    line(0,34,17,455,735,t=>403-14*t,1,10)
    line(1,166,34,1050,1300,t=>353+39*t,-2,10)
    line(2,76,19,12,314,t=>788-97*t-14*Math.sin(3*t),-4,24)
    line(3,74,19,37,366,t=>414-37*t-13*Math.sin(t*3),6,12)
    line(4,166,21,1046,1449,t=>581+39*t,6,33)
  }
  // 가상 적군과 우군
  line(10,43,15,871,986,t=>274+12*Math.sin(5*t),3,7)
  line(10,18,9,1007,1088,t=>291+13*t,0,8)
  line(9,31,16,688,827,t=>313-14*t,4,9)
}
function mini(c){
  c.scale(c.canvas.width/420,c.canvas.height/296)
  c.fillStyle='#192335';c.fillRect(0,0,420,296)
  c.lineWidth=1;c.strokeStyle='#2b384a'
  for(let i=1;i<7;i++){c.beginPath();c.moveTo(i*60,0);c.lineTo(i*60,296);c.stroke()}
  for(let i=1;i<5;i++){c.beginPath();c.moveTo(0,i*59);c.lineTo(420,i*59);c.stroke()}
  const coords=[[295,146],[186,184],[245,236],[366,196],[114,159],[53,213],[96,266],[321,273],[375,100]]
  const n=groups==='five'?5:9
  for(let k=0;k<n+2;k++){
    const [x,y]=k<n?coords[k]:k===n?[105,103]:[198,34]
    for(let i=0;i<(k===n+1?41:20);i++){
      const xx=x-30+(i%10)*4.9, yy=y+8+Math.floor(i/10)*5+Math.sin(i*.7)*2
      disc(c,xx,yy,2.1,mapColor[k<n?k:k===n?9:10])
    }
  }
  for(let i=0;i<n;i++){
    let [x,y]=coords[i]
    if(groups==='stack'){x=245;y=193}
    const u=groups==='stack'?x+((i%3)-1)*48:x+13
    const v=groups==='stack'?y-105+Math.floor(i/3)*32:y-24
    c.strokeStyle='#dfd6bc';c.lineWidth=1.5;c.beginPath();c.moveTo(x,y);c.lineTo(u-14,v+9);c.stroke()
    disc(c,x,y,2.25,'#fff8d8')
  }
  for(let i=0;i<n;i++){
    const x=groups==='stack'?245+((i%3)-1)*48:coords[i][0]+13
    const y=groups==='stack'?88+Math.floor(i/3)*32:coords[i][1]-24
    const dark=rim || mixed&&i>=3
    c.fillStyle=dark?'#0c1924':color[i];c.strokeStyle=dark?color[i]:'#08121d';c.lineWidth=1.5
    c.beginPath();c.rect(x-14,y-12,28,24);c.fill();c.stroke()
    if(rim){c.fillStyle=color[i];c.fillRect(x-13,y-11,4,22)}
    c.textAlign='center';c.textBaseline='middle'
    c.fillStyle=dark||[0,4].includes(i)?'#fff8df':'#091323'
    c.font='bold 18px "Segoe UI Symbol",Arial'
    c.fillText(mixed&&i<3?['⚔','➶','♞'][i]:String(i+1),x+(rim?1:0),y+1)
  }
}
function paint(){
  const deploy=phase==='deploy',w=deploy?1911:1916,h=deploy?1001:1009
  el('stage').style.aspectRatio=w+'/'+h
  field.style.top=deploy?'0':'-2.38%'
  const c=ctx('dots',w,h);troops(c,deploy)
  const map=ctx('map',840,592);mini(map)
  const zoom=ctx('zoom',960,676);zoom.drawImage(el('map'),0,0,960,676)
  const s=ctx('sample',900,246)
  s.fillStyle='#273245';s.fillRect(0,0,900,246)
  s.drawImage(el('dots'),650,215,480,131,0,0,900,246)
  s.textAlign='center';s.font='bold 21px Malgun Gothic';s.fillStyle='#fff4dc'
  if(height==='far'){s.fillText('우군',207,220);s.fillText('적군',618,220)}
  else s.fillText('최대 높이 미만 · 색원 숨김',450,125)
  el('state').textContent=groups==='five'?'5기':groups==='nine'?'9기':'같은 목표 9기'
  document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',[phase,height,groups].includes(b.id)))
}
function change(id){
  if(['battle','deploy'].includes(id)){
    phase=id;field.hidden=false
    field.src='../../../build/rtc_markers_preview/'+phase+'.png'
  }else if(['near','far'].includes(id))height=id
  else groups=id
  paint()
}
field.onerror=()=>{field.style.display='none';field.alt='로컬 캡처 없음'}
field.onload=()=>{field.style.display='block'}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>change(b.id))
change('battle')
