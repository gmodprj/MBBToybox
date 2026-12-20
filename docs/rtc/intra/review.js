// 독립 화면 시안. 데이터는 이 페이지에만 남는다.
const $=s=>document.querySelector(s), stage=$('#stage'), variant=document.body.className;
const troop='펜도르 보병', steps=['최소 인원 설정','200명 나누기','다시 나누기','다른 부대로','선택 합치기','25명씩 8개 조'];
let groups, selected, page, mode, dest, num, pct, ratio, base=25, minEdit, info='';
const minimum=()=>base;
const button=(op,t,cls='',disabled=false)=>'<button data-do="'+op+'" class="'+cls+'" '+(disabled?'disabled':'')+'>'+t+'</button>';
const active=v=>v?'active':'';
function loadStep(i){
 page=i;  info=''; mode=i===0?'settings':i===4?'merge':i===5?'list':'split'; minEdit=minimum();
 groups=(i===5?Array.from({length:8},()=>[1,25]):i<2?[[1,200]]:i===2?[[1,100],[1,100]]:i===3?[[1,100],[1,50],[1,50]]:[[1,100],[1,25],[1,50],[2,25]]).map(([d,n],k)=>({d,n,id:k+1}));
 selected=i===4?[2,3]:[i<2?1:2]; resetNumber(); if(i===3)dest=2; draw();
}
function resetNumber(){dest=source().d;pct=50;ratio=true;num=Math.round(source().n/2)}
function source(){return groups.find(g=>g.id===selected[0])}
function terrain(){
 let lines='';
 for(let k=0;k<22;k++)lines+='<path d="M-50 '+(k*33-170)+' C200 '+(k*32+90)+' 310 '+(k*30-235)+' 520 '+(k*31-70)+' S820 '+(k*33+85)+' 1060 '+(k*36-76)+'" stroke="'+(k%3?'#3e392c':'#443c2d')+'" stroke-opacity="'+(k%3?.23:.45)+'" stroke-width="'+(k%3?1:1.55)+'" fill="none"/>';
 return '<div class="terrain"><svg viewBox="0 0 1000 520" preserveAspectRatio="none"><defs><filter id="grain"><feTurbulence baseFrequency=".65" numOctaves="3" stitchTiles="stitch"/></filter></defs>'+lines+'<rect width="100%" height="100%" filter="url(#grain)" opacity=".18"/></svg></div>';
}
const backdrop=terrain();
function settings(){
 const m=minEdit,valid=Number.isInteger(m)&&m>0&&m<=9999;
 return '<div class="settings"><div class="line title">전장 지휘 설정 <span>명령</span></div><div class="tabs">'+['기본','카메라','병력 표시','지형','명령','조작 안내'].map((s,i)=>'<span class="'+(i===4?'current':'')+'">'+s+'</span>').join('')+'</div>'+
 '<div class="line"><span>조별 최소 인원</span><strong>모든 병종 공통</strong></div>'+
 '<div class="line"><span>인원</span>'+button('m-10','-10')+button('m-1','-1')+'<input aria-label="최소 인원" type="number" min="1" max="9999" value="'+m+'">'+button('m+1','+1')+button('m+10','+10')+'</div>'+
 '<div class="result"><div class="line"><span>200명 기준</span><strong class="mint">'+(valid?(m<=100?'최대 '+Math.floor(200/m)+'개 조':'분할 불가'):'1~9999 사이 정수 입력')+'</strong></div>남는 조와 새 조에 각각 최소 인원이 필요합니다.</div>'+
 '<div class="note">현재 '+base+'명　 모든 저장에 적용, 다음 전투부터 사용</div><div class="actions">'+button('cancelCfg','취소')+button('applyCfg','적용','go',!valid)+'</div></div>';
}
function panel(g){
 const m=minimum(),left=g.n-num,ok=left>=m&&num>=m,local=g.d===dest;
 const header='<div class="line title">'+g.d+'번 / '+troop+' '+g.id+'조 <b>'+g.n+'명</b></div>';
 const destination='<div class="line"><span>보낼 곳</span>'+button('local','부대 안',active(local))+button('back','이전')+'<b class="gold">'+dest+'번</b>'+button('next','다음')+'</div>';
 const control='<div class="adjust">'+button('mode',ratio?'비율':'인원')+button('n-10','-10')+button('n-1','-1')+'<strong>'+(ratio?pct+'%':num+'명')+'</strong>'+button('n+1','+1')+button('n+10','+10')+'</div>';
 const result='<div class="duo"><div class="result">'+g.d+'번 남음　<strong>'+left+'명</strong></div><div class="result mint">'+dest+'번 새 조　<strong>'+num+'명</strong></div></div>';
 const reason=ok?'최소 '+m+'명 / '+(local?'현재 부대에서 따로 배치':dest+'번에 새 조 추가'):(g.n<2*m?'최소 '+m+'명 / '+(2*m)+'명부터 나눌 수 있습니다.':'양쪽에 최소 '+m+'명씩 남겨야 합니다.');
 return '<div class="panel">'+(variant==='B'?'<div class="line">'+g.d+'번 병종 목록 <span>1종</span></div>':'')+header+destination+(variant==='C'?result+control:control+result)+'<div class="note '+(ok?'':'warn')+'">'+reason+'</div><div class="actions">'+button('close','취소')+button('split','나누기','go',!ok)+'</div></div>';
}
function merged(g){
 const parts=groups.filter(x=>selected.includes(x.id)), n=parts.reduce((a,b)=>a+b.n,0);
 return '<div class="panel"><div class="line title">'+g.d+'번 / '+troop+' 합치기</div><div class="result">'+(parts.length>4?parts.length+'개 조 선택':parts.map(x=>x.id+'조 '+x.n+'명').join(' + '))+'<div class="mint">합계 '+n+'명</div></div><div class="note">고른 조의 개별 명령과 예약이 풀립니다.</div><div class="actions">'+button('close','취소')+button('join','합치기','go')+'</div></div>';
}
function draw(){
 $('#steps').innerHTML=steps.map((s,i)=>button('step'+i,s,active(page===i))).join('');
 const g=source(),same=groups.filter(x=>x.d===g.d), n=groups.filter(x=>selected.includes(x.id)).reduce((sum,x)=>sum+x.n,0);
 const rows=same.map(x=>button('pick'+x.id,'<span>'+(selected.includes(x.id)?'V ':'')+troop+' '+x.id+'조</span><b>'+x.n+'명</b>','row '+active(selected.includes(x.id)))).join('');
 const list='<div class="roster"><div class="line title">'+g.d+'번 / 1종 <span>'+same.length+'개 조</span></div>'+rows+'<div class="note">Ctrl + 클릭으로 여러 조 선택</div></div>';
 const cards=Array.from({length:9},(_,k)=>{
 const d=k+1,v=groups.filter(x=>x.d===d).reduce((s,x)=>s+x.n,0);
 return '<div class="card">'+(v?button('div'+d,(d===g.d?'&gt;':'&lt;')+' 1종','',mode!=='list'):'')+button('div'+d,'<span>'+d+'번 부대</span>'+(v?v+'명':'<i>비어 있음</i>'),d===g.d?'sel':'',!v||mode!=='list')+'</div>';
 }).join('');
 const figures=groups.slice(0,8).map((x,i)=>'<div class="group" style="left:'+(17+ i%2*19)+'%;top:'+(30+Math.floor(i/2)*15)+'%;--cols:'+Math.min(25,Math.ceil(x.n/4))+';--hue:'+['','#7ae6d3','#edcd7a','#d6b2ec','#add2fe','#ea9973','#c4db83','#e0a7c6','#aed1a2','#c3b6e9'][x.d]+'"><b>'+x.d+'번 / '+x.id+'조 ('+x.n+')</b><div>'+('<i></i>'.repeat(x.n))+'</div></div>').join('');
 const hud='<div class="legend">1~9 부대 고르기　　 Ctrl 더하고 빼기　　 왼쪽 클릭/끌기 배치　　 Enter 전투 시작<br><span class="mint">배치 중　 /　 사격 중지　　　 이동은 고른 조만　 /　 사격은 소속 부대 전체</span></div><div class="map"><svg viewBox="0 0 210 120"><path d="M149 25l32 8" stroke="#cf4438" stroke-width="4"/><path d="M42 82l27 -4m-25 10l27 -4" stroke="#a6e7d0" stroke-width="4"/></svg></div>'+
 '<div class="deck"><div class="actions">'+button('open','나누기','',selected.length!==1||mode!=='list')+button('merge','합치기','',selected.length<2||mode!=='list')+button('original','편성대로','',mode!=='list')+'</div>'+cards+'</div>'+
 '<div class="bottom"><div class="status">'+g.d+'번 / '+troop+' / '+(selected.length>4?selected.length+'개 조':selected.map(k=>k+'조').join(', '))+'　 '+n+'명 선택</div><div class="bar">'+['F1　이동','F2　진형','F3　사격','F4　무장'].map(t=>'<span>'+t+'</span>').join('')+'</div></div>';
 stage.innerHTML=backdrop+(mode==='settings'?settings():figures+hud+(mode==='merge'?merged(g):mode==='list'?list:panel(g)));
 $('#hint').textContent=info||(mode==='settings'?'예시값은 25명입니다. 숫자를 바꾸고 적용하면 200명 예시로 돌아갑니다.':mode==='list'?'행을 선택해 다시 나누거나 Ctrl로 같은 부대의 조를 더 선택한 뒤 합치세요.':'위 메뉴는 독립된 예시입니다. 새 조는 자동 선택됩니다. 병사 점은 배치 예시로 최대 8개 조를 그립니다.');
}
document.addEventListener('input',e=>{
 if(!e.target.matches('input'))return;
 minEdit=Number(e.target.value);
 const copy=document.createElement('div');copy.innerHTML=settings();
 $('.settings .result').innerHTML=copy.querySelector('.result').innerHTML;
 $('[data-do="applyCfg"]').disabled=copy.querySelector('[data-do="applyCfg"]').disabled;
});
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b||b.disabled)return;
 const op=b.dataset.do, g=source(), m=minimum();info='';
 if(op.startsWith('step'))return loadStep(Number(op.slice(4)));
 if(op==='reset'){base=25;return loadStep(1)}
 if(op==='cancelCfg')return loadStep(1);
 if(/^m[+-]/.test(op))minEdit=Math.max(1,Math.min(9999,minEdit+Number(op.slice(1))));
 if(op==='applyCfg'){base=minEdit;return loadStep(1)}
 if(op==='original')return loadStep(1);
 if(op==='open'){resetNumber();mode='split'}
 if(op==='close')mode='list';
 if(op==='local')dest=g.d;
 if(op==='next'||op==='back'){dest=(dest+(op==='next'?1:8)-1)%9+1}
 if(op==='mode'){ratio=!ratio;if(ratio){pct=Math.max(1,Math.min(99,pct));num=Math.round(g.n*pct/100)}}
 if(/^n[+-]/.test(op)){
 const step=Number(op.slice(1));if(ratio){pct=Math.min(99,Math.max(1,pct+step));num=Math.round(g.n*pct/100)}
 else {num=Math.min(g.n,Math.max(0,num+step));pct=Math.round(num/g.n*100)}
 }
 if(op==='split'&&num>=m&&g.n-num>=m){
 g.n-=num;const id=1+Math.max(...groups.map(x=>x.id));groups.push({id,n:num,d:dest});selected=[id];mode='list';
 }
 if(op==='merge')mode='merge';
 if(op==='join'){g.n=groups.filter(x=>selected.includes(x.id)).reduce((s,x)=>s+x.n,0);groups=groups.filter(x=>x===g||!selected.includes(x.id));selected=[g.id];mode='list'}
 if(op.startsWith('div')){selected=[groups.find(x=>x.d===Number(op.slice(3))).id];mode='list'}
 if(op.startsWith('pick')){
 const id=Number(op.slice(4));
 if(!e.ctrlKey)selected=[id];else if(!selected.includes(id))selected.push(id);else if(selected.length>1)selected=selected.filter(k=>k!==id);
 }
 draw();
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(mode==='settings')loadStep(1);else{mode='list';draw()}}});
loadStep(1);
