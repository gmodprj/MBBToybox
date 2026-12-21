// Offline mockups only. All ids are local to this view.
const variant = document.body.className, B = variant === 'B', C = variant === 'C'
const pageSize = B ? 10 : 12
const app = document.querySelector('article')
const all = window.entries
const labels = ['전체','세력','인물','병종','장비']
const factions = all.filter(r=>r.k===1)
const priority = [7,8,9,10,11,12,13,14,15,16,17,18,19,29,30,31,32,33,34]
const rank = i=>priority.includes(i)?priority.indexOf(i):50+i
factions.sort((a,b)=>rank(a.s)-rank(b.s))
const groups = new Map([[-1,'전체 세력'],...factions.map(r=>[r.s,r.n+(r.s===48?' (사건)':'')])])
const esc = v=>String(v).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const fmt = n=>Number(n).toLocaleString('ko-KR')
const div = (cl,s)=>'<div class="'+cl+'">'+s+'</div>'
const btn = (action,title,current=false,off=false,tip='')=>'<button type="button" data-id="'+action+'"'+(current?' aria-pressed="true"':'')+(off?' disabled':'')+(tip?' title="'+esc(tip)+'"':'')+'>'+title+'</button>'
const mark = '<svg class="seal" viewBox="0 0 48 48" aria-hidden="true"><path d="M6 6H42V42H6ZM11 13L35 37M32 37H36V32M10 17V12L15 12M11 32Q11 36 15 35Q32 33 35 15Q35 11 31 11M13 35L35 13" fill="none" stroke="currentColor" stroke-width="1.9"/></svg>'
// Landscape drawn from layered ridgelines. No game textures or network resources.
function mountains(){
 let seed=701
 const rand=()=>((seed=seed*16807%2147483647)/2147483647)
 let out='<svg class="hills" viewBox="0 0 560 108" preserveAspectRatio="none" aria-hidden="true"><circle cx="356" cy="47" r="29" fill="#b94931" opacity=".83"/>'
 for(let k=0;k<4;k++){
  let points='M0 112', y=100
  for(let x=0;x<=560;x+=2){
   let h=94+9*k-(13*Math.sin(x*.034+k*5)+10*Math.cos(x*.061+k)+28+24*Math.cos(x*.015-3+k*.39))*Math.min(x/170,1)
   y=y*.66+.34*h+4*rand()-2
   points+='L'+x+' '+Math.round(y)
   if(y<104 && rand()<.35)out+='<path stroke="currentColor" stroke-width="1" opacity=".12" d="M'+x+' '+y+'l-8 16"/>'
  }
  out+='<path d="'+points+'V112Z" fill="currentColor" opacity="'+(.16+.14*k)+'"/>'
 }
 return out+'<path d="M270 27q8 0 11 5q2-5 10-6 M250 38q6 0 8 4q2-4 8-5 M304 19q5 0 7 3q2-3 6-4" stroke="currentColor" stroke-width="1.7" fill="none"/></svg>'
}
const art=mountains()
let group=7, query='후예', tab=0, page=0, sel=0, opened=false, pane=0, leftTop=0
function field(r,key){
 return r.t.find(v=>v.startsWith(key+'   '))?.slice(key.length).trim()||''
}
function sub(r){
 return r.k===4?r.t[0].split('   ')[0]:r.k===1?r.t[0]:field(r,'소속')
}
function detail(r){
 const t=r.t, people=r.k===2||r.k===3
 const line=(k,v)=>v?div('pair','<b>'+esc(k)+'</b><span>'+esc(v)+'</span>'):''
 const section=(k,v)=>'<h3>'+k+'</h3>'+v
 const grid=(values,skills=false)=>div(skills?'stats':'gear',values.split(', ').map(s=>{
  let m=skills&&s.match(/^(.+) (\d+)$/)
  return m?'<span>'+esc(m[1])+'<b>'+m[2]+'</b></span>':'<span>'+esc(s)+'</span>'
 }).join(''))
 let head=div('lead','<small>'+labels[r.k]+' &nbsp; / &nbsp; '+esc(sub(r))+'</small><h2>'+esc(r.n)+'</h2>')
 let a='',b='',toggle=''
 if(people){
  let gear=field(r,'장비'), skills=field(r,'기술')
  a=(r.k===2?line('역할',t[0]):'')+line('출현',t.at(-1))+line('승급',field(r,'승급'))+line('부대 포함',field(r,'부대 포함'))
  a+=section('장비',grid(gear))
  b=section('기술',grid(skills,true))
  if(B){
   toggle=div('toggle',btn('info','기본 / 장비',!pane)+btn('skills','기술',pane))
   if(pane)a=''
   else b=''
  }
 }else if(r.k===4){
  a=line('기본가',fmt(t[0].split('기본가 ')[1]))+line('요구 조건',field(r,'요구')||'없음')
  const notes=t.slice(1).filter(p=>!p.includes('   '))
  if(notes.length)a+=section('효과와 사용',notes.map(p=>'<p>'+esc(p)+'</p>').join(''))
  a+=section('이용 구분',line('전체 아이템 상점',field(r,'전체 아이템 상점'))+line('병종 공방',field(r,'병종 공방')))
  b=section('관련 세력',grid(field(r,'관련 세력')))+section('착용자',grid(field(r,'착용자')))
 }else{
  a=section('소속과 부대',t.slice(1,3).map(p=>'<p>'+esc(p)+'</p>').join(''))
  b=section('중립 세력',line('국가화',t[3])+line('등록',t[4]))
 }
 return '<section class="detail">'+head+toggle+div('scroll',div('details',div('part',a)+div('part',b)))+div('ids','원본 '+r.s+' &nbsp; / &nbsp; 등록 '+r.id)+'</section>'
}
function draw(){
 const byName=all.filter(r=>r.n.includes(query))
 const base=byName.filter(r=>group===-1||r.g.includes(group))
 const data=base.filter(r=>!tab||r.k===tab)
 const n=data.length, last=Math.max(0,Math.ceil(n/pageSize)-1)
 const start=page*pageSize
 const rows=data.slice(start,start+pageSize)
 const active=rows[sel]
 const back=btn('back',opened?'목록으로':'뒤로')
 let header='<header>'+art+mark+'<h1>천현열전 도감</h1><span>야영지 &nbsp; / &nbsp; 외교와 세력</span>'+(B?back:'')+'</header>'
 if(all.length!==2610)header=header.replace('야영지','예시 자료 &nbsp; / &nbsp; 야영지')
 const counts=labels.map((v,i)=>i?base.filter(r=>r.k===i).length:base.length)
 const tabs=div('tabs',labels.map((v,i)=>btn('tab'+i,v+' <em>'+fmt(counts[i])+'</em>',tab===i)).join(''))
 const select='<select aria-label="세력 선택">'+Array.from(groups,([id,name])=>'<option value="'+id+'"'+(group===id?' selected':'')+'>'+esc(name)+'</option>').join('')+'</select>'
 const search='<form>'+(B?'':select)+'<input aria-label="이름 검색" maxlength="40" placeholder="이름 검색" value="'+esc(query)+'"><button type="submit">검색</button>'+btn('reset','초기화')+'</form>'
 const filters=div('filters',C?search+tabs:tabs+search)
 const list=B?'<aside><h3>소속 세력</h3>'+div('rail',Array.from(groups,([id,name])=>btn('group'+id,esc(name),group===id)).join(''))+'</aside>':''
 const title=div('caption','<strong>'+(B?'검색 결과':esc(groups.get(group))+' &nbsp; / &nbsp; '+labels[tab])+'</strong><span>'+fmt(n)+'건</span>')
 const result=rows.map((r,i)=>{
  let content='<span>'+esc(r.n)+'</span><small>'+labels[r.k]+'</small>'
  if(C)content='<em>'+String(i+start+1).padStart(2,'0')+'</em>'+content+'<b>'+esc(sub(r))+'</b>'
  return btn('row'+i,content,sel===i,false,r.n+' / '+labels[r.k]+' / '+r.id)
 }).join('')
 const empty=div('empty','<h2>검색 결과가 없습니다.</h2><p>세력이나 분류를 바꾸거나 이름을 다시 입력하세요.</p>'+btn('reset','전체 목록 보기'))
 const catalog='<section class="results">'+title+(n?div('rows',result):empty)+'</section>'
 const pageButtons=div('pages',btn('first','처음',false,!page)+btn('prev','이전',false,!page)+'<b>'+(n?page+1:0)+' / '+(n?last+1:0)+'</b>'+btn('next','다음',false,page===last)+btn('last','끝',false,page===last))
 const status=n?fmt(start+1)+' - '+fmt(start+rows.length)+' / '+fmt(n)+'건':'0건'
 let body=div('content',list+catalog+(!C&&active?detail(active):''))
 let footer='<footer><span>'+status+'</span>'+pageButtons+(B?'':back)+'</footer>'
 if(opened){
  body=div('content open',detail(active))
  footer='<footer><span>'+esc(groups.get(group))+' / '+labels[tab]+'</span>'+div('pages',btn('prior','이전 항목',false,start+sel===0)+'<b>'+fmt(start+sel+1)+' / '+fmt(n)+'</b>'+btn('later','다음 항목',false,start+sel+1===n))+back+'</footer>'
 }
 app.innerHTML=header+(opened?'':filters)+body+footer
 const rail=app.querySelector('.rail')
 if(rail)rail.scrollTop=leftTop
 app.onsubmit=e=>{e.preventDefault();query=app.querySelector('input').value.trim();resetPage()}
 app.onchange=e=>{if(e.target.matches('select')){group=+e.target.value;resetPage()}}
 app.onclick=e=>{
  const id=e.target.closest('button')?.dataset.id
  if(!id)return
  if(rail)leftTop=rail.scrollTop
  if(id==='back'){
   if(opened){opened=false;draw();return}
   app.innerHTML=header.replace(back,'')+div('parent','<h2>외교와 세력</h2><p>시안에서 돌아온 위치입니다.</p>'+btn('return','천현열전 도감')+'<a href="codex.html">시안 비교</a>')
   app.onclick=e=>{if(e.target.dataset.id==='return')draw()}
   return
  }
  if(id==='reset'){tab=leftTop=0;group=-1;query='';return resetPage()}
  if(id.startsWith('group')){group=+id.slice(5);return resetPage()}
  if(id.startsWith('tab')){tab=+id.slice(3);return resetPage()}
  if(id.startsWith('row')){sel=+id.slice(3);opened=C;pane=0}
  else if(id==='skills'||id==='info')pane=Number(id==='skills')
  else if(opened){
   let j=start+sel+(id==='prior'?-1:1)
   page=Math.floor(j/pageSize);sel=j%pageSize
  }else{
   page=({first:0,prev:page-1,next:page+1,last})[id]
   sel=pane=0
  }
  draw()
 }
}
function resetPage(){page=sel=pane=0;opened=false;draw()}
document.addEventListener('keydown',e=>{if(e.key==='Escape')app.querySelector('[data-id=back]')?.click()})
draw()
