(()=>{
const host=document.getElementById('pdrTerrain')
const presets=[
 ['전장 지휘 사용',true],['부대 카드',true],['배치 거리',50,[10,25,50,100,200,500,1000],'m'],['전투 전 배치',true],['조작 안내',true],
 ['기본 이동 속도',100,[25,50,75,100,125,150,200,300,400],'%'],['휠 이동량',100,[50,75,100,125,150,175,200],'%'],['줌 전환 시간',180,[0,60,120,180,240,300],'ms'],['가장자리 이동',true],['가운데 끌기 이동',true],
 ['화면 표식',true],['병사 색원',true],['색원 시작 높이',150,[10,20,30,40,50,60,70,80,90,100,110,120,130,140,150],'m'],['대형 이름표',true],['목표와 대기열 표시',true],['끌기 윤곽',true],
 ['등고선',false],['고저차 색상',false],['지형 시작 높이',80,[10,20,30,40,50,60,70,80,90,100,110,120,130,140,150],'m'],['등고 간격',10,[5,10,20],'m'],['색상 농도',30,[10,20,30,40,50],'%'],['고도 범례',true],
 ['미니맵 번호 깃발',true],['가운데 클릭 선택',true],['Shift 명령 대기열',true],['일제 사격 단축키',true],['끌기 방향 지정',true]
]
const groups={'기본':[1,2,3,4],'카메라':[5,6,7,8,9],'병력 표시':[10,11,12,13,14,15],'지형':[16,17,18,19,20,21],'명령':[22,23,24,25,26]}
const notes=['공용 설정  ·  부대 편성은 저장별로 유지','100% 기준  ·  휠 한 칸은 2 m + 높이의 24%','색원은 지정 높이부터 표시  ·  윤곽은 별도','시작 지점의 지면이 0 m  ·  건물 높이 제외','번호 깃발은 펜도르 미니맵이 켜져 있을 때 표시']
const sub={'부대 관리':['부대 사열','부대 편성','병종 공방','부대 정렬 · 높은 레벨순','포로 모집'],'장비와 물자':['부대 소지품','동료 소지품','소지품 정렬','전체 아이템 상점','쿠알리스 보석 꺼내기'],'기사단':['기사단 현황과 깃발','기사단 군사 지휘','기사단 요새 설정'],'외교와 세력':['세력 관계 · 6개국','외교 · 조약과 전령','중립 세력 국가화','중립 국가 지위와 모집'],'이름과 외형':['부대 이름','왕국 이름','봉신 칭호','기사단 이름','옛 폐허 야영지 이름','본대 깃발','민간 복장'],'야영 활동':['책 읽기','이름과 외형','복무와 제대','모험 은퇴'],'복무와 제대':['명예 제대 요청','탈영'],'설정과 규칙':['펜도르 설정','토너먼트 장비 변경','참수 연출 전환'],'개발자 도구':['테스트 메뉴','VADER 테스트','VADER 병종 테스트','테스터 디버그','게임 복구']}
const symbols=['부대 관리','장비와 물자','기사단','외교와 세력']
const roots=['야영지','야영지','야영지']
const tree=v=>({...sub,...[
 {'야영지':['부대 사열','부대와 장비','야영 활동','모드 기능','설정과 규칙','잠시 기다리기','개발자 도구','여행 계속'],'부대와 장비':['부대 편성','부대 정렬 · 높은 레벨순','포로 모집','장비와 물자'],'모드 기능':['병종 공방','기사단','외교와 세력']},
 {'야영지':[...symbols,'야영 활동','설정과 규칙','잠시 기다리기','개발자 도구','여행 계속']},
 {'야영지':['부대 편성','기사단','펜도르 설정','부대와 물자','외교와 세력','개인과 규칙','잠시 기다리기','개발자 도구','여행 계속'],'부대와 물자':['부대 사열','병종 공방','포로 모집','부대 정렬 · 높은 레벨순','장비와 물자'],'개인과 규칙':['책 읽기','이름과 외형','복무와 제대','토너먼트 장비 변경','참수 연출 전환','모험 은퇴']}
][v]})
const palette=['#477eaa','#749eaa','#9eaf93','#d6b56c','#e58b43']
function map(canvas,v,a,h,angle){
 const w=Math.round(canvas.clientWidth),b=Math.round(canvas.clientHeight)
 if(!w||!b)return
 const c=canvas.getContext('2d')
 canvas.width=w*2;canvas.height=b*2;c.scale(2,2)
 const k=120/h, aspect=w/b
 const z=(x,y)=>42*Math.exp(-((x-.72)**2*22+(y-.25)**2*11))+25*Math.exp(-((x-.13)**2*20+(y-.18)**2*8))-23*Math.exp(-((x-.31)**2*15+(y-.68)**2*13))+3*Math.cos(11*x+6*y)+2*Math.sin(16*y-5*x)
 const Z=(x,y)=>z((x/w-.5)/k+.5,(y/b-.5)/k+.5)-z(.5,.84)
 const band=n=>Math.max(0,Math.min(4,Math.floor((n+10)/10)))
 const show=a[0]&&h>=a[18],colors=show&&a[17],lines=show&&a[16]
 const seed=(x,y)=>{let n=Math.sin(x*18.75+y*124.58)*3513;return n-Math.floor(n)}
 for(let i=0;i<w;i+=2)for(let j=0;j<b;j+=2){
 let n=Z(i,j),shade=Math.max(-22,Math.min(20,(Z(i+3,j+2)-n)*13)),noise=seed(i,j)*9
 c.fillStyle='rgb('+[58+n*.5+shade+noise,77+n*.32+shade+noise,69+shade+noise].join(',')+')';c.fillRect(i,j,2,2)
 }
 for(let j=0;j<200;j++){
 let x=seed(j,50)*w,y=seed(83,j)*b
 if(Z(x,y)>12||seed(j,2)>.53)continue
 for(let i=0;i<5;i++){
 let u=x+seed(i,j)*16,r=y+seed(j,i)*10,s=(2+seed(i,j)*4)*k
 c.fillStyle='#17241f82';c.beginPath();c.ellipse(u+s*.6,r+s*.25,s*1.3,s*.38,.25,0,7);c.fill()
 c.fillStyle='#283e32';c.beginPath();c.moveTo(u-s*.4,r);c.lineTo(u,r-s);c.lineTo(u+s*.4,r);c.fill()
 }}
 if(colors){
 let step=v===0?22:v===1?24:8
 c.globalAlpha=a[20]/100
 for(let x=1;x<w;x+=step)for(let y=1;y<b;y+=step){
 let n=Z(x,y);c.fillStyle=palette[band(n)]
 if(!v){c.beginPath();c.arc(x,y,3,0,7);c.fill()}else c.fillRect(x,y,v===1?step-1:step,v===1?step-1:step)
 }
 c.globalAlpha=1
 }
 if(lines){
 const step=v===0?8:v===1?7:6
 for(let x=0;x<w;x+=step)for(let y=0;y<b;y+=step){
 let n=Z(x,y),l=Math.floor(n/a[19]),m=Math.floor(Z(x+step,y)/a[19]),p=Math.floor(Z(x,y+step)/a[19])
 if(l===m&&l===p)continue
 c.fillStyle=n<0?'#aed3ef':'#f7dca5';c.globalAlpha=.86
 c.beginPath();c.arc(x+step/2,y+step/2,v===0?1.5:v===1?1.35:1,0,7);c.fill()
 }
 c.globalAlpha=1
 }
 const label=(txt,x,y,ink='#fff1cc')=>{
 c.font='bold 12px Malgun Gothic,sans-serif';let t=c.measureText(txt).width+13
 x=Math.max(t/2+3,Math.min(w-t/2-3,x));y=Math.max(13,Math.min(b-13,y))
 c.fillStyle='#102523e6';c.fillRect(x-t/2,y-11,t,21);c.fillStyle=ink;c.textAlign='center';c.fillText(txt,x,y+4)}
 if(show&&a[21]&&(lines||colors)){
 for(const [x,y] of [[.17,.18],[.68,.19],[.115,.60]]){let n=Math.round(Z(x*w,y*b));label((n>0?'+':'')+n+' m',x*w,y*b)}
 }
 const radius=Math.min(1,w/550)*Math.min(1.15,Math.max(.86,k)),a0=angle*Math.PI/180
 const army=(x,y,n,r,ink,title,rot)=>{
 c.save();c.translate(x*w,y*b);c.rotate(rot)
 for(let i=0;i<n;i++)for(let j=0;j<r;j++){
 let u=(i-(n-1)/2)*6.8*radius,q=j*7*radius
 c.fillStyle='#141b19';c.fillRect(u-1.4,q-1,3,5)
 if(a[0]&&a[10]&&a[11]&&h>=a[12]){c.beginPath();c.arc(u,q-2,Math.max(1.5,2.6*radius),0,7);c.fillStyle=ink;c.fill();c.lineWidth=.8;c.strokeStyle='#0f1c22';c.stroke()}
 }c.restore();if(a[0]&&a[10]&&a[13])label(title,x*w,y*b-24,ink)
 }
 army(.24,.39,14,3,'#ff9391','적군 42',.18)
 army(.31,.82,16,3,'#70e8ff','2 궁병 48',-.1)
 army(.8,.81,10,3,'#c4ec86','3 기병 30',.24)
 if(a[0]&&a[26]){
 c.save();c.translate(w*.55,b*.49);c.rotate(a0);let u=Math.min(64,w*.115),r=u*.49
 function dot(x,y,front){c.beginPath();c.arc(x,y,front?2.7:1.8,0,7);c.fillStyle=front?'#8fffcd':'#fff0c4';c.strokeStyle='#17241e';c.lineWidth=1.5;c.stroke();c.fill()}
 if(a[15]){
 for(let i=0;i<13;i++)dot((i/6-1)*u,0,true)
 for(let i=0;i<9;i++)dot((i/4-1)*u,r)
 for(let i=1;i<=5;i++){dot(-u,r*i/6);dot(u,r*i/6)}
 }
 c.strokeStyle='#fff0b2';c.lineWidth=2;c.beginPath();c.moveTo(0,-4);c.lineTo(0,-34);c.moveTo(-7,-25);c.lineTo(0,-35);c.lineTo(7,-25);c.stroke();c.restore()
 }
 if(!a[0])label('전장 지휘 끔',w/2,b/2)
}
host.querySelectorAll('[data-mode]').forEach(el=>{
 const v=Number(el.dataset.mode),A=presets.map(p=>p[1]),routes=tree(v)
 const demo=A.slice();demo[12]=100;demo[16]=true;demo[17]=true;demo[19]=[10,10,5][v];demo[20]=[20,30,50][v]
 const a=demo.slice(),edit={radius:120,angle:0,dev:false}
 let page=0,chapter=2,trail=[roots[v]],leaf='',confirm=false
 const box=document.createElement('div');box.className='pb';el.append(box)
 const btn=(cmd,t,sel,dis=false)=>'<button type="button" class="cursor-interaction" data-do="'+cmd+'" '+(sel===undefined?'':'aria-pressed="'+sel+'"')+(dis?' disabled':'')+'>'+t+'</button>'
 const set=()=>Object.assign(a,A)
 const names=Object.keys(groups)
 const row=i=>{
 let [t,,vs,unit]=presets[i],off=!a[0]||([11,12,13,14].includes(i)&&!a[10])||(i===12&&!a[11])||(i===2&&!a[3])||(i===15&&!a[26])||(i===19&&!a[16])||(i===20&&!a[17])||([18,21].includes(i)&&!a[16]&&!a[17])
 return '<div class="row"><span>'+t+'</span>'+(vs?'<select aria-label="'+t+'" data-idx="'+i+'" '+(off?'disabled':'')+'>'+vs.map(n=>'<option value="'+n+'" '+(n===a[i]?'selected':'')+'>'+n+' '+unit+'</option>').join('')+'</select>':btn('flag'+i,(a[i]?'✓ 켬':'끔'),a[i],off))+'</div>'}
 function field(){
 let height=edit.radius,terrain=a[0]&&height>=a[18],key=terrain&&a[21]&&(a[16]||a[17])
 return '<div class="hud"><strong>F10　전장 지휘</strong><span>'+(a[0]&&a[10]&&a[11]?'색원 '+a[12]+' m부터':'색원 끔')+'</span><span>'+(a[0]&&a[26]?'2 궁병 · 방향 지정 중':'방향 지정 끔')+'</span></div><div class="terrain"><canvas role="img" aria-label="능선과 계곡이 있는 가상 전장에서 궁병과 기병, 적군 위치 및 배치 윤곽 비교"></canvas></div><div class="key">'+(key?'<span>시작점 기준</span>'+(a[17]?palette.map((col,i)=>'<span><i style="background:'+col+'"></i>'+['−10 미만','−10~0','0~10','10~20','20 이상'][i]+'</span>').join('')+' m':'')+(a[16]?'<span>　등고선 '+a[19]+' m</span>':''):'지형 범례 숨김')+'</div><div class="strip"><label>줌 높이 <output>'+height+' m</output><input type="range" aria-label="줌 높이" min="10" max="150" step="1" value="'+height+'"></label>'+btn('rot','방향 ↻ '+edit.angle+'°')+btn('flag16','등고선',a[16],!a[0])+btn('flag17','고저차',a[17],!a[0])+'</div>'
 }
 function settings(){
 const tabs=names.map((n,j)=>btn('tab'+j,n,j===chapter)).join('')
 return '<div class="sheet"><h2>펜도르 설정　·　전장 지휘</h2>'+(confirm?'<div class="note">공용 설정을 기본값으로 되돌리시겠습니까?<br>전장 지휘 켬 · 색원 150 m · 지형 끔 · 배치 50 m<br>저장한 편성은 유지됩니다.</div><div class="foot">'+btn('cancel','취소')+btn('yes','기본값으로 복원')+'</div>':'<div class="mast">전장 지휘 사용　·　모든 저장에 공통'+btn('flag0',a[0]?'✓ 켬':'끔',a[0])+'</div><div class="cols b'+v+'"><div class="chapter">'+tabs+'</div><div class="rows">'+groups[names[chapter]].map(row).join('')+'</div></div><div class="note">'+(a[0]?notes[chapter]:'전장 지휘를 켜면 저장된 세부 설정이 다시 적용됩니다.')+'</div><div class="foot">'+btn('reset','기본값')+'<span>변경 즉시 반영</span>'+btn('done','완료')+'</div>')+'</div>'
 }
 function camp(){
 const t=trail[trail.length-1],items=routes[t].filter(s=>s!=='개발자 도구'||edit.dev)
 const picture='<div class="seal"><svg viewBox="0 0 220 188" width="100%" aria-hidden="true"><g stroke="#694c2b" stroke-width="2" fill="none"><path d="M8 150L44 109 74 124 130 70 185 103 213 99M9 158L211 158M34 164L201 164M56 171L172 171"/><path fill="#bfa071" d="M33 150L99 53 151 61 201 151Z"/><path fill="#e5ca96" d="M29 152L99 53 150 152Z"/><path fill="#735337" d="M68 152L98 68 116 152Z"/><path d="M98 72V12M102 56L12 149M151 61L210 147"/><path fill="#386356" d="M99 14Q130 8 154 25L138 29 153 41Q126 27 99 36Z"/><path stroke="#d7bc85" d="M121 17V32M114 23H129"/></g></svg>펜도르의 예언</div>'
 return '<div class="sheet"><h2>'+trail.join('　›　')+'</h2><div class="tent">'+picture+'<div class="camp">'+items.map(q=>btn('go'+q,q+'<b>'+(routes[q]?'›':leaf===q?'선택':'')+'</b>')).join('')+(trail.length>1?btn('back','‹ '+trail[trail.length-2]+' 돌아가기'):'')+'</div></div><div class="note" role="status">'+(leaf?leaf+'　·　연결 위치 미리보기':'조건부 항목 포함　·　'+(items.length+(trail.length>1?1:0))+'줄')+'</div></div>'
 }
 function draw(){let cv=box.querySelector('canvas');if(cv)map(cv,v,a,edit.radius,edit.angle)}
 function render(){
 box.innerHTML='<div class="tabs">'+['전장','전장 지휘 설정','야영지'].map((t,i)=>btn('page'+i,t,page===i)).join('')+'</div>'+[field,settings,camp][page]()
 draw()
 }
 box.addEventListener('click',e=>{
 let p=e.target.closest('button')?.dataset.do;if(!p)return
 leaf=''
 if(p.startsWith('page')){page=+p.slice(4);confirm=false}
 else if(p.startsWith('flag')){let n=+p.slice(4);a[n]=!a[n]}
 else if(p.startsWith('tab'))chapter=+p.slice(3)
 else if(p==='reset')confirm=true
 else if(p==='cancel')confirm=false
 else if(p==='yes'){set();confirm=false}
 else if(p==='rot')edit.angle=(edit.angle+45)%360
 else if(p==='done')page=0
 else if(p==='back')trail.pop()
 else if(p.startsWith('go')){let n=p.slice(2);if(routes[n])trail.push(n);else if(n==='펜도르 설정'){page=1;chapter=0}else leaf=n}
 render()
 const target=Array.from(box.querySelectorAll('button')).find(x=>x.dataset.do===p)
 if(target)target.focus({preventScroll:true})
 })
 box.addEventListener('input',e=>{if(e.target.type==='range'){edit.radius=+e.target.value;box.querySelector('output').textContent=edit.radius+' m';const t=document.createElement('div');t.innerHTML=field();box.querySelector('.key').replaceWith(t.querySelector('.key'));draw()}})
 box.addEventListener('change',e=>{if(e.target.tagName==='SELECT')a[+e.target.dataset.idx]=+e.target.value;render()})
 new ResizeObserver(draw).observe(box)
 render()
 if(globalThis.Tweak){
 const tuning=new Tweak({container:el,onChange:()=>{if(!edit.dev&&trail.includes('개발자 도구'))trail=['야영지'];render()}})
 tuning.addToggle(edit,'dev',{label:'야영지 개발자 메뉴 노출 예시'})
 }
})
})()
