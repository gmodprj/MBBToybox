// Offline prototypes only. Never read keys outside the active mock field.
const $ = s => document.querySelector(s)
const inline = document.body.dataset.design==='2'
const box=$('input'), hint=$('#hint')
const rows=window.entries.filter(x=>x.g.includes(7))
for(const [id,n,kind,base] of [[3225,'가죽 장갑','손',90],[4000,'오십련환도','한손 무기',2000],[4007,'의천검','한손 무기',3000],[4054,'용수궁','활',10000]])
  rows.push({id,n,k:4,t:[kind+'   /   기본가 '+base,'관련 세력   대예 유민']})
rows.sort((a,b)=>a.k===4&&b.k===4?a.id-b.id:0)
const ks=new Set(), decoder=new TextDecoder('euc-kr')
for(let i=176;i<=200;i++) for(let j=161;j<=254;j++)
  ks.add(decoder.decode(new Uint8Array([i,j])))
const initial='rRseEfaqQtTdwWczxvg'
const vowels='k o i O j p u P h hk ho hl y n nj np nl b m ml l'.split(' ')
const final=' r R rt s sw sg e f fr fa fq ft fx fv fg a q qt t T d w c z x v g'.split(' ')
function compose(src){
  const key=src.replace(/[A-Z]/g,c=>'REQTWOP'.includes(c)?c:c.toLowerCase())
  let view='',valid=true
  for(let i=0;i<key.length;){
    const start=i, lead=initial.indexOf(key[i])
    if(lead>=0 && vowels.includes(key[i+1])){
      i++
      let v=key[i++],t=''
      if(vowels.includes(v+key[i])) v+=key[i++]
      if(final.includes(key[i]) && !vowels.includes(key[i+1])){
        t=key[i++]
        if(final.includes(t+key[i])&&!vowels.includes(key[i+1])) t+=key[i++]
      }
      const s=String.fromCharCode(44032+(lead*21+vowels.indexOf(v))*28+final.indexOf(t))
      if(ks.has(s)){view+=s;continue}
    }else{
      const ch=src[i++]
      if(ks.has(ch)||/^[0-9 .-]$/.test(ch)){view+=ch;continue}
    }
    valid=false
    view+='['+src.slice(start,i)+']'
  }
  return {view,valid}
}
let shop=location.hash==='#shop', assisted=true, raw='', applied='', composing=false, cursor=0
const isDirect=()=>inline&&assisted
const getDraft=()=>assisted?compose(raw):{view:raw,valid:true}
function update(){
  const {view,valid}=getDraft()
  box.readOnly=isDirect()
  box.value=isDirect()?view:raw
  box.placeholder=''
  hint.textContent=document.body.dataset.choice==='2'&&document.activeElement===box?
    (assisted?'Enter로 검색　·　우클릭으로 일반 입력':'왼쪽 클릭으로 한글 입력'):''
  if(raw.length>=box.maxLength)hint.textContent='입력 한도 40자　'+(inline?'':view)
  hint.title=hint.textContent
  $('#find').disabled=composing||!valid
  if(!valid)hint.title='대괄호는 미완성 또는 글꼴 미지원입니다'
  if(isDirect())box.scrollLeft=box.scrollWidth
}
function setRaw(s){
  raw=s.slice(0,box.maxLength);cursor=raw.length;update()
}
function draw(){
  const items=rows.filter(x=>(!shop||x.k===4)&&x.n.includes(applied))
  const pages=$('footer span:nth-child(2)')
  pages.replaceChildren()
  if(!shop&&items.length>12){
    const toggle=document.createElement('button')
    toggle.textContent='다음  1 / 2'
    toggle.onclick=()=>{const page=toggle.textContent.startsWith('다음')?1:0;renderPage(page);toggle.textContent=page?'이전  2 / 2':'다음  1 / 2'}
    pages.append(toggle)
  }else pages.textContent=items.length?'1　/　1':'0　/　0'
  const group=['전체','세력','인물','병종','장비']
  $('#categories').textContent=shop?'분류　 전체 ▾　　 범위　 전체 ▾':group.join('　　')+'　　　대예 유민 ▾'
  $('#caption').textContent=(shop?'전체 아이템 상점':'검색 결과')+'　　 '+items.length+(shop?'개':'건')
  $('#state').textContent='적용한 이름　'+(applied||'전체 표본')
  const list=$('#results')
  list.replaceChildren()
  function inspect(x,btn){
    list.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===btn))
    const panel=$('aside')
    panel.replaceChildren()
    for(const [i,line] of [x.n,...x.t,'등록 번호　'+x.id].entries()){
      const el=document.createElement(i?'p':'h2')
      el.textContent=line;panel.append(el)
    }
  }
  function renderPage(page){
  list.replaceChildren()
  for(const x of shop?items:items.slice(page*12,page*12+12)){
    const el=document.createElement('button')
    if(shop){
      const icon=document.createElement('i')
      icon.textContent=x.t[0].split(' ')[0]
      el.append(icon)
    }
    el.append(x.n)
    if(!shop){const tag=document.createElement('small');tag.textContent=group[x.k];el.append(tag)}
    el.onclick=()=>inspect(x,el)
    list.append(el)
    if(list.children.length===1)inspect(x,el)
  }
  if(!items.length)$('aside').textContent='일치하는 표본이 없습니다.'
  }
  renderPage(0)
}
function show(next){
  shop=next;composing=false;assisted=true;applied=''
  document.body.classList.toggle('store',shop)
  for(const id of ['book','shop'])$('#'+id).setAttribute('aria-pressed',shop===(id==='shop'))
  $('h1').textContent=shop?'전체 아이템 상점':'천현열전 도감'
  $('#mark').textContent=shop?'상':'도'
  $('#find').textContent=shop?'이름 찾기':'검색'
  $('#clear').textContent=shop?'검색 지우기':'초기화'
  $('#help').textContent=inline?'왼쪽 클릭은 한글, 오른쪽 클릭은 일반 입력입니다.':'영문 모드로 입력하면 위에 한글이 보입니다.'
  $('#back').textContent=shop?'닫기':'뒤로'
  setRaw('');draw()
}
$('#book').onclick=()=>show(false)
$('#shop').onclick=()=>show(true)
function activate(direct){
  if(assisted!==direct){assisted=direct;composing=false;setRaw('')}
  box.focus();update()
}
box.oncontextmenu=e=>{e.preventDefault();activate(false)}
box.onclick=()=>activate(true)
box.onfocus=box.onblur=update
$('#clear').onclick=()=>{applied='';composing=false;setRaw('');draw();box.focus()}
$('#back').onclick=()=>{show(shop);$('#book').focus()}
box.oncompositionstart=()=>{composing=true;$('#find').disabled=true}
box.oncompositionend=()=>{composing=false;if(!isDirect())raw=box.value;update()}
box.oninput=()=>{if(!composing&&!isDirect()){raw=box.value;update()}}
function erase(){
  if(cursor>0){raw=raw.slice(0,cursor-1)+raw.slice(cursor);cursor--}
  update()
}
box.onkeydown=e=>{
  if(composing||e.isComposing||e.keyCode===229){
    if(!isDirect()||!e.code.startsWith('Key'))return
  }
  if(!isDirect()||e.altKey||e.ctrlKey||e.metaKey)return
  if(e.key==='Tab')return
  e.preventDefault()
  if(e.key==='Enter')return $('#find').click()
  if(e.key==='Escape'){setRaw('');box.blur();return}
  if(e.key==='Backspace')return erase()
  let c=''
  if(/^Key[A-Z]$/.test(e.code))c=e.shiftKey?e.code[3]:e.code[3].toLowerCase()
  if(/^Digit\d$/.test(e.code))c=e.code[5]
  if(e.code==='Space')c=' '
  if(c)setRaw(raw+c)
}
$('form').onsubmit=e=>{
  e.preventDefault()
  const draft=getDraft()
  if(composing||!draft.valid)return
  applied=draft.view.trim()
  draw();box.blur()
}
$('#example').onclick=()=>{
  assisted=true;composing=false
  setRaw('gndP'.slice(0,raw.length<4&&'gndP'.startsWith(raw)?raw.length+1:1))
  box.focus()
}
$('#undo').onclick=()=>{setRaw(raw.slice(0,-1));box.focus()}
show(shop)
