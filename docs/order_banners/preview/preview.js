// 로컬 검토용 예시. 외부 통신과 저장을 하지 않는다.
const orders = [["lion","사자 기사단",82],["griffon","그리폰 기사단",79],["dawn","새벽 기사단",32],["eventide","황혼 기사단",-12],["dragon","용 기사단",80],["valkyrie","발키리 자매단",61],["immortal","제국 불멸자",87],["windriders","드샤 윈드라이더",21],["falcon","매 기사단",15],["raven","까마귀창 기사단",81],["radiant","광휘의 십자가 기사단",77],["clarion","클라리온 콜 기사단",65],["ebony","흑단 건틀릿 기사단",90],["shadow","그림자 군단",35],["silvermist","은빛안개 순찰대",3],["shadowwolves","그림자 늑대 기사단",0],["scorpion_assassin","전갈 암살단",-25],["kraken","크라켄 숭배단",80],["phoenix","불사조 기사단",88]]
  .map(([key,name,rel],i)=>({key,name,rel,i,joined:i===2,ok:i===2||rel>=80}))
const view=document.body.dataset.view
const modes={A:['목록과 큰 미리보기',7,'우호도와 가입 상태를 행별로 비교합니다.'],B:['문양 비교와 상세 보기',10,'두 쪽에서 모든 깃발을 보고 선택한 문양을 확대합니다.'],C:['대형 깃발 전시',4,'네 장씩 펼쳐 놓고 자수와 테두리를 살펴봅니다.']}
const main=document.querySelector('main')
const nav=document.querySelector('nav')
nav.innerHTML='<a href="index.html">시안 비교</a>'+Object.keys(modes).map(k=>'<a class="'+(k===view?'on':'')+'" href="'+k+'.html">'+k+'안</a>').join('')+'<span>검토용 시안 / 예시 우호도 / 게임에 반영되지 않음</span>'
const pic=o=>'<img src="../../../build/order_banners/png/'+o.key+'.png" alt="'+o.name+' 깃발">'
if(view==='index'){
  main.className='index'
  main.innerHTML='<small>PROPHESY OF PENDOR　 /　 COMPLETE</small><h1>기사단 깃발 변경</h1><p>야영지 &gt; 행동을 취하기 &gt; 모드 기능을 연다. &gt; 기사단 깃발 변경</p><section>'+Object.entries(modes).map(([k,[title,n,detail]])=>'<a href="'+k+'.html"><div>'+[orders[{A:0,B:4,C:15}[k]],orders[{A:1,B:2,C:18}[k]],orders[{A:3,B:17,C:14}[k]]].map(pic).join('')+'</div><b>'+k+'안　'+title+'</b><p>'+detail+'</p><strong>'+Math.ceil(19/n)+'쪽　 /　 '+n+'개씩　'+(k==='B'?'추천':'')+'</strong></a>').join('')+'</section><p>그리폰은 79로 잠겨 있고, 용은 80으로 사용할 수 있습니다. 새벽은 우호도 32여도 가입 중이어서 사용할 수 있습니다.</p><p>19번째 불사조는 기존 설치의 배정을 유지하는 제안입니다. 각 시안의 선택과 적용은 해당 화면에서만 유지됩니다.</p>'
} else {
  const per=modes[view][1],pages=Math.ceil(orders.length/per)
  let page=0,pick=0,current=-1,notice=''
  main.innerHTML='<div id="stage"><article></article></div>'
  const stage=document.querySelector('#stage'),art=stage.firstChild
  function scale(){
    const z=Math.min((innerWidth-18)/1000,(innerHeight-nav.offsetHeight-14)/750,1.65)
    stage.style.cssText='width:'+1000*z+'px;height:'+750*z+'px'
    art.style.transform='scale('+z+')'
  }
  window.addEventListener('resize',scale)
  scale()
  const status=o=>o.i===current?'사용 중':o.joined?'가입 중':o.ok?'사용 가능':'잠김'
  const why=o=>o.joined?'가입한 기사단입니다.':o.ok?'우호도 조건을 충족했습니다.':'가입하거나 우호도를 '+(80-o.rel)+' 더 올리세요.'
  const button=(id,label,off=false)=>'<button data-act="'+id+'" '+(off?'disabled':'')+'>'+label+'</button>'
  const crest='<svg width="26" height="32" viewBox="0 0 26 32" aria-hidden="true"><path d="M4 4H23L19 10L23 17L4 15Z" fill="#842c1d" stroke="#4f2614"/><path d="M4 2V30M9 6V14M6 10H13" stroke="#623a1c" stroke-width="2"/><circle cx="4" cy="3" r="2.5" fill="#966425"/></svg>'
  function render(){
    const o=orders[pick],using=orders[current]?.name||'일반 깃발'
    const rows=orders.slice(page*per,page*per+per).map(x=>
      '<button data-order="'+x.i+'" aria-pressed="'+(x.i===pick)+'" class="option '+(x.ok?'ok':'locked')+'">'+
      '<span class="silk">'+pic(x)+'</span><b>'+x.name+'</b><span class="rel">'+(view==='A'?'':'우호도 ')+x.rel+'</span><em>'+status(x)+'</em></button>').join('')
    art.innerHTML='<header><h1>'+crest+'기사단 깃발 변경</h1><div>현재 깃발　<b>'+using+'</b></div></header>'+
      '<div class="rule">가입한 기사단이나 우호도 80 이상인 기사단의 깃발을 사용할 수 있습니다.</div>'+
      '<div class="group">'+(view==='A'?'<div class="legend"><b>기사단</b><span>우호도</span><span>상태</span></div>':'')+rows+'</div>'+
      '<aside>'+(view!=='C'?'<div class="large">'+pic(o)+'</div>':'')+
      '<div class="info"><small>미리보기</small><h2>'+o.name+'</h2><strong class="'+(o.ok?'ok':'locked')+'">우호도 '+o.rel+'　/　'+status(o)+'</strong><p>'+why(o)+'</p></div></aside>'+
      '<section class="pager">'+button('prev','이전',page===0)+'<b>'+(page+1)+' / '+pages+' 쪽</b>'+button('next','다음',page+1===pages)+'</section>'+
      '<div class="note" role="status">'+(notice||'지도에서 내 부대의 깃발만 바뀝니다. 게임을 저장해야 유지됩니다.')+'</div>'+
      '<footer>'+button('back','뒤로')+button('reset','일반 깃발로 복귀',current===-1)+button('apply',current===pick?'사용 중':o.ok?'적용':'잠김',!o.ok||current===pick)+'</footer>'
  }
  function back(){
    pick=current===-1?0:current
    page=Math.floor(pick/per)
    art.innerHTML='<div class="return"><h1>모드 기능</h1><p>미리보기를 닫았습니다.</p><p>현재 깃발　'+(orders[current]?.name||'일반 깃발')+'</p>'+button('open','기사단 깃발 변경')+'</div>'
  }
  art.addEventListener('click',event=>{
    const target=event.target.closest('button')
    if(!target||target.disabled)return
    const act=target.dataset.act
    notice=''
    if(target.hasAttribute('data-order'))pick=Number(target.dataset.order)
    if(act==='next'||act==='prev'){page+=act==='next'?1:-1;pick=page*per}
    if(act==='apply'&&orders[pick].ok){current=pick;notice=orders[pick].name+' 깃발을 적용했습니다. 게임을 저장해야 유지됩니다.'}
    if(act==='reset'){current=-1;notice='일반 깃발로 돌아왔습니다. 게임을 저장해야 유지됩니다.'}
    if(act==='back')return back()
    render()
  })
  window.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.repeat&&art.querySelector('footer'))back()})
  render()
}
