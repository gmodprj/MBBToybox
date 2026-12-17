(()=>{
const root=document.getElementById('order-camp-review')
const rows=[
['dragon','용 기사단',80],['lion','사자 기사단',85],['immortal','불멸군단',30],['windriders','어풍군단',0],['valkyrie','발키리 자매단',35],['griffon','그리폰 기사단',79],['falcon','매 기사단',12],['raven','까마귀 창 용병단',65],['radiant','광휘의 십자가 기사단',40],['clarion','나팔부름 기사단',45],
['dawn','새벽 기사단',100],['ebony','흑단 건틀릿 기사단',-10],['shadow','그림자 군단',100],['silvermist','은빛안개 순찰단',0],['eventide','황혼 기사단',85],['phoenix','불사조 기사단',100],['shadowwolves','그림자 늑대 기사단',0],['scorpion_assassin','전갈 암살단',0],['kraken','크라켄 광신도 기사단',0]]
const tones=['#1d593c','#872920','#593a5a','#8b5531','#293d7b','#612e22','#803427','#313440','#b59746','#204d55','#263f68','#30252a','#543557','#316952','#69274b','#9c2718','#343e42','#735226','#225563']
const glyphs=['✧','♜','♞','✥','✠','♛','✦','♞','✙','✥','☀','✠','♜','✦','☾','✧','◆','✥','✷']
const local=root.dataset.local==='flags'
function emblem(i){
 if(local)return '<img class="mark" src="../../../../build/order_banners/png/'+rows[i][0]+'.png" alt="'+rows[i][1]+' 깃발">'
 return '<svg class="mark" aria-hidden="true" viewBox="0 0 76 164"><path d="M6 5H70V154L38 132 6 154Z" fill="'+tones[i]+'" stroke="#392412" stroke-width="2"/><path d="M11 12H65V144L38 125 11 144Z" fill="none" stroke="#e1bc75" stroke-width="2"/><path d="M14 15H62V138L38 121 14 138Z" fill="none" stroke="#daba7e" stroke-width=".7"/><path d="M38 22L44 32 38 42 32 32Z M38 101L43 108 38 115 33 108Z" fill="#e7c177"/><circle cx="38" cy="70" r="22" stroke="#edcf8c" fill="none"/><text x="38" y="81" font-size="32" text-anchor="middle" fill="#ffe6a5">'+glyphs[i]+'</text><path d="M3 5H73" stroke="#a98140" stroke-width="6"/></svg>'
}
const button=(key,text,disabled=false,css='')=>'<button type="button" data-op="'+key+'" class="'+css+'" '+(disabled?'disabled':'')+'>'+text+'</button>'
const views=[]
for(const box of root.querySelectorAll('.oc')){
 const kind=box.dataset.kind
 const s={id:10,flag:-1,tab:false,page:'view'}
 const design={accent:'#155333'}
 function render(){
  const i=s.id, start=i<10?0:10, n=rows[i][1], rel=rows[i][2], member=i===10, ok=member||rel>=80
  const grid=kind==='C'||kind==='B'&&s.tab, showFlag=kind!=='B'||s.tab
  const which=j=>s.flag===j?'사용 중':j===10?'소속':rows[j][2]>=80?'사용 가능':'잠김'
  const current=s.flag===-1?'일반 깃발':rows[s.flag][1]
  const head='<h2>기사단 현황과 깃발</h2><div class="band"><span>현재 소속　새벽 기사단</span><span>현재 깃발　'+current+'</span></div>'
  const tabs=kind==='B'?'<div class="actions"><button data-op="status" aria-pressed="'+!s.tab+'">관계와 퀘스트</button><button data-op="flags" aria-pressed="'+s.tab+'">깃발 변경</button></div>':''
  const list=rows.slice(start,start+10).map((r,k)=>{
   const j=start+k
   const name=(j===10?'* ':'')+r[1]
   return '<button data-op="pick'+j+'" aria-pressed="'+(i===j)+'" class="'+(grid?'tile':'row')+'">'+(grid?emblem(j)+'<b>'+name+'</b><span>관계 '+r[2]+'</span><span>'+which(j)+'</span>':'<span>'+name+'</span><span>관계 '+r[2]+' / '+(j===10?7:0)+'급</span>')+'</button>'
  }).join('')
  const picker='<div class="plate"><div class="pair"><span class="smalltitle">'+(grid?'깃발':'기사단')+' 목록　'+(start?2:1)+'/2쪽</span>'+button('page',start?'이전':'다음')+'</div><div class="well '+(grid?'grid':'')+'">'+list+'</div><div class="muted">* 현재 소속 기사단</div></div>'
  const note=member?'소속 기사단':ok?'관계 조건 충족':'가입 또는 관계 '+(80-rel)+' 추가 필요'
  const flagState='<div class="'+(ok?'good':'bad')+'">'+note+'</div>'
  const facts='<div class="summary">'+(showFlag?emblem(i):'')+'<div class="facts"><h3>'+n+'</h3><div class="pair"><span>관계</span><b class="'+(rel>=0?'good':'bad')+'">'+rel+'</b></div><div class="pair"><span>계급</span><b>'+(member?'기사단장 (7)':'없음 (0)')+'</b></div><div class="pair"><span>계급 점수</span><b>'+(member?'1060':'0　(다음까지 30)')+'</b></div><div class="pair"><span>지부 거점</span><b>'+(member?1:i%3)+'곳</b></div>'+(showFlag?flagState:'<span class="muted">'+(member?'소속 기사단':'소속 아님')+'</span>')+'</div></div>'
  const quest='<div class="plate quest"><h3>기사단장 퀘스트</h3><div class="pair good"><span>6/6단계　기사단장 완료</span><span>요새 재건 완료</span></div><div>맡긴 기사단　새벽 기사단</div><div>시작 거점　발롱브레</div><div>요새 근처　하이클리프 성</div></div>'
  const large='<div class="plate large"><h3>'+n+'</h3>'+emblem(i)+'<b>관계 '+rel+'</b>'+flagState+'</div>'
  const desc=kind==='B'&&s.tab?large:facts+quest
  const foot='<div class="foot">'+button('back','뒤로')+(showFlag?'<div class="actions">'+button('reset','일반 깃발로 복귀',s.flag<0)+button('apply',!ok?'잠김':s.flag===i?'사용 중':'깃발 적용',!ok||s.flag===i,ok&&s.flag!==i?'go':'')+'</div>':'<span class="muted">관계가 음수이면 기사단 대화 시 제명될 수 있습니다.</span>')+'</div>'
  const view=head+tabs+'<div class="layout '+(grid?'gallery':'')+'">'+picker+'<div class="right" aria-live="polite">'+desc+'</div></div>'+(showFlag?'<div class="hint">가입한 기사단 또는 관계 80 이상인 기사단의 깃발을 내 부대에 적용할 수 있습니다.</div>':'')+foot
  const camp='<h2>모드 기능</h2><div class="band">야영지　〉　행동을 취하기　〉　모드 기능을 연다</div><div class="plate menu"><div class="muted">기사단 관련 메뉴 발췌</div>'+button('view','기사단 현황과 깃발')+button('settings','기사단 요새 설정')+'</div>'
  const settings='<h2>기사단 요새 설정</h2><div class="band">야영지에서 연 기존 설정 화면</div><div class="plate menu"><b>기사단 요새 기능 사용</b><div>수치 설정　·　군사 지휘 설정</div><div>치트　·　설정 파일</div><div class="muted">시안에서는 복귀 경로만 확인할 수 있습니다.</div></div><div class="foot">'+button('back','완료')+'</div>'
  box.innerHTML='<div class="sheet">'+(s.page==='view'?view:s.page==='camp'?camp:settings)+'<div class="hint">검토용 예시　·　'+(local?'기존 깃발':'문양은 예시')+'　·　게임에 저장되지 않음</div></div>'
 }
 views.push({s,kind,render})
 box.addEventListener('click',e=>{
  const b=e.target.closest('button[data-op]')
  if(!b||b.disabled)return
  const op=b.dataset.op
  if(op.startsWith('pick'))s.id=Number(op.slice(4))
  else if(op==='page')s.id=s.id<10?10:0
  else if(op==='apply'&&(s.id===10||rows[s.id][2]>=80))s.flag=s.id
  else if(op==='reset')s.flag=-1
  else if(op==='flags'||op==='status')s.tab=op==='flags'
  else if(op==='back')s.page='camp'
  else if(op==='settings'||op==='view')s.page=op
  render()
  const target=box.querySelector('[data-op="'+op+'"]:enabled')||box.querySelector('button[aria-pressed=true]')||box.querySelector('button:enabled')
  target?.focus({preventScroll:true})
  if(window.openai?.setWidgetState)window.openai.setWidgetState({modelContent:null,privateContent:Object.fromEntries(views.map(v=>[v.kind,{...v.s}]))}).catch(()=>{})
 })
 render()
 if(globalThis.Tweak){const t=new Tweak({container:box,onChange:()=>box.style.setProperty('--green',design.accent)});t.addColorPicker(design,'accent',{label:'소속과 퀘스트 강조색',reference:'--green'})}
}
function restore(data){
 for(const {s,kind,render} of views){
  const x=data?.privateContent?.[kind]
  if(!x||!Number.isInteger(x.id)||!rows[x.id]||!Number.isInteger(x.flag)||x.flag< -1||x.flag>=rows.length||!['view','camp','settings'].includes(x.page))continue
  Object.assign(s,{id:x.id,flag:x.flag,page:x.page,tab:!!x.tab});render()
 }
}
restore(window.openai?.widgetState)
window.addEventListener('openai:set_globals',e=>restore(e.detail?.globals?.widgetState))
})()
