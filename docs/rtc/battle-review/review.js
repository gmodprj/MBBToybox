// 문서 전용. 게임 좌표 1000 × 750 중 위쪽 395만 비교한다.
const el = id => document.getElementById(id)
const mode = document.querySelector('main').dataset.view
const field = el('field')
let phase = 'new', lines = true, tint = true
const buttons = [...document.querySelectorAll('[data-state]')]
const desc = {
  A:'두 버튼과 범례를 함께 29만큼 올립니다. 버튼의 가로 위치가 유지되고 배치 때와 안내 아래 여백이 같습니다.',
  B:'두 버튼을 오른쪽으로 125만큼 더 옮깁니다. 높이색과 이전 시작 버튼의 가로 범위가 겹칩니다.',
  C:'등고 간격을 버튼 옆 두 줄로 옮깁니다. 색띠 아래로 A안보다 19만큼 더 보입니다. 긴 문구의 폭을 확인해야 합니다.'
}
field.innerHTML = `
<svg id="land" width="1000" height="395" viewBox="0 0 1000 395" aria-hidden="true">
<defs>
<linearGradient id="grass" x2="0" y2="1"><stop stop-color="#536050"/><stop offset="1" stop-color="#252e29"/></linearGradient>
<linearGradient id="ramp" x2="0.85" y2="0.36"><stop stop-color="#5f8ac4"/><stop offset=".4" stop-color="#74a698"/><stop offset=".72" stop-color="#c4ae5a"/><stop offset="1" stop-color="#bc6c39"/></linearGradient>
<path id="hill" d="M-10 195 Q98 127 260 183 T600 152 T1010 123 L1010 405 H-10 Z"/>
<clipPath id="slope"><use href="#hill"/></clipPath>
</defs>
<path fill="#516175" d="M0 70L83 90 164 53 322 95 430 58 586 91 691 75 817 103 970 58 1000 63V395H0Z"/>
<path fill="#404f59" d="M0 132L205 104 375 162 558 132 658 157 844 95 1000 134V395H0Z"/>
<g id="trees" fill="#2c3a40" opacity=".72"></g>
<use href="#hill" fill="url(#grass)"/>
<use href="#hill" class="tint" fill="url(#ramp)" opacity=".35"/>
<g clip-path="url(#slope)" class="lines" fill="none" stroke="#ffedd0" stroke-width=".85" opacity=".59"></g>
</svg>
<div id="tips"><div>W A S D 이동　 Left Arrow Right Arrow 돌기　 휠 높이　 Left Shift 빠르게　 Shift+명령 대기열</div><div id="keys"></div><div>가운데 클릭 선택　 가운데 끌기 이동　 Up Arrow Down Arrow 속도 (Home 처음)　 N 수동 일제 사격　 M 발사　 , 자동</div></div>
<div id="deploy">배치 중　/　사격 중지　　 시작 지점에서 150 m 안을 클릭해 배치 (끌어서 방향 지정)</div>
<div id="map"><b>2</b> <b>1</b> <b>3</b><i>✹</i></div>
<button id="lines"></button><button id="tint"></button><button id="go">전투 시작 (Enter)</button>
<div id="interval"></div>
<div id="height"><span>시작점 기준 (m)</span><span>-10 미만</span><span>-10~0</span><span>0~10</span><span>10~20</span><span>20 이상</span></div>
<div id="bar"></div>
<span class="sample" style="left:23%;top:225px">-6 m</span>
<span class="sample" style="left:49%;top:217px">+3 m</span>
<span class="sample" style="left:72%;top:200px">+12 m</span>
<span style="left:45%;top:251px">2 궁병 (346)</span>`
for(let i=0;i<26;i++){
  const y = 97+i*13
  field.querySelector('.lines').insertAdjacentHTML('beforeend',
    `<path d="M-5 ${y} Q140 ${y-68+i*1.4} 305 ${y+5} T616 ${y-18-i*2} T1010 ${y-90+i*1.3}"/>`)
}
for(let i=0;i<106;i++){
  const x=(i*177)%1010, y=147+20*Math.sin(i*11)+22*Math.sin(x/178), h=18+(i*17)%35
  el('trees').insertAdjacentHTML('beforeend',`<path d="M${x} ${y-h} l-9 ${h} h18 Z"/>`)
}
for(let i=0;i<31;i++){
  const unit = document.createElement('span')
  unit.className = 'troop'
  unit.innerHTML = '<i></i>'
  unit.style.left = (12+32*i)+'px'
  unit.style.top = (345-0.15*(i-13)**2)+'px'
  field.append(unit)
}
const asset = new Image()
asset.onload = () => {
  field.style.setProperty('--flag','url("../../../build/order_banners/png/phoenix.png")')
  field.classList.add('asset')
}
if(location.protocol === 'file:') asset.src = '../../../build/order_banners/png/phoenix.png'
function locate(id,x,y,width,height){
  Object.assign(el(id).style,{left:x+'px',top:(750-y-height)+'px',width:width+'px',height:height+'px'})
}
function render(){
  const deploy = phase==='deploy', up = phase==='new'
  const compact = up && mode==='C', dx = up && mode==='B' ? 125:0, dy = up?29:0
  const legend = el('key').checked
  for(const b of buttons) b.setAttribute('aria-pressed',b.dataset.state===phase)
  field.classList.toggle('no-lines',!lines)
  field.classList.toggle('no-tint',!tint)
  field.classList.toggle('crest',el('order').checked)
  el('keys').textContent = '1~9 대형 고르기 (Ctrl 더하고 빼기)　 0 전체　 왼쪽 클릭/끌기 '+(deploy?'배치':'이동')+'　 오른쪽 끌기 시점　 '+(deploy?'Enter 전투 시작':'V 돌격　 B 정지')+'　 F10 끝내기'
  el('deploy').hidden = el('go').hidden = !deploy
  locate('go',630,606,119,35)
  for(const [id,name,x,on] of [['lines','등고선',398,lines],['tint','높이색',514,tint]]){
    locate(id,x+dx,606+dy,110,35)
    el(id).textContent = name+'　'+(on?'켬':'끔')
    el(id).setAttribute('aria-pressed',on)
  }
  el('interval').hidden = !legend || !lines
  el('interval').innerText = '시작점 기준'+(compact?'\n':'　 ')+'등고 간격 5 m'
  if(compact) locate('interval',630,635,119,35)
  else locate('interval',394,588+dy,224,16)
  const lift = dy+(compact?19:0)
  el('bar').hidden = el('height').hidden = !legend || !tint
  locate('height',394,569+lift,325,15)
  locate('bar',498,564+lift,220,4)
  field.querySelectorAll('.sample').forEach(s=>s.hidden=!legend||!(lines||tint))
  const gap = (deploy?652:681)-(641+dy)
  el('gap').textContent=gap+' 단위 · 약 '+Math.round(gap*1009/750)+' px'
  el('note').textContent=up?desc[mode]:deploy?'배치 중 세 버튼은 그대로 둡니다. 시작하면 선택한 시안으로 넘어갑니다.':'현재는 배치 안내가 사라진 자리가 비어 있습니다. 개선 후 교전과 비교해 보세요.'
}
function resize(){
  const width=Math.max(el('crop').clientWidth,760)
  field.style.transform='scale('+(width/1000)+')'
  el('crop').style.height=(Math.ceil(width*395/1000)+(width>el('crop').clientWidth?18:0))+'px'
  if(width>el('crop').clientWidth) el('crop').scrollLeft=(width-el('crop').clientWidth)*.73
}
buttons.forEach(b=>b.onclick=()=>{phase=b.dataset.state;render()})
el('lines').onclick=()=>{lines=!lines;render()}
el('tint').onclick=()=>{tint=!tint;render()}
el('key').onchange=el('order').onchange=render
el('go').onclick=()=>{phase='new';render()}
window.addEventListener('keydown',e=>{
  if(e.key==='Enter' && !e.repeat && phase==='deploy'){
    e.preventDefault()
    el('go').click()
  }
})
window.addEventListener('resize',resize)
render()
resize()
