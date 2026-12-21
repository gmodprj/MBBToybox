// 검토용으로 선별한 원본 번호와 한국어 가칭. 게임 데이터에 연결하지 않는다.
const houses = ['전체 세력','대예 유민','여희씨','한 왕조']
const tabs = ['전체','세력','인물','병종','장비']
const more = [
  [9,'치우인','치우, 과보, 공공','형천의 부대 소속 대조'],
  [10,'명계','명계 천사','지도자와 보충 조건 확인'],
  [11,'이방인','은창 전위대','특수 장비와 출현 확인'],
  [12,'절교','신공표','영웅과 정예 병종 확인'],
  [13,'서백군','황비호','원본 부대의 혼성 병력 확인'],
  [14,'조가 왕군','비렴, 악래','원본 부대의 혼성 병력 확인'],
  [15,'진 북정군','백기, 몽염','진 왕조와 지휘 관계 확인'],
  [16,'자객의 뜻','형가','전용 지도자와 대화 확인'],
  [17,'조나라 유민','조괄','기병과 궁수 보충 확인'],
  [18,'초군','항우','정예 기병의 모집 조건 확인'],
  [19,'동이','동이 용사','지도자 부재 확인'],
  [30,'상 왕조','자이','출현과 건국 조건 검토'],
  [31,'하 왕조','우왕','출현과 건국 조건 검토'],
  [32,'진 왕조','영정','출현과 건국 조건 검토'],
  [33,'송 왕조','조구, 악비','출현과 건국 조건 검토'],
  [34,'주 왕조','희발','출현과 건국 조건 검토']
]
const records = [
  [1,1,7,'대예 유민','야외 세력','후예, 후예 친위대, 후예 부족민','영웅 출현과 국가화 조건 검토'],
  [1,2,202,'후예','영웅','후예 신궁, 후예 신전, 후예 대검','발사 효과 별도 검토. 곡사 보류'],
  [1,3,161,'후예 친위대','레벨 43','후예 일족의 활, 후예 신전, 의천검','모집 등급과 무기 숙련 확인'],
  [1,4,981,'후예 신궁','활','후예, 후예 신전','궁술과 발사 효과 확인. 곡사 보류'],
  [1,4,997,'후예 신전','화살','후예, 후예 친위대, 후예 신궁','화살집과 발사체 외형 확인'],
  [1,3,160,'후예 부족민','레벨 35','용수궁, 후예 신전','부대 편성과 탄약 확인'],
  [1,4,982,'후예 일족의 활','활','후예 친위대, 후예 신전','발사 효과 별도 검토. 곡사 보류'],
  [1,4,931,'후예 대검','양손 무기','후예','무기 숙련과 착용 조건 확인'],
  [2,1,8,'여희씨','야외 세력','여와, 여와 일족 궁수','영웅 출현과 국가화 조건 검토'],
  [2,2,203,'여와','영웅','여희씨 방패','고유 능력과 장비 조건 확인'],
  [2,3,165,'여와 일족 궁수','궁수','여희씨','전투 장비와 모집 등급 확인'],
  [2,4,887,'여희씨 방패','방패','여와','방패 기술과 착용 조건 확인'],
  [3,1,29,'한 왕조','왕조','유철, 한 향용','중립 출현과 건국 조건 검토'],
  [3,2,298,'유철','군주','한 왕조','중립 지도자와 군주 대화 확인'],
  [3,3,40,'한 향용','레벨 6','철제 단검, 한 왕조','첫 승급 대상과 모집 경로 확인'],
  [3,4,1010,'철제 단검','한손 무기','한 향용','장착 가능 칸과 숙련 확인']
]
for(const [id,name,links,note] of more){
  records.push([houses.length,1,id,name,id<29?'야외 세력':'왕조',links,note])
  houses.push(name)
}
const mode = document.body.className
const routes=['','중립 세력 국가화','지도와 대화','중립 국가 병영','상점과 병종 공방']
const per=5, byHouse=mode==='B', table=mode==='C'
let group=byHouse?1:0, type=0, page=0, query='', current=records[3]
const el=id=>document.getElementById(id)
const btn=(value,label,active)=>`<button data-action="${value}" aria-pressed="${active}">${label}</button>`
const mark=`<svg viewBox="0 0 100 100" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round">
<circle cx="50" cy="50" r="44" stroke-dasharray="1 5" stroke-width="2"/>
<path d="M20 49H84M71 44L84 49L71 54M16 44L23 49L16 54M22 44L29 49L22 54" stroke-width="2.5"/>
<path d="M32 14Q31 23 45 25Q64 28 61 49Q64 70 45 73Q31 75 32 84" stroke-width="4"/>
<path d="M32 14L18 49L32 84M38 23L45 16M38 75L45 82" stroke-width="1.4"/></svg>`
function render(){
  const scroll=document.querySelector('.houses')?.scrollTop||0
  const filter = byHouse?'':`<select aria-label="세력">${houses.map((x,i)=>`<option value="${i}" ${group===i?'selected':''}>${x}</option>`).join('')}</select>`
  el('control').innerHTML=filter+'<div class="tabs">'+tabs.map((x,i)=>btn('t'+i,x,i===type)).join('')+
    '</div><form class="search"><input aria-label="이름 검색" placeholder="이름 검색" maxlength="24"><button>검색</button><button type="button" data-action="reset">초기화</button></form>'
  document.querySelector('input').value=query
  const list=records.filter(([g,t,,n])=>(!group||g===group)&&(!type||t===type)&&n.includes(query))
  const shown=list.slice(page*per,page*per+per)
  if(!shown.includes(current)) current=shown[0]
  const groups=byHouse?'<div class="houses">'+houses.map((x,i)=>btn('g'+i,x,i===group)).join('')+'</div>':''
  const head=table?'<div class="columns"><span>이름</span><span>세력</span><span>분류</span><span>확인 경로</span></div>':''
  const rows=shown.map(r=>{
    const [g,t,,n]=r
    const data=table?`<span>${n}</span><span>${houses[g]}</span><span>${tabs[t]}</span><span>${routes[t]}</span>`:`<span>${n}</span><small>${tabs[t]}</small>`
    return btn('r'+records.indexOf(r),data,r===current).replace('<button','<button class="row"')
  }).join('')
  el('body').innerHTML=groups+head+'<div class="rows">'+(rows||'검색 결과가 없습니다.')+'</div>'+details(current)
  if(byHouse){
    const box=document.querySelector('.houses')
    box.scrollTop=scroll
    const selected=box.querySelector('[aria-pressed=true]')
    if(selected.offsetTop<box.scrollTop||selected.offsetTop+selected.offsetHeight>box.scrollTop+box.clientHeight)
      box.scrollTop=selected.offsetTop
  }
  el('total').textContent='목록 '+list.length+'건'
  el('pages').innerHTML=`<button data-action="prev" ${page?'':'disabled'}>이전</button> ${page+1} / ${Math.max(1,Math.ceil(list.length/per))} <button data-action="next" ${(page+1)*per>=list.length?'disabled':''}>다음</button>`
}
function details(row){
  if(!row) return '<div class="sheet">다른 이름이나 분류를 선택하세요.</div>'
  const [g,t,id,n,kind,links,note]=row
  if(table)return `<div class="sheet"><strong>${n}</strong> / ${kind} / 원본 ${id}<p>관련 항목　${links}</p><p>미확인　${note}</p></div>`
  return `<div class="sheet"><div class="hero">${mark}<div><small>${houses[g]} / ${tabs[t]}</small><h2>${n}</h2></div></div>
  <dl><dt>분류</dt><dd>${kind}</dd><dt>원본 번호</dt><dd>${id}</dd><dt>관련 항목</dt><dd>${links}</dd><dt>확인 경로</dt><dd>${routes[t]}</dd><dt>참고</dt><dd>${note}</dd><dt>등록 상태</dt><dd>미확인</dd></dl></div>`
}
document.addEventListener('submit',e=>{e.preventDefault();query=document.querySelector('input').value.trim();page=0;render()})
document.addEventListener('change',e=>{if(e.target.tagName==='SELECT'){group=Number(e.target.value);page=0;render()}})
document.addEventListener('click',e=>{
  const a=e.target.closest('button')?.dataset.action
  if(!a)return
  const i=Number(a.slice(1))
  if(a==='reset'){query='';type=group=page=0}
  else if(a==='prev')page--
  else if(a==='next')page++
  else if(a[0]==='t'){type=i;page=0}
  else if(a[0]==='g'){group=i;page=0}
  else current=records[i]
  render()
})
document.addEventListener('keydown',e=>{if(e.key==='Escape')location.href='index.html'})
render()
