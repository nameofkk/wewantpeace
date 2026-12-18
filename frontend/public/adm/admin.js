/* 관리 콘솔 (/admin) 화면 엔진
 * 디자인 시안 design/prototype/admin.html 의 엔진을 그대로 옮기고, 예시 데이터 대신 서버(/admin/*)에서 읽는다.
 * React 쪽(app/admin/layout.tsx)이 로그인·관리자 확인을 마친 뒤 뼈대(#app, #drw …)를 그리고
 * window.WWP_ADMIN.api 를 준비한 다음 window.__adMount() 를 부른다.
 * 관리자만 보는 화면이라 한국어만 쓴다(신혁님 지시, 12-17).
 * 화면 주소: /admin/<화면>. 시안처럼 #<화면>!drawer 같은 상태 주소도 받는다(검사 도구가 씀). */
(function(){
'use strict';
if(window.__adEngine)return;window.__adEngine=1;
/* ── 도우미 ── */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const n=v=>v==null||v===''||Number.isNaN(+v)?'—':Number(v).toLocaleString('ko-KR');
const pc=(v,d=1)=>v==null||Number.isNaN(+v)?'—':(+v).toFixed(d)+'%';
const p2=v=>String(v).padStart(2,'0');
const ymd=d=>d?`${d.getFullYear()}.${p2(d.getMonth()+1)}.${p2(d.getDate())}`:'—';
const hm=d=>`${p2(d.getHours())}:${p2(d.getMinutes())}`;
const dt=d=>d?`${p2(d.getMonth()+1)}.${p2(d.getDate())} ${hm(d)}`:'—';
const full=d=>d?`${ymd(d)} ${hm(d)}:${p2(d.getSeconds())}`:'—';
const rel=d=>{if(!d)return'—';const m=(Date.now()-d)/60000;if(m<1)return'방금';if(m<60)return Math.floor(m)+'분 전';if(m<1440)return Math.floor(m/60)+'시간 전';if(m<43200)return Math.floor(m/1440)+'일 전';return ymd(d)};
const D=s=>{if(!s)return null;const d=new Date(/^\d{4}-\d\d-\d\d$/.test(s)?s+'T00:00:00':s);return isNaN(d)?null:d};
const maskMail=e=>{if(!e||e.indexOf('@')<0)return e||'—';const[a,b]=e.split('@');return a.slice(0,2)+'•'.repeat(Math.max(2,Math.min(5,a.length-2)))+'@'+b};
const short=(s,k)=>{s=String(s||'');return s.length>k?s.slice(0,k-1)+'…':s};
const MARK='<svg viewBox="0 0 28 28" aria-hidden="true"><path d="M23.84 14.05L23.84 18.07L18.07 23.84L9.93 23.84L4.77 18.69A34 34 0 0 1 23.84 14.05Z" fill="currentColor" opacity=".88"/><path d="M4.41 16.7A35.9 35.9 0 0 1 23.59 12.14" fill="none" stroke="currentColor" stroke-width=".9" opacity=".6" stroke-linecap="round"/><path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>';
const IC={dash:'M4 4h6v8H4zM14 4h6v4h-6zM14 12h6v8h-6zM4 16h6v4H4z',todo:'M9 11.5l2 2 4-4.5M5 4h14v16H5z',users:'M15 19v-1a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1M9 10.5a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4zM21 19v-1a4 4 0 0 0-3-3.8M15.5 4.3a3.2 3.2 0 0 1 0 6',card:'M3 6h18v12H3zM3 10h18M7 15h4',mega:'M4 10v4h3l6 4V6L7 10zM16.5 9.5a3.5 3.5 0 0 1 0 5M19 7a7 7 0 0 1 0 10',file:'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6',chat:'M4 5h16v11H9l-5 4z',inbox:'M3 13l3-8h12l3 8v6H3zM3 13h5l1 2h6l1-2h5',check:'M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6zM8.5 12l2.5 2.5 4.5-5',flow:'M4 5h5v5H4zM15 14h5v5h-5zM9 7.5h3a2 2 0 0 1 2 2v5a2 2 0 0 0 1 1.7',alert:'M12 4l9 16H3zM12 10v4M12 17v.5',radio:'M12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM8.5 15.5a5 5 0 0 1 0-7M15.5 8.5a5 5 0 0 1 0 7M5.6 18.4a9 9 0 0 1 0-12.8M18.4 5.6a9 9 0 0 1 0 12.8',chart:'M4 4v16h16M8 16v-5M12 16V8M16 16v-3',pulse:'M3 12h4l2-6 4 12 2-6h6',brief:'M4 8h16v11H4zM9 8V5h6v3M4 13h16',hand:'M2.5 11.5L7 7l3.5 1.8L14 7l7.5 5-3.5 3.5M7 7l5.5 5.5M13.5 10l3 3M10.5 15l2 2M8 12.5l2 2',link:'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',mail:'M3 6h18v12H3zM3 7l9 6 9-6',report:'M5 3h14v18H5zM9 8h6M9 12h6M9 16h3',news:'M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M8 9h5M8 13h5M8 16h3',share:'M18 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM6 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM18 22a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM8.6 13.5l6.8 4M15.4 6.5l-6.8 4',book:'M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z',gear:'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM12 2.5v3M12 18.5v3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M2.5 12h3M18.5 12h3M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1',log:'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01',search:'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l4.5 4.5',x:'M6 6l12 12M18 6L6 18',more:'M5 12h.01M12 12h.01M19 12h.01',refresh:'M20 11a8 8 0 0 0-14.5-4.5L4 8M4 4v4h4M4 13a8 8 0 0 0 14.5 4.5L20 16M20 20v-4h-4',eye:'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',eyeoff:'M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3 3.9M6.6 6.6C3.8 8.3 2 12 2 12s3.5 7 10 7a9.7 9.7 0 0 0 5.4-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2',plus:'M12 5v14M5 12h14',ext:'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6',undo:'M9 14L4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3',chev:'M9 6l6 6-6 6',chevl:'M15 6l-6 6 6 6',down:'M6 9l6 6 6-6',up:'M6 15l6-6 6 6',home:'M3 11l9-7 9 7M5 10v10h14V10',out:'M15 4h4v16h-4M10 16l4-4-4-4M14 12H3',menu:'M4 7h16M4 12h16M4 17h16',filter:'M4 5h16l-6 8v5l-4 2v-7z',dl:'M12 4v11M7 11l5 5 5-5M5 20h14',copy:'M8 8h12v12H8zM16 8V4H4v12h4',send:'M4 12l16-8-6 16-3-6z',play:'M7 5l12 7-12 7z',ok:'M5 12.5l4.5 4.5L19 7.5',ban:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM5.7 5.7l12.6 12.6',trash:'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13',edit:'M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4',bell:'M6 16V11a6 6 0 0 1 12 0v5l2 2H4zM10 20a2 2 0 0 0 4 0',clock:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2',bolt:'M13 3L5 14h6l-1 7 8-11h-6z',sort:'M8 5v14M5 16l3 3 3-3M16 19V5M13 8l3-3 3 3',info:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5M12 8v.5',globe:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3',lock:'M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3'};
const ic=(k,c='')=>`<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true"><path d="${IC[k]||IC.info}"${k==='more'?' stroke-width="3"':''}/></svg>`;
const pill=(t,tone='mu',dot=1)=>`<span class="pl ${tone}">${dot?'<i></i>':''}${esc(t)}</span>`;
const TIER={A:'var(--ok)',B:'var(--info)',C:'var(--warn)',D:'var(--bad)'};
const tier=t=>t?`<span class="tier" style="--tc:${TIER[t]||'var(--mut)'}" title="${t}등급">${esc(t)}</span>`:'—';
const SEVW=['없음','낮음','보통','높음','심각','위급'],SEVC=['#8a96a6','var(--ok)','#c7d36a','var(--warn)','#ff9157','var(--bad)'];
const sev=v=>{v=Math.max(0,Math.min(5,Math.round(+v||0)));return `<span class="sev" style="--tc:${SEVC[v]}" title="심각도 ${v} · ${SEVW[v]}"><i>${[1,2,3,4,5].map(k=>`<b class="${k<=v?'f':''}"></b>`).join('')}</i>${v}</span>`};
const btn=(b)=>`<button class="bt ${b.c||''}" data-act="${b.act}"${b.dis?' disabled':''}${b.title?` title="${esc(b.title)}"`:''}>${b.ic?ic(b.ic):''}<span>${esc(b.l)}</span></button>`;
const kv=a=>`<dl class="kv">${a.filter(Boolean).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${v}</dd>`).join('')}</dl>`;
const CC={UA:'우크라이나',RU:'러시아',IL:'이스라엘',PS:'팔레스타인',LB:'레바논',SY:'시리아',IR:'이란',YE:'예멘',SD:'수단',SS:'남수단',ET:'에티오피아',SO:'소말리아',CD:'콩고민주공화국',ML:'말리',BF:'부르키나파소',NE:'니제르',NG:'나이지리아',MM:'미얀마',AF:'아프가니스탄',PK:'파키스탄',IN:'인도',TW:'대만',CN:'중국',KP:'북한',KR:'한국',PH:'필리핀',HT:'아이티',MX:'멕시코',CO:'콜롬비아',VE:'베네수엘라',RS:'세르비아',XK:'코소보',AM:'아르메니아',AZ:'아제르바이잔',GE:'조지아',LY:'리비아',IQ:'이라크',TR:'튀르키예',JP:'일본',NP:'네팔',ID:'인도네시아',CL:'칠레',US:'미국',GB:'영국',FR:'프랑스',DE:'독일',SA:'사우디아라비아',EG:'이집트',JO:'요르단',QA:'카타르',AE:'아랍에미리트',KE:'케냐',RW:'르완다',UG:'우간다',TD:'차드',CF:'중앙아프리카공화국',MZ:'모잠비크',LK:'스리랑카',BD:'방글라데시',TH:'태국',VN:'베트남',MY:'말레이시아',KH:'캄보디아',BY:'벨라루스',MD:'몰도바',PL:'폴란드',EE:'에스토니아',LV:'라트비아',LT:'리투아니아',FI:'핀란드',SE:'스웨덴',NO:'노르웨이',CA:'캐나다',BR:'브라질',AR:'아르헨티나',PE:'페루',EC:'에콰도르',BO:'볼리비아',CU:'쿠바',NI:'니카라과',SV:'엘살바도르',GT:'과테말라',HN:'온두라스',DZ:'알제리',TN:'튀니지',MA:'모로코',SN:'세네갈',GN:'기니',CM:'카메룬',ER:'에리트레아',DJ:'지부티',BI:'부룬디',ZW:'짐바브웨',ZA:'남아프리카공화국',AO:'앙골라',KZ:'카자흐스탄',KG:'키르기스스탄',TJ:'타지키스탄',UZ:'우즈베키스탄',TM:'투르크메니스탄',MN:'몽골',AU:'오스트레일리아',NZ:'뉴질랜드',IT:'이탈리아',ES:'스페인',GR:'그리스',CY:'키프로스',BA:'보스니아 헤르체고비나',ME:'몬테네그로',MK:'북마케도니아',AL:'알바니아',HU:'헝가리',RO:'루마니아',BG:'불가리아',SK:'슬로바키아',CZ:'체코',AT:'오스트리아',CH:'스위스',NL:'네덜란드',BE:'벨기에',IE:'아일랜드',PT:'포르투갈',DK:'덴마크',IS:'아이슬란드',SG:'싱가포르',HK:'홍콩',KW:'쿠웨이트',BH:'바레인',OM:'오만'};
const cc=c=>c?`<span class="tg cc" title="${esc(CC[c]||c)}">${esc(c)}</span>`:'—';
const ccn=c=>c?`${cc(c)} ${esc(CC[c]||'')}`:'—';
const TOPK={conflict:'교전',terror:'테러',coup:'쿠데타',sanctions:'제재',cyber:'사이버',protest:'시위',diplomacy:'외교',maritime:'해상',disaster:'재난',health:'보건',unknown:'미분류'};
const topk=t=>TOPK[t]||t||'미분류';
const TOPO=Object.keys(TOPK).map(k=>[k,TOPK[k]]);
const U=k=>'/admin'+(k==='dash'?'':'/'+k);
const ALIAS={posts:'content'};
const SITE='https://www.wewantpeace.live';

/* ── 서버 ── */
// 응답이 오면 상태 막대의 "서버 연결"을 바꿉니다. 오류는 {status, detail} 을 담아 던집니다
const NET={ok:true,at:null,msg:''};
async function api(path,o={}){
 const A=window.WWP_ADMIN;
 if(!A||!A.api){const e=new Error('관리자 연결이 준비되지 않았습니다');e.status=0;throw e}
 try{const r=await A.api(path,o);NET.ok=true;NET.at=new Date();netBar();return r}
 catch(e){if(!e.status||e.status>=500){NET.ok=false;NET.msg=e.message;netBar()}throw e}
}
const errText=e=>{if(!e)return'';const d=e.detail;if(typeof d==='string')return d;if(Array.isArray(d))return d.map(x=>x.msg||'').join(', ');return e.message||'알 수 없는 오류'};
const errMsg=(e,what)=>{const s=e&&e.status;if(s===401||s===403)return '관리자 권한이 없거나 로그인이 풀렸습니다. 다시 로그인해 주세요.';if(s===404)return `${what||'요청한 것'}을(를) 서버에서 찾지 못했습니다.`;if(s===409||s===422||s===400)return errText(e)||'서버가 요청을 받아들이지 않았습니다.';if(!s)return '서버에 닿지 못했습니다. 인터넷 연결을 확인해 주세요.';return `서버 오류(${s}): ${errText(e)||'잠시 뒤 다시 시도해 주세요.'}`};
const fail=(e,what)=>toast(esc(errMsg(e,what)),{tone:'bad'});
const qs=o=>{const p=new URLSearchParams();for(const[k,v]of Object.entries(o))if(v!=null&&v!=='')p.set(k,v);const s=p.toString();return s?'?'+s:''};
// 여러 쪽에 나뉜 목록을 모두 받습니다(작은 목록용). 한 번에 limit 개, 많아야 max 개
async function all(path,o={}){const lim=o.limit||100,max=o.max||2000,key=o.key||'items';let page=1,out=[],tot=null,first=null;
 while(out.length<max){const r=await api(path+(path.includes('?')?'&':'?')+`page=${page}`+(o.noLimit?'':`&limit=${lim}`));if(!first)first=r;const it=Array.isArray(r)?r:(r[key]||[]);out=out.concat(it);tot=Array.isArray(r)?null:r.total;if(!it.length||it.length<(o.per||lim)||(tot!=null&&out.length>=tot))break;page++}
 return{rows:out,first:first||{},total:tot==null?out.length:tot}}
// 화면 말고 따로 받아 두는 값(요약 숫자 등). 받으면 done() 을 부릅니다
const NEED={};
function need(key,fn,done,ttl=60000){
 const N=NEED[key]||(NEED[key]={cb:[]});
 if(N.v!==undefined&&!N.stale&&Date.now()-N.at<ttl)return N.v;
 const cb=done||render;if(!N.cb.includes(cb))N.cb.push(cb);
 if(!N.p&&!(N.err&&!N.stale&&Date.now()-N.at<ttl)){const k=CUR;N.p=Promise.resolve().then(fn).then(v=>{N.v=v;N.err=null},e=>{N.err=e}).finally(()=>{N.p=null;N.at=Date.now();N.stale=false;const cbs=N.cb;N.cb=[];if(CUR===k&&$('#scr'))cbs.forEach(f=>{try{f()}catch(e){console.error(e)}})})}
 return N.v===undefined?null:N.v;
}
const needErr=key=>NEED[key]&&NEED[key].err;
const stale=(...keys)=>keys.forEach(k=>{if(NEED[k])NEED[k].stale=true});

/* ── 페이지 등록부와 메뉴 ── */
const PG={},ST={};let CUR='dash';const LAST={};
const NAV=[
 {g:'개요',ic:'dash',p:['dash','todo']},
 {g:'사용자',ic:'users',p:['users','subscriptions','marketing']},
 {g:'콘텐츠',ic:'file',p:['content','comments','feedbacks','verification']},
 {g:'데이터',ic:'flow',p:['pipeline','issues','sources']},
 {g:'분석',ic:'chart',p:['kpi','monitoring']},
 {g:'운영',ic:'brief',p:['business','partners','links','weekly','social','guide'],old:['newsletter','weekly-report']},
 {g:'시스템',ic:'gear',p:['settings','logs']}];
const grpOf=k=>NAV.find(G=>G.p.includes(k)||(G.old||[]).includes(k));
const pagesOf=G=>[...G.p,...(G.old||[])];
const st=k=>ST[k]||(ST[k]={tab:PG[k]?.tabs?.[0]?.k,f:{},q:'',page:0,sel:new Set(),sort:PG[k]?.sort||null,data:'ok',ui:{}});
const badge=k=>{const P=PG[k];const v=P&&P.badge?P.badge():0;return v||0};
const narrow=()=>matchMedia('(max-width:1179px)').matches,phone=()=>matchMedia('(max-width:767px)').matches;

function renderRail(){
 const G0=grpOf(CUR);
 $('#rail').innerHTML=`<div class="eng"><span>관리 메뉴</span><i></i></div>`+NAV.map(G=>{
  const on=G===G0,b=pagesOf(G).reduce((s,k)=>s+badge(k),0);
  return `<div class="rg"><button class="gk${on?' on':''}" data-act="grp" data-g="${G.g}" aria-expanded="${on}" title="${G.g}"><span class="led"></span>${ic(G.ic)}<span class="gl">${G.g}</span>${b&&(!on||narrow())?`<span class="bd">${b}</span>`:''}</button>${on?`<div class="tray">${G.p.map(si).join('')}${G.old?`<div class="trs">옛 도구</div>${G.old.map(si).join('')}`:''}</div>`:''}</div>`}).join('')+`<div class="rfoot"><div class="vent" aria-hidden="true"></div><div class="eng tag" aria-hidden="true">CSL 01<span class="eng2"> · ADM</span></div></div>`;
}
const si=k=>{const P=PG[k],b=badge(k);return `<a class="si${k===CUR?' on':''}" href="${U(k)}"${k===CUR?' aria-current="page"':''}>${ic(P.ic)}<span>${esc(P.t)}</span>${b?`<span class="bd${P.bt?' '+P.bt:''}">${b}</span>`:''}</a>`};
const TABS=[['dash','대시보드','dash'],['todo','할 일','todo'],['users','사용자','users'],['pipeline','수집','flow'],['_menu','전체','menu']];
function renderTabs(){
 $('#tabs').innerHTML=TABS.map(([k,l,i])=>{const on=k===CUR||(k==='_menu'&&!TABS.some(t=>t[0]===CUR));const b=k==='todo'?badge('todo'):0;
  return k==='_menu'?`<button data-act="menu" class="${on?'on':''}">${ic(i)}${l}</button>`:`<a href="${U(k)}" class="${on?'on':''}"${on?' aria-current="page"':''}>${ic(i)}${l}${b?`<span class="bd">${b}</span>`:''}</a>`}).join('');
}
// 배지·경고등 숫자가 바뀌면 메뉴만 다시 그립니다(화면은 그대로)
function chrome(){if(!$('#rail'))return;renderRail();renderTabs();renderAnn()}

/* ── 경고등 ── */
const LAMPS=[];// {l, s(), to, why()}
function renderAnn(){const a=$('#ann');if(!a)return;a.innerHTML=LAMPS.map((L,i)=>{const s=L.s();return `<button class="lamp ${s}" data-act="lamp" data-i="${i}" aria-label="${L.l}: ${({ok:'정상',warn:'주의',bad:'경고',off:'모름'})[s]}">${phone()?L.l.slice(0,2):L.l}</button>`}).join('')}

/* ── 화면 그리기 ── */
function header(P){
 const G=grpOf(CUR);
 return `<div class="phd"><div class="pt"><button class="crumb" data-act="sib" aria-haspopup="menu">${G.g}${ic('down')}</button><h1>${esc(P.t)}</h1>${P.sub?`<p class="sub">${esc(typeof P.sub==='function'?P.sub():P.sub)}</p>`:''}</div><div class="pa">${(P.actions||[]).map(btn).join('')}<button class="ib" data-act="refresh" title="새로 불러오기" aria-label="새로 불러오기">${ic('refresh')}</button></div></div>`;
}
let UPD=new Date();
function statusBar(P){return `<div class="sb"><span id="net"><i class="led${NET.ok?'':' bad'}"></i>${NET.ok?'서버 연결 정상':'서버 응답 없음'}</span><span>갱신 <b class="nm" id="upd">${hm(UPD)}:${p2(UPD.getSeconds())}</b></span><span>${esc(P.auto||'자동 갱신 없음')}</span><span class="sp"></span><span>관리자 전용</span></div>`}
function netBar(){const e=$('#net');if(e)e.innerHTML=`<i class="led${NET.ok?'':' bad'}"></i>${NET.ok?'서버 연결 정상':'서버 응답 없음'}`}
function render(){
 if(!$('#scr'))return;
 const P=PG[CUR];
 document.title=P.t+' · 관리 콘솔';
 $('#scr').innerHTML=header(P)+`<div class="pb" id="pb"></div>`+statusBar(P);
 const pb=$('#pb'),S=st(CUR),V=view(P,S);
 // 목록 탭으로 오면 앞 탭(편집 칸 등)의 장 나누기를 지웁니다. 안 지우면 앞 탭의 장 번호가 목록 아래에 남습니다
 if(V.render)V.render(pb,P,S);else{noLeaves();listRender(pb,P)}
}
function show(k){
 closeAll();
 k=ALIAS[k]||k;if(!PG[k])k='dash';
 if(CUR!==k){const S=ST[CUR];if(S){S.ui.fo=false}}
 CUR=k;const G=grpOf(k);LAST[G.g]=k;
 renderRail();renderTabs();renderAnn();render();
}
const keyOfPath=()=>{const m=location.pathname.replace(/\/+$/,'').match(/^\/admin(?:\/([^/]+))?/);return m&&m[1]?decodeURIComponent(m[1]):'dash'};
// 주소: /admin/<화면>. 시안·검사 도구의 #<화면>!<상태> 도 받아서 /admin/<화면> 으로 바꿉니다
function route(){
 if(!$('#scr'))return;
 const h=decodeURIComponent(location.hash.slice(1));let[k,s]=h.split('!');
 if(k&&(PG[k]||ALIAS[k])){k=ALIAS[k]||k;history.replaceState(null,'',U(k))}
 else{k=keyOfPath();if(h)history.replaceState(null,'',location.pathname+location.search)}
 if(ALIAS[k]){k=ALIAS[k];history.replaceState(null,'',U(k))}
 show(k);if(s)stateOf(s);
}
addEventListener('hashchange',route);
addEventListener('popstate',()=>setTimeout(route,0));
const go=k=>{k=ALIAS[k]||k;if(location.pathname.replace(/\/+$/,'')!==U(k)||location.hash)history.pushState(null,'',U(k));route()};

/* ── 목록 엔진 ── */
const view=(P,S)=>{const T=(P.tabs||[]).find(t=>t.k===S.tab);return T?{...P,...T,_tab:T}:P};
// 데이터 담는 곳: 탭이 rows 를 가지면 탭 객체, 아니면 화면 객체에 둡니다(rowsKey 로 바꿀 수 있음)
const srcOf=V=>V.rowsKey||(V._tab&&(V._tab.load||V._tab.remote)?V._tab:PG[CUR]);
function rowsOf(V){const src=srcOf(V);return src._r||[]}
// 작은 목록: 처음 볼 때 서버에서 전부 받고, 거르기·찾기·정렬·장 나누기는 시안처럼 화면에서 합니다
function ensure(V){
 const src=srcOf(V),k=CUR;
 if(src._r&&!src._stale)return true;
 if(src._err&&!src._stale)return false;
 if(!src._p){src._p=Promise.resolve().then(()=>V.load(st(k))).then(r=>{src._r=r;src._err=null;src._at=Date.now()},e=>{src._err=e}).finally(()=>{src._p=null;src._stale=false;if(CUR===k&&$('#scr')){UPD=new Date();const u=$('#upd');if(u)u.textContent=hm(UPD)+':'+p2(UPD.getSeconds());chrome();refreshList()}})}
 return !!src._r;
}
const reload=(...pages)=>pages.forEach(k=>{const P=PG[k];if(!P)return;[P,...(P.tabs||[])].forEach(x=>{if(x._r||x._err){x._stale=true;x._err=null}});const S=ST[k];if(S)S.rm=null});
function filtered(V,S){
 let r=rowsOf(V);
 if(V.where)r=r.filter(V.where);
 for(const f of V.filters||[]){const v=S.f[f.k];if(v!=null&&v!=='')r=r.filter(x=>f.test?f.test(x,v):String(x[f.k])===String(v))}
 if(S.q&&V.search){const q=S.q.toLowerCase();r=r.filter(x=>V.search.keys.some(k=>String(Array.isArray(x[k])?x[k].join(' '):x[k]??'').toLowerCase().includes(q)))}
 const so=S.sort||V.sort;
 if(so){const c=V.cols.find(c=>c.k===so.k)||{};const g=c.sv||(x=>{const v=x[so.k];return v instanceof Date?v.getTime():v==null?-Infinity:v});r=[...r].sort((a,b)=>{const A=g(a),B=g(b);return(A>B?1:A<B?-1:0)*so.d})}
 return r;
}
function statTile(t){const on=t.f&&st(CUR).f[t.f[0]]===t.f[1];const tag=t.f?'button':'div';return `<${tag} class="stt ${t.tone||''}${on?' on':''}"${t.title?` title="${esc(t.title)}"`:''}${t.f?` data-act="stf" data-k="${t.f[0]}" data-v="${t.f[1]}" aria-pressed="${on}"`:''}><span>${esc(t.l)}</span><b>${t.v}</b>${t.sub?`<small>${t.sub}</small>`:''}</${tag}>`}
// 요약 숫자가 아직 안 왔으면 '—' 로 둡니다(0 으로 보이면 잘못 읽힘)
const statsHtml=(V,S)=>{let a;try{a=V.stats(S)||[]}catch(e){a=[]}return a.map(t=>statTile(t.v==null||t.v==='NaN'?{...t,v:'—',sub:''}:t)).join('')};
function refreshStats(){const V=view(PG[CUR],st(CUR)),el=$('#pb > .stats');if(el&&V.stats)el.innerHTML=statsHtml(V,st(CUR))}
const selHtml=(f,S)=>{const o=typeof f.o==='function'?f.o():f.o;return `<span class="fs"><select data-chg="flt" data-k="${f.k}" aria-label="${esc(f.l)}" class="${S.f[f.k]?'set':''}"><option value="">${esc(f.l)}</option>${o.map(([v,l])=>`<option value="${esc(v)}"${String(S.f[f.k]??'')===String(v)?' selected':''}>${esc(l)}</option>`).join('')}</select>${ic('down')}</span>`};
const chipHtml=(f,S)=>{const o=typeof f.o==='function'?f.o():f.o;return `<span class="chips" role="group" aria-label="${esc(f.l)}"><button class="chip" data-act="chip" data-k="${f.k}" data-v="" aria-pressed="${!S.f[f.k]}">전체</button>${o.map(([v,l])=>`<button class="chip" data-act="chip" data-k="${f.k}" data-v="${esc(v)}" aria-pressed="${String(S.f[f.k]??'')===String(v)}">${esc(l)}</button>`).join('')}</span>`};
const segHtml=(P,S)=>P.tabs&&P.tabs.length>1?`<div class="seg" role="tablist">${P.tabs.map(t=>{const c=t.n?t.n():null;return `<button role="tab" aria-selected="${t.k===S.tab}" data-act="tab" data-k="${t.k}">${esc(t.l)}${c?`<span class="sn">${n(c)}</span>`:''}</button>`}).join('')}</div>`:'';
function toolbar(P,V,S){
 const tabs=segHtml(P,S),fl=(V.filters||[]).filter(f=>!f.hidden);
 // 휴대폰: 조건(필터)은 '조건' 단추 뒤에 접어 두고, 켠 조건 수만 보여 줍니다. 목록이 한 장에 더 많이 들어갑니다
 const fold=innerWidth<768&&fl.length&&(fl.length>1||V.search),on=fl.filter(f=>S.f[f.k]!=null&&S.f[f.k]!=='').length;
 const fs=!fold||S.ui.fo?fl.map(f=>f.chips?chipHtml(f,S):selHtml(f,S)).join(''):'';
 const fb=fold?`<button class="bt sm ghost fbt" data-act="ftog" aria-expanded="${!!S.ui.fo}">${ic('filter')}<span>조건</span>${on?`<span class="sn">${on}</span>`:''}</button>`:'';
 const sr=V.search?`<label class="srf">${ic('search')}<input type="search" id="q_${CUR}" placeholder="${esc(V.search.ph)}" value="${esc(S.q)}" data-chg="q" autocomplete="off"></label>`:'';
 return `<div class="tool" id="tool">${tabs}${fold?fb+sr+fs:fs+sr}<span class="sp"></span><span id="rst"></span>${V.tools?V.tools(S):''}</div>`;
}
function listRender(pb,P){
 const S=st(CUR),V=view(P,S);
 pb.className='pb';
 pb.innerHTML=(V.note?`<div class="note ${V.note.tone||''}">${ic(V.note.ic||'info')}<span>${typeof V.note.t==='function'?V.note.t():V.note.t}</span></div>`:'')+(V.stats?`<div class="stats">${statsHtml(V,S)}</div>`:'')+(V.above?V.above(S):'')+toolbar(P,V,S)+`<div class="lst${V.card?' bare':''}" id="lst"></div><div class="pg" id="pgr"></div>`;
 fitList();LRO.disconnect();LH=$('#lst').clientHeight;LRO.observe($('#lst'));
}
let LH=0,LRT=0;const LRO=new ResizeObserver(()=>{clearTimeout(LRT);LRT=setTimeout(()=>{const b=$('#lst');if(b&&Math.abs(b.clientHeight-LH)>2){LH=b.clientHeight;fitList()}},60)});
function rstBtn(){const S=st(CUR),on=Object.values(S.f).some(v=>v)||S.q;const el=$('#rst');if(el)el.innerHTML=on?`<button class="lk" data-act="reset">${ic('x')}조건 지우기</button>`:''}
function stateHtml(V,S,kind,err){
 if(kind==='loading')return `<div class="skel" aria-label="불러오는 중">${'<i></i>'.repeat(8)}</div>`;
 if(kind==='error'){const nf=err&&err.status===404&&V.notDeployed;return nf?`<div class="state">${ic('info')}<b>${esc(V.notDeployed.t)}</b><p>${esc(V.notDeployed.b)}</p></div>`:`<div class="state err">${ic('alert')}<b>목록을 불러오지 못했습니다</b><p>${esc(err?errMsg(err):'서버가 500 오류를 돌려줬습니다. 잠시 뒤 다시 시도하거나 수집 현황에서 서버 상태를 확인해 주세요.')}</p><button class="bt sm" data-act="retry">${ic('refresh')}<span>다시 시도</span></button></div>`}
 const fil=Object.values(S.f).some(v=>v)||S.q;
 return `<div class="state">${ic(V.emptyIc||'inbox')}<b>${esc(fil?'조건에 맞는 항목이 없습니다':(V.empty||'아직 항목이 없습니다'))}</b>${fil?`<button class="bt sm" data-act="reset">${ic('x')}<span>조건 지우기</span></button>`:V.emptySub?`<p>${V.emptySub}</p>`:''}</div>`;
}
function fitList(){
 const P=PG[CUR],S=st(CUR),V=view(P,S),box=$('#lst');if(!box)return;
 rstBtn();updBulk();
 const forced=S.force;
 if(forced==='loading'||forced==='error'){box.innerHTML=stateHtml(V,S,forced);$('#pgr').innerHTML='';return}
 if(V.remote&&forced!=='empty')return fitRemote(V,S,box);
 if(forced!=='empty'&&!ensure(V)){const src=srcOf(V);box.innerHTML=stateHtml(V,S,src._err?'error':'loading',src._err);$('#pgr').innerHTML='';if(V.stats)refreshStats();return}
 const rows=forced==='empty'?[]:filtered(V,S);
 if(!rows.length){box.innerHTML=stateHtml(V,S,'empty');$('#pgr').innerHTML=`<span class="rng">0${V.unit||'개'}</span>`;return}
 const card=V.card||box.clientWidth<640;
 const H=box.clientHeight;let cap;
 box.innerHTML=card?cardsHtml(V,rows.slice(0,Math.min(rows.length,8)),S):tableHtml(V,rows.slice(0,1),S);
 if(card){const g=box.querySelector('.cards'),cs=getComputedStyle(g),cols=cs.gridTemplateColumns.split(' ').length,gap=parseFloat(cs.rowGap)||0,pad=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom);
  // 한 줄에 카드 하나(휴대폰): 카드 높이가 제각각이라 개수 대신 실제 높이로 장을 나눕니다
  if(cols===1){const key=['c',CUR,S.tab,box.clientWidth,H,rows.map(r=>r.id+(r._v||'')).join(',')].join('|');
   if(S.pk!==key){S.tight=false;box.innerHTML=cardsHtml(V,rows,S);const g2=box.querySelector('.cards');
    // 장마다 가장 덜 찬 정도(0~1). 카드 하나만 남은 장이 40%를 못 채우면 여백을 줄인 모양(tight)으로 한 번 더 나눠 봅니다
    const cut=()=>{const hs=[...g2.children].map(c=>c.offsetHeight),gp=parseFloat(getComputedStyle(g2).rowGap)||0,P=evenSplit(hs,gp,H-pad);return{P,min:Math.min(...P.map(L=>(L.reduce((a,i)=>a+hs[i],0)+gp*(L.length-1))/(H-pad)))}};
    let r=cut();if(r.P.length>1&&r.min<.42){g2.classList.add('tight');const t=cut();if(t.P.length<r.P.length||t.min>r.min){r=t;S.tight=true}else g2.classList.remove('tight')}
    S.packs=r.P;S.pk=key}
   const N=S.packs.length;S.page=Math.max(0,Math.min(S.page,N-1));const ix=S.packs[S.page],sl=ix.map(i=>rows[i]);S.vis=sl;S.per=Math.max(...S.packs.map(p=>p.length));
   box.innerHTML=cardsHtml(V,sl,S);pager($('#pgr'),S.page,N,ix[0]+1,ix[ix.length-1]+1,rows.length,V.unit||'개');return}
  S.tight=false;const h=Math.max(...[...g.children].map(c=>c.offsetHeight));cap=cols*Math.max(1,Math.floor((H-pad+gap)/(h+gap)))}
 else{S.tight=false;// 표: 줄마다 높이가 달라(두 줄로 접힌 칸) 실제 높이로 장을 나눕니다. 칸 너비는 고정이라 한 번 재면 됩니다
  const key=['t',CUR,S.tab,box.clientWidth,H,rows.map(r=>r.id+(r._v||'')).join(',')].join('|');
  if(S.pk!==key){box.innerHTML=tableHtml(V,rows,S);const th=box.querySelector('thead').getBoundingClientRect().height;S.packs=evenSplit([...box.querySelectorAll('tbody tr')].map(t=>t.getBoundingClientRect().height),0,H-th-2);S.pk=key}
  const N=S.packs.length;S.page=Math.max(0,Math.min(S.page,N-1));const ix=S.packs[S.page],sl=ix.map(i=>rows[i]);S.vis=sl;S.per=Math.max(...S.packs.map(p=>p.length));
  box.innerHTML=tableHtml(V,sl,S);pager($('#pgr'),S.page,N,ix[0]+1,ix[ix.length-1]+1,rows.length,V.unit||'개');return}
 const N=Math.max(1,Math.ceil(rows.length/cap)),bs=Math.floor(rows.length/N),ex=rows.length%N,at=k=>k*bs+Math.min(k,ex);
 S.page=Math.max(0,Math.min(S.page,N-1));S.per=Math.ceil(rows.length/N);
 const a0=at(S.page),sl=rows.slice(a0,at(S.page+1));S.vis=sl;
 box.innerHTML=card?cardsHtml(V,sl,S):tableHtml(V,sl,S);
 pager($('#pgr'),S.page,N,a0+1,a0+sl.length,rows.length,V.unit||'개');
}
/* 큰 목록(회원·클러스터·이벤트·로그 …): 서버가 쪽(chunk)으로 나눠 줍니다.
   거르기·찾기·정렬은 서버에 맡기고, 한 장에 들어가는 줄 수는 줄의 실제 높이를 재서 정합니다 */
function fitRemote(V,S,box){
 const R=V.remote,key=CUR+'|'+S.tab+'|'+R.key(S)+'|'+S.q+'|'+JSON.stringify(S.sort||V.sort||'');
 if(!S.rm||S.rm.key!==key)S.rm={key,total:null,chunks:{},err:null,busy:{},maxh:0};S.tight=false;
 const M=S.rm,size=R.size||100,k=CUR;
 const load=c=>{if(M.chunks[c]||M.busy[c])return;M.busy[c]=1;Promise.resolve(R.fetch(S,c,size)).then(r=>{M.chunks[c]=r.rows;M.total=r.total;M.err=null;if(R.after)R.after(r,S)},e=>{M.err=e}).finally(()=>{delete M.busy[c];if(CUR===k&&S.rm===M&&$('#lst')){UPD=new Date();const u=$('#upd');if(u)u.textContent=hm(UPD)+':'+p2(UPD.getSeconds());if(V.stats)refreshStats();chrome();fitList()}})};
 const range=(off,len)=>{const out=[];let miss=false;for(let i=off;i<Math.min(off+len,M.total);i++){const c=Math.floor(i/size)+1;if(!M.chunks[c]){load(c);miss=true;continue}out.push(M.chunks[c][i%size])}return miss?null:out.filter(Boolean)};
 if(M.total==null){if(M.err){box.innerHTML=stateHtml(V,S,'error',M.err);$('#pgr').innerHTML='';return}load(1);box.innerHTML=stateHtml(V,S,'loading');$('#pgr').innerHTML='';return}
 if(!M.total){box.innerHTML=stateHtml(V,S,'empty');$('#pgr').innerHTML=`<span class="rng">0${V.unit||'개'}</span>`;return}
 const card=V.card||box.clientWidth<640,H=box.clientHeight;
 const mk=[card,box.clientWidth,H].join('|');
 if(M.mk!==mk){// 첫 쪽의 줄을 모두 그려 가장 높은 줄을 잽니다
  const sample=(M.chunks[1]||[]).slice(0,size);
  box.innerHTML=card?cardsHtml(V,sample,S):tableHtml(V,sample,S);
  if(card){const g=box.querySelector('.cards'),cs=getComputedStyle(g),cols=cs.gridTemplateColumns.split(' ').length,gap=parseFloat(cs.rowGap)||0,pad=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom);M.maxh=Math.max(...[...g.children].map(c=>c.offsetHeight),1);M.cap=cols*Math.max(1,Math.floor((H-pad+gap)/(M.maxh+gap)));M.geo={cols,gap,pad}}
  else{const th=box.querySelector('thead').getBoundingClientRect().height;M.maxh=Math.max(...[...box.querySelectorAll('tbody tr')].map(t=>t.getBoundingClientRect().height),1);M.cap=Math.max(1,Math.floor((H-th-2)/M.maxh));M.geo={th}}
  M.mk=mk;
 }
 // 장마다 고르게: 장 수는 한 장에 들어가는 줄 수로 정하고, 줄은 장마다 거의 같은 수로 나눕니다(마지막 장만 텅 비지 않게)
 const N=Math.max(1,Math.ceil(M.total/M.cap)),at=k=>Math.floor(k*M.total/N);S.page=Math.max(0,Math.min(S.page,N-1));
 const off=at(S.page),len=at(S.page+1)-off,sl=range(off,len);
 if(!sl){box.innerHTML=stateHtml(V,S,'loading');pager($('#pgr'),S.page,N,off+1,off+len,M.total,V.unit||'개');return}
 S.vis=sl;S.per=Math.ceil(M.total/N);
 box.innerHTML=card?cardsHtml(V,sl,S):tableHtml(V,sl,S);
 // 첫 쪽보다 높은 줄이 있어 넘치면, 그 높이로 다시 재서 나눕니다
 if(box.scrollHeight>box.clientHeight+2&&sl.length>1){const hs=card?[...box.querySelectorAll('.cards>*')].map(c=>c.offsetHeight):[...box.querySelectorAll('tbody tr')].map(t=>t.getBoundingClientRect().height);const mx=Math.max(...hs);if(mx>M.maxh){M.maxh=mx;M.cap=card?M.geo.cols*Math.max(1,Math.floor((H-M.geo.pad+M.geo.gap)/(mx+M.geo.gap))):Math.max(1,Math.floor((H-M.geo.th-2)/mx));const was=off,N2=Math.max(1,Math.ceil(M.total/M.cap));S.page=Math.min(N2-1,Math.floor(was*N2/M.total));return fitRemote(V,S,box)}}
 pager($('#pgr'),S.page,N,off+1,off+sl.length,M.total,V.unit||'개');
}
function pager(el,k,N,a,b,tot,unit){el.innerHTML=`<span class="rng">${n(a)}–${n(b)} / ${n(tot)}${unit}</span><span class="sp"></span><button class="ib" data-act="pgp" aria-label="이전 장"${k?'':' disabled'}>${ic('chevl')}</button><span class="pn"><b>${k+1}</b> / ${N}쪽</span><button class="ib" data-act="pgn" aria-label="다음 장"${k<N-1?'':' disabled'}>${ic('chev')}</button>`}
const sortIc=(S,c,V)=>{const so=S.sort||V.sort;return so&&so.k===c.k?ic(so.d>0?'up':'down'):ic('sort')};
function cell(c,r){
 const v=c.get?c.get(r):r[c.k];
 switch(c.t){
  case 'two':return `<div class="two"><b>${esc(v)}</b><small>${c.sub?c.sub(r):''}</small></div>`;
  case 'num':return `<span class="nm">${c.f?c.f(v,r):n(v)}</span>`;
  case 'pill':{const m=c.map[v]||[v??'—','mu'];return pill(m[0],m[1])}
  case 'date':return v?`<span class="nm" title="${full(v)}">${dt(v)}</span>`:'—';
  case 'rel':return v?`<span title="${full(v)}">${rel(v)}</span>`:'—';
  case 'mono':return `<code class="tx">${esc(v)}</code>`;
  case 'tier':return tier(v);
  case 'sev':return sev(v);
  case 'cc':return cc(v);
  case 'sw':return `<button class="sw" role="switch" aria-checked="${!!v}" data-act="${c.act}" aria-label="${esc(c.l)}"><i></i></button>`;
  case 'h':return c.h(r);
  default:return `<span class="tx" title="${esc(v)}">${esc(v??'—')}</span>`;
 }
}
function tableHtml(V,rows,S){
 const cb=!!V.bulk,all=rows.length&&rows.every(r=>S.sel.has(r.id));
 const sortable=c=>c.s&&(!V.remote||(V.remote.sorts||[]).includes(c.k));
 return `<table class="tb"><thead><tr>${cb?`<th class="cb"><input type="checkbox" data-act="selall" aria-label="이 장 모두 고르기"${all?' checked':''}></th>`:''}${V.cols.map(c=>`<th class="${c.pri?'p'+c.pri:''} ${c.al||''}"${c.w?` style="width:${c.w}"`:''}>${sortable(c)?`<button data-act="sort" data-k="${c.k}">${esc(c.l)}${sortIc(S,c,V)}</button>`:esc(c.l)}</th>`).join('')}${V.rowAct?'<th class="ra"><span class="sr">작업</span></th>':''}</tr></thead><tbody>${rows.map(r=>`<tr data-id="${esc(r.id)}"${S.sel.has(r.id)?' class="sel"':''}${V.dim&&V.dim(r)?' data-dim':''}>${cb?`<td class="cb"><input type="checkbox" data-act="sel" aria-label="고르기"${S.sel.has(r.id)?' checked':''}></td>`:''}${V.cols.map(c=>`<td class="${c.pri?'p'+c.pri:''} ${c.al||''}">${cell(c,r)}</td>`).join('')}${V.rowAct?`<td class="ra"><button class="ib sm" data-act="rowmenu" aria-label="작업 더 보기" aria-haspopup="menu">${ic('more')}</button></td>`:''}</tr>`).join('')}</tbody></table>`;
}
function cardsHtml(V,rows,S){return `<div class="cards${S&&S.tight?' tight':''}">${rows.map(r=>V.card?V.card(r,S):autoCard(V,r,S)).join('')}</div>`}
function autoCard(V,r,S){
 const c0=V.cardT?V.cols.find(c=>c.k===V.cardT):V.cols[0],rest=V.cols.filter(c=>c!==c0),stc=rest.find(c=>c.st);
 const pool=rest.filter(c=>c!==stc&&!c.nocard),meta=[...pool.filter(c=>!c.pri),...pool.filter(c=>c.pri===2),...pool.filter(c=>c.pri===3)].slice(0,V.cardN||2);
 return `<div class="card ac${S.sel.has(r.id)?' sel':''}" data-id="${esc(r.id)}"${V.dim&&V.dim(r)?' data-dim':''}><div class="ch">${V.bulk?`<input type="checkbox" data-act="sel" aria-label="고르기"${S.sel.has(r.id)?' checked':''}>`:''}<h3 class="ttl">${V.cardTitle?V.cardTitle(r):c0.t==='two'?`${esc(c0.get?c0.get(r):r[c0.k])}`:cell(c0,r)}</h3>${stc?cell(stc,r):''}${V.rowAct?`<button class="ib sm" data-act="rowmenu" aria-label="작업 더 보기">${ic('more')}</button>`:''}</div>${V.cardMeta?`<div class="meta">${V.cardMeta(r)}</div>`:c0.t==='two'&&c0.sub?`<div class="meta">${c0.sub(r)}</div>`:''}${meta.length?`<div class="facts">${meta.map(c=>{const h=cell(c,r),w=c.wide||['two','mono'].includes(c.t)||/mailx/.test(h);return `<span${w?' class="w"':''}><i>${esc(c.cl||c.l)}</i>${h}</span>`}).join('')}</div>`:''}</div>`;
}
function updBulk(){
 const tool=$('#tool');if(!tool)return;const S=st(CUR),V=view(PG[CUR],S);let b=$('#bulk');
 if(!V.bulk||!S.sel.size){b&&b.remove();return}
 if(!b){b=document.createElement('div');b.id='bulk';b.className='bulk';tool.appendChild(b)}
 b.innerHTML=`<b>${S.sel.size}개 고름</b>${V.bulk.map(x=>`<button class="bt sm ${x.c||''}" data-act="bulk" data-k="${x.k}">${x.ic?ic(x.ic):''}<span>${esc(x.l)}</span></button>`).join('')}<span class="sp" style="flex:1"></span><button class="bt sm ghost" data-act="selclr">고르기 풀기</button>`;
}
// 지금 보이는(또는 받아 둔) 줄에서 id 로 찾습니다
function rowsAll(V){if(V.remote){const M=st(CUR).rm;return M?Object.values(M.chunks).flat():[]}return rowsOf(V)}
function rowOf(el){const id=el.closest('[data-id]')?.dataset.id;if(id==null)return null;const V=view(PG[CUR],st(CUR));if(DRW&&DRW.row&&String(DRW.row.id)===id&&el.closest('#drw'))return DRW.row;return (V.rows||V.load||V.remote?rowsAll(V).find(r=>String(r.id)===id):null)||(V.find?V.find(id):null)}
function refreshList(){const V=view(PG[CUR],st(CUR));if(V.render){render();return}const S=st(CUR);S.pk=null;fitList();if(V.stats)refreshStats();const nt=$('#pb > .note > span');if(nt&&V.note&&typeof V.note.t==='function')nt.innerHTML=V.note.t();const t=$('.seg[role=tablist]');if(t&&PG[CUR].tabs)t.outerHTML=segHtml(PG[CUR],S)}
// 한 줄 바꾼 뒤: 표를 다시 재고(줄 높이가 바뀔 수 있음) 그립니다
const touch=r=>{if(r)r._v=(r._v||0)+1;st(CUR).pk=null;if(st(CUR).rm)st(CUR).rm.mk=null};
const redraw=r=>{touch(r);refreshList()};

/* ── 겹 화면 ── */
let POPA=null,DLG=null,DRW=null;
function pop(anchor,html){const p=$('#pop');p.innerHTML=html;p.className='on';const r=anchor.getBoundingClientRect(),w=p.offsetWidth,h=p.offsetHeight,rl=anchor.closest('#rail');let x,y;if(rl){x=r.right+8;y=r.top}else if(anchor.closest('.phd .pt,.pnl header')){x=r.left;y=r.bottom+6}else{x=r.right-w;y=r.bottom+6}x=Math.max(8,Math.min(x,innerWidth-w-8));if(y+h>innerHeight-8)y=Math.max(8,rl?innerHeight-h-8:r.top-h-6);p.style.left=x+'px';p.style.top=y+'px';POPA=anchor;const f=p.querySelector('button,a');f&&f.focus({preventScroll:true})}
function closePop(){const p=$('#pop');if(p&&p.className){p.className='';p.innerHTML='';POPA=null}}
function scrim(on){const s=$('#scrim');if(s)s.classList.toggle('on',on)}
function drawer(d){
 const D=$('#drw');if(!D||!d)return;D.dataset.id=d.id??'';DRW=d;
 D.innerHTML=`<div class="dh"><div><small>${esc(d.kind||'')}</small><h2>${d.title}</h2>${d.pills?`<div class="pls">${d.pills}</div>`:''}</div><button class="ib" data-act="close" aria-label="닫기">${ic('x')}</button></div><div class="db">${d.body}</div>${d.foot?`<div class="df">${d.foot}</div>`:''}`;
 D.classList.add('on');D.setAttribute('aria-hidden','false');scrim(true);setTimeout(()=>{const b=D.querySelector('.dh .ib');b&&b.focus({preventScroll:true})},30);
 if(d.after)d.after(D);
}
// 서랍을 연 채로 내용만 바꿉니다(서버에서 더 받아 온 뒤 등). 그 사이 다른 서랍이 열렸으면 건드리지 않습니다
const redrawer=(id,make)=>{if(DRW&&String(DRW.id)===String(id)&&$('#drw').classList.contains('on'))drawer(make())};
function closeDrw(){const D=$('#drw');DRW=null;if(D&&D.classList.contains('on')){D.classList.remove('on');D.dataset.id='';D.setAttribute('aria-hidden','true');scrim(false)}}
function ask(o){
 DLG=o;const d=$('#dlg');
 d.innerHTML=`<div class="dbox" role="alertdialog" aria-modal="true" aria-labelledby="dlgT"><h2 id="dlgT">${o.t}</h2>${o.b?`<p>${o.b}</p>`:''}${o.extra||''}${o.reason?`<label class="fld" id="dlgF"><span>${esc(o.reason.l)}${o.reason.req?' (꼭 적기)':' (적지 않아도 됨)'}</span><textarea id="dlgR" rows="2" placeholder="${esc(o.reason.ph||'')}"></textarea><em id="dlgE"></em></label>`:''}<div class="dact"><button class="bt ghost" data-act="close">취소</button><button class="bt ${o.danger?'danger':'pri'}" data-act="dlgok">${esc(o.ok||'확인')}</button></div></div>`;
 d.classList.add('on');setTimeout(()=>{const f=d.querySelector('#dlgR')||d.querySelector(o.danger?'[data-act=close]':'[data-act=dlgok]');f&&f.focus()},30);
}
function closeDlg(){const d=$('#dlg');if(!d)return;d.classList.remove('on');d.innerHTML='';DLG=null}
function toast(msg,o={}){
 const T=$('#toasts');if(!T)return;
 const el=document.createElement('div');el.className='tst '+(o.tone||'');el.setAttribute('role','status');
 el.innerHTML=`${ic(o.tone==='bad'?'alert':'ok')}<span>${msg}</span>${o.undo?'<button>되돌리기</button>':''}`;
 T.appendChild(el);while(T.children.length>3)T.firstChild.remove();
 const t=setTimeout(()=>el.remove(),o.undo?6500:o.tone==='bad'?6000:3600);
 if(o.undo)el.querySelector('button').onclick=async()=>{clearTimeout(t);el.remove();try{await o.undo();toast('되돌렸습니다')}catch(e){fail(e)}};
}
function sheet(){
 const S=$('#sheet');
 S.innerHTML=`<div class="shh"><b>전체 메뉴</b><button class="ib" data-act="close" aria-label="닫기">${ic('x')}</button></div><div class="shb">${NAV.map(G=>`<div class="shg"><h3>${G.g}</h3><div>${pagesOf(G).map(k=>{const b=badge(k);return `<a href="${U(k)}" class="${k===CUR?'on':''}">${ic(PG[k].ic)}<span>${esc(PG[k].t)}</span>${b?`<span class="bd">${b}</span>`:''}</a>`}).join('')}</div></div>`).join('')}<div class="shg"><h3>계정</h3><div><a href="/" data-act="site">${ic('home')}<span>메인 사이트</span></a><a href="#" data-act="logout">${ic('out')}<span>로그아웃</span></a></div></div></div>`;
 S.classList.add('on');S.setAttribute('aria-hidden','false');scrim(true);
}
function closeSheet(){const S=$('#sheet');if(S&&S.classList.contains('on')){S.classList.remove('on');S.setAttribute('aria-hidden','true');scrim(false)}}
function closeAll(){closePop();closeDrw();closeDlg();closeSheet();closeCmd()}

/* ── 찾기 (Ctrl K): 메뉴 이름은 바로, 사용자·이슈·소스는 서버에서 찾아 덧붙입니다 ── */
let CMDI=0,CMDR=[],CMDX=[],CMDT=0,CMDQ='';
function cmdOpen(){
 const c=$('#cmd');c.innerHTML=`<div class="cbox" role="dialog" aria-label="찾기"><label class="cin">${ic('search')}<input id="cq" placeholder="페이지 이름, 사용자 닉네임, 소스 이름" autocomplete="off" aria-label="찾을 말"><kbd>Esc</kbd></label><div class="cres" id="cres" role="listbox"></div><div class="chint"><span>↑↓ 고르기</span><span>Enter 열기</span><span>Esc 닫기</span></div></div>`;
 c.classList.add('on');const q=$('#cq');q.focus();q.oninput=()=>{CMDI=0;cmdList(q.value);cmdFind(q.value)};CMDX=[];cmdList('');
}
function cmdList(q){
 q=q.trim().toLowerCase();const out=[];
 for(const G of NAV)for(const k of pagesOf(G)){const P=PG[k];if(!q||P.t.toLowerCase().includes(q)||G.g.includes(q))out.push({ic:P.ic,t:P.t,s:G.g,go:()=>go(k)})}
 if(q&&q===CMDQ)out.push(...CMDX);
 CMDR=out.slice(0,8);if(CMDI>=CMDR.length)CMDI=0;
 const box=$('#cres');if(!box)return;
 box.innerHTML=CMDR.length?CMDR.map((x,i)=>`<button class="cr${i===CMDI?' on':''}" role="option" aria-selected="${i===CMDI}" data-act="cmdgo" data-i="${i}">${ic(x.ic)}<span>${esc(x.t)}</span><small>${esc(x.s)}</small></button>`).join(''):`<div class="state" style="position:static;padding:24px">${ic('search')}<b>${q.length>=2&&q!==CMDQ?'찾는 중…':'찾은 것이 없습니다'}</b></div>`;
}
const SEARCHERS=[];// async q => [{ic,t,s,go}]
function cmdFind(raw){
 clearTimeout(CMDT);const q=raw.trim().toLowerCase();if(q.length<2){CMDQ='';CMDX=[];return}
 CMDT=setTimeout(async()=>{const res=await Promise.all(SEARCHERS.map(f=>Promise.resolve().then(()=>f(q)).catch(()=>[])));const cq=$('#cq');if(!cq||cq.value.trim().toLowerCase()!==q)return;CMDQ=q;CMDX=res.flat().slice(0,6);cmdList(cq.value)},260);
}
function closeCmd(){const c=$('#cmd');if(c&&c.classList.contains('on')){c.classList.remove('on');c.innerHTML=''}}
// 다른 화면으로 가서 그 줄의 서랍을 엽니다(찾기·할 일에서 씀)
const openOn=(k,make)=>{go(k);setTimeout(()=>{const d=make();d&&drawer(d)},60)};

/* ── 동작 (클릭) ── */
let POPR=null,POPI=[];
const A={
 close(){if($('#dlg').classList.contains('on'))return closeDlg();if($('#cmd').classList.contains('on'))return closeCmd();closePop();closeDrw();closeSheet()},
 cmd(){closeAll();cmdOpen()},
 cmdgo(a){const x=CMDR[+a.dataset.i];closeCmd();x&&x.go()},
 menu(){closeAll();sheet()},
 site(a,r,e){e&&e.preventDefault();closeAll();location.href='/'},
 logout(a,r,e){e&&e.preventDefault();closeAll();ask({t:'로그아웃할까요?',b:'다시 들어오려면 관리자 계정으로 로그인해야 합니다.',ok:'로그아웃',then:async()=>{try{if(window.WWP_ADMIN&&window.WWP_ADMIN.logout)await window.WWP_ADMIN.logout()}catch(e){}location.href='/'}})},
 who(a){pop(a,`<div class="mh">운영팀 · 관리자</div><button class="mi" data-act="site">${ic('home')}메인 사이트</button><button class="mi" data-act="cmd">${ic('search')}찾기<small>Ctrl K</small></button><div class="msep"></div><button class="mi danger" data-act="logout">${ic('out')}로그아웃</button>`)},
 grp(a){const G=NAV.find(G=>G.g===a.dataset.g);if(narrow()){pop(a,`<div class="mh">${G.g}</div>${G.p.map(k=>`<a class="mi" href="${U(k)}">${ic(PG[k].ic)}${esc(PG[k].t)}${badge(k)?`<small>${badge(k)}</small>`:''}</a>`).join('')}${G.old?`<div class="msep"></div><div class="mh">옛 도구</div>${G.old.map(k=>`<a class="mi" href="${U(k)}">${ic(PG[k].ic)}${esc(PG[k].t)}</a>`).join('')}`:''}`);return}go(LAST[G.g]||G.p[0])},
 sib(a){const G=grpOf(CUR);pop(a,`<div class="mh">${G.g}</div>${pagesOf(G).map(k=>`<a class="mi" href="${U(k)}"${k===CUR?' aria-current="page"':''}>${ic(PG[k].ic)}${esc(PG[k].t)}${k===CUR?`<small>지금 화면</small>`:badge(k)?`<small>${badge(k)}</small>`:''}</a>`).join('')}`)},
 lamp(a){const L=LAMPS[+a.dataset.i],s=L.s();pop(a,`<div class="mh">${L.l} · ${({ok:'정상',warn:'주의',bad:'경고',off:'모름'})[s]}</div><div class="ptx">${L.why()}</div><a class="mi" href="${U(L.to)}">${ic('chev')}${esc(PG[L.to].t)}에서 보기</a>`)},
 // 새로 불러오기: 이 화면이 받아 둔 목록·숫자를 버리고 서버에서 다시 받습니다
 refresh(a){const i=a&&a.querySelector('.ic');i&&i.animate([{transform:'rotate(0)'},{transform:'rotate(360deg)'}],{duration:500});freshen(CUR)},
 retry(){freshen(CUR)},
 tab(a){const S=st(CUR);S.tab=a.dataset.k;S.f={};S.q='';S.page=0;S.sel.clear();S.sort=null;render()},
 stf(a){const S=st(CUR),k=a.dataset.k,v=a.dataset.v;S.f[k]=S.f[k]===v?'':v;S.page=0;render()},
 chip(a){const S=st(CUR);S.f[a.dataset.k]=a.dataset.v;S.page=0;render()},
 reset(){const S=st(CUR);S.f={};S.q='';S.page=0;render()},
 sort(a){const S=st(CUR),V=view(PG[CUR],S),k=a.dataset.k,cur=S.sort||V.sort;S.sort={k,d:cur&&cur.k===k?-cur.d:-1};S.page=0;fitList()},
 ftog(){const S=st(CUR);S.ui.fo=!S.ui.fo;render();const b=$('.fbt');b&&b.focus({preventScroll:true})},
 pgp(){const S=st(CUR);if(S.leaf!=null&&S.leaves)return leafGo(-1);S.page--;fitList()},
 pgn(){const S=st(CUR);if(S.leaf!=null&&S.leaves)return leafGo(1);S.page++;fitList()},
 sel(a,r){if(!r)return;const S=st(CUR);S.sel.has(r.id)?S.sel.delete(r.id):S.sel.add(r.id);a.closest('tr,.card').classList.toggle('sel',S.sel.has(r.id));const all=$('[data-act=selall]');if(all)all.checked=(S.vis||[]).every(x=>S.sel.has(x.id));updBulk()},
 selall(a){const S=st(CUR);const on=a.checked;(S.vis||[]).forEach(r=>on?S.sel.add(r.id):S.sel.delete(r.id));fitList()},
 selclr(){st(CUR).sel.clear();fitList()},
 bulk(a){const S=st(CUR),V=view(PG[CUR],S),b=V.bulk.find(x=>x.k===a.dataset.k);const rows=rowsAll(V).filter(r=>S.sel.has(r.id));b.run(rows)},
 rowmenu(a,r){if(!r)return;const V=view(PG[CUR],st(CUR));const items=V.rowAct(r).filter(Boolean);pop(a,items.map(x=>x==='-'?'<div class="msep"></div>':`<button class="mi${x.danger?' danger':''}" data-act="rowdo" data-k="${x.k}">${ic(x.ic||'chev')}${esc(x.l)}</button>`).join(''));POPR=r;POPI=items},
 rowdo(a){const x=POPI.find(i=>i&&i.k===a.dataset.k),r=POPR;closePop();x&&x.run(r)},
 dlgok(a){if(!DLG)return;const R=$('#dlgR');const v=R?R.value.trim():'';if(DLG.reason&&DLG.reason.req&&!v){$('#dlgF').classList.add('err');$('#dlgE').textContent='사유를 적어 주세요. 관리자 기록에 남습니다.';R.focus();return}
  let x=null;if(DLG.read){x=DLG.read();if(x&&x.__err){const e=$('#dlgE')||$('#dlg .dact');toast(esc(x.__err),{tone:'bad'});return}}
  const f=DLG.then;closeDlg();f&&f(v,x)},
 // 이메일 보기: 서버에 "봤다"는 기록을 남기고(관리자 기록) 화면에 펼칩니다. 기록 기능이 아직 없는 서버면 그렇다고 알립니다
 async reveal(a){const w=a.closest('[data-mail]');if(!w)return;const mail=w.dataset.mail,tt=w.dataset.tt||'user',tid=w.dataset.tid||'';
  let logged=false;try{await api('/admin/audit/email-view',{method:'POST',body:{target_type:tt,target_id:String(tid)}});logged=true}catch(e){if(e.status&&e.status!==404&&e.status!==405){fail(e,'기록');return}}
  w.innerHTML=`<span class="nm">${esc(mail)}</span>`;toast(logged?'이메일을 펼쳤습니다. 관리자 기록에 남았습니다':'이메일을 펼쳤습니다. 서버에 기록 기능이 아직 없어 기록에는 남지 않았습니다',{tone:logged?'':'bad'})}
};
// 가린 이메일 + "보기" 단추. tt·tid 는 기록에 남길 대상
const mailx=(e,tt,tid)=>e?`<span class="mailx" data-mail="${esc(e)}" data-tt="${esc(tt||'user')}" data-tid="${esc(tid??'')}"><span class="mask">${esc(maskMail(e))}</span><button class="lk" data-act="reveal">보기</button></span>`:'—';
function freshen(k){
 const S=st(k);S.force=null;reload(k);const P=PG[k];if(P&&P.needs)stale(...P.needs);
 if(P&&P.onRefresh)P.onRefresh();UPD=new Date();const u=$('#upd');if(u)u.textContent=hm(UPD)+':'+p2(UPD.getSeconds());
 if(CUR===k)refreshList();
}
document.addEventListener('click',e=>{
 if(!$('#app'))return;
 const a=e.target.closest('[data-act]');
 if(a&&!a.matches('select,input[type=search],input[type=text],input[type=number],input[type=email],input[type=url],input[type=date],textarea')){
  const act=a.dataset.act,P=PG[CUR],V=view(P,st(CUR)),r=a.closest('#lst,#drw,.pnl,#pb')?rowOf(a):null;
  if(a.tagName==='A'&&(a.getAttribute('href')==='#'||act==='site'||act==='logout'))e.preventDefault();
  if(act!=='rowmenu'&&act!=='who'&&act!=='lamp'&&act!=='grp'&&act!=='sib'&&!a.closest('#pop'))closePop();
  if(A[act]){A[act](a,r,e);return}
  if(DRW&&DRW.act&&DRW.act[act]&&a.closest('#drw')){DRW.act[act](DRW.row,a,e);return}
  if(V.act&&V.act[act]){V.act[act](r,a,e);return}
  if(P.act&&P.act[act]){P.act[act](r,a,e);return}
  return;
 }
 // /admin 안의 이동은 새로 고치지 않고 화면만 바꿉니다(새 탭 열기·가운데 단추는 그대로)
 const ln=e.target.closest('a[href^="/admin"]');
 if(ln&&!e.defaultPrevented&&e.button===0&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey&&!e.altKey&&ln.target!=='_blank'){
  e.preventDefault();const k=ln.getAttribute('href').replace(/^\/admin\/?/,'').split(/[?#]/)[0]||'dash';closeAll();go(k);return}
 if(!e.target.closest('#pop'))closePop();
 if(e.target.closest('#pop a'))closePop();
 const row=e.target.closest('#lst tr[data-id],#lst .card[data-id]');
 if(row&&!e.target.closest('input,select,button,a,textarea,label')){const P=PG[CUR],V=view(P,st(CUR)),r=rowOf(row);if(r&&V.drawer)drawer(V.drawer(r))}
});
document.addEventListener('change',e=>{
 if(!$('#app'))return;
 const a=e.target.closest('[data-chg]');if(!a)return;const k=a.dataset.chg,P=PG[CUR],S=st(CUR),V=view(P,S),r=rowOf(a);
 if(k==='flt'){S.f[a.dataset.k]=a.value;S.page=0;a.classList.toggle('set',!!a.value);fitList();return}
 if(k==='q')return;
 if(DRW&&DRW.chg&&DRW.chg[k]&&a.closest('#drw')){DRW.chg[k](DRW.row,a,e);return}
 const fn=(V.chg&&V.chg[k])||(P.chg&&P.chg[k]);fn&&fn(r,a,e);
});
let QT=0;
document.addEventListener('input',e=>{const a=e.target;if(!$('#app'))return;if(a.dataset.chg==='q'){clearTimeout(QT);QT=setTimeout(()=>{const S=st(CUR);S.q=a.value;S.page=0;fitList()},280);return}
 const k=a.dataset.inp;if(!k)return;const P=PG[CUR],V=view(P,st(CUR));const fn=(DRW&&DRW.inp&&a.closest('#drw')&&DRW.inp[k])||(V.inp&&V.inp[k])||(P.inp&&P.inp[k]);fn&&fn(rowOf(a),a,e)});
document.addEventListener('keydown',e=>{
 if(!$('#app'))return;
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();$('#cmd').classList.contains('on')?closeCmd():(closeAll(),cmdOpen());return}
 if(e.key==='Escape'){A.close();return}
 if($('#cmd').classList.contains('on')){if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();CMDI=(CMDI+(e.key==='ArrowDown'?1:-1)+CMDR.length)%Math.max(1,CMDR.length);cmdList($('#cq').value)}else if(e.key==='Enter'){const x=CMDR[CMDI];if(x){closeCmd();x.go()}}return}
 const typing=/input|select|textarea/i.test(document.activeElement.tagName)||document.activeElement.isContentEditable;
 if(typing&&e.key==='Enter'&&document.activeElement.matches('input[data-chg]:not([type=search])')){document.activeElement.blur();return}
 if(!typing&&e.key==='/'&&!$('#dlg').classList.contains('on')){e.preventDefault();closeAll();cmdOpen();return}
 if(!typing&&!$('#drw').classList.contains('on')&&!$('#dlg').classList.contains('on')&&(e.key==='ArrowRight'||e.key==='ArrowLeft')){const b=$(e.key==='ArrowRight'?'#pgr [data-act=pgn]':'#pgr [data-act=pgp]');if(b&&!b.disabled){e.preventDefault();b.click()}}
});
let RT=0,LW=innerWidth;addEventListener('resize',()=>{if(!$('#scr'))return;clearTimeout(RT);RT=setTimeout(()=>{const was=LW<=1179,is=innerWidth<=1179;LW=innerWidth;closePop();renderAnn();if(was!==is)renderRail();if(view(PG[CUR],st(CUR)).render)render();else fitList()},120)});

/* ── 장(페이지) 나누기: 휴대폰처럼 좁은 화면에서 길어지는 패널 묶음 ── */
function leafify(box){
 const S=st(CUR),kids=[...box.children];kids.forEach(k=>k.hidden=false);box.classList.add('lf');
 const cs=getComputedStyle(box),H=box.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom),gap=parseFloat(cs.rowGap)||0,hs=kids.map(k=>{const m=getComputedStyle(k);return k.offsetHeight+parseFloat(m.marginTop)+parseFloat(m.marginBottom)});
 S.leaves=evenSplit(hs,gap,H-1);S.lmin=Math.min(...S.leaves.map(L=>(L.reduce((a,i)=>a+hs[i],0)+gap*(L.length-1))/H));S.lbox=box;if(S.leaf==null||S.leaf>=S.leaves.length)S.leaf=0;
 leafShow();
 return S.leaves.length;
}
// 높이 hs 인 것들을 순서대로 장에 담습니다: 장 수는 가장 적게, 그 안에서 가장 덜 찬 장이 가장 많이 차도록
function evenSplit(hs,gap,H){
 const n=hs.length,pre=[0];hs.forEach(h=>pre.push(pre[pre.length-1]+h));const span=(a,b)=>pre[b]-pre[a]+gap*(b-a-1);
 let L=[[]],cur=0;hs.forEach((h,i)=>{const add=(L[L.length-1].length?gap:0)+h;if(L[L.length-1].length&&cur+add>H){L.push([i]);cur=h}else{L[L.length-1].push(i);cur+=add}});
 const K=L.length;if(K<2)return L;
 const best=Array.from({length:K+1},()=>new Float64Array(n+1).fill(-1)),cut=Array.from({length:K+1},()=>new Int32Array(n+1));best[0][0]=Infinity;
 for(let k=1;k<=K;k++)for(let i=k;i<=n;i++)for(let j=i-1;j>=k-1;j--){const h=span(j,i);if(h>H&&i-j>1)break;if(best[k-1][j]<0)continue;const v=Math.min(best[k-1][j],h);if(v>best[k][i]){best[k][i]=v;cut[k][i]=j}}
 if(best[K][n]<0)return L;
 const out=[];let i=n;for(let k=K;k>0;k--){const j=cut[k][i];out.unshift(Array.from({length:i-j},(_,x)=>j+x));i=j}
 return out;
}
function leafShow(){const S=st(CUR);if(!S.lbox||!S.leaves)return;const kids=[...S.lbox.children];kids.forEach((k,i)=>k.hidden=!S.leaves[S.leaf].includes(i));const g=$('#pgr');if(g){if(S.leaves.length>1)g.innerHTML=`<span class="rng">${S.leafName?esc(S.leafName(S.leaf)):''}</span><span class="sp"></span><button class="ib" data-act="pgp" aria-label="이전 장"${S.leaf?'':' disabled'}>${ic('chevl')}</button><span class="pn"><b>${S.leaf+1}</b> / ${S.leaves.length}쪽</span><button class="ib" data-act="pgn" aria-label="다음 장"${S.leaf<S.leaves.length-1?'':' disabled'}>${ic('chev')}</button>`;else g.innerHTML=''}}
function leafGo(d){const S=st(CUR);S.leaf=Math.max(0,Math.min(S.leaves.length-1,S.leaf+d));leafShow()}
const overH=el=>el.scrollHeight>el.clientHeight+2||[...el.querySelectorAll('.pnl>.in,.pnl')].some(x=>x.scrollHeight>x.clientHeight+2);
function wideLeaves(box,groups,names){const k=[...box.children];box.classList.add('wp');groups.forEach((g,i)=>{const d=document.createElement('div');d.className='grp g'+(i+1);g.forEach(j=>d.appendChild(k[j]));box.appendChild(d)});const S=st(CUR);S.leaves=groups.map((g,i)=>[i]);S.lbox=box;S.leaf=0;S.leafName=i=>names[i];let bad=false;for(let i=0;i<groups.length;i++){S.leaf=i;leafShow();if(overH(box.children[i]))bad=true}S.leaf=0;leafShow();return !bad}
function noLeaves(){const S=st(CUR);S.leaf=null;S.leaves=null;S.lbox=null}

/* ── 시계 ── */
function tick(){const a=$('#cU'),b=$('#cK');if(!a||!b)return;const d=new Date(),u=`${p2(d.getUTCHours())}:${p2(d.getUTCMinutes())}`,k=new Date(d.getTime()+9*3600e3);a.textContent=u;b.textContent=`${p2(k.getUTCHours())}:${p2(k.getUTCMinutes())}`}

/* ── 상태 주소: /admin/users#users!drawer 같은 주소로 서랍·확인 창·빈 화면을 바로 엽니다(검사 도구용) ── */
function stateOf(s,tries=0){
 const P=PG[CUR],S=st(CUR),V=view(P,S);
 if(['empty','error','loading'].includes(s)){S.force=s;refreshList();return}
 if(s==='drawer'){
  const r=(S.vis||[])[0];
  if(r&&V.drawer){drawer(V.drawer(r));return}
  if(P.demoDrawer&&P.demoDrawer()!==false)return;
  // 목록이 아직 오는 중이면 조금 기다렸다가 다시 봅니다
  if(tries<40){const k=CUR;setTimeout(()=>{if(CUR===k)stateOf(s,tries+1)},100)}
  return}
 if(s==='confirm'){if(P.demoConfirm){if(P.demoConfirm()===false&&tries<40){const k=CUR;setTimeout(()=>{if(CUR===k)stateOf(s,tries+1)},100)}}return}
 if(s==='cmd'){cmdOpen();return}
 if(s==='menu'){sheet();return}
 if(s==='bulk'){(S.vis||[]).slice(0,3).forEach(r=>S.sel.add(r.id));fitList();return}
 if(P.states&&P.states[s])P.states[s]();
}

/* ════════ 화면: 개요·데이터 ════════ */
// 서버 요약값. 한 번 받아 두고 여러 화면이 같이 씁니다(60초 동안)
const gStats=d=>need('stats',()=>api('/admin/stats'),d);
const gPipe=d=>need('pstats',()=>api('/admin/pipeline/stats'),d);
const gTension=d=>need('tension',()=>api('/admin/tension'),d);
const gTrend=d=>need('trending',()=>api('/admin/trending'),d);
const ccOpts=()=>Object.keys(CC).sort((a,b)=>CC[a].localeCompare(CC[b],'ko')).map(c=>[c,`${c} ${CC[c]}`]);
const fr=v=>v==null?null:+v*100;// 0~1 비율 → 퍼센트
const usd=c=>c==null?'—':'$'+(c/100).toLocaleString('en-US',{maximumFractionDigits:0});
// 주소 속 열쇠·토큰은 가립니다(관리자 화면이라도 보이면 안 됨)
const maskUrl=u=>{if(!u)return'';return String(u).replace(/([?&](?:key|api_key|apikey|token|access_token|secret|auth|sig|signature|client_secret|password)=)[^&#]*/gi,'$1•••').replace(/bot\d+:[A-Za-z0-9_-]+/g,'bot•••')};
const copy=async(t,what)=>{try{await navigator.clipboard.writeText(t);toast(`${what||'주소'}를 복사했습니다`)}catch(e){toast('복사하지 못했습니다. 브라우저가 클립보드를 막았습니다',{tone:'bad'})}};

/* ── 긴장도 레벨(서버 0~4) ── */
const LVW=['안정','주의','경계','심각','극심'],LVC=['var(--ok)','#c7d36a','var(--warn)','#ff9157','var(--bad)'];
const lv=v=>{v=Math.max(0,Math.min(4,+v||0));return `<span class="lv" style="--tc:${LVC[v]}">Lv.${v} ${LVW[v]}</span>`};
const ksTone=v=>v>=7?'bad':v>=5?'warn':v>=3?'info':'mu';

/* ── 수집 단계 11개: 서버 /admin/pipeline/stats 숫자로 색을 정합니다 ── */
const STG_DEF=[
 {k:'collect',l:'수집',rule:'활성 소스의 5%를 넘게 오류면 빨강, 오류가 하나라도 있거나 24시간 0건이 15%를 넘으면 호박색.',list:'errsrc'},
 {k:'norm',l:'정규화',rule:'미분류가 35%를 넘으면 빨강, 15%를 넘으면 호박색.',list:'topics',acts:[{k:'reproc',l:'재처리',d:'최근 24시간 이벤트의 심각도를 다시 매기고 비슷한 묶음을 합칩니다. 무거운 작업이라 몇 분 걸리고 그동안 서버 부하가 큽니다.'}]},
 {k:'dedup',l:'중복 제거',rule:'항상 초록 (기준 없음).'},
 {k:'cluster',l:'클러스터',rule:'새 클러스터 중 노이즈가 5%를 넘으면 빨강, 2%를 넘으면 호박색.',list:'recent'},
 {k:'spike',l:'KScore 알림',rule:'항상 초록 (기준 없음).',list:'spikes'},
 {k:'deliver',l:'알림 전달',rule:'성공률 70% 아래면 빨강, 90% 아래이거나 미전달 KScore 알림이 있으면 호박색.',list:'deliver'},
 {k:'kscore',l:'KScore',rule:'항상 초록 (기준 없음).',list:'kstop',acts:[{k:'retrend',l:'재계산',d:'트렌딩 키워드와 KScore를 지금 다시 계산합니다. 트렌딩 단계와 같은 작업입니다.'}]},
 {k:'tension',l:'긴장도',rule:'항상 초록 (기준 없음).',list:'tntop',acts:[{k:'reten',l:'재계산',d:'모든 나라의 긴장도를 다시 계산합니다.'}]},
 {k:'trend',l:'트렌딩',rule:'항상 초록 (기준 없음).',list:'kwtop',acts:[{k:'retrend',l:'재계산',d:'KScore 단계와 같은 작업입니다.'}]},
 {k:'push',l:'푸시',rule:'토큰이 0개면 빨강.',acts:[{k:'testpush',l:'테스트 푸시',d:'관리자 본인 계정에 등록된 기기로 실제 푸시를 한 번 보냅니다.'}]},
 {k:'orphan',l:'오펀 재처리',rule:'항상 초록 (기준 없음).',acts:[{k:'orphan',l:'수동 실행',d:'48시간 안에 어느 묶음에도 들어가지 못한 이벤트를 다시 묶어 봅니다.'}]}];
function stages(){
 const s=NEED.pstats&&NEED.pstats.v,T=NEED.trending&&NEED.trending.v;
 if(!s)return STG_DEF.map(d=>({...d,h:'off',m:needErr('pstats')?'불러오지 못함':'불러오는 중'}));
 const P=(v,d=1)=>v==null?'—':pc(v,d);
 const act=s.active_sources||0,er=s.error_sources||0,si=s.silent_sources||0,eR=act?er/act:0,sR=act?si/act:0;
 const un=fr(s.unclassified_rate),tf=fr(s.translation_fail_rate),gf=fr(s.geo_fail_rate);
 const raw=s.raw_24h||0,dup=s.duplicates_24h||0;
 const nc=s.new_clusters_24h||0,noise=s.noise_clusters||0,nR=nc?noise/nc:0;
 const sent=s.alert_sent_6h||0,fl=s.alert_failed_6h||0,okR=sent+fl?sent/(sent+fl):1,und=s.spike_undelivered_6h||0;
 const kw=Array.isArray(T)?T.filter(k=>!k.is_expired).length:null;
 const top=Array.isArray(T)?[...T].filter(k=>!k.is_expired).sort((a,b)=>(b.kscore||0)-(a.kscore||0))[0]:null;
 const V={
  collect:{h:act&&eR>.05?'bad':er>0||sR>.15?'warn':'ok',m:`오류 소스 ${n(er)}`,pills:[['활성 소스',`${n(act)} / ${n(s.total_sources)}`],['오류 소스',n(er),er?'warn':''],['24시간 0건',`${n(si)}곳 · ${pc(sR*100)}`],['RSS · 텔레그램',`${n(s.rss_count)} · ${n(s.telegram_count)}`]]},
  norm:{h:un>35?'bad':un>15?'warn':'ok',m:`미분류 ${P(un)}`,pills:[['24시간 이벤트',n(s.events_24h)],['미분류율',P(un)],['번역 실패율',P(tf)],['지오 실패율',P(gf)]]},
  dedup:{h:'ok',m:`중복률 ${raw?pc(dup/raw*100):'—'}`,pills:[['원본 이벤트',n(raw)],['고유 이벤트',n(raw-dup)],['중복률',raw?pc(dup/raw*100):'—']]},
  cluster:{h:nR>.05?'bad':nR>.02?'warn':'ok',m:`노이즈 ${nc?pc(nR*100):'—'}`,pills:[['활성 클러스터',n(s.active_clusters)],['노이즈 클러스터',`${n(noise)} / ${n(nc)}`],['KScore 알림 클러스터',n(s.spike_clusters)]]},
  spike:{h:'ok',m:`알림 ${n(s.spike_clusters)}건`,pills:[['KScore 알림 클러스터',n(s.spike_clusters)]]},
  deliver:{h:okR<.7?'bad':okR<.9||und>0?'warn':'ok',m:sent+fl?`성공 ${pc(okR*100)}`:'6시간 전송 없음',pills:[['푸시 성공 (6시간)',n(sent)],['푸시 실패',n(fl),fl?'warn':''],['대기 중',n(s.alert_pending)],['억제됨',n(s.alert_suppressed_6h)],['KScore 알림 전달',`${n(s.spike_delivered_6h)} / ${n(s.spike_total_6h)}`],['SNS 검수 대기',n(s.sns_pending_review)]]},
  kscore:{h:'ok',m:top?`최고 ${(+top.kscore).toFixed(1)}`:'상위 5'},
  tension:{h:'ok',m:`위기 국가 ${n(s.crisis_countries)}`,pills:[['위기 국가 (Lv.3 이상)',n(s.crisis_countries)]]},
  trend:{h:'ok',m:kw==null?'키워드':`키워드 ${n(kw)}`,pills:kw==null?null:[['활성 키워드',n(kw)]]},
  push:{h:(s.push_tokens||0)===0?'bad':'ok',m:`토큰 ${n(s.push_tokens)}`,pills:[['푸시 토큰',n(s.push_tokens)],['웹',n(s.push_web)],['안드로이드',n(s.push_android)],['iOS',n(s.push_ios)]]},
  orphan:{h:'ok',m:'48시간 기준'}};
 return STG_DEF.map(d=>({...d,...V[d.k]}));
}
const worst=a=>a.find(s=>s.h==='bad')||a.find(s=>s.h==='warn')||a[0];

/* ── 할 일: 사람이 봐야 하는 것 6가지. 메뉴 숫자(배지)도 여기서 나옵니다 ── */
const safe=p=>p.then(v=>({v}),e=>({e}));
async function loadTodo(){
 const [ver,rep,soc,biz,src,fb]=await Promise.all([
  safe(api('/verification/review?status=pending&limit=200')),
  safe(api('/admin/reports?status=pending&page=1')),
  safe(api('/admin/social?status=pending_review&page=1')),
  safe(api('/admin/business/inquiries?status=new&limit=500')),
  safe(api('/admin/sources?status=error&limit=100')),
  safe(api('/admin/feedbacks?page=1'))]);
 const old=(a,k)=>{const d=a.map(x=>D(x[k])).filter(Boolean).sort((x,y)=>x-y)[0];return d?`가장 오래된 것 ${rel(d)}`:''};
 const out=[];
 {const it=ver.v?(ver.v.items||[]):[];out.push({k:'verification',ic:'check',l:'독자 검증 대기',tone:'warn',err:ver.e,n:ver.v?(ver.v.total??it.length):null,s:it.length?old(it,'created_at'):'',items:it.slice().sort((a,b)=>new Date(a.created_at)-new Date(b.created_at)).slice(0,3).map(x=>[`${x.kind==='mistake'?'오류 신고':'출처 추가'} · ${x.kind==='mistake'?(MISTAKE[x.mistake_type]||x.mistake_type||'기타'):(x.domain||'')}`,`${x.cluster_title||''} · ${rel(D(x.created_at))}`])})}
 {const it=Array.isArray(rep.v)?rep.v:[];const p=it.filter(x=>x.target_type==='post').length;out.push({k:'content',ic:'alert',l:'신고 처리',tone:'bad',err:rep.e,n:rep.v?(it.length>=20?'20+':it.length):null,s:it.length?`게시글 ${p} · 댓글 ${it.length-p}`:'',items:it.slice(0,3).map(x=>[`${x.target_type==='post'?'게시글':'댓글'} · ${RREASON[x.reason]||x.reason||'사유 없음'}`,`#${x.target_id} · ${rel(D(x.created_at))}`])})}
 {const it=soc.v?(soc.v.items||[]):[];out.push({k:'social',ic:'share',l:'SNS 승인 대기',tone:'warn',err:soc.e,n:soc.v?(soc.v.total??it.length):null,s:it.length?Object.entries(it.reduce((m,x)=>(m[SCT[x.content_type]||x.content_type]=(m[SCT[x.content_type]||x.content_type]||0)+1,m),{})).map(([a,b])=>`${a} ${b}`).join(' · '):'',items:it.slice(0,3).map(x=>[`${SCT[x.content_type]||x.content_type} · ${LANGK[x.lang]||x.lang||''}`,short(x.body_text,60)])})}
 {const it=biz.v?(biz.v.items||[]):[];out.push({k:'business',ic:'brief',l:'업무용 새 문의',tone:'info',err:biz.e,n:biz.v?it.length:null,s:'답장 안 한 문의',items:it.slice(0,3).map(x=>[`${x.company||x.name||'이름 없음'}${x.team_size?' · '+x.team_size:''}`,`${short(x.use_case||'',30)} · ${rel(D(x.created_at))}`])})}
 {const it=src.v?(src.v.items||[]):[];out.push({k:'sources',ic:'radio',l:'수집 오류 소스',tone:'warn',err:src.e,n:src.v?(src.v.error_count??it.length):null,s:'꺼 둘지 확인',items:it.slice(0,3).map(x=>[x.display_name||x.username||x.channel_id||('#'+x.id),`${short((x.collect_status&&x.collect_status.error)||'오류',40)} · ${rel(D(x.collect_status&&x.collect_status.last_collected_at))}`])})}
 {const it=fb.v?(fb.v.items||[]):[];const day=it.filter(x=>Date.now()-new Date(x.created_at)<864e5);out.push({k:'feedbacks',ic:'inbox',l:'새 피드백',tone:'info',err:fb.e,n:fb.v?day.length:null,s:'최근 24시간',items:it.slice(0,3).map(x=>[nick(x.user_nickname),short(x.message,50)])})}
 return out;
}
const gTodo=d=>need('todo',loadTodo,d||chrome);
const todoN=k=>{const T=NEED.todo&&NEED.todo.v;const x=T&&T.find(t=>t.k===k);return x&&x.n?x.n:0};
const todoSum=()=>{const T=NEED.todo&&NEED.todo.v;if(!T)return null;return T.reduce((a,t)=>a+(typeof t.n==='number'?t.n:t.n?20:0),0)};
const tone2c=t=>({ok:'var(--ok)',warn:'var(--warn)',bad:'var(--bad)',info:'var(--info)'})[t];
// 닉네임 자리에 이메일이 오면(옛 서버) 가립니다
const nick=v=>!v?'익명':String(v).includes('@')?maskMail(v):v;
const MISTAKE={wrong_topic:'주제가 다름',wrong_country:'나라가 다름',wrong_place:'장소가 다름',wrong_facts:'사실이 다름',duplicate:'중복',other:'기타'};
const RREASON={spam:'스팸',hate:'혐오 표현',abuse:'욕설·괴롭힘',misinformation:'허위 정보',violence:'폭력',sexual:'선정성',other:'기타'};
const SCT={daily_movers:'오늘 크게 바뀐 나라',weekly_recap:'주간 요약',weekly_report:'주간 요약',kscore_alert:'급상승 알림',spike_alert:'급상승 알림',spike:'급상승 알림'};
const LANGK={ko:'한국어',en:'영어'};

/* ── 경고등 4개 ── */
async function loadPay(){const r=await api('/admin/payments?page=1');const it=r.items||[];const day=it.filter(x=>Date.now()-new Date(x.paid_at)<864e5);return{fail:day.filter(x=>x.status==='failed'),n:day.length}}
LAMPS.push(
 {l:'수집',s:()=>{gPipe(chrome);return stages()[0].h},to:'pipeline',why:()=>{const s=NEED.pstats&&NEED.pstats.v;return s?`활성 소스 ${n(s.active_sources)}곳 중 ${n(s.error_sources)}곳이 수집 오류입니다. 24시간 동안 0건인 곳은 ${n(s.silent_sources)}곳입니다.`:'수집 통계를 아직 못 받았습니다. 회색은 정상이라는 뜻이 아닙니다.'}},
 {l:'분류',s:()=>stages()[1].h,to:'pipeline',why:()=>{const s=NEED.pstats&&NEED.pstats.v;return s?`미분류 ${pc(fr(s.unclassified_rate))}, 번역 실패 ${pc(fr(s.translation_fail_rate))}, 지오 실패 ${pc(fr(s.geo_fail_rate))}. 기준은 미분류 15%(호박색)·35%(빨강)입니다.`:'수집 통계를 아직 못 받았습니다.'}},
 {l:'푸시',s:()=>{const a=stages(),p=a[9].h,d=a[5].h;return p==='off'?'off':p==='bad'||d==='bad'?'bad':p==='warn'||d==='warn'?'warn':'ok'},to:'pipeline',why:()=>{const s=NEED.pstats&&NEED.pstats.v;if(!s)return '수집 통계를 아직 못 받았습니다.';const t=(s.alert_sent_6h||0)+(s.alert_failed_6h||0);return `최근 6시간 푸시 ${t?`성공 ${pc((s.alert_sent_6h||0)/t*100)}`:'전송 없음'}, 미전달 KScore 알림 ${n(s.spike_undelivered_6h)}건. 토큰 ${n(s.push_tokens)}개.`}},
 {l:'결제',s:()=>{const v=need('pay24',loadPay,chrome,300000);if(!v)return 'off';const f=v.fail.length;return f>=5?'bad':f>=2?'warn':'ok'},to:'subscriptions',why:()=>{const v=NEED.pay24&&NEED.pay24.v;if(!v)return needErr('pay24')?'결제 내역을 불러오지 못했습니다.':'결제 내역을 아직 못 받았습니다.';return `최근 24시간 결제 ${n(v.n)}건 중 실패 ${n(v.fail.length)}건${v.fail.length?` (${[...new Set(v.fail.map(x=>PLAT[x.platform]||x.platform))].join(', ')})`:''}. 기준은 실패 2건(호박색)·5건(빨강)입니다. 최근 20건 안에서 셉니다.`}});
const PLAT={dodopayments:'웹 결제',admin:'관리자',dodo:'웹 결제',web:'웹 결제',google:'구글 플레이',google_play:'구글 플레이',apple:'앱스토어',app_store:'앱스토어',ios:'앱스토어',android:'구글 플레이',toss:'토스'};

/* ── 찾기 대상(서버) ── */
SEARCHERS.push(async q=>{const r=await api(`/admin/users${qs({search:q,limit:4})}`);return (r.users||[]).map(u=>{const x=userRow(u);return{ic:'users',t:x.nick||'(닉네임 없음)',s:'사용자',go:()=>openOn('users',()=>PG.users.drawer(x))}})});
SEARCHERS.push(async q=>{const r=await api(`/admin/clusters${qs({search:q,limit:3})}`);return (r.items||[]).map(c=>{const x=clRow(c);return{ic:'alert',t:x.title,s:'이슈',go:()=>openOn('issues',()=>PG.issues.tabs[0].drawer(x))}})});
SEARCHERS.push(async q=>{const R=PG.sources._r||(await PG.sources.load());return R.filter(s=>s.name.toLowerCase().includes(q)).slice(0,3).map(s=>({ic:'radio',t:s.name,s:'소스 채널',go:()=>openOn('sources',()=>PG.sources.drawer(s))}))});

/* ── 대시보드 ── */
PG.dash={t:'대시보드',ic:'dash',sub:'오늘 상태와 처리할 일을 한눈에 봅니다',auto:'5분마다 자동 갱신',autoMs:300000,needs:['stats','pstats','daily','tension','todo'],
 render(pb){
  noLeaves();const w=pb.clientWidth,mode=PG.dash._fm||(w<600?'ph':w<960?'mid':'wide');PG.dash._fm=null;
  pb.className='pb';
  const R=()=>{if(CUR==='dash')render()};
  const s=gStats(R),ps=gPipe(R),dc=need('daily',()=>api('/admin/events/daily-counts?days=7'),R),tn=gTension(R),T=gTodo(()=>{chrome();R()});
  const STG=stages();
  const days=(Array.isArray(dc)?dc:[]).slice(-7).map((d,i,a)=>[i===a.length-1&&d.date===new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,10)?'오늘':String(d.date).slice(5).replace('-','.'),d.count]);
  const mx=Math.max(1,...days.map(d=>d[1])),avg=days.length?Math.round(days.reduce((a,d)=>a+d[1],0)/days.length):null;
  const wc=s&&s.week_comparison||{},wk=(l,o)=>{const t=o&&o.this,la=o&&o.last;const d=la?((t-la)/la*100):null;return[l,n(t),d]};
  const tiles=s?[{l:'총 사용자',v:n(s.total_users),sub:`<span class="up">+${n(s.new_today)}</span> · 오늘`},{l:'활성 구독',v:n(s.subscribers),sub:`월 매출 ${usd(s.monthly_revenue)}`},{l:'활성 클러스터',v:n(s.active_clusters)},{l:'오늘 이벤트',v:n(s.events_today)},{l:'위기 국가',v:n(s.crisis_countries),tone:'warn',sub:'Lv.3 이상'},{l:'대기 신고',v:n(s.pending_reports),tone:s.pending_reports?'bad':'',sub:s.pending_reports?'처리 필요':''},{l:'푸시 토큰',v:n(s.push_tokens)}]:['총 사용자','활성 구독','활성 클러스터','오늘 이벤트','위기 국가','대기 신고','푸시 토큰'].map(l=>({l,v:'—'}));
  const errS=needErr('stats');
  const tsum=todoSum();
  pb.innerHTML=(errS?`<div class="note bad">${ic('alert')}<span>요약 숫자를 불러오지 못했습니다. ${esc(errMsg(errS))} <button class="lk" data-act="retry">다시 시도</button></span></div>`:'')+`<div class="dg ${mode}" id="dg">
  <div class="stats">${tiles.map(statTile).join('')}</div>
  <section class="pnl d-todo"><header><h2>오늘 처리할 일</h2><small>${tsum==null?'':n(tsum)+'건'}</small><a class="lk" href="${U('todo')}">모두 보기</a></header><div class="in">${T?T.map(t=>`<a class="todo" href="${U(t.k)}" style="--tc:${tone2c(t.tone)}"><span class="tn">${t.err?'!':t.n==null?'—':t.n}</span><span><b>${t.l}</b><small>${t.err?'불러오지 못함':esc(t.s||'')}</small></span>${ic('chev')}</a>`).join(''):'<div class="skel">'+'<i></i>'.repeat(6)+'</div>'}</div></section>
  <section class="pnl d-pipe"><header><h2>수집 상태</h2><small>1분마다</small><a class="lk" href="${U('pipeline')}">자세히</a></header><div class="in"><div class="stg">${STG.map(g=>`<button class="sl ${g.h}-c" data-act="stage" data-k="${g.k}" title="${esc(g.rule)}"><b>${g.l}</b><small>${esc(g.m)}</small></button>`).join('')}</div></div></section>
  <section class="pnl d-ten"><header><h2>긴장도 상위</h2><a class="lk" href="${U('monitoring')}">모두</a></header><div class="in">${Array.isArray(tn)?tn.slice(0,5).map(t=>`<div class="rk2">${cc(t.country_code)}<span class="tx">${esc(CC[t.country_code]||t.country_code)}</span>${lv(t.tension_level)}<span class="nm">${(+t.raw_score).toFixed(1)}</span></div>`).join('')||'<p class="why">계산된 나라가 아직 없습니다.</p>':needErr('tension')?'<p class="why">긴장도를 불러오지 못했습니다.</p>':'<div class="skel">'+'<i></i>'.repeat(5)+'</div>'}</div></section>
  <section class="pnl d-chart"><header><h2>이벤트 수 · 7일</h2><small>${avg==null?'':'하루 평균 '+n(avg)}</small></header><div class="in">${days.length?`<div class="bars">${days.map((d,i)=>`<div class="bar${d[0]==='오늘'?' today':''}"><small>${n(d[1])}</small><i style="height:${Math.round(d[1]/mx*100)}%"></i><span>${d[0]}</span></div>`).join('')}</div>`:needErr('daily')?'<p class="why">이벤트 수를 불러오지 못했습니다.</p>':'<div class="skel">'+'<i></i>'.repeat(4)+'</div>'}</div></section>
  <section class="pnl d-week"><header><h2>지난주와 비교</h2></header><div class="in">${[wk('신규 사용자',wc.new_users),wk('이벤트',wc.events),wk('새 구독',wc.subscriptions),wk('체험 시작',wc.trials)].map(([l,v,d])=>`<div class="wk"><span>${l}</span><b>${v}</b>${d==null?'<em>—</em>':`<em class="${d>0?'up':d<0?'dn':''}">${d>0?'▲':d<0?'▼':''} ${Math.abs(d).toFixed(1)}%</em>`}</div>`).join('')}<div class="qm">${[['미분류',s&&s.unclassified_rate,15],['번역 실패',s&&s.translation_fail_rate,5],['지오 실패',s&&s.geo_fail_rate,10]].map(([l,v,lim])=>`<div><span>${l}</span><b>${v==null?'—':pc(v)}</b><div class="meter" style="--tc:${v==null?'var(--mut)':v>lim?'var(--bad)':v>lim*.7?'var(--warn)':'var(--ok)'}"><i style="width:${v==null?0:Math.min(100,v/lim*100)}%"></i></div></div>`).join('')}</div></div></section>
  </div>${mode==='ph'||mode==='wp'?'<div class="pg" id="pgr"></div>':''}`;
  if(mode==='wp'){if(!wideLeaves($('#dg'),[[0,1,2],[3,4,5]],['요약 · 처리할 일 · 수집 상태','긴장도 · 이벤트 · 지난주 비교'])){PG.dash._fm='ph';PG.dash.render(pb)}}
  else if(mode==='ph'){const S=st('dash'),dg=$('#dg'),NM={stats:'요약','d-todo':'처리할 일','d-pipe':'수집 상태','d-ten':'긴장도','d-chart':'이벤트','d-week':'지난주 비교'};
   S.leafName=k=>{const c=dg.children[S.leaves[k][0]];return c?NM[c.classList.contains('stats')?'stats':[...c.classList].find(x=>x.startsWith('d-'))]||'':''};
   leafify(dg);if(S.lmin<.45){const a=[S.leaves.length,S.lmin],ch=dg.querySelector('.d-chart'),ten=dg.querySelector('.d-ten');dg.insertBefore(ch,dg.querySelector('.d-todo'));leafify(dg);if(S.leaves.length>a[0]||(S.leaves.length===a[0]&&S.lmin<=a[1])){dg.insertBefore(ch,ten.nextSibling);leafify(dg)}}}
  else if(mode==='mid'&&overH(pb)){PG.dash._fm=w>=720?'wp':'ph';PG.dash.render(pb)}
  else if(mode==='wide'&&overH(pb)){PG.dash._fm='wp';PG.dash.render(pb)}
 },
 act:{stage(r,a){st('pipeline').ui.stage=a.dataset.k;go('pipeline')}}};

/* ── 할 일 ── */
PG.todo={t:'할 일',ic:'todo',sub:'사람이 확인해야 하는 것만 모았습니다. 오래된 것부터 보입니다',badge:()=>{gTodo();return todoSum()||0},auto:'1분마다 자동 갱신',autoMs:60000,needs:['todo'],
 render(pb){
  noLeaves();const w=pb.clientWidth,mode=PG.todo._fm||(w<600?'ph':w<960?'mid':'wide');PG.todo._fm=null;pb.className='pb';
  const T=gTodo(()=>{chrome();if(CUR==='todo')render()});
  if(!T){pb.innerHTML=needErr('todo')?stateHtml(PG.todo,st('todo'),'error',needErr('todo')):stateHtml(PG.todo,st('todo'),'loading');return}
  pb.innerHTML=`<div class="tg2 ${mode}" id="tg2">${T.map(t=>`<section class="tk" style="--tc:${tone2c(t.tone)}"><header>${ic(t.ic)}<b>${t.l}</b><span class="big">${t.err?'!':t.n==null?'—':t.n}</span></header><ul>${t.err?`<li><span>불러오지 못했습니다</span><small>${esc(errMsg(t.err))}</small></li>`:t.items.length?t.items.map(([a,b])=>`<li><span>${esc(a)}</span><small>${esc(b)}</small></li>`).join(''):'<li><span>지금은 없습니다</span><small>새로 들어오면 여기에 보입니다</small></li>'}</ul><a class="bt sm" href="${U(t.k)}">${esc(PG[t.k].t)} 열기${ic('chev')}</a></section>`).join('')}</div>${mode==='ph'?'<div class="pg" id="pgr"></div>':''}`;
  if(mode==='ph'){st('todo').leafName=k=>T[st('todo').leaves[k][0]].l;leafify($('#tg2'))}
  else if(mode==='mid'&&overH(pb)){PG.todo._fm='ph';PG.todo.render(pb)}
 }};

/* ── 수집 현황 ── */
PG.pipeline={t:'수집 현황',ic:'flow',sub:'수집부터 알림까지 11단계. 색을 누르면 그 단계의 숫자와 조치가 아래에 나옵니다',auto:'1분마다 자동 갱신',autoMs:60000,needs:['pstats','trending','tension','errsrc','recentcl','spikes'],
 render(pb){
  noLeaves();const S=st('pipeline'),w=pb.clientWidth,mode=PG.pipeline._fm||(w<600?'ph':w<1000?'mid':'wide');PG.pipeline._fm=null;
  const R=()=>{if(CUR==='pipeline')render()};
  gPipe(R);gTrend(R);
  const STG=S.force==='error'?STG_DEF.map(d=>({...d,h:'off',m:'불러오지 못함'})):stages();
  const sg=STG.find(s=>s.k===S.ui.stage)||worst(STG);S.ui.stage=sg.k;
  pb.className='pb';
  const failed=S.force==='error'||(!NEED.pstats?.v&&needErr('pstats'));
  pb.innerHTML=(failed?`<div class="note bad">${ic('alert')}<span>통계를 불러오지 못해 모든 단계를 회색으로 표시합니다. 회색은 정상이라는 뜻이 아닙니다. <button class="lk" data-act="retry">다시 시도</button></span></div>`:'')+`<div class="pv ${mode}" id="pvb"><div class="stg" role="tablist" aria-label="단계">${STG.map(s=>`<button role="tab" aria-selected="${s===sg}" class="sl ${failed?'off':s.h}-c${s===sg?' on':''}" data-act="stage" data-k="${s.k}"><b>${s.l}</b><small>${esc(failed?'불러오지 못함':s.m)}</small></button>`).join('')}</div>
  ${mode==='ph'?'':'<div class="pd">'}
   <section class="pnl"><header><span class="led ${sg.h==='ok'?'':sg.h}"></span><h2>${sg.l}</h2><small>${({ok:'정상',warn:'주의',bad:'경고',off:'모름'})[sg.h]}</small></header><div class="in">${sg.pills?`<div class="mt">${sg.pills.map(([l,v,t])=>statTile({l,v:esc(v),tone:t})).join('')}</div>`:''}<p class="why">${ic('info')} ${esc(sg.rule)}</p></div></section>
   <section class="pnl"><header><h2>${({errsrc:'오류 소스',topics:'주제 분포 (24시간)',recent:'최근 클러스터',spikes:'KScore 알림 클러스터',deliver:'전달 내역 (최근 6시간)',kstop:'트렌딩 상위 5',tntop:'긴장도 상위 5',kwtop:'키워드 상위 5'})[sg.list]||'목록'}</h2>${sg.list==='errsrc'?'<small>켜진 소스 전부에서 찾음</small>':''}</header><div class="in">${this.list(sg,R)}</div></section>
   <section class="pnl"><header><h2>조치</h2></header><div class="in">${(sg.acts||[]).map(a=>`<div class="acd"><b>${a.l}</b><p>${a.d}</p><button class="bt sm" data-act="${a.k}">${ic(a.k==='testpush'?'bell':'refresh')}<span>${a.l}</span></button></div>`).join('')||'<p class="why">이 단계는 직접 실행할 조치가 없습니다.</p>'}${sg.k==='cluster'||sg.k==='spike'?`<p class="why">클러스터를 고치거나 끄려면 목록의 단추를 쓰세요. 이슈 화면과 같은 방식(공개 화면에서 내림)으로 끕니다.</p>`:''}${(()=>{const L={collect:['sources','소스 채널 전체 보기'],cluster:['issues','이슈 전체 보기'],spike:['issues','이슈 전체 보기'],kscore:['monitoring','모니터링 전체 보기'],tension:['monitoring','모니터링 전체 보기'],trend:['monitoring','모니터링 전체 보기'],deliver:['social','SNS 검수 보기']}[sg.k];return L?`<a class="lk" href="${U(L[0])}">${L[1]}${ic('chev')}</a>`:''})()}</div></section>
  ${mode==='ph'?'':'</div>'}</div>${mode==='ph'?'<div class="pg" id="pgr"></div>':''}`;
  if(mode==='ph'){S.leafName=k=>['단계',sg.l+' 숫자','목록','조치'][S.leaves[k][0]]||'';leafify($('#pvb'))}
  else if(mode==='mid'&&overH(pb)){PG.pipeline._fm='ph';PG.pipeline.render(pb)}
 },
 list(sg,R){
  const row=(t,s,acts='')=>`<div class="lr"><div class="two"><b>${t}</b><small>${s}</small></div>${acts?`<div class="acts">${acts}</div>`:''}</div>`;
  const wait=k=>needErr(k)?`<p class="why">불러오지 못했습니다. ${esc(errMsg(needErr(k)))}</p>`:'<div class="skel">'+'<i></i>'.repeat(4)+'</div>';
  const s=NEED.pstats&&NEED.pstats.v;
  switch(sg.list){
   case 'errsrc':{const v=need('errsrc',()=>api('/admin/sources?status=error&limit=100'),R);if(!v)return wait('errsrc');const it=(v.items||[]).filter(x=>x.is_active).slice(0,5);PG.pipeline._err=it;return it.length?it.map(x=>row(esc(x.display_name||x.username||x.channel_id),`${esc(String(x.source_type||'').toUpperCase())} · ${esc(short((x.collect_status&&x.collect_status.error)||'오류',60))}`,`<button class="bt sm" data-act="srcoff" data-id="${x.id}">끄기</button>`)).join(''):'<p class="why">수집 오류가 난 소스가 없습니다.</p>'}
   case 'topics':return s&&(s.topic_distribution||[]).length?`<div class="topic-ch">${s.topic_distribution.map(t=>`<span class="tg">${esc(topk(t.topic))} <b class="nm">&nbsp;${n(t.count)}</b></span>`).join('')}</div>`:s?'<p class="why">24시간 안에 분류된 이벤트가 없습니다.</p>':wait('pstats');
   case 'recent':{const v=need('recentcl',()=>api('/admin/clusters?limit=5'),R);if(!v)return wait('recentcl');const it=(v.items||[]).map(clRow);PG.pipeline._cl=it;return it.map(c=>row(esc(c.title),`${esc(topk(c.topic))} · 심각도 ${c.sev}`,`<button class="bt sm" data-act="cledit" data-id="${esc(c.id)}">고치기</button>`)).join('')||'<p class="why">클러스터가 없습니다.</p>'}
   case 'spikes':{const v=need('spikes',()=>api('/admin/spike-clusters'),R);if(!v)return wait('spikes');const it=(Array.isArray(v)?v:v.items||[]).map(clRow).slice(0,4);PG.pipeline._cl=it;return it.map(c=>row(esc(c.title),`KScore ${c.ks.toFixed(2)} · ${n(c.ev)}건`,`<button class="bt sm ghost" data-act="cloff" data-id="${esc(c.id)}">끄기</button>`)).join('')||'<p class="why">KScore 5 이상인 클러스터가 없습니다.</p>'}
   case 'deliver':{if(!s)return wait('pstats');const t=(s.alert_sent_6h||0)+(s.alert_failed_6h||0),r=t?(s.alert_sent_6h||0)/t*100:100;return [['푸시',`성공 ${n(s.alert_sent_6h)} · 실패 ${n(s.alert_failed_6h)} · 대기 ${n(s.alert_pending)} · 억제 ${n(s.alert_suppressed_6h)}`],['KScore 알림',`${n(s.spike_total_6h)}건 중 ${n(s.spike_delivered_6h)}건 전달`],['SNS',`검수 대기 ${n(s.sns_pending_review)} · 승인 ${n(s.sns_approved)} · 발행 ${n(s.sns_published_24h)} (24시간) · 실패 ${n(s.sns_failed_24h)}`]].map(([a,b])=>row(a,b)).join('')+`<div class="meter" style="--tc:${r<70?'var(--bad)':r<90?'var(--warn)':'var(--ok)'};margin-top:6px"><i style="width:${r}%"></i></div>`}
   case 'kstop':case 'kwtop':{const T=NEED.trending&&NEED.trending.v;if(!T)return wait('trending');const it=[...T].filter(k=>!k.is_expired).sort((a,b)=>(b.kscore||0)-(a.kscore||0)).slice(0,5);return it.map(k=>row(esc(k.keyword_ko||k.keyword),sg.list==='kstop'?`KScore ${(+k.kscore).toFixed(1)} · ${n(k.event_count)}건`:`이벤트 ${n(k.event_count)}건`)).join('')||'<p class="why">살아 있는 트렌딩 키워드가 없습니다.</p>'}
   case 'tntop':{const T=gTension(R);if(!T)return wait('tension');return T.slice(0,5).map(t=>`<div class="rk2">${cc(t.country_code)}<span class="tx">${esc(CC[t.country_code]||t.country_code)}</span>${lv(t.tension_level)}<span class="nm">${(+t.raw_score).toFixed(1)}</span></div>`).join('')||'<p class="why">계산된 나라가 없습니다.</p>'}
   default:return '<p class="why">이 단계는 따로 보여 줄 목록이 없습니다.</p>';
  }
 },
 demoConfirm(){PG.pipeline.act.testpush()},
 act:{
  stage(r,a){st('pipeline').ui.stage=a.dataset.k;render()},
  srcoff(r,a){const x=(PG.pipeline._err||[]).find(s=>String(s.id)===a.dataset.id);if(!x)return;const nm=x.display_name||x.username||x.channel_id;ask({t:`‘${esc(nm)}’ 수집을 끌까요?`,b:'끄면 이 소스에서 새 기사를 가져오지 않습니다. 소스 채널 화면에서 언제든 다시 켤 수 있습니다.',ok:'끄기',danger:true,then:async()=>{try{await api(`/admin/sources/${x.id}`,{method:'PATCH',body:{is_active:false}});stale('errsrc','pstats','todo');reload('sources');render();chrome();toast(`‘${esc(nm)}’ 수집을 껐습니다`,{undo:async()=>{await api(`/admin/sources/${x.id}`,{method:'PATCH',body:{is_active:true}});stale('errsrc','pstats','todo');reload('sources');render()}})}catch(e){fail(e,'소스')}}})},
  reproc(){ask({t:'최근 24시간 이벤트를 재처리할까요?',b:'심각도를 다시 매기고 비슷한 묶음을 합칩니다. 몇 분 걸리고 그동안 수집이 느려질 수 있습니다.',ok:'재처리 시작',then:()=>runJob('/admin/reprocess-events','재처리',r=>`재처리를 마쳤습니다 · 심각도 ${n(r.severity_updated)}건, 묶음 합침 ${n(r.clusters_merged)}건`)})},
  retrend(){ask({t:'트렌딩·KScore를 다시 계산할까요?',b:'지금 바로 다시 계산합니다. 1분 정도 걸릴 수 있습니다.',ok:'재계산',then:()=>runJob('/admin/trending/recalculate','재계산',r=>`트렌딩·KScore 재계산을 마쳤습니다 · 키워드 ${n(r.keywords)}개`,['trending'])})},
  reten(){ask({t:'전체 긴장도를 다시 계산할까요?',b:'모든 나라를 다시 계산합니다. 1분 정도 걸립니다.',ok:'재계산',then:()=>runJob('/admin/tension/recalculate','재계산',r=>`긴장도 재계산을 마쳤습니다 · ${n(r.countries)}개국`,['tension'])})},
  testpush(){ask({t:'관리자 기기로 테스트 푸시를 보낼까요?',b:'실제 푸시가 지금 로그인한 관리자 계정에 등록된 기기로 한 번 갑니다. 다른 사용자에게는 가지 않습니다.',ok:'보내기',then:()=>runJob('/admin/test-push','테스트 푸시',r=>r.total_tokens?`테스트 푸시를 보냈습니다 · ${n(r.sent)} / ${n(r.total_tokens)}대`:'이 관리자 계정에 등록된 기기가 없어 보내지 못했습니다',null,{})})},
  orphan(){ask({t:'오펀 재처리를 실행할까요?',b:'48시간 안에 어느 묶음에도 들어가지 못한 이벤트를 다시 묶어 봅니다. 몇 분 걸릴 수 있습니다.',ok:'실행',then:()=>runJob('/admin/trigger-orphan-reprocess','오펀 재처리',r=>`오펀 재처리를 마쳤습니다 · ${n(r.orphan_count)}건 중 ${n(r.reprocessed)}건을 다시 묶었습니다`)})},
  cledit(r,a){const c=(PG.pipeline._cl||[]).find(x=>String(x.id)===a.dataset.id);c&&clusterEdit(c,()=>{stale('recentcl','spikes');render()})},
  cloff(r,a){const c=(PG.pipeline._cl||[]).find(x=>String(x.id)===a.dataset.id);c&&clusterOff(c,()=>{stale('recentcl','spikes','pstats');render()})}
 }};
// 오래 걸리는 서버 작업: 누른 뒤 "시작했습니다"를 먼저 보이고, 끝나면 결과를 알립니다
async function runJob(path,what,msg,staleKeys,body){
 toast(`${what}을(를) 시작했습니다. 끝나면 알려 드립니다`);
 try{const r=await api(path,{method:'POST',body:body||undefined});toast(esc(msg(r||{})));stale('pstats',...(staleKeys||[]));if(CUR==='pipeline'||CUR==='monitoring'){reload('monitoring');refreshList()}}
 catch(e){fail(e)}
}

/* ── 클러스터(이슈) ── */
const clRow=c=>({id:c.id,title:c.title_ko||c.title||'(제목 없음)',title_en:c.title,cc:c.country_code,topic:c.topic||'unknown',sev:+c.severity||0,ks:+(c.kscore||0),ev:c.event_count||0,last:D(c.last_event_at),first:D(c.first_event_at),on:(+c.severity||0)>0,conf:c.confidence,flag:!!c.is_flagged});
function clusterEdit(c,done){
 ask({t:'클러스터 고치기',b:esc(c.title),extra:`<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><label class="fld"><span>주제</span><select id="ceT">${TOPO.map(([k,l])=>`<option value="${k}"${k===c.topic?' selected':''}>${l}</option>`).join('')}</select></label><label class="fld"><span>심각도 (0~5)</span><select id="ceS">${[0,1,2,3,4,5].map(v=>`<option value="${v}"${v===c.sev?' selected':''}>${v} · ${SEVW[v]}</option>`).join('')}</select></label></div>`,ok:'저장',
  read:()=>({t:$('#ceT').value,s:+$('#ceS').value}),
  then:async(v,x)=>{const was={topic:c.topic,severity:c.sev};try{await api(`/admin/clusters/${c.id}`,{method:'PATCH',body:{topic:x.t,severity:x.s}});c.topic=x.t;c.sev=x.s;c.on=x.s>0;touch(c);done?done():refreshList();toast('클러스터를 고쳤습니다',{undo:async()=>{await api(`/admin/clusters/${c.id}`,{method:'PATCH',body:was});c.topic=was.topic;c.sev=was.severity;c.on=was.severity>0;touch(c);done?done():refreshList()}})}catch(e){fail(e,'클러스터')}}});
}
function clusterOff(c,done){ask({t:`‘${esc(c.title)}’를 끌까요?`,b:'공개 화면(지도·보드·알림)에서 이 이슈가 내려갑니다(심각도 0). 수집된 이벤트는 지워지지 않습니다.',ok:'끄기',danger:true,then:async()=>{const was=c.sev;try{await api(`/admin/clusters/${c.id}`,{method:'PATCH',body:{is_active:false}});c.sev=0;c.on=false;touch(c);done&&done();stale('stats','pstats');toast('이슈를 껐습니다',{undo:async()=>{await api(`/admin/clusters/${c.id}`,{method:'PATCH',body:{severity:was||1}});c.sev=was||1;c.on=true;touch(c);done&&done()}})}catch(e){fail(e,'클러스터')}}})}
async function clusterOn(c,done){try{await api(`/admin/clusters/${c.id}`,{method:'PATCH',body:{severity:1}});c.sev=1;c.on=true;touch(c);done&&done();toast('이슈를 다시 켰습니다 · 심각도 1. 필요하면 심각도를 고쳐 주세요')}catch(e){fail(e,'클러스터')}}
const evRow=e=>({id:e.id,title:e.title_ko||e.title||'(제목 없음)',title_en:e.title,cc:e.country_code,topic:e.topic||'unknown',sev:+e.severity||0,tier:e.source_tier,conf:e.confidence==null?null:Math.round(e.confidence<=1?e.confidence*100:e.confidence),at:D(e.event_time||e.created_at)});
const TIERL={A:'A 공식',B:'B 확인됨',C:'C OSINT',D:'D 미확인'};
PG.issues={t:'이슈',ic:'alert',sub:'클러스터(묶인 이슈)를 고치거나 끄고, 들어온 이벤트를 봅니다',auto:'1분마다 자동 갱신',autoMs:60000,needs:['stats','clOff','spikes'],
 tabs:[
  {k:'cl',l:'클러스터',unit:'개',
   remote:{size:100,key:S=>JSON.stringify(S.f),fetch:async(S,c,size)=>{const f=S.f;const r=await api(`/admin/clusters${qs({page:c,limit:size,search:S.q||null,topic:f.topic||null,severity:f.sev!==''&&f.sev!=null?f.sev:null,severity_min:f.on==='1'?1:null,country:f.cc||null})}`);return{rows:(r.items||[]).map(clRow),total:r.total||0}}},
   stats:()=>{const s=gStats(refreshStats),off=need('clOff',()=>api('/admin/clusters?severity=0&limit=1'),refreshStats),sp=need('spikes',()=>api('/admin/spike-clusters'),refreshStats);return[{l:'활성 클러스터',v:s&&n(s.active_clusters),f:['on','1']},{l:'꺼진 클러스터',v:off&&n(off.total),f:['sev','0']},{l:'KScore 5 이상',v:sp&&n((Array.isArray(sp)?sp:sp.items||[]).length),tone:'bad',sub:'상위 20개까지'},{l:'오늘 이벤트',v:s&&n(s.events_today)}]},
   search:{ph:'제목 검색',keys:['title']},
   filters:[{k:'topic',l:'주제 전체',o:TOPO},{k:'sev',l:'심각도 전체',o:[0,1,2,3,4,5].map(v=>[String(v),`${v} · ${SEVW[v]}`])},{k:'cc',l:'나라 전체',o:ccOpts},{k:'on',hidden:1}],
   cols:[{k:'title',l:'제목',t:'two',sub:r=>`${ccn(r.cc)} · 마지막 이벤트 ${rel(r.last)}`,get:r=>r.title},{k:'topic',l:'주제',w:'110px',t:'h',h:r=>`<select class="isel" data-chg="cltopic" aria-label="주제">${TOPO.map(([k,l])=>`<option value="${k}"${k===r.topic?' selected':''}>${l}</option>`).join('')}</select>`,cl:'주제'},{k:'sev',l:'심각도',w:'150px',t:'h',h:r=>`<span style="display:inline-flex;gap:8px;align-items:center">${sev(r.sev)}<select class="isel sev-in" data-chg="clsev" aria-label="심각도">${[0,1,2,3,4,5].map(v=>`<option${v===r.sev?' selected':''}>${v}</option>`).join('')}</select></span>`},{k:'ks',l:'KScore',w:'96px',t:'h',al:'r',h:r=>pill(r.ks.toFixed(2),ksTone(r.ks),0)},{k:'ev',l:'이벤트',w:'84px',t:'num',al:'r',pri:2},{k:'last',l:'마지막 이벤트',w:'120px',t:'date',pri:3},{k:'on',l:'상태',w:'92px',t:'pill',st:1,map:{true:['공개','ok'],false:['꺼짐','mu']}}],
   dim:r=>!r.on,
   rowAct:r=>[{k:'ed',l:'주제·심각도 고치기',ic:'edit',run:c=>clusterEdit(c)},{k:'op',l:'공개 화면에서 보기',ic:'ext',run:c=>window.open('/issues/'+c.id,'_blank','noopener')},'-',r.on?{k:'off',l:'공개 화면에서 끄기',ic:'eyeoff',danger:true,run:c=>clusterOff(c,fitList)}:{k:'onn',l:'다시 켜기',ic:'eye',run:c=>clusterOn(c,fitList)}],
   drawer:r=>({id:r.id,row:r,kind:'클러스터',title:esc(r.title),pills:pill(r.on?'공개':'꺼짐',r.on?'ok':'mu')+pill(topk(r.topic),'info',0)+(r.flag?pill('표시됨','warn'):''),body:`<section><h3>요약</h3>${kv([['나라',ccn(r.cc)],['심각도',sev(r.sev)],['KScore',`<span class="nm">${r.ks.toFixed(2)}</span>`],['이벤트',`<span class="nm">${n(r.ev)}건</span>`],['신뢰도',r.conf==null?'—':`<span class="nm">${Math.round(r.conf<=1?r.conf*100:r.conf)}%</span>`],['처음 이벤트',full(r.first)],['마지막 이벤트',full(r.last)],r.title_en&&r.title_en!==r.title?['원문 제목',esc(r.title_en)]:null,['ID',`<code>${esc(r.id)}</code>`]])}</section><section><h3>최근 이벤트</h3><div id="clEv"><div class="skel">${'<i></i>'.repeat(3)}</div></div></section>`,foot:`<button class="bt" data-act="dred">${ic('edit')}<span>고치기</span></button><a class="bt ghost" href="/issues/${esc(r.id)}" target="_blank" rel="noopener">${ic('ext')}<span>공개 화면</span></a><span class="sp"></span>${r.on?`<button class="bt danger" data-act="droff">${ic('eyeoff')}<span>끄기</span></button>`:`<button class="bt pri" data-act="dron">${ic('eye')}<span>다시 켜기</span></button>`}`,
    act:{dred(c){closeDrw();clusterEdit(c)},droff(c){closeDrw();clusterOff(c,fitList)},dron(c){closeDrw();clusterOn(c,fitList)}},
    after(){if(!r.cc){$('#clEv').innerHTML='<p class="why">나라 정보가 없어 최근 이벤트를 찾지 못했습니다.</p>';return}api(`/admin/events${qs({country:r.cc,limit:4})}`).then(v=>{const el=$('#clEv');if(!el||!DRW||DRW.id!==r.id)return;const it=(v.items||[]).map(evRow);el.innerHTML=it.length?it.map(e=>`<div class="lr"><div class="two"><b>${esc(e.title)}</b><small>${esc(topk(e.topic))} · ${dt(e.at)}</small></div>${tier(e.tier)}</div>`).join('')+'<p class="why">같은 나라의 최근 이벤트입니다.</p>':'<p class="why">같은 나라의 최근 이벤트가 없습니다.</p>'},e=>{const el=$('#clEv');if(el)el.innerHTML=`<p class="why">${esc(errMsg(e))}</p>`})}}),
   chg:{async cltopic(r,a){const was=r.topic;try{await api(`/admin/clusters/${r.id}`,{method:'PATCH',body:{topic:a.value}});r.topic=a.value;touch(r);toast(`주제를 ‘${topk(r.topic)}’로 바꿨습니다`,{undo:async()=>{await api(`/admin/clusters/${r.id}`,{method:'PATCH',body:{topic:was}});r.topic=was;redraw(r)}})}catch(e){a.value=was;fail(e,'클러스터')}},
    async clsev(r,a){const was=r.sev,v=+a.value;try{await api(`/admin/clusters/${r.id}`,{method:'PATCH',body:{severity:v}});r.sev=v;r.on=v>0;redraw(r);toast(`심각도를 ${v}로 바꿨습니다${v===0?' · 공개 화면에서 내려갔습니다':''}`,{undo:async()=>{await api(`/admin/clusters/${r.id}`,{method:'PATCH',body:{severity:was}});r.sev=was;r.on=was>0;redraw(r)}})}catch(e){a.value=was;fail(e,'클러스터')}}}},
  {k:'ev',l:'이벤트',unit:'건',
   remote:{size:100,key:S=>JSON.stringify(S.f),fetch:async(S,c,size)=>{const f=S.f;const r=await api(`/admin/events${qs({page:c,limit:size,search:S.q||null,source:f.tier||null,country:f.cc||null,severity:f.sev||null})}`);return{rows:(r.items||[]).map(evRow),total:r.total||0}}},
   stats:()=>{const s=gStats(refreshStats),p=gPipe(refreshStats);return[{l:'오늘 이벤트',v:s&&n(s.events_today)},{l:'24시간 이벤트',v:p&&n(p.events_24h)},{l:'미분류율',v:p&&pc(fr(p.unclassified_rate))},{l:'중복 제거됨 (24시간)',v:p&&n(p.duplicates_24h)}]},
   search:{ph:'제목 검색',keys:['title']},
   filters:[{k:'tier',l:'출처 등급 전체',o:Object.entries(TIERL)},{k:'cc',l:'나라 전체',o:ccOpts},{k:'sev',l:'심각도 전체',o:[1,2,3,4,5].map(v=>[String(v),`${v} 이상`])}],
   cols:[{k:'title',l:'제목',t:'two',sub:r=>`${esc(TIERL[r.tier]||'출처 등급 없음')} · ${esc(topk(r.topic))}`},{k:'cc',l:'나라',w:'72px',t:'cc'},{k:'sev',l:'심각도',w:'104px',t:'sev'},{k:'tier',l:'출처',w:'64px',t:'tier',al:'c'},{k:'conf',l:'신뢰도',w:'80px',t:'num',al:'r',f:v=>v==null?'—':v+'%',pri:2},{k:'at',l:'시각',w:'110px',t:'date'}],
   drawer:r=>({id:r.id,kind:'이벤트 (읽기 전용)',title:esc(r.title),body:`<section>${kv([['출처 등급',tier(r.tier)+' '+esc(TIERL[r.tier]||'')],['신뢰도',r.conf==null?'—':r.conf+'%'],['나라',ccn(r.cc)],['주제',esc(topk(r.topic))],['심각도',sev(r.sev)],['시각',full(r.at)],r.title_en&&r.title_en!==r.title?['원문 제목',esc(r.title_en)]:null,['ID',`<code>${esc(r.id)}</code>`]])}</section>`})}],
 demoConfirm(){const r=(st('issues').vis||[])[0];if(!r)return false;if(st('issues').tab==='cl')clusterOff(r,fitList);else return false}};

/* ── 소스 채널 ── */
const SRCT={rss:['RSS','warn'],telegram:['텔레그램','info'],api:['API','vio']};
const srcRow=x=>{const cs=x.collect_status||null;const err=cs&&cs.status==='error'?(cs.error||'수집 오류'):null;return{id:x.id,name:x.display_name||x.username||x.channel_id||('#'+x.id),type:x.source_type||'api',lang:x.language||'—',tier:x.tier||'C',conf:x.base_confidence==null?0.5:+x.base_confidence,url:maskUrl(x.feed_url||x.api_endpoint||(x.username?'@'+x.username:x.channel_id||'')),topics:x.topics||[],geo:x.geo_focus||[],last:D(cs&&cs.last_collected_at),got:cs?cs.collected:null,skip:cs?cs.skipped:null,ev24:x.events_24h||0,lastEv:D(x.last_event_at),err,on:!!x.is_active,at:D(x.created_at)}};
const srcStat=s=>!s.on?['꺼짐','mu']:s.err?['수집 오류','bad']:s.ev24>0?[`24시간 ${n(s.ev24)}건`,'ok']:['24시간 0건','warn'];
PG.sources={t:'소스 채널',ic:'radio',sub:'수집 채널을 켜고 끄고, 등급과 신뢰도를 정합니다',badge:()=>{gTodo();return todoN('sources')},auto:'1분마다 자동 갱신',autoMs:60000,
 load:async()=>{const r=await all('/admin/sources',{limit:100,max:3000});PG.sources._cnt=r.first;return r.rows.map(srcRow)},unit:'곳',
 stats:()=>{const R=PG.sources._r;if(!R)return[{l:'전체 소스'},{l:'켜짐'},{l:'꺼짐'},{l:'수집 오류'},{l:'24시간 0건'}];return[{l:'전체 소스',v:n(R.length)},{l:'켜짐',v:n(R.filter(s=>s.on).length),tone:'ok',f:['on','1']},{l:'꺼짐',v:n(R.filter(s=>!s.on).length),f:['on','0']},{l:'수집 오류',v:n(R.filter(s=>s.on&&s.err).length),tone:'bad',f:['st','error']},{l:'24시간 0건',v:n(R.filter(s=>s.on&&!s.err&&!s.ev24).length),tone:'warn',f:['st','silent']}]},
 search:{ph:'채널 이름·주소 검색',keys:['name','url']},
 filters:[{k:'type',l:'유형 전체',o:()=>[...new Set((PG.sources._r||[]).map(s=>s.type))].map(t=>[t,(SRCT[t]||[t.toUpperCase()])[0]])},{k:'tier',l:'등급 전체',o:['A','B','C','D'].map(t=>[t,t+'등급'])},{k:'on',l:'켜짐·꺼짐',o:[['1','켜짐'],['0','꺼짐']],test:(x,v)=>x.on===(v==='1')},{k:'st',hidden:1,test:(x,v)=>v==='error'?x.on&&!!x.err:x.on&&!x.err&&!x.ev24}],
 cols:[{k:'name',l:'채널',t:'two',sub:r=>`<span class="mono">${esc(r.url)}</span>`},{k:'st',l:'상태',w:'132px',t:'h',st:1,h:r=>{const[a,b]=srcStat(r);return pill(a,b)},sv:r=>!r.on?0:r.err?3:r.ev24?1:2,s:1},{k:'type',l:'유형',w:'86px',t:'pill',pri:2,map:SRCT},{k:'lang',l:'언어',w:'64px',pri:3},{k:'tier',l:'등급',w:'84px',t:'h',s:1,h:r=>`<select class="isel" style="--tc:${TIER[r.tier]}" data-chg="tier" aria-label="등급">${['A','B','C','D'].map(t=>`<option${t===r.tier?' selected':''}>${t}</option>`).join('')}</select>`},{k:'conf',l:'신뢰도',w:'96px',t:'h',s:1,pri:2,h:r=>`<input class="num-in" type="number" min="0" max="1" step="0.05" value="${r.conf.toFixed(2)}" data-chg="conf" aria-label="신뢰도">`},{k:'ev24',l:'24시간',w:'80px',t:'num',al:'r',s:1,pri:2},{k:'last',l:'최근 수집',w:'110px',t:'date',s:1,pri:3},{k:'on',l:'켜기',w:'64px',t:'sw',act:'srcsw',al:'c',nocard:1}],
 dim:r=>!r.on,
 bulk:[{k:'off',l:'끄기',ic:'eyeoff',run:rows=>{const on=rows.filter(r=>r.on);if(!on.length)return toast('고른 소스가 이미 모두 꺼져 있습니다');ask({t:`소스 ${on.length}곳의 수집을 끌까요?`,b:on.slice(0,4).map(r=>esc(r.name)).join(', ')+(on.length>4?` 외 ${on.length-4}곳`:''),ok:'모두 끄기',danger:true,then:()=>srcBulk(on,false)})}},{k:'onn',l:'켜기',ic:'eye',run:rows=>{const off=rows.filter(r=>!r.on);if(!off.length)return toast('고른 소스가 이미 모두 켜져 있습니다');srcBulk(off,true)}}],
 rowAct:r=>[{k:'d',l:'자세히',ic:'info',run:x=>drawer(PG.sources.drawer(x))},{k:'cp',l:'주소 복사',ic:'copy',run:x=>copy(x.url)},'-',r.on?{k:'off',l:'수집 끄기',ic:'eyeoff',danger:true,run:x=>srcToggle(x)}:{k:'on',l:'수집 켜기',ic:'eye',run:x=>srcToggle(x)}],
 drawer:r=>{const[a,b]=srcStat(r);return{id:r.id,row:r,kind:'소스 채널',title:esc(r.name),pills:pill(a,b)+tier(r.tier),body:`<section><h3>수집</h3>${kv([['주소',`<span class="mono">${esc(r.url)||'—'}</span>`],['유형',esc((SRCT[r.type]||[String(r.type).toUpperCase()])[0])],['언어',esc(r.lang)],['최근 수집',r.last?`${full(r.last)}${r.got!=null?` · 가져옴 ${n(r.got)} · 건너뜀 ${n(r.skip)}`:''}`:'기록 없음'],['24시간 이벤트',r.ev24?n(r.ev24)+'건':r.lastEv?'0건 · 마지막 '+ymd(r.lastEv):'0건 · 기록 없음'],r.err?['오류',`<span style="color:var(--bad)">${esc(r.err)}</span>`]:null,['등록',ymd(r.at)]])}</section><section><h3>주제·지역</h3><div class="chips">${r.topics.map(t=>`<span class="tg">${esc(topk(t))}</span>`).join('')}${r.geo.map(c=>cc(c)).join('')}${!r.topics.length&&!r.geo.length?'<span class="why">정해 둔 주제·지역이 없습니다.</span>':''}</div></section><section><h3>등급·신뢰도</h3><div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><select class="isel" style="--tc:${TIER[r.tier]}" data-chg="tier" aria-label="등급">${['A','B','C','D'].map(t=>`<option${t===r.tier?' selected':''}>${t}</option>`).join('')}</select><input class="num-in" type="number" min="0" max="1" step="0.05" value="${r.conf.toFixed(2)}" data-chg="conf" aria-label="신뢰도"><small class="why">신뢰도는 칸을 벗어나거나 Enter 를 누를 때 저장합니다.</small></div></section>`,foot:`<button class="bt ghost" data-act="drcp">${ic('copy')}<span>주소 복사</span></button><span class="sp"></span><button class="bt ${r.on?'danger':'pri'}" data-act="drsw">${ic(r.on?'eyeoff':'eye')}<span>${r.on?'수집 끄기':'수집 켜기'}</span></button>`,act:{drsw(x){srcToggle(x)},drcp(x){copy(x.url)}}}},
 act:{srcsw(r){r&&srcToggle(r)}},
 chg:{async tier(r,a){if(!r)return;const was=r.tier,v=a.value;try{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{tier:v}});r.tier=v;a.style.setProperty('--tc',TIER[v]);touch(r);toast(`‘${esc(r.name)}’ 등급을 ${v}로 바꿨습니다`,{undo:async()=>{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{tier:was}});r.tier=was;redraw(r)}})}catch(e){a.value=was;fail(e,'소스')}},
  async conf(r,a){if(!r)return;const v=Math.max(0,Math.min(1,Math.round((+a.value||0)*100)/100)),was=r.conf;if(v===was){a.value=v.toFixed(2);return}try{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{base_confidence:v}});r.conf=v;a.value=v.toFixed(2);touch(r);toast(`신뢰도를 ${v.toFixed(2)}로 저장했습니다`,{undo:async()=>{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{base_confidence:was}});r.conf=was;redraw(r)}})}catch(e){a.value=was.toFixed(2);fail(e,'소스')}}},
 demoConfirm(){const r=(PG.sources._r||[]).find(s=>s.on);if(!r)return false;ask({t:`‘${esc(r.name)}’ 수집을 끌까요?`,b:'끄면 이 소스에서 새 기사를 가져오지 않습니다. 언제든 다시 켤 수 있습니다.',ok:'끄기',danger:true,then:()=>srcToggle(r,true)})}};
async function srcToggle(r,sure){
 const to=!r.on;
 try{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{is_active:to}});r.on=to;redraw(r);stale('pstats','errsrc','todo');chrome();
  toast(`‘${esc(r.name)}’ 수집을 ${to?'켰':'껐'}습니다`,to?{}:{undo:async()=>{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{is_active:true}});r.on=true;redraw(r)}})}
 catch(e){fail(e,'소스')}
 redrawer(r.id,()=>PG.sources.drawer(r));
}
async function srcBulk(rows,to){
 let ok=0,bad=0;for(const r of rows){try{await api(`/admin/sources/${r.id}`,{method:'PATCH',body:{is_active:to}});r.on=to;touch(r);ok++}catch(e){bad++}}
 st('sources').sel.clear();refreshList();stale('pstats','errsrc','todo');chrome();
 toast(`${ok}곳을 ${to?'켰':'껐'}습니다${bad?` · ${bad}곳은 실패했습니다`:''}`,{tone:bad?'bad':''});
}

/* ── 모니터링 ── */
const kwRow=k=>({id:k.id,kw:k.keyword_ko||k.keyword,en:k.keyword,topic:k.topic||'unknown',ccs:k.country_codes||[],ks:+(k.kscore||0),sev:+k.severity||0,ev:k.event_count||0,srcs:k.independent_sources||0,at:D(k.calculated_at),exp:!!k.is_expired,spike:!!k.is_spike,conf:k.confidence});
const tnRow=t=>({id:t.country_code,cc:t.country_code,name:CC[t.country_code]||t.country_code,lv:+t.tension_level||0,score:+t.raw_score||0,pct:+t.percentile_30d||0,evs:+t.event_score||0,acc:+t.accel_score||0,spill:+t.spillover_score||0,at:D(t.updated_at)});
PG.monitoring={t:'모니터링',ic:'pulse',sub:'트렌딩 KScore와 나라별 긴장도를 보고 다시 계산합니다',auto:'5분마다 자동 갱신',autoMs:300000,needs:['stats'],
 tabs:[
  {k:'ks',l:'KScore 트렌딩',unit:'개',sort:{k:'ks',d:-1},load:async()=>{const r=await api('/admin/trending');NEED.trending={v:r,at:Date.now(),cb:[]};return(r||[]).map(kwRow)},
   stats:()=>{const R=PG.monitoring.tabs[0]._r,s=gStats(refreshStats);if(!R)return[{l:'트렌딩 키워드'},{l:'살아 있는 KScore'},{l:'평균 KScore'},{l:'위기 국가',v:s&&n(s.crisis_countries)}];const L=R.filter(k=>!k.exp);return[{l:'트렌딩 키워드',v:n(R.length)},{l:'살아 있는 KScore',v:n(L.length),tone:'ok'},{l:'평균 KScore',sub:'만료 제외',v:L.length?(L.reduce((a,k)=>a+k.ks,0)/L.length).toFixed(2):'—'},{l:'위기 국가',v:s&&n(s.crisis_countries),tone:'warn'}]},
   search:{ph:'키워드·나라 검색',keys:['kw','en','ccs']},
   filters:[{k:'topic',l:'주제 전체',o:TOPO}],
   tools:()=>`<button class="bt sm" data-act="retrend">${ic('refresh')}<span>트렌딩 재계산</span></button>`,
   cols:[{k:'kw',l:'키워드',t:'two',sub:r=>esc(r.en)+(r.exp?' · 만료':'')+(r.spike?' · 급증':'')},{k:'ks',l:'KScore',w:'150px',t:'h',s:1,h:r=>`<span style="display:inline-flex;gap:8px;align-items:center">${pill(r.ks.toFixed(2),ksTone(r.ks),0)}<span class="meter" style="width:56px;--tc:${r.ks>=7?'var(--bad)':r.ks>=5?'var(--warn)':'var(--info)'}"><i style="width:${Math.min(100,r.ks*10)}%"></i></span></span>`},{k:'topic',l:'주제',w:'84px',t:'h',h:r=>`<span class="tg">${esc(topk(r.topic))}</span>`},{k:'ccs',l:'나라',w:'104px',t:'h',pri:2,h:r=>r.ccs.slice(0,3).map(cc).join(' ')||'—'},{k:'sev',l:'심각도',w:'104px',t:'sev',s:1,pri:3},{k:'ev',l:'이벤트 수',w:'92px',t:'num',al:'r',s:1},{k:'srcs',l:'독립 출처',w:'92px',t:'num',al:'r',pri:2,s:1},{k:'at',l:'계산 시각',w:'110px',t:'date',pri:3}],
   dim:r=>r.exp,
   drawer:r=>({id:r.id,kind:'트렌딩 키워드',title:esc(r.kw),pills:pill('KScore '+r.ks.toFixed(2),ksTone(r.ks),0)+(r.exp?pill('만료','mu'):'')+(r.spike?pill('급증','bad'):''),body:`<section>${kv([['원문',esc(r.en)],['주제',esc(topk(r.topic))],['나라',r.ccs.map(ccn).join(', ')||'—'],['심각도',sev(r.sev)],['이벤트 수',n(r.ev)],['독립 출처',n(r.srcs)+'곳'],['계산 시각',full(r.at)]])}</section><section><h3>KScore 기준</h3><p>7 이상 빨강, 5 이상 호박색, 3 이상 파랑. 이슈 화면과 같은 기준입니다.</p></section>`}),
   act:{retrend(){PG.pipeline.act.retrend()}}},
  {k:'tn',l:'긴장도 인덱스',unit:'개국',sort:{k:'score',d:-1},load:async()=>{const r=await api('/admin/tension');NEED.tension={v:r,at:Date.now(),cb:[]};return(r||[]).map(tnRow)},
   stats:()=>{const R=PG.monitoring.tabs[1]._r;if(!R)return[{l:'나라'},{l:'위기 국가 (Lv.3+)'},{l:'Lv.4 극심'},{l:'마지막 계산'}];const last=R.map(t=>t.at).filter(Boolean).sort((a,b)=>b-a)[0];return[{l:'나라',v:n(R.length)},{l:'위기 국가 (Lv.3+)',v:n(R.filter(t=>t.lv>=3).length),tone:'warn',f:['lv','3+']},{l:'Lv.4 극심',v:n(R.filter(t=>t.lv>=4).length),tone:'bad',f:['lv','4']},{l:'마지막 계산',v:last?hm(last):'—',sub:last?rel(last):''}]},
   search:{ph:'나라 검색',keys:['cc','name']},
   filters:[{k:'lv',l:'레벨 전체',o:[...[0,1,2,3,4].map(v=>[String(v),`Lv.${v} ${LVW[v]}`]),['3+','Lv.3 이상 (위기)']],test:(x,v)=>v==='3+'?x.lv>=3:x.lv===+v}],
   tools:()=>`<button class="bt sm" data-act="reten">${ic('refresh')}<span>전체 긴장도 재계산</span></button>`,
   cols:[{k:'cc',l:'나라',t:'h',h:r=>`<span style="display:inline-flex;gap:8px;align-items:center">${cc(r.cc)}<span class="tx">${esc(r.name)}</span></span>`,sv:r=>r.name,s:1},{k:'score',l:'긴장 점수',w:'100px',t:'num',al:'r',s:1,f:v=>(+v).toFixed(1)},{k:'lv',l:'레벨',w:'112px',t:'h',s:1,h:r=>lv(r.lv)},{k:'pct',l:'30일 백분위',w:'140px',t:'h',pri:2,s:1,h:r=>`<span style="display:inline-flex;gap:8px;align-items:center"><span class="meter" style="width:60px;--tc:${r.pct>=80?'var(--bad)':r.pct>=60?'#ff9157':r.pct>=40?'var(--warn)':'var(--ok)'}"><i style="width:${Math.min(100,r.pct)}%"></i></span><span class="nm">${r.pct.toFixed(0)}%</span></span>`},{k:'evs',l:'이벤트 점수',w:'96px',t:'num',al:'r',pri:2,f:v=>(+v).toFixed(1)},{k:'acc',l:'가속도',w:'80px',t:'num',al:'r',pri:3,f:v=>(+v).toFixed(1)},{k:'spill',l:'파급',w:'72px',t:'num',al:'r',pri:3,f:v=>(+v).toFixed(1)},{k:'at',l:'갱신',w:'110px',t:'date',pri:3}],
   drawer:r=>({id:r.id,kind:'긴장도',title:ccn(r.cc),pills:lv(r.lv),body:`<section>${kv([['긴장 점수',r.score.toFixed(1)],['30일 백분위',r.pct.toFixed(1)+'%'],['이벤트 점수',r.evs.toFixed(1)],['가속도',r.acc.toFixed(1)],['파급',r.spill.toFixed(1)],['갱신',full(r.at)]])}</section><section><h3>레벨 색</h3><p>Lv.0 안정 초록, Lv.1 주의, Lv.2 경계 호박색, Lv.3 심각 주황, Lv.4 극심 빨강. Lv.3 이상을 위기 국가로 셉니다. 수집 현황·대시보드와 같은 색입니다.</p></section>`}),
   act:{reten(){PG.pipeline.act.reten()}}}]};

/* ════════ 화면: 사용자·콘텐츠 ════════ */
const PLANS={free:['FREE','mu'],pro:['PRO','warn'],pro_plus:['PRO+ · 판매 중단','vio'],business:['BUSINESS','info']};
const planOf=p=>PLANS[p]||[String(p||'—').toUpperCase(),'mu'];
const SUBT={paid:'실결제',trial:'체험판',promo:'프로모',admin:'관리자 부여'};
const PROV={google:'Google',apple:'Apple',toss:'Toss',email:'이메일',password:'이메일',kakao:'카카오'};
const UST={active:['활성','ok'],suspended:['정지','bad'],deleted:['탈퇴','mu']};
const ust=s=>UST[s]||[s||'—','mu'];
const ROLEK={user:'일반',moderator:'운영자',admin:'관리자'};
const planCell=r=>`<span class="plan">${pill(planOf(r.plan)[0],planOf(r.plan)[1],0)}${r.sub?`<span class="plsub">${esc(SUBT[r.sub]||r.sub)}</span>`:''}</span>`;
// 돈: 서버는 가장 작은 단위(센트 등)로 줍니다. 원·엔처럼 소수점이 없는 돈은 그대로
const money=(c,v)=>v==null?'—':(['KRW','JPY','VND','IDR'].includes(c)?Math.round(v).toLocaleString('ko-KR'):(v/100).toFixed(2))+' '+(c||'');
const userRow=u=>({id:u.id,nick:u.nickname||u.display_name||'',email:u.email,prov:u.auth_provider,plan:u.plan||'free',sub:u.sub_type&&u.sub_type!=='free'?u.sub_type:null,subAt:D(u.sub_started_at),subExp:D(u.sub_expires_at),trialEnd:D(u.sub_trial_end),subPlat:u.sub_platform,status:u.status||'active',role:u.role||'user',ca:D(u.created_at),la:D(u.last_active),visits:u.visit_count});
const userDet=(u,d)=>Object.assign(u,{birth:d.birth_year,bio:d.bio,terms:D(d.agreed_terms_at),susR:d.suspend_reason,susU:D(d.suspended_until),_det:1});
// 다른 화면(구독·마케팅·피드백)에서 회원 서랍 열기
async function openUser(id){try{const d=await api(`/admin/users/${id}`);const u=userDet(userRow(d),d);drawer(PG.users.drawer(u))}catch(e){fail(e,'회원')}}
const segR=()=>{const t=$('.seg[role=tablist]');if(t&&PG[CUR].tabs)t.outerHTML=segHtml(PG[CUR],st(CUR))};
const reU=u=>{if(u)touch(u);if(CUR==='users')st('users').rm=null;refreshList();if(u)redrawer(u.id,()=>PG.users.drawer(u))};
function planChange(u,to){
 const subs=u.plan!=='free'&&u.sub&&u.sub!=='admin';
 ask({t:`${esc(u.nick||'이 회원')} 님 플랜을 ${planOf(to)[0]}로 바꿀까요?`,b:to==='free'?(subs?'<b>이용 중인 구독(체험·결제 유예 포함)이 모두 해지됩니다.</b> 스토어 쪽 환불은 따로 처리해야 합니다. 되돌릴 수 없습니다.':'유료 기능이 바로 닫힙니다.'):to==='business'?'업무용 계약을 마친 경우에만 바꿉니다. 관리자가 정한 플랜이라 만료 작업이 되돌리지 않습니다.':'관리자 부여로 표시되고 결제 없이 바로 열립니다.',ok:'플랜 바꾸기',danger:to==='free',reason:{l:'바꾸는 이유',req:to==='free',ph:'예: 환불 처리, 업무용 계약 #B-0142'},
  then:async v=>{try{await api(`/admin/users/${u.id}`,{method:'PATCH',body:{plan:to,reason:v||undefined}});u.plan=to;u.sub=to==='free'?null:'admin';reU(u);reload('subscriptions');toast(`플랜을 ${planOf(to)[0]}로 바꿨습니다`)}catch(e){fail(e,'회원')}}});
}
function suspend(u){
 if(u.status==='suspended'){ask({t:`${esc(u.nick||'이 회원')} 님 정지를 풀까요?`,ok:'정지 풀기',reason:{l:'푸는 이유',req:false},then:async v=>{try{await api(`/admin/users/${u.id}`,{method:'PATCH',body:{status:'active',reason:v||undefined}});u.status='active';u.susR=u.susU=null;reU(u);toast('정지를 풀었습니다')}catch(e){fail(e,'회원')}}});return}
 ask({t:`${esc(u.nick||'이 회원')} 님을 정지할까요?`,b:'정지된 동안 로그인과 댓글·게시글 작성이 막힙니다.',extra:`<label class="fld" style="margin-bottom:10px"><span>기간</span><select id="spD"><option value="1">1일</option><option value="7" selected>7일</option><option value="30">30일</option><option value="0">풀 때까지</option></select></label>`,ok:'정지',danger:true,reason:{l:'정지 사유',req:true,ph:'사용자에게도 보입니다'},read:()=>+$('#spD').value,
  then:async(v,d)=>{const until=d?new Date(Date.now()+d*864e5):null;try{await api(`/admin/users/${u.id}`,{method:'PATCH',body:{status:'suspended',suspend_reason:v,suspended_until:until?until.toISOString():undefined}});u.status='suspended';u.susR=v;u.susU=until;reU(u);toast(`정지했습니다 · ${d?d+'일':'풀 때까지'}`,{undo:async()=>{await api(`/admin/users/${u.id}`,{method:'PATCH',body:{status:'active'}});u.status='active';u.susR=u.susU=null;reU(u)}})}catch(e){fail(e,'회원')}}});
}
function delUser(u){ask({t:`${esc(u.nick||'이 회원')} 님을 탈퇴 처리할까요?`,b:'계정 상태가 ‘탈퇴’로 바뀌고 로그인할 수 없게 됩니다. 기록은 남아 탈퇴 회원 탭에서 볼 수 있습니다.',ok:'탈퇴 처리',danger:true,reason:{l:'사유',req:true,ph:'예: 본인 요청 메일 2026-12-16'},then:async v=>{try{await api(`/admin/users/${u.id}${qs({reason:v})}`,{method:'DELETE'});u.status='deleted';closeDrw();reU(u);stale('udel','uact');toast('탈퇴 처리했습니다')}catch(e){fail(e,'회원')}}})}
function roleChange(u,to){ask({t:`${esc(u.nick||'이 회원')} 님 역할을 ‘${ROLEK[to]}’로 바꿀까요?`,b:to==='admin'?'<b>관리자는 이 콘솔의 모든 기능을 씁니다.</b> 결제·사용자 정보까지 볼 수 있습니다.':to==='moderator'?'운영자는 독자 검증을 검토할 수 있습니다.':'',ok:'역할 바꾸기',danger:to==='admin',reason:{l:'바꾸는 이유',req:to==='admin'},then:async v=>{try{await api(`/admin/users/${u.id}`,{method:'PATCH',body:{role:to,reason:v||undefined}});u.role=to;reU(u);toast('역할을 바꿨습니다')}catch(e){fail(e,'회원')}}})}
const USORT={nick:'nickname',ca:'created_at',la:'last_active',visits:'visit_count',plan:'plan'};
PG.users={t:'사용자',ic:'users',sub:'회원을 찾고 플랜·역할·정지·탈퇴를 처리합니다',auto:'자동 갱신 없음',needs:['uact','udel'],
 tabs:[{k:'act',l:'가입 회원',n:()=>{const v=need('uact',()=>api('/admin/users?exclude_status=deleted&limit=1'),segR);return v&&v.total}},{k:'del',l:'탈퇴 회원',n:()=>{const v=need('udel',()=>api('/admin/users?status=deleted&limit=1'),segR);return v&&v.total}}],
 unit:'명',sort:{k:'ca',d:-1},
 remote:{size:100,sorts:Object.keys(USORT),key:S=>JSON.stringify(S.f),fetch:async(S,c,size)=>{const so=S.sort||{k:'ca',d:-1},del=S.tab==='del';const r=await api(`/admin/users${qs({page:c,limit:size,search:S.q||null,status:del?'deleted':(S.f.status||null),exclude_status:del||S.f.status?null:'deleted',plan:S.f.plan||null,sort_by:USORT[so.k],sort_order:so.d>0?'asc':'desc'})}`);return{rows:(r.users||[]).map(userRow),total:r.total||0}}},
 search:{ph:'닉네임·이메일 검색',keys:['nick','email']},
 filters:[{k:'status',l:'상태 전체',o:[['active','활성'],['suspended','정지']]},{k:'plan',l:'플랜 전체',o:[['free','FREE'],['pro','PRO'],['pro_plus','PRO+ (판매 중단)'],['business','BUSINESS']]}],
 cols:[{k:'nick',l:'회원',t:'two',s:1,get:r=>r.nick||'(닉네임 없음)',sub:r=>`${mailx(r.email,'user',r.id)} · ${esc(PROV[r.prov]||r.prov||'—')}`},{k:'plan',l:'플랜',w:'190px',t:'h',s:1,h:planCell},{k:'status',l:'상태',w:'86px',t:'h',st:1,h:r=>pill(...ust(r.status))},{k:'ca',l:'가입일',w:'108px',t:'h',s:1,pri:2,h:r=>r.ca?`<span class="nm" title="${full(r.ca)}">${ymd(r.ca)}</span>`:'—'},{k:'la',l:'최근 방문',w:'100px',t:'rel',s:1,pri:2},{k:'visits',l:'방문',w:'70px',t:'num',al:'r',s:1,pri:3}],
 dim:r=>r.status!=='active',
 rowAct:r=>r.status==='deleted'?[{k:'d',l:'자세히',ic:'info',run:u=>drawer(PG.users.drawer(u))}]:[{k:'d',l:'자세히',ic:'info',run:u=>drawer(PG.users.drawer(u))},{k:'pl',l:'플랜 바꾸기',ic:'card',run:u=>drawer(PG.users.drawer(u))},'-',{k:'sp',l:r.status==='suspended'?'정지 풀기':'정지',ic:'ban',danger:r.status!=='suspended',run:u=>suspend(u)},{k:'dl',l:'탈퇴 처리',ic:'trash',danger:true,run:u=>delUser(u)}],
 drawer:u=>{const dead=u.status==='deleted',det=u._det;const sk='<span class="mut">불러오는 중</span>';return{id:u.id,row:u,kind:dead?'탈퇴 회원 (읽기 전용)':'회원',title:esc(u.nick||'(닉네임 없음)'),pills:pill(planOf(u.plan)[0],planOf(u.plan)[1],0)+pill(...ust(u.status))+(u.role!=='user'?pill(ROLEK[u.role]||u.role,'vio',0):''),
  body:`<section><h3>계정</h3>${kv([['이메일',mailx(u.email,'user',u.id)],['로그인',esc(PROV[u.prov]||u.prov||'—')],['소개',det?esc(u.bio)||'—':sk],['출생 연도',det?esc(u.birth||'—'):sk],['가입',full(u.ca)],['약관 동의',det?full(u.terms):sk],['최근 방문',`${full(u.la)}${u.visits!=null?` · 방문 ${n(u.visits)}회`:''}`],['ID',`<code>${esc(u.id)}</code>`]])}</section>
  <section><h3>구독</h3>${u.sub?kv([['플랜',planCell(u)],['종류',esc(SUBT[u.sub]||u.sub)],['경로',esc(PLAT[u.subPlat]||u.subPlat||'—')],['시작',ymd(u.subAt)],u.trialEnd?['체험 끝',ymd(u.trialEnd)]:null,['만료·다음 결제',ymd(u.subExp)]]):'<p>구독 없음</p>'}<a class="lk" href="${U('subscriptions')}">구독·결제에서 보기${ic('chev')}</a></section>
  ${u.status==='suspended'?`<section><h3>정지</h3>${kv([['사유',det?esc(u.susR||'관리자 정지'):sk],['풀리는 때',det?(u.susU?full(u.susU):'풀 때까지'):sk]])}</section>`:''}
  ${dead?'':`<section><h3>바꾸기</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><label class="fld"><span>플랜</span><select data-chg="uplan">${['free','pro','business'].map(p=>`<option value="${p}"${p===u.plan?' selected':''}>${planOf(p)[0]}</option>`).join('')}${u.plan==='pro_plus'?'<option value="pro_plus" selected disabled>PRO+ (판매 중단)</option>':''}</select></label><label class="fld"><span>역할</span><select data-chg="urole">${Object.entries(ROLEK).map(([v,l])=>`<option value="${v}"${v===u.role?' selected':''}>${l}</option>`).join('')}</select></label></div><small class="why" style="display:block;margin-top:6px">고르면 확인 창이 먼저 뜹니다.</small></section>`}`,
  act:{usus(r){suspend(r)},udel(r){delUser(r)}},chg:{uplan(r,a){const to=a.value;a.value=r.plan;planChange(r,to)},urole(r,a){const to=a.value;a.value=r.role;roleChange(r,to)}},
  foot:dead?'':`<button class="bt" data-act="usus">${ic('ban')}<span>${u.status==='suspended'?'정지 풀기':'정지'}</span></button><span class="sp"></span><button class="bt danger" data-act="udel">${ic('trash')}<span>탈퇴 처리</span></button>`,
  after(){if(u._det)return;api(`/admin/users/${u.id}`).then(d=>{userDet(u,d);redrawer(u.id,()=>PG.users.drawer(u))},e=>{u._det=1;redrawer(u.id,()=>PG.users.drawer(u));fail(e,'회원 자세히')})}}},
 demoConfirm(){const u=(st('users').vis||[]).find(x=>x.status==='active');if(!u)return false;planChange(u,'free')}};

/* ── 구독·결제 ── */
const SST={active:['이용 중','ok'],admin_granted:['관리자 부여','info'],cancelled:['해지 예약','warn'],expired:['만료','bad'],trial:['체험 중','info'],grace_period:['결제 유예','warn'],billing_retry:['결제 재시도','warn'],on_hold:['보류','warn'],paused:['일시 정지','mu']};
const sst=s=>SST[s]||[s||'—','mu'];
const PKIND={ok:['결제됨','ok'],trial:['무료 체험','mu'],refund:['환불','mu'],refunded:['결제 뒤 환불','mu'],fail:['실패','bad']};
const subRow=s=>({id:s.id,uid:s.user_id||s.id,nick:s.nickname||'',email:s.email,plan:s.plan,st:s.status,plat:s.platform,cur:s.currency,amt:s.amount,start:D(s.started_at),exp:D(s.expires_at||s.next_billing_at),next:D(s.next_billing_at)});
const payRow=p=>{const kind=p.status==='failed'?'fail':p.status==='refunded'?'refund':p.refunded_later?'refunded':(!p.amount&&!p.charged_amount)?'trial':'ok';return{id:p.id,at:D(p.paid_at),email:p.email,nick:p.nickname||'',plat:p.platform,plan:p.plan||p.user_plan,cur:p.charged_currency||p.currency,amt:p.charged_amount??p.amount,cur0:p.currency,amt0:p.amount,kind,sst:p.sub_status,exp:D(p.expires_at),order:p.order_id,auto:p.auto_renewing}};
PG.subscriptions={t:'구독·결제',ic:'card',sub:'유료 회원의 구독 상태와 앱·웹 결제 기록입니다',auto:'자동 갱신 없음',
 tabs:[
  {k:'sub',l:'구독',unit:'건',load:async()=>(await all('/admin/subscriptions',{noLimit:true,per:20,max:5000})).rows.map(subRow),
   stats:()=>{const R=PG.subscriptions.tabs[0]._r;if(!R)return[{l:'이용 중'},{l:'체험 중'},{l:'결제 유예·재시도'},{l:'해지 예약'}];return[{l:'이용 중',v:n(R.filter(s=>s.st==='active').length),tone:'ok',f:['st','active']},{l:'체험 중',v:n(R.filter(s=>s.st==='trial').length),tone:'info',f:['st','trial']},{l:'결제 유예·재시도',v:n(R.filter(s=>s.st==='grace_period'||s.st==='billing_retry').length),tone:'warn',f:['st2','risk']},{l:'해지 예약',v:n(R.filter(s=>s.st==='cancelled').length),f:['st','cancelled']}]},
   filters:[{k:'plan',l:'플랜 전체',o:[['pro','PRO'],['pro_plus','PRO+ (판매 중단)'],['business','BUSINESS']]},{k:'st',l:'상태 전체',o:Object.keys(SST).map(k=>[k,SST[k][0]])},{k:'plat',l:'경로 전체',o:()=>[...new Set((PG.subscriptions.tabs[0]._r||[]).map(s=>s.plat))].filter(Boolean).map(k=>[k,PLAT[k]||k])},{k:'st2',hidden:1,test:x=>x.st==='grace_period'||x.st==='billing_retry'}],
   search:{ph:'닉네임·이메일 검색',keys:['nick','email']},
   cols:[{k:'nick',l:'회원',t:'two',get:r=>r.nick||'(닉네임 없음)',sub:r=>mailx(r.email,'user',r.uid)},{k:'plan',l:'플랜',w:'150px',t:'h',h:r=>pill(planOf(r.plan)[0],planOf(r.plan)[1],0)},{k:'st',l:'상태',w:'112px',t:'h',st:1,h:r=>pill(...sst(r.st))},{k:'plat',l:'경로',w:'96px',pri:2,get:r=>PLAT[r.plat]||r.plat||'—'},{k:'amt',l:'금액',w:'110px',t:'h',al:'r',pri:2,h:r=>`<span class="nm">${r.plat==='admin'?'—':money(r.cur,r.amt)}</span>`},{k:'start',l:'시작',w:'100px',t:'h',pri:3,h:r=>`<span class="nm">${ymd(r.start)}</span>`,s:1},{k:'exp',l:'만료·다음 결제',w:'116px',t:'h',s:1,h:r=>`<span class="nm">${ymd(r.exp)}</span>`}],
   rowAct:r=>[{k:'u',l:'회원 자세히',ic:'users',run:s=>openUser(s.uid)},{k:'p',l:'플랜 바꾸기',ic:'card',run:s=>openUser(s.uid)}],
   drawer:s=>({id:s.id,row:s,kind:'구독',title:esc(s.nick||'(닉네임 없음)'),pills:pill(planOf(s.plan)[0],planOf(s.plan)[1],0)+pill(...sst(s.st)),body:`<section>${kv([['이메일',mailx(s.email,'user',s.uid)],['경로',esc(PLAT[s.plat]||s.plat||'—')],['금액',s.plat==='admin'?'—':money(s.cur,s.amt)],['시작',full(s.start)],['만료·다음 결제',full(s.exp)]])}</section><section><h3>이 회원의 결제</h3><div id="subPay"><div class="skel">${'<i></i>'.repeat(3)}</div></div></section><section><h3>플랜 바꾸기</h3><p>플랜은 회원 화면에서 바꿉니다. 같은 확인 창과 기록이 남습니다.</p></section>`,foot:`<button class="bt pri" data-act="tou">${ic('users')}<span>회원 서랍 열기</span></button>`,
    act:{tou(r){openUser(r.uid)}},
    after(){if(!s.email){$('#subPay').innerHTML='<p>이메일이 없어 결제를 찾지 못했습니다.</p>';return}api(`/admin/payments${qs({q:s.email})}`).then(v=>{const el=$('#subPay');if(!el)return;const it=(v.items||[]).filter(p=>p.email===s.email).map(payRow).slice(0,5);el.innerHTML=it.map(p=>`<div class="lr"><div class="two"><b class="nm">${money(p.cur,p.amt)}</b><small>${dt(p.at)} · ${esc(PLAT[p.plat]||p.plat||'')}</small></div>${p.kind!=='ok'?pill(PKIND[p.kind][0],PKIND[p.kind][1],0):''}</div>`).join('')||'<p>결제 기록 없음</p>'},e=>{const el=$('#subPay');if(el)el.innerHTML=`<p>${esc(errMsg(e))}</p>`})}})},
  {k:'pay',l:'결제 내역',unit:'건',note:{t:'앱·웹 결제 전체 기록입니다. 해지·만료된 손님의 결제도 남습니다. 환불은 각 스토어·Dodo 관리 화면에서 합니다.'},
   remote:{size:20,key:S=>JSON.stringify(S.f),fetch:async(S,c)=>{const r=await api(`/admin/payments${qs({page:c,platform:S.f.plat||null,q:S.q||null})}`);if(r.platforms)PG.subscriptions._plats=r.platforms;return{rows:(r.items||[]).map(payRow),total:r.total||0}}},
   search:{ph:'닉네임·이메일·주문번호 검색',keys:['nick','order']},
   filters:[{k:'plat',l:'결제 경로 전체',o:()=>(PG.subscriptions._plats||['android','ios','dodopayments']).map(k=>[k,PLAT[k]||k])}],
   cols:[{k:'at',l:'결제 시각',w:'112px',t:'date'},{k:'nick',l:'손님',t:'two',get:r=>r.nick||'(닉네임 없음)',sub:r=>mailx(r.email,'payment',r.id)},{k:'plat',l:'경로',w:'96px',get:r=>PLAT[r.plat]||r.plat||'—'},{k:'plan',l:'플랜',w:'84px',pri:2,get:r=>planOf(r.plan)[0].split(' ')[0]},{k:'amt',l:'청구액',w:'130px',t:'h',al:'r',st:1,h:r=>`<span class="amw"><span class="nm" style="${r.kind==='fail'?'color:var(--bad)':''}">${money(r.cur,r.amt)}</span>${r.kind!=='ok'?pill(PKIND[r.kind][0],PKIND[r.kind][1],0):''}</span>`},{k:'sst',l:'구독 상태',w:'100px',t:'h',pri:2,h:r=>r.sst?pill(...sst(r.sst)):'—'},{k:'exp',l:'이용 기한',w:'112px',t:'date',pri:3},{k:'order',l:'주문번호',w:'150px',t:'mono',pri:3}],
   drawer:p=>({id:p.id,kind:'결제',title:money(p.cur,p.amt),pills:pill(PKIND[p.kind][0],PKIND[p.kind][1]),body:`<section>${kv([['손님',`${esc(p.nick||'(닉네임 없음)')} · ${mailx(p.email,'payment',p.id)}`],['경로',esc(PLAT[p.plat]||p.plat||'—')],['플랜',planOf(p.plan)[0]],['결제 시각',full(p.at)],p.cur0&&p.cur0!==p.cur?['원래 금액',money(p.cur0,p.amt0)]:null,['구독 상태',p.sst?pill(...sst(p.sst)):'—'],['자동 갱신',p.auto==null?'—':p.auto?'켜짐':'꺼짐'],['이용 기한',full(p.exp)],['주문번호',p.order?`<code>${esc(p.order)}</code>`:'—']])}</section>`})}]};

/* ── 마케팅 ── */
// 미리보기에 넣기 전 위험한 태그·속성을 빼냅니다
const clean=h=>{const d=new DOMParser().parseFromString(`<div>${h}</div>`,'text/html');d.querySelectorAll('script,style,iframe,object,embed,link,meta,base,form').forEach(x=>x.remove());d.querySelectorAll('*').forEach(x=>{for(const a of [...x.attributes]){if(/^on/i.test(a.name)||(/^(href|src|xlink:href|action)$/i.test(a.name)&&/^\s*(javascript|data):/i.test(a.value)))x.removeAttribute(a.name)}});return d.body.firstChild.innerHTML};
const mkCount=()=>{const pf=st('marketing').ui.pf||'';const v=need('mkc:'+pf,()=>api(`/admin/marketing${qs({page:1,plan:pf||null})}`),mkPrev,30000);return v?v.total:null};
function mkRead(){const ui=st('marketing').ui,S=$('#mS'),B=$('#mB'),P=$('#mP');if(S)ui.subj=S.value;if(B)ui.body=B.value;if(P)ui.pf=P.value}
function mkPrev(){const ui=st('marketing').ui,C=$('#mC'),V=$('#mV'),G=$('#mGo');if(!V)return;const c=mkCount();C.textContent=c==null?'—':n(c);V.innerHTML=`<div class="pm2">보내는 사람: WeWantPeace &lt;noreply@wewantpeace.live&gt;<br>제목: ${esc(ui.subj||'(제목 없음)')}</div>${clean(ui.body)}<p class="pm2" style="margin-top:18px">이 메일은 마케팅 수신에 동의한 분께 보냅니다. 수신 거부</p>`;G.disabled=!(ui.subj.trim()&&ui.body.trim())||!c}
document.addEventListener('input',e=>{if(e.target.matches('#mS,#mB')){mkRead();mkPrev()}});
async function download(path,name){try{const r=await api(path,{raw:true});const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1000);toast(`${esc(name)} 를 받았습니다`)}catch(e){fail(e,'파일')}}
PG.marketing={t:'마케팅',ic:'mega',sub:'마케팅 수신에 동의한 회원에게 메일을 보내고 추천 성과를 봅니다',auto:'자동 갱신 없음',
 tabs:[
  {k:'u',l:'동의 회원',n:()=>{const v=need('mkc:',()=>api('/admin/marketing?page=1'),segR,30000);return v&&v.total},unit:'명',
   remote:{size:20,key:S=>JSON.stringify(S.f),fetch:async(S,c)=>{const r=await api(`/admin/marketing${qs({page:c,plan:S.f.plan||null})}`);return{rows:(r.items||[]).map(m=>({id:m.id,email:m.email,nick:m.nickname||'',plan:m.plan,at:D(m.marketing_agreed_at)})),total:r.total||0}}},
   filters:[{k:'plan',l:'플랜',chips:1,o:[['free','FREE'],['pro','PRO'],['pro_plus','PRO+'],['business','BUSINESS']]}],
   tools:()=>`<button class="bt sm" data-act="csv">${ic('dl')}<span>CSV 받기</span></button>`,
   cols:[{k:'email',l:'이메일',t:'h',h:r=>mailx(r.email,'user',r.id)},{k:'nick',l:'닉네임',w:'180px'},{k:'plan',l:'플랜',w:'150px',t:'h',st:1,h:r=>pill(planOf(r.plan)[0],planOf(r.plan)[1],0)},{k:'at',l:'동의일',w:'110px',t:'h',h:r=>`<span class="nm">${ymd(r.at)}</span>`}],
   drawer:r=>{openUser(r.id);return null},
   act:{csv(){const S=st('marketing'),pf=S.f.plan||'',c=S.rm&&S.rm.total;ask({t:`이메일${c!=null?' '+n(c)+'개가':''} 담긴 CSV를 받을까요?`,b:'개인정보가 담긴 파일입니다. 받은 관리자와 시각이 관리자 기록에 남습니다. 쓰고 나면 지워 주세요.',ok:'받기',reason:{l:'쓰는 곳',req:true,ph:'예: 12월 뉴스레터 발송 대상 확인'},then:v=>download(`/admin/marketing/export-csv${qs({plan:pf||null,reason:v})}`,'marketing_users.csv')})}}},
  {k:'send',l:'메일 보내기',render(pb,P,S){
    noLeaves();const ui=S.ui;ui.subj=ui.subj??'';ui.body=ui.body??'<h1>안녕하세요</h1>\n<p>이번 주 WeWantPeace 소식입니다.</p>\n<p>새로 생긴 기능과 많이 본 이슈를 모았습니다.</p>';ui.pf=ui.pf??'';ui.step=ui.step||1;
    const w=pb.clientWidth,ph=w<700;pb.className='pb';
    pb.innerHTML=`<div class="tool">${segHtml(P,S)}${ph?`<span class="sp"></span><span class="stp2">${ui.step} / 2단계</span>`:''}</div><div class="cmp${ph?' ph':''}"><section class="pnl${ph&&ui.step!==1?' off':''}"><header><h2>쓰기</h2><small>${ph?'다 쓰면 미리보기로':'오른쪽에 바로 보입니다'}</small></header><div class="in"><label class="fld"><span>제목</span><input id="mS" value="${esc(ui.subj)}" placeholder="메일 제목" autocomplete="off" maxlength="200"></label><label class="fld"><span>받는 사람</span><select id="mP" data-chg="mk"><option value="">동의 회원 전체</option>${['free','pro','pro_plus','business'].map(p=>`<option value="${p}"${ui.pf===p?' selected':''}>${planOf(p)[0]} 만</option>`).join('')}</select></label><label class="fld grow"><span>본문 (HTML)</span><textarea id="mB" spellcheck="false">${esc(ui.body)}</textarea></label>${ph?`<div class="fend"><button class="bt pri" data-act="mkstep" data-s="2">${ic('eye')}<span>미리보기</span></button></div>`:''}</div></section><section class="pnl${ph&&ui.step!==2?' off':''}"><header><h2>미리보기</h2><small>받는 사람 화면</small></header><div class="in"><div class="rcp"><b id="mC"></b><span>명에게 갑니다 · 수신 거부 링크는 자동으로 붙습니다</span></div><div class="prev" id="mV"></div><div class="fend">${ph?`<button class="bt ghost" data-act="mkstep" data-s="1">${ic('chevl')}<span>고치기</span></button>`:''}<span class="sp"></span><button class="bt pri" id="mGo" data-act="mksend">${ic('send')}<span>보내기</span></button></div></div></section></div>`;
    mkPrev();
   },
   act:{mkstep(r,a){mkRead();st('marketing').ui.step=+a.dataset.s;render()},
    mksend(){mkRead();const S=st('marketing'),ui=S.ui,c=mkCount();if(!ui.subj.trim()||!ui.body.trim()){toast('제목과 본문을 먼저 적어 주세요',{tone:'bad'});return}if(!c){toast('받을 사람이 없습니다',{tone:'bad'});return}
     ask({t:`${n(c)}명에게 메일을 보낼까요?`,b:`제목 ‘${esc(ui.subj)}’. 보내고 나면 취소할 수 없습니다. 테스트 발송 기능이 없으니 미리보기를 한 번 더 확인해 주세요.`,ok:`${n(c)}명에게 보내기`,danger:true,then:async()=>{toast('보내는 중입니다. 사람이 많으면 몇 분 걸립니다');try{const r=await api('/admin/marketing/send-email',{method:'POST',body:{subject:ui.subj,body:ui.body,plan_filter:ui.pf||null}});ui.subj='';ui.step=1;reload('marketing');toast(`보냈습니다 · ${n(r.sent)}건 성공, ${n(r.failed)}건 실패`,{tone:r.failed?'bad':''});if(CUR==='marketing')render()}catch(e){fail(e,'메일 보내기')}}})}},
   chg:{mk(){mkRead();mkPrev()}}},
  {k:'log',l:'보낸 기록',unit:'건',cardT:'sub',cardN:3,load:async()=>{const r=await api('/admin/marketing/email-logs?page=1');return((r&&r.items)||(Array.isArray(r)?r:[])).map(m=>({id:m.id,at:D(m.created_at),sub:m.subject,ok:m.sent_count,fail:m.failed_count,st:m.status}))},
   cols:[{k:'at',l:'보낸 때',w:'120px',t:'date'},{k:'sub',l:'제목'},{k:'ok',l:'성공',w:'90px',t:'num',al:'r'},{k:'fail',l:'실패',w:'80px',t:'h',al:'r',h:r=>`<span class="nm" style="color:${r.fail?'var(--bad)':'inherit'}">${n(r.fail)}</span>`},{k:'st',l:'상태',w:'92px',t:'pill',st:1,map:{completed:['완료','ok'],sent:['완료','ok'],failed:['실패','bad'],sending:['보내는 중','warn'],partial:['일부 실패','warn']}}]},
  {k:'ref',l:'추천 현황',unit:'명',sort:{k:'n',d:-1},load:async()=>{const r=await api('/admin/reports/referral-kpi');PG.marketing.tabs[3]._kpi=r;return(r.top_referrers||[]).map((x,i)=>({id:x.code||String(i),nick:x.nickname||'(닉네임 없음)',code:x.code,n:x.count||0}))},
   stats:()=>{const k=PG.marketing.tabs[3]._kpi;if(!k)return[{l:'추천 코드'},{l:'쓰인 코드'},{l:'Pro 전환'}];return[{l:'추천 코드',v:n(k.total_codes)},{l:'쓰인 코드',v:n(k.total_used),sub:k.total_codes?`사용률 ${pc(k.total_used/k.total_codes*100)}`:''},{l:'Pro 전환',v:n(k.pro_converted),tone:'ok',sub:k.total_used?`전환율 ${pc(k.pro_converted/k.total_used*100)}`:''}]},
   cols:[{k:'nick',l:'추천한 회원'},{k:'code',l:'추천 코드',w:'160px',t:'mono',pri:2},{k:'n',l:'추천 수',w:'100px',t:'num',al:'r',s:1}]}]};

/* ── 게시글·신고 ── */
const PTY={discussion:['토론','info'],question:['질문','vio'],analysis:['분석','ok'],link:['링크','mu'],news:['뉴스','info'],general:['일반','mu']};
const pty=t=>PTY[t]||[t||'글','mu'];
const PST={active:['공개','ok'],hidden:['숨김','warn'],deleted:['삭제됨','bad']};
const pst=s=>PST[s]||[s||'—','mu'];
const RST={pending:['대기','warn'],resolved:['처리함','ok'],dismissed:['기각함','mu']};
const rst=s=>RST[s]||[s||'—','mu'];
const RTT={post:'게시글',comment:'댓글',user:'회원'};
const repRow=r=>({id:r.id,tt:r.target_type,tid:String(r.target_id||''),reporter:r.reporter_nickname,reason:r.reason||'',st:r.status,at:D(r.created_at)});
const loadReports=async()=>(await all('/admin/reports',{noLimit:true,per:20,max:600})).rows.map(repRow);
// 게시글마다 대기 중인 신고 수(신고 탭 목록에서 셉니다)
const repCount=()=>{const R=PG.content.tabs[1]._r;if(!R){ensure(view(PG.content,{...st('content'),tab:'rp'}));return null}const m={};R.forEach(r=>{if(r.tt==='post'&&r.st==='pending')m[r.tid]=(m[r.tid]||0)+1});return m};
const postRow=p=>({id:String(p.id),title:p.title||'(제목 없음)',author:p.author_nickname,type:p.post_type,st:p.status,views:p.views||0,likes:p.likes||0,cmts:p.comment_count||0,at:D(p.created_at)});
async function hidePost(p,done){if(p.st==='deleted')return;try{const r=await api(`/admin/posts/${p.id}/hide`,{method:'PATCH'});p.st=r.status||(p.st==='hidden'?'active':'hidden');touch(p);done();toast(p.st==='hidden'?'게시글을 숨겼습니다':'숨김을 풀었습니다',{undo:async()=>{const r2=await api(`/admin/posts/${p.id}/hide`,{method:'PATCH'});p.st=r2.status;touch(p);done()}})}catch(e){fail(e,'게시글')}}
async function setRep(r,status,hide){const was=r.st;try{await api(`/admin/reports/${r.id}`,{method:'PATCH',body:{status,hide_content:!!hide}});r.st=status;touch(r);refreshList();stale('todo','stats');chrome();
 toast(hide?'숨기고 처리했습니다':status==='resolved'?'처리함으로 바꿨습니다':'기각했습니다',{undo:async()=>{await api(`/admin/reports/${r.id}`,{method:'PATCH',body:{status:was}});if(hide)await api(`/admin/posts/${r.tid}/hide`,{method:'PATCH'});r.st=was;touch(r);refreshList();stale('todo')}})}catch(e){fail(e,'신고')}}
PG.content={t:'게시글·신고',ic:'file',sub:'커뮤니티 게시글을 숨기거나 풀고, 들어온 신고를 처리합니다',badge:()=>{gTodo();return todoN('content')},bt:'bad',auto:'1분마다 자동 갱신',autoMs:60000,
 tabs:[
  {k:'po',l:'게시글',unit:'개',
   remote:{size:20,key:S=>JSON.stringify(S.f),fetch:async(S,c)=>{const r=await api(`/admin/posts${qs({page:c,status:S.f.st||null,search:S.q||null})}`);return{rows:(r.items||[]).map(postRow),total:r.total||0}}},
   search:{ph:'제목 검색',keys:['title']},
   filters:[{k:'st',l:'상태 전체',o:Object.keys(PST).map(k=>[k,PST[k][0]])}],
   cols:[{k:'title',l:'제목',t:'two',sub:r=>`${esc(nick(r.author))} · ${esc(pty(r.type)[0])}`},{k:'st',l:'상태',w:'88px',t:'h',st:1,h:r=>pill(...pst(r.st))},{k:'reports',l:'신고',w:'70px',t:'h',al:'c',h:r=>{const m=repCount(),c=m&&m[r.id];return c?pill(c,'bad',0):'<span class="mut">—</span>'}},{k:'views',l:'조회',w:'80px',t:'num',al:'r',pri:2},{k:'likes',l:'좋아요',w:'78px',t:'num',al:'r',pri:3},{k:'cmts',l:'댓글',w:'70px',t:'num',al:'r',pri:3},{k:'at',l:'작성',w:'110px',t:'date',pri:2}],
   dim:r=>r.st!=='active',
   rowAct:r=>[{k:'o',l:'원문 보기',ic:'ext',run:p=>window.open('/community/'+p.id,'_blank','noopener')},r.st==='deleted'?null:{k:'h',l:r.st==='hidden'?'숨김 풀기':'숨기기',ic:r.st==='hidden'?'eye':'eyeoff',danger:r.st!=='hidden',run:p=>hidePost(p,fitList)}],
   drawer:p=>{const reps=(PG.content.tabs[1]._r||[]).filter(r=>r.tt==='post'&&r.tid===p.id);return{id:p.id,row:p,kind:'게시글',title:esc(p.title),pills:pill(...pst(p.st))+pill(pty(p.type)[0],pty(p.type)[1],0)+(reps.filter(r=>r.st==='pending').length?pill('신고 '+reps.filter(r=>r.st==='pending').length,'bad',0):''),body:`<section>${kv([['작성자',esc(nick(p.author))],['작성',full(p.at)],['조회',n(p.views)],['좋아요',n(p.likes)],['댓글',n(p.cmts)],['ID',`<code>${esc(p.id)}</code>`]])}</section>${reps.length?`<section><h3>이 글의 신고</h3>${reps.map(r=>`<div class="lr"><div class="two"><b>${esc(r.reason)}</b><small>${esc(nick(r.reporter))} · ${dt(r.at)}</small></div>${pill(...rst(r.st))}</div>`).join('')}</section>`:''}`,foot:`<a class="bt" href="/community/${esc(p.id)}" target="_blank" rel="noopener">${ic('ext')}<span>원문 보기</span></a><span class="sp"></span>${p.st==='deleted'?'':`<button class="bt ${p.st==='hidden'?'pri':'danger'}" data-act="phide">${ic(p.st==='hidden'?'eye':'eyeoff')}<span>${p.st==='hidden'?'숨김 풀기':'숨기기'}</span></button>`}`,act:{phide(r){hidePost(r,()=>{fitList();redrawer(r.id,()=>view(PG.content,st('content')).drawer(r))})}}}}},
  {k:'rp',l:'신고',n:()=>todoN('content'),unit:'건',load:loadReports,
   note:{t:'‘처리함’은 신고 상태만 바꿉니다. 글을 내리려면 ‘숨기고 처리’를 누르세요. 댓글 신고는 댓글 화면에서 숨깁니다.'},
   filters:[{k:'st',l:'상태',chips:1,o:[['pending','대기'],['resolved','처리함'],['dismissed','기각함']]},{k:'tt',l:'대상 전체',o:Object.keys(RTT).map(k=>[k,RTT[k]])}],
   card:r=>`<div class="card" data-id="${esc(r.id)}"><div class="ch"><span class="tg">${esc(RTT[r.tt]||r.tt)} #${esc(r.tid.slice(0,8))}</span><span class="ttl">${esc(r.reason||'사유 없음')}</span>${pill(...rst(r.st))}</div><p class="meta">${r.tt==='post'?'게시글 내용은 원문에서 봅니다':r.tt==='comment'?'댓글 내용은 댓글 화면에서 봅니다':'회원 신고: 회원 화면에서 확인합니다'}</p><div class="meta">${esc(nick(r.reporter))} 신고 · ${dt(r.at)}</div>${r.st==='pending'?`<div class="acts">${r.tt==='post'?`<button class="bt sm danger" data-act="rhide">${ic('eyeoff')}<span>숨기고 처리</span></button>`:''}<button class="bt sm" data-act="rok">${ic('ok')}<span>처리함</span></button><button class="bt sm ghost" data-act="rno">기각</button>${r.tt==='post'?`<a class="bt sm ghost" href="/community/${esc(r.tid)}" target="_blank" rel="noopener">${ic('ext')}<span>원문</span></a>`:`<a class="bt sm ghost" href="${U(r.tt==='comment'?'comments':'users')}">${r.tt==='comment'?'댓글 화면':'회원 화면'}</a>`}</div>`:''}</div>`,
   drawer:r=>({id:r.id,kind:'신고',title:esc(r.reason||'사유 없음'),pills:pill(...rst(r.st)),body:`<section>${kv([['대상',`${esc(RTT[r.tt]||r.tt)} <code>${esc(r.tid)}</code>`],['신고한 사람',esc(nick(r.reporter))],['시각',full(r.at)]])}</section>`}),
   act:{rok(r){setRep(r,'resolved')},rno(r){setRep(r,'dismissed')},rhide(r){ask({t:'글을 숨기고 신고를 처리할까요?',b:'이 글이 커뮤니티에서 내려갑니다. 같은 글의 다른 신고는 그대로 남습니다.',ok:'숨기고 처리',danger:true,then:()=>setRep(r,'resolved',true)})}}}],
 demoConfirm(){const S=st('content');if(S.tab!=='rp'){S.tab='rp';render()}const r=(PG.content.tabs[1]._r||[]).find(x=>x.st==='pending'&&x.tt==='post');if(!r)return false;PG.content.tabs[1].act.rhide(r)}};

/* ── 댓글 ── */
const cmtRow=c=>({id:String(c.id),author:c.author_nickname,content:c.content||'',st:c.status,hidden:c.status==='hidden',postId:c.post_id,postTitle:c.post_title||'',likes:c.like_count||0,at:D(c.created_at)});
async function hideCmt(c,done,quiet){if(c.st==='deleted')return;try{const r=await api(`/admin/comments/${c.id}/hide`,{method:'PATCH'});c.st=r.status||(c.hidden?'active':'hidden');c.hidden=c.st==='hidden';touch(c);done();if(!quiet)toast(c.hidden?'댓글을 숨겼습니다':'숨김을 풀었습니다',{undo:async()=>{const r2=await api(`/admin/comments/${c.id}/hide`,{method:'PATCH'});c.st=r2.status;c.hidden=c.st==='hidden';touch(c);done()}})}catch(e){fail(e,'댓글')}}
PG.comments={t:'댓글',ic:'chat',sub:'부적절한 댓글을 숨기거나 숨김을 풉니다',auto:'1분마다 자동 갱신',autoMs:60000,unit:'개',
 remote:{size:20,key:S=>JSON.stringify(S.f),fetch:async(S,c)=>{const h=S.f.hidden;const r=await api(`/admin/comments${qs({page:c,status:h==='1'?'hidden':h==='0'?'active':null})}`);return{rows:(r.items||[]).map(cmtRow),total:r.total||0}}},
 filters:[{k:'hidden',l:'상태',chips:1,o:[['0','공개'],['1','숨김']]}],
 cols:[{k:'author',l:'작성자'},{k:'content',l:'내용'}],
 bulk:[{k:'h',l:'숨기기',ic:'eyeoff',run:async rows=>{const on=rows.filter(r=>!r.hidden&&r.st!=='deleted');let ok=0;for(const r of on){try{await hideCmt(r,()=>{},true);ok++}catch(e){}}st('comments').sel.clear();refreshList();toast(`${ok}개를 숨겼습니다`)}}],
 card:(c,S)=>`<div class="card${S.sel.has(c.id)?' sel':''}" data-id="${esc(c.id)}"${c.st!=='active'?' data-dim':''}><div class="ch"><input type="checkbox" data-act="sel" aria-label="고르기"${S.sel.has(c.id)?' checked':''}><span class="ttl">${esc(nick(c.author))}</span>${c.hidden?pill('숨김','warn'):c.st==='deleted'?pill('삭제됨','bad'):''}${c.st==='deleted'?'':`<button class="ib sm" data-act="chide" aria-label="${c.hidden?'숨김 풀기':'숨기기'}" title="${c.hidden?'숨김 풀기':'숨기기'}">${ic(c.hidden?'eye':'eyeoff')}</button>`}</div><p>${esc(c.content)}</p><div class="meta">게시글 ‘${esc(c.postTitle||'제목 없음')}’ · ${dt(c.at)}</div></div>`,
 drawer:c=>({id:c.id,row:c,kind:'댓글',title:esc(nick(c.author)),pills:c.hidden?pill('숨김','warn'):c.st==='deleted'?pill('삭제됨','bad'):pill('공개','ok'),body:`<section><p>${esc(c.content)}</p></section><section>${kv([['게시글',esc(c.postTitle||'—')],['좋아요',n(c.likes)],['작성',full(c.at)]])}</section>`,foot:`${c.postId?`<a class="bt" href="/community/${esc(c.postId)}" target="_blank" rel="noopener">${ic('ext')}<span>게시글 보기</span></a>`:''}<span class="sp"></span>${c.st==='deleted'?'':`<button class="bt ${c.hidden?'pri':'danger'}" data-act="dchide">${ic(c.hidden?'eye':'eyeoff')}<span>${c.hidden?'숨김 풀기':'숨기기'}</span></button>`}`,act:{dchide(r){hideCmt(r,()=>{fitList();redrawer(r.id,()=>PG.comments.drawer(r))})}}}),
 act:{chide(c){c&&hideCmt(c,fitList)}}};

/* ── 피드백 ── */
PG.feedbacks={t:'피드백',ic:'inbox',sub:'회원이 앱에서 보낸 의견입니다. 읽기 전용입니다',badge:()=>{gTodo();return todoN('feedbacks')},bt:'mu',auto:'자동 갱신 없음',unit:'건',
 remote:{size:20,key:()=>'',fetch:async(S,c)=>{const r=await api(`/admin/feedbacks${qs({page:c,search:S.q||null})}`);return{rows:(r.items||[]).map(f=>({id:f.id,nick:nick(f.user_nickname),msg:f.message||'',at:D(f.created_at)})),total:r.total||0}}},
 search:{ph:'내용 검색',keys:['msg']},
 cols:[{k:'nick',l:'보낸 사람'},{k:'msg',l:'내용'}],
 card:f=>`<div class="card" data-id="${esc(f.id)}"><div class="ch"><span class="ttl">${esc(f.nick)}</span><span class="meta">${dt(f.at)}</span></div><p>${esc(f.msg)}</p></div>`,
 drawer:f=>({id:f.id,row:f,kind:'피드백',title:esc(f.nick),body:`<section><p>${esc(f.msg)}</p></section><section>${kv([['보낸 때',full(f.at)]])}</section>`,foot:f.nick&&f.nick!=='익명'&&!f.nick.includes('@')?`<button class="bt" data-act="fbu">${ic('users')}<span>회원 찾기</span></button>`:'',act:{fbu(x){closeDrw();const S=st('users');S.q=x.nick;S.tab='act';S.page=0;go('users')}}})};

/* ── 독자 검증 ── */
const VST={pending:['검토 대기','warn'],accepted:['받아들임','ok'],rejected:['거절함','mu']};
const VERR={submission_not_found:'이 제출을 찾지 못했습니다. 이미 지워졌을 수 있습니다.',already_reviewed:'다른 관리자가 먼저 처리했습니다. 목록을 새로 불러옵니다.',change_log_only_for_accepted_mistake:'정정 기록 번호는 오류 신고를 받아들일 때만 넣을 수 있습니다.',change_log_mismatch:'그 정정 기록은 이 이슈의 것이 아닙니다. 번호를 확인해 주세요.',outlet_already_accepted:'같은 매체의 링크가 이 이슈에 이미 받아들여져 있습니다.',reviewer_only:'운영자 또는 관리자만 검토할 수 있습니다.'};
const verRow=v=>({id:v.id,kind:v.kind,mt:v.mistake_type,cc:v.country_code,nick:v.submitter_nickname,at:D(v.created_at),clId:v.cluster_id,clt:v.cluster_title||'',url:v.url,dom:v.domain||(v.url?String(v.url).replace(/^https?:\/\/(www\.)?/,'').split('/')[0]:''),note:v.note||'',pend:v.pending_on_cluster||1,st:v.status,rv:v.reviewed_at?{at:D(v.reviewed_at),note:v.review_note||'',log:v.change_log_id}:null});
const loadVer=st2=>async()=>{let out=[],off=0;for(;;){const r=await api(`/verification/review${qs({status:st2,limit:200,offset:off})}`);const it=r.items||[];out=out.concat(it.map(verRow));if(it.length<200||out.length>=2000)break;off+=200}return out};
function review(v,ok){
 ask({t:ok?'받아들일까요?':'거절할까요?',b:ok?(v.kind==='source'?'받아들인 기사 링크는 그 이슈 출처 목록에 ‘독자 추가’로 붙습니다.':'정정 기록 번호를 넣으면 보낸 사람 기여 목록에 그 정정이 함께 보입니다.'):'보낸 사람 기여 목록에 거절로 남습니다.',extra:`<label class="fld" style="margin-bottom:10px"><span>보낸 사람에게 보일 한 줄 (적지 않아도 됨, 영어 권장)</span><input id="rvN" maxlength="300" placeholder="Thanks, …"></label>${ok&&v.kind==='mistake'?`<label class="fld"><span>고친 정정 기록 번호 (적지 않아도 됨)</span><input id="rvL" inputmode="numeric" placeholder="예: 412"><em id="rvE"></em></label>`:''}`,ok:ok?'받아들이기':'거절하기',danger:!ok,
  read:()=>{const x={note:$('#rvN').value.trim(),log:$('#rvL')?$('#rvL').value.trim():''};if(x.log&&!/^\d+$/.test(x.log))return{__err:'정정 기록 번호는 숫자로 넣어 주세요'};return x},
  then:async(r,x)=>{try{await api(`/verification/review/${v.id}`,{method:'PATCH',body:{status:ok?'accepted':'rejected',review_note:x.note||null,change_log_id:x.log?+x.log:null}});reload('verification');stale('todo');chrome();refreshList();toast(ok?'받아들였습니다':'거절했습니다')}
   catch(e){const code=typeof e.detail==='string'?e.detail:e.detail&&e.detail.code;if(code&&VERR[code]){toast(esc(VERR[code]),{tone:'bad'});if(code==='already_reviewed'){reload('verification');refreshList()}}else fail(e,'제출')}}});
}
const VERND={t:'서버에 검토 기능이 아직 배포되지 않았습니다',b:'독자 검증 서버 변경(0068 마이그레이션)이 배포되면 여기에 목록이 나옵니다.'};
PG.verification={t:'독자 검증',ic:'check',sub:'독자가 보낸 기사 링크와 오류 신고를 검토합니다. 받아들인 링크만 출처 목록에 ‘독자 추가’로 붙습니다',badge:()=>{gTodo();return todoN('verification')},auto:'자동 갱신 없음',notDeployed:VERND,
 tabs:[{k:'pending',l:'검토 대기',n:()=>todoN('verification'),load:loadVer('pending')},{k:'accepted',l:'받아들임',load:loadVer('accepted')},{k:'rejected',l:'거절함',load:loadVer('rejected')}],
 unit:'건',empty:'검토할 항목이 없습니다',emptyIc:'check',
 filters:[{k:'kind',l:'종류',chips:1,o:[['source','출처 추가'],['mistake','오류 신고']]}],
 cols:[{k:'clt',l:'이슈'},{k:'note',l:'적은 말'}],
 card:v=>`<div class="card rv" data-id="${esc(v.id)}"><div class="ch"><span class="tg">${v.kind==='source'?'출처 추가':'오류 신고'}</span>${v.mt?`<span class="tg">${esc(MISTAKE[v.mt]||v.mt)}</span>`:''}${cc(v.cc)}<span class="ttl"></span>${v.pend>1&&v.st==='pending'?`<span class="flag" title="같은 이슈에 들어온 대기 제보 수">대기 ${v.pend}건</span>`:''}</div><div class="meta">${v.clId?`<a class="lk" href="/issues/${esc(v.clId)}" target="_blank" rel="noopener">${esc(v.clt||'이슈 열기')}</a>`:`묶음이 지워졌습니다${v.clt?` (${esc(v.clt)})`:''}`}</div>${v.url?`<a class="src" href="${esc(v.url)}" target="_blank" rel="noopener nofollow">${ic('ext')}<span><b>${esc(v.dom)}</b> ${esc(String(v.url).replace(/^https?:\/\/(www\.)?[^/]+/,''))}</span></a>`:''}${v.note?`<p>${esc(v.note)}</p>`:''}<div class="meta">${esc(nick(v.nick)||'알 수 없음')} · ${dt(v.at)}${v.rv?` · 처리 ${dt(v.rv.at)}${v.rv.log?' · 정정 기록 #'+esc(v.rv.log):''}`:''}</div>${v.st==='pending'?`<div class="acts"><button class="bt sm pri" data-act="vok">${ic('ok')}<span>받아들이기</span></button><button class="bt sm ghost" data-act="vno">거절하기</button></div>`:v.rv&&v.rv.note?`<div class="meta">남긴 한 줄: ${esc(v.rv.note)}</div>`:''}</div>`,
 drawer:v=>({id:v.id,row:v,kind:v.kind==='source'?'출처 추가':'오류 신고',title:esc(v.clt||'(지워진 이슈)'),pills:pill(...(VST[v.st]||[v.st,'mu']))+(v.mt?pill(MISTAKE[v.mt]||v.mt,'info',0):''),body:`<section>${kv([['보낸 사람',esc(nick(v.nick))],['보낸 때',full(v.at)],['나라',ccn(v.cc)],v.url?['링크',`<span class="mono">${esc(v.url)}</span>`]:null,['적은 말',esc(v.note)||'—']])}</section>${v.rv?`<section><h3>처리</h3>${kv([['때',full(v.rv.at)],['남긴 한 줄',esc(v.rv.note)||'—'],['정정 기록',v.rv.log?'#'+esc(v.rv.log):'—']])}</section>`:''}`,foot:v.st==='pending'?`<button class="bt pri" data-act="vok">${ic('ok')}<span>받아들이기</span></button><button class="bt ghost" data-act="vno">거절하기</button>`:'',act:{vok(x){closeDrw();review(x,true)},vno(x){closeDrw();review(x,false)}}}),
 act:{vok(v){v&&review(v,true)},vno(v){v&&review(v,false)}},
 demoConfirm(){const v=(view(PG.verification,st('verification'))._tab._r||[])[0];if(!v)return false;review(v,true)}};

/* ════════ 화면: 분석·운영·시스템 ════════ */
// 비율 변화: 앞 값 대비 10% 넘게 줄면 빨강, 조금 줄면 주황, 늘면 초록
function chg(a,b,unit){if(a==null||b==null||!b)return'—';const d=(a-b)/b*100,c=d>=0?'up':d<=-10?'dn':'warnc';const v=unit==='p'?`${Math.abs(a-b).toFixed(1)}%p`:`${Math.abs(d).toFixed(1)}%`;return `<span class="${c}">${d>=0?'▲':'▼'} ${v}</span>`}
// 퍼널 막대: 첫 단계와 마지막 단계가 수백 배 차이 나도 보이게 제곱근 비율로 그립니다
const funnel=rows=>{const mx=Math.max(1,rows[0][1]||0);return `<div class="fn">${rows.map(([l,v],i)=>{const pv=i?rows[i-1][1]:null;return `<div class="fr${i===rows.length-1?' last':''}"><span>${esc(l)}</span><div class="tr"><i style="width:${Math.max(3,Math.sqrt((v||0)/mx)*100)}%"></i><b>${n(v)}</b></div><em>${i?(pv?pc(v/pv*100):'—'):'100%'}</em></div>`}).join('')}</div>`};
const skel=k=>`<div class="skel" aria-label="불러오는 중">${'<i></i>'.repeat(k||4)}</div>`;
const today0=()=>{const d=new Date();d.setHours(0,0,0,0);return d};
const isMail=s=>/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s);

/* ── KPI ── */
const KPIL=[['a1_onboarding_rate','온보딩 완료율',r=>[r.onboarding_complete,r.auth_success],'로그인'],['paywall_conversion_rate','결제 화면 전환율',r=>[r.paywall_purchase,r.paywall_shown],'결제 화면'],['trial_to_paid_rate','체험 → 유료',r=>[r.trial_converted,r.trial_started],'체험'],['d7_retention_rate','D7 유지',r=>[r.d7_retained,r.d7_cohort],'7일 전 가입']];
const wkLabel=s=>{const d=D(s);return d?`${p2(d.getMonth()+1)}.${p2(d.getDate())}`:'—'};
PG.kpi={t:'KPI',ic:'chart',sub:'온보딩·결제 화면 전환·체험→유료·7일 유지를 기간별로 봅니다',auto:'열 때 서버가 계산',needs:['kpi7','kpi14','kpi30','kpisnap'],
 actions:[{act:'snap',l:'지난주 스냅샷',ic:'plus',c:'sm'}],
 render(pb){
  noLeaves();const S=st('kpi'),d=S.ui.days||7,w=pb.clientWidth,mode=PG.kpi._fm||(w<600?'ph':w<960?'mid':'wide');PG.kpi._fm=null;
  pb.className='pb';
  const R=()=>{if(CUR==='kpi')render()};
  const K=need('kpi'+d,()=>api(`/admin/kpi?days=${d}`),R,300000),SN=need('kpisnap',()=>api('/admin/kpi/snapshots?weeks=8'),R,300000);
  const eK=needErr('kpi'+d),eS=needErr('kpisnap'),raw=(K&&K.raw)||{};
  const cards=KPIL.map(([k,l,f,base])=>{const[a,b]=f(raw);return K?{l,v:pc(K[k]),sub:`${n(a)} / ${n(b)}`,title:`${base} 기준`}:{l,v:null}});
  const fun=[['로그인',raw.auth_success],['온보딩 완료',raw.onboarding_complete],['결제 화면 봄',raw.paywall_shown],['결제 완료',raw.paywall_purchase]];
  const sn=Array.isArray(SN)?[...SN].reverse():[],kv2=(s,k)=>s&&s.kpi?s.kpi[k]:null,last=sn[sn.length-1];
  const alerts=last&&Array.isArray(last.alerts)?last.alerts:[];
  const er=e=>`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`;
  pb.innerHTML=`<div class="tool"><div class="seg" role="tablist" aria-label="기간">${[7,14,30].map(x=>`<button role="tab" aria-selected="${x===d}" data-act="kd" data-d="${x}">${x}일</button>`).join('')}</div><span class="sp"></span><span class="hint">최근 ${d}일 · 한국 시간</span></div>
  <div class="kg ${mode}" id="kg"><div class="stats">${cards.map(c=>statTile(c.v==null?{...c,v:'—'}:c)).join('')}</div>
  <section class="pnl"><header><h2>전환 단계</h2><small>${d}일 · 단계마다 앞 단계 대비</small></header><div class="in">${eK?er(eK):K?funnel(fun)+`<p class="why" style="margin-top:12px">${ic('info')} 막대 길이는 제곱근 비율입니다. 결제 화면은 본 횟수로 세서 앞 단계보다 많을 수 있습니다.</p>`:skel(4)}</div></section>
  <section class="pnl"><header><h2>주별 스냅샷</h2><small>월~일 · 최근 8주</small></header><div class="in">${eS?er(eS):!SN?skel(5):!sn.length?`<p class="why">${ic('info')} 아직 저장된 스냅샷이 없습니다. 매주 월요일 00:05(한국 시간)에 지난주 것을 자동으로 만듭니다.</p>`:`<table class="mt2"><thead><tr><th>주</th><th>온보딩</th><th class="q2">결제 전환</th><th>체험→유료</th><th class="q2">D7 유지</th><th title="10% 넘게 줄면 빨강, 조금 줄면 주황, 늘면 초록">D7 변화</th></tr></thead><tbody>${sn.map((s,i)=>`<tr class="${i===sn.length-1?'now':''}"><td>${wkLabel(s.week_start)}${i===sn.length-1?'<small class="nw">지난주</small>':''}</td><td>${pc(kv2(s,'a1_onboarding_rate'))}</td><td class="q2">${pc(kv2(s,'paywall_conversion_rate'))}</td><td>${pc(kv2(s,'trial_to_paid_rate'))}</td><td class="q2">${pc(kv2(s,'d7_retention_rate'))}</td><td>${i?chg(kv2(s,'d7_retention_rate'),kv2(sn[i-1],'d7_retention_rate'),'p'):'—'}</td></tr>`).join('')}</tbody></table>${alerts.length?`<div class="note bad" style="margin-top:10px">${ic('alert')}<span>지난주에 30% 넘게 떨어진 지표: ${alerts.map(a=>esc((KPIL.find(k=>k[0]===a.kpi)||[0,a.kpi])[1])).join(', ')}</span></div>`:''}`}</div></section>
  </div>${mode==='ph'||mode==='wp'?'<div class="pg" id="pgr"></div>':''}`;
  if(mode==='wp'){if(!wideLeaves($('#kg'),[[0,1],[2]],['요약 · 전환 단계','주별 스냅샷'])){PG.kpi._fm='ph';PG.kpi.render(pb)}}
  else if(mode==='ph'){pb.querySelectorAll('.q2').forEach(e=>e.style.display='none');S.leafName=k=>['요약','전환 단계','주별 스냅샷'][S.leaves[k][0]]||'';leafify($('#kg'))}
  else if(mode==='mid'&&overH(pb)){PG.kpi._fm=w>=720?'wp':'ph';PG.kpi.render(pb)}
  else if(mode==='wide'&&overH(pb)){PG.kpi._fm='wp';PG.kpi.render(pb)}
 },
 act:{kd(r,a){st('kpi').ui.days=+a.dataset.d;render()},
  snap(){ask({t:'지난주 스냅샷을 만들까요?',b:'지난주(월~일, 한국 시간) 숫자를 지금 값으로 저장합니다. 이미 있으면 새로 만들지 않습니다. 매주 월요일 00:05에 자동으로도 만듭니다.',ok:'만들기',then:async()=>{try{const r=await api('/admin/kpi/snapshots/generate',{method:'POST'});stale('kpisnap');if(CUR==='kpi')render();toast(`${esc(wkLabel(r.week_start))} 주 스냅샷을 저장했습니다`)}catch(e){if(e.status===409)toast('지난주 스냅샷이 이미 있습니다',{tone:'bad'});else fail(e,'스냅샷')}}})}},
 demoConfirm(){PG.kpi.act.snap()}};

const wkShort=w=>{const m=String(w||'').match(/\d{4}-(\d\d)-(\d\d)\s*~\s*\d{4}-(\d\d)-(\d\d)/);return m?`${m[1]}.${m[2]}~${m[3]}.${m[4]}`:String(w||'')};
/* ── 영업 문의 ── */
const BST={new:['새 문의','warn'],replied:['답장함','info'],trial:['체험 중','vio'],won:['계약','ok'],lost:['안 됨','mu']};
const bst=s=>BST[s]||[s||'—','mu'];
const INTK={place_alerts:'장소 알림',team_alerts:'팀 알림',csv:'CSV 내보내기',api:'API',sector_analysis:'업종 분석',checkin_broadcast:'안부 확인 알림'};
const bizRow=b=>({id:b.id,org:b.company||b.name||'(회사 이름 없음)',role:b.role||'',seats:b.team_size,msg:b.use_case||'',ints:b.interests||[],cc:b.country,lang:b.lang,src:b.source,name:b.name||'',email:b.email,st:b.status||'new',note:b.admin_note||'',uid:b.user_id,at:D(b.created_at)});
const bizMeta=b=>[b.seats?`${esc(b.seats)}명`:'',b.role?esc(b.role):'',b.name?esc(b.name):'',b.cc?cc(b.cc):''].filter(Boolean).join(' · ');
const bizCnt=()=>{const R=PG.business.tabs[0]._r;if(!R)return null;const m={};R.forEach(b=>m[b.st]=(m[b.st]||0)+1);return m};
async function bizPatch(b,body,msg,undo){try{await api(`/admin/business/inquiries/${b.id}`,{method:'PATCH',body});Object.assign(b,body.status?{st:body.status}:{},body.admin_note!=null?{note:body.admin_note}:{});touch(b);stale('todo','bizfun');chrome();refreshList();redrawer(b.id,()=>PG.business.tabs[0].drawer(b));toast(msg,undo?{undo}:{})}catch(e){fail(e,'문의');refreshList()}}
function bizNote(b){ask({t:`${esc(b.org)} 메모`,extra:`<label class="fld"><span>관리자만 봅니다</span><textarea id="bN" rows="4" maxlength="4000">${esc(b.note)}</textarea></label>`,ok:'저장',read:()=>$('#bN').value.trim(),then:(v,x)=>{const was=b.note;bizPatch(b,{admin_note:x},'메모를 저장했습니다',()=>bizPatch(b,{admin_note:was},'메모를 되돌렸습니다'))}})}
PG.business={t:'영업 문의',ic:'brief',sub:'Business 요금제 문의와 결제 화면 전환을 봅니다',badge:()=>{gTodo();return todoN('business')},bt:'warn',auto:'자동 갱신 없음',needs:['bizfun','payfun'],
 tabs:[
  {k:'inq',l:'문의',n:()=>todoN('business'),unit:'건',load:async()=>{const r=await api('/admin/business/inquiries?limit=500');return(r.items||[]).map(bizRow)},
   note:{t:()=>{const f=need('bizfun',()=>api('/admin/business/funnel?days=56'),refreshList,300000);if(!f)return '팀 좌석 기능을 만들 기준: 8주 안에 문의 5건 또는 계약 1건.';return `팀 좌석 기능을 만들 기준: 8주 안에 문의 5건 또는 계약 1건. 지금 8주 문의 ${n(f.inquiries)}건, 계약 ${n(f.won)}건${f.team_seats_trigger_met?'으로 기준을 넘었습니다.':'입니다.'}`}},
   filters:[{k:'st',l:'상태',chips:1,o:()=>{const m=bizCnt()||{};return Object.keys(BST).map(k=>[k,`${BST[k][0]}${m[k]!=null?' '+m[k]:''}`])}}],
   search:{ph:'회사·이름·내용 검색',keys:['org','name','msg']},
   empty:'아직 들어온 문의가 없습니다',
   card:b=>`<div class="card" data-id="${esc(b.id)}"><div class="ch"><span class="ttl">${esc(b.org)}</span>${pill(...bst(b.st))}</div><div class="meta">${bizMeta(b)}${bizMeta(b)?' · ':''}${mailx(b.email,'business_inquiry',b.id)}</div><p>${esc(short(b.msg,240))}</p>${b.note?`<div class="meta">메모: ${esc(short(b.note,120))}</div>`:''}<div class="acts"><span class="fs"><select data-chg="bst" aria-label="상태">${Object.keys(BST).map(k=>`<option value="${k}"${k===b.st?' selected':''}>${BST[k][0]}</option>`).join('')}</select>${ic('down')}</span><button class="bt sm ghost" data-act="bnote">${ic('edit')}<span>메모</span></button><span class="meta" style="margin-left:auto">${dt(b.at)}</span></div></div>`,
   drawer:b=>({id:b.id,row:b,kind:'영업 문의',title:esc(b.org),pills:pill(...bst(b.st)),body:`<section><p>${esc(b.msg)}</p></section><section>${kv([['담당자',esc(b.name)||'—'],['이메일',mailx(b.email,'business_inquiry',b.id)],['역할',esc(b.role)||'—'],['팀 크기',b.seats?esc(b.seats)+'명':'—'],['관심 기능',b.ints.length?b.ints.map(x=>esc(INTK[x]||x)).join(', '):'—'],['나라',b.cc?ccn(b.cc):'—'],['들어온 곳',esc(b.src)||'—'],['받은 때',full(b.at)],['메모',esc(b.note)||'—']])}</section>`,foot:`${b.uid?`<button class="bt ghost" data-act="bu">${ic('users')}<span>회원 보기</span></button>`:''}<span class="sp"></span><button class="bt" data-act="bnote">${ic('edit')}<span>메모 쓰기</span></button>`,act:{bnote(r){bizNote(r)},bu(r){openUser(r.uid)}}}),
   act:{bnote(b){b&&bizNote(b)}},
   chg:{bst(b,a){if(!b)return;const was=b.st,to=a.value;bizPatch(b,{status:to},`‘${BST[to][0]}’로 바꿨습니다`,()=>bizPatch(b,{status:was},'상태를 되돌렸습니다'))}}},
  {k:'fun',l:'전환',render(pb,P,S){
    noLeaves();const w=pb.clientWidth,ph=w<640;pb.className='pb';const R=()=>{if(CUR==='business')render()};
    const bf=need('bizfun',()=>api('/admin/business/funnel?days=56'),R,300000),pf=need('payfun',()=>api('/admin/paywall/funnel?days=30'),R,300000);
    const steps=(f,L)=>(f&&f.steps||[]).map(s=>[L[s.action]||s.action,s.sessions]);
    const F=(t,sub,f,e,L,extra)=>`<section class="pnl"><header><h2>${t}</h2><small>${sub}</small></header><div class="in">${e?`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:f?funnel(steps(f,L).concat(extra?extra(f):[])):skel(4)}</div></section>`;
    pb.innerHTML=`<div class="tool">${segHtml(P,S)}<span class="sp"></span><span class="hint">세션 수 · 같은 사람은 한 번</span></div><div class="fx2${ph?' ph':''}" id="fx2">${F('Business 문의','최근 8주 · 요금제 화면에서 계약까지',bf,needErr('bizfun'),{business_click:'업무용 단추 누름',business_view:'업무용 페이지 봄',inquiry:'문의 보냄'},f=>[['계약',f.won]])}${F('결제 화면','최근 30일 · 앱·웹 결제 화면에서 완료까지',pf,needErr('payfun'),{shown:'결제 화면 봄',click:'플랜 누름',login_required:'로그인 필요',resume:'로그인 뒤 돌아옴',checkout_open:'결제 창 열림',purchase:'결제 완료'})}</div>${ph?'<div class="pg" id="pgr"></div>':''}`;
    if(ph){S.leafName=k=>['Business 문의','결제 화면'][k];leafify($('#fx2'))}
   }}],
 demoConfirm(){const b=(PG.business.tabs[0]._r||[])[0];if(!b)return false;bizNote(b)}};

/* ── 파트너 ── */
const PST2={prospect:['후보','mu'],contacted:['연락함','info'],negotiating:['논의 중','vio'],active:['진행 중','ok'],churned:['이탈','warn'],rejected:['거절','mu']};
const pst2=s=>PST2[s]||[s||'—','mu'];
const PSEG={media:'언론',ngo:'NGO',gov:'정부',corp:'기업',edu:'교육',other:'기타'};
const partRow=p=>({id:p.id,name:p.name||'',seg:p.company_type||'other',ch:p.channel||'',segm:p.segment||'',st:p.status||'prospect',who:p.contact_name||'',email:p.contact_email||'',phone:p.contact_phone||'',url:p.url||'',fu:D(p.next_follow_up),memo:p.notes||'',at:D(p.created_at),pub:D(p.last_published_at)});
const fuCell=r=>{if(!r.fu)return'<span class="mut">—</span>';const d=Math.round((r.fu-today0())/864e5);return `<span class="nm ${d<0?'dn':d===0?'warnc':''}">${d<0?`${-d}일 지남`:d===0?'오늘':ymd(r.fu)}</span>`};
const ymdISO=d=>d?`${d.getFullYear()}-${p2(d.getMonth()+1)}-${p2(d.getDate())}`:'';
const reP=()=>{reload('partners');if(CUR==='partners')refreshList()};
function partForm(p){const isNew=!p;p=p||{name:'',seg:'media',ch:'',segm:'',st:'prospect',who:'',email:'',phone:'',url:'',fu:null,memo:''};
 drawer({id:isNew?'':p.id,kind:isNew?'파트너 추가':'파트너 고치기',title:isNew?'새 파트너':esc(p.name),body:`<section style="display:grid;gap:10px"><label class="fld"><span>이름</span><input id="fN" value="${esc(p.name)}" placeholder="기관·채널 이름" maxlength="200"></label><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><label class="fld"><span>분류</span><select id="fS">${Object.entries(PSEG).map(([k,l])=>`<option value="${k}"${k===p.seg?' selected':''}>${l}</option>`).join('')}</select></label><label class="fld"><span>상태</span><select id="fT">${Object.keys(PST2).map(k=>`<option value="${k}"${k===p.st?' selected':''}>${PST2[k][0]}</option>`).join('')}</select></label><label class="fld"><span>경로</span><input id="fC" value="${esc(p.ch)}" list="fCl" placeholder="예: 메일, 소개"><datalist id="fCl"><option value="메일"><option value="X"><option value="LinkedIn"><option value="소개"></datalist></label><label class="fld"><span>다음 연락일</span><input id="fF" type="date" value="${ymdISO(p.fu)}"></label><label class="fld"><span>담당자</span><input id="fW" value="${esc(p.who)}" maxlength="120"></label><label class="fld"><span>지역·묶음</span><input id="fG" value="${esc(p.segm)}" placeholder="예: 동아시아" maxlength="120"></label></div><label class="fld"><span>연락 이메일</span><input id="fE" type="email" value="${esc(p.email)}" placeholder="name@example.com"><em id="fEe"></em></label><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><label class="fld"><span>전화</span><input id="fP" value="${esc(p.phone)}" inputmode="tel"></label><label class="fld"><span>웹사이트</span><input id="fU" value="${esc(p.url)}" placeholder="https://"></label></div><label class="fld"><span>메모</span><textarea id="fM" rows="3">${esc(p.memo)}</textarea></label></section>`,foot:`${isNew?'':`<button class="bt ghost danger-t" data-act="pdel">${ic('trash')}<span>지우기</span></button>`}<span class="sp"></span><button class="bt ghost" data-act="close">취소</button><button class="bt pri" data-act="psave">${ic('ok')}<span>${isNew?'추가':'저장'}</span></button>`,row:isNew?null:p,
  act:{async psave(r){const nm=$('#fN').value.trim(),em=$('#fE').value.trim(),url=$('#fU').value.trim();if(!nm){$('#fN').focus();toast('이름을 적어 주세요',{tone:'bad'});return}if(em&&!isMail(em)){$('#fEe').textContent='이메일 모양이 아닙니다';$('#fE').focus();return}if(url&&!/^https?:\/\//i.test(url)){toast('웹사이트는 https:// 로 시작하게 적어 주세요',{tone:'bad'});$('#fU').focus();return}
    const body={name:nm,company_type:$('#fS').value,status:$('#fT').value,channel:$('#fC').value.trim(),segment:$('#fG').value.trim(),contact_name:$('#fW').value.trim(),contact_email:em,contact_phone:$('#fP').value.trim(),url,notes:$('#fM').value.trim(),next_follow_up:$('#fF').value||''};
    const b=$('#drw [data-act=psave]');if(b)b.disabled=true;
    try{if(r)await api(`/admin/partners/${r.id}`,{method:'PATCH',body});else await api('/admin/partners',{method:'POST',body:{...body,next_follow_up:body.next_follow_up||null}});closeDrw();reP();toast(r?'저장했습니다':'파트너를 추가했습니다')}catch(e){if(b)b.disabled=false;fail(e,'파트너')}},
   pdel(r){partDel(r)}}})}
function partDel(p){ask({t:`${esc(p.name)}을(를) 지울까요?`,b:'메모와 연락 정보도 함께 지워지고 되돌릴 수 없습니다.',ok:'지우기',danger:true,then:async()=>{try{await api(`/admin/partners/${p.id}`,{method:'DELETE'});closeDrw();reP();toast('지웠습니다')}catch(e){fail(e,'파트너')}}})}
PG.partners={t:'파트너',ic:'hand',sub:'제휴 후보와 진행 상황, 다음 연락일을 관리합니다',auto:'자동 갱신 없음',
 actions:[{act:'padd',l:'파트너 추가',ic:'plus',c:'pri sm'}],
 load:async()=>(await all('/admin/partners',{limit:100,max:3000})).rows.map(partRow),unit:'곳',sort:{k:'fu',d:1},
 stats:()=>{const R=PG.partners._r;if(!R)return[{l:'전체'},{l:'진행 중'},{l:'연락일 지남'},{l:'이번 주 연락'}];const t=today0(),wk=new Date(t.getTime()+7*864e5);return[{l:'전체',v:n(R.length)},{l:'진행 중',v:n(R.filter(p=>p.st==='active').length),tone:'ok',f:['st','active']},{l:'연락일 지남',v:n(R.filter(p=>p.fu&&p.fu<t).length),tone:'bad',f:['due','over']},{l:'이번 주 연락',v:n(R.filter(p=>p.fu&&p.fu>=t&&p.fu<wk).length)}]},
 search:{ph:'이름·담당자 검색',keys:['name','who','memo']},
 filters:[{k:'st',l:'상태 전체',o:Object.keys(PST2).map(k=>[k,PST2[k][0]])},{k:'seg',l:'분류 전체',o:Object.entries(PSEG)},{k:'ch',l:'경로 전체',o:()=>[...new Set((PG.partners._r||[]).map(p=>p.ch).filter(Boolean))].sort().map(c=>[c,c])},{k:'due',hidden:1,test:x=>x.fu&&x.fu<today0()}],
 cols:[{k:'name',l:'이름',t:'two',s:1,sub:r=>[PSEG[r.seg]||esc(r.seg),esc(r.ch),esc(r.who||'담당 없음')].filter(Boolean).join(' · ')},{k:'st',l:'상태',w:'128px',t:'h',st:1,h:r=>`<span class="fs"><select data-chg="pst" aria-label="상태">${Object.keys(PST2).map(k=>`<option value="${k}"${k===r.st?' selected':''}>${PST2[k][0]}</option>`).join('')}${PST2[r.st]?'':`<option selected>${esc(r.st)}</option>`}</select>${ic('down')}</span>`},{k:'email',l:'연락',w:'200px',t:'h',pri:2,h:r=>r.email?mailx(r.email,'partner',r.id):'<span class="mut">—</span>'},{k:'fu',l:'다음 연락',w:'110px',t:'h',s:1,sv:r=>r.fu?r.fu.getTime():9e15,h:fuCell},{k:'memo',l:'메모',pri:3}],
 rowAct:r=>[{k:'e',l:'고치기',ic:'edit',run:p=>partForm(p)},r.url?{k:'u',l:'웹사이트 열기',ic:'ext',run:p=>window.open(p.url,'_blank','noopener')}:null,'-',{k:'d',l:'지우기',ic:'trash',danger:true,run:partDel}],
 drawer:p=>{setTimeout(()=>partForm(p));return null},demoDrawer(){const p=(PG.partners._r||[])[0];partForm(p||null)},demoConfirm(){const p=(PG.partners._r||[])[0];if(!p)return false;partDel(p)},
 act:{padd(){partForm(null)}},
 chg:{async pst(p,a){if(!p)return;const was=p.st,to=a.value;try{await api(`/admin/partners/${p.id}`,{method:'PATCH',body:{status:to}});p.st=to;touch(p);fitList();refreshStats();toast(`‘${PST2[to][0]}’로 바꿨습니다`,{undo:async()=>{await api(`/admin/partners/${p.id}`,{method:'PATCH',body:{status:was}});p.st=was;touch(p);fitList();refreshStats()}})}catch(e){a.value=was;fail(e,'파트너')}}}};

/* ── 추적 링크 ── */
// 짧은 주소는 서버가 만든 short_url 을 먼저 씁니다(없으면 사이트 주소로 만듦)
const SURL={};const shortUrl=c=>SURL[c]||`${SITE}/r/${c}`;
const destOf=u=>{try{const x=new URL(u);if(/play\.google\.com$/.test(x.hostname))return'Google Play';if(/apps\.apple\.com$/.test(x.hostname))return'App Store';return x.hostname.replace(/^www\./,'')+(x.pathname!=='/'?short(x.pathname,28):'')}catch(e){return u||'—'}};
const linkRow=l=>(l.short_url&&(SURL[l.code]=l.short_url),{id:l.id,name:l.title||l.code,title:l.title||'',code:l.code,target:l.target_url,dest:destOf(l.target_url),on:!!l.is_active,all:l.click_count||0,at:D(l.created_at),exp:D(l.expires_at),utm:[l.utm_source,l.utm_medium,l.utm_campaign].filter(Boolean).join(' / ')});
const reL=l=>{if(l)touch(l);if(CUR==='links')refreshList();if(l)redrawer(l.id,()=>PG.links.drawer(l))};
function linkNew(){ask({t:'새 추적 링크',b:'링크를 누른 수와 들어온 곳(나라·앞 페이지)을 셉니다. IP 주소는 해시로만 남고 화면에 보이지 않습니다.',extra:`<div style="display:grid;gap:10px;margin-bottom:6px"><label class="fld"><span>이름</span><input id="lN" placeholder="예: 1월 보도자료" maxlength="200"></label><label class="fld"><span>보낼 주소</span><input id="lD" type="url" list="lDl" value="${SITE}/"><datalist id="lDl"><option value="${SITE}/"><option value="https://play.google.com/store/apps/details?id=com.wewantpeace.app"></datalist></label><label class="fld"><span>짧은 코드 (적지 않으면 자동)</span><input id="lC" placeholder="press-01" maxlength="32" autocomplete="off"></label></div>`,ok:'만들기',
  read:()=>{const x={nm:$('#lN').value.trim(),d:$('#lD').value.trim(),c:$('#lC').value.trim().toLowerCase()};if(!x.nm)return{__err:'이름을 적어 주세요'};if(!/^https:\/\/\S+$/.test(x.d))return{__err:'보낼 주소는 https:// 로 시작해야 합니다'};if(x.c&&!/^[a-z0-9-]{2,32}$/.test(x.c))return{__err:'짧은 코드는 영어 소문자·숫자·붙임표(-)로 2~32자입니다'};return x},
  then:async(v,x)=>{try{const r=await api('/admin/links',{method:'POST',body:{target_url:x.d,title:x.nm,code:x.c||undefined}});reload('links');if(CUR==='links')refreshList();toast(`링크를 만들었습니다 · /r/${esc(r.code)}`)}catch(e){if(e.status===409)toast('이미 쓰는 코드입니다. 다른 코드를 적어 주세요',{tone:'bad'});else fail(e,'링크')}}})}
async function linkToggle(l){const to=!l.on;try{await api(`/admin/links/${l.id}`,{method:'PATCH',body:{is_active:to}});l.on=to;reL(l);toast(to?'링크를 켰습니다':'링크를 껐습니다. 들어오는 사람은 첫 화면으로 갑니다',{undo:async()=>{await api(`/admin/links/${l.id}`,{method:'PATCH',body:{is_active:!to}});l.on=!to;reL(l)}})}catch(e){fail(e,'링크')}}
function linkRename(l){ask({t:'이름 바꾸기',extra:`<label class="fld"><span>이름</span><input id="lR" value="${esc(l.title)}" maxlength="200"></label>`,ok:'저장',read:()=>$('#lR').value.trim(),then:async(v,x)=>{if(!x)return;try{await api(`/admin/links/${l.id}`,{method:'PATCH',body:{title:x}});l.title=l.name=x;reL(l);toast('이름을 바꿨습니다')}catch(e){fail(e,'링크')}}})}
function linkDel(l){ask({t:`‘${esc(l.name)}’ 링크를 지울까요?`,b:'이 주소로 들어오는 사람은 첫 화면으로 갑니다. 클릭 기록도 지워지고 되돌릴 수 없습니다. 잠깐 멈추려면 끄기를 쓰세요.',ok:'지우기',danger:true,then:async()=>{try{await api(`/admin/links/${l.id}`,{method:'DELETE'});closeDrw();reload('links');if(CUR==='links')refreshList();toast('지웠습니다')}catch(e){fail(e,'링크')}}})}
const refHost=r=>{if(!r)return'직접 입력';try{return new URL(r).hostname.replace(/^www\./,'')}catch(e){return short(r,30)}};
PG.links={t:'추적 링크',ic:'link',sub:'홍보에 쓰는 짧은 링크와 클릭 수를 봅니다',auto:'자동 갱신 없음',
 actions:[{act:'lnew',l:'새 링크',ic:'plus',c:'pri sm'}],
 load:async()=>(await all('/admin/links',{noLimit:true,per:20,max:3000})).rows.map(linkRow),unit:'개',sort:{k:'all',d:-1},search:{ph:'이름·코드 검색',keys:['name','code']},
 filters:[{k:'on',l:'상태',chips:1,o:[['1','켜짐'],['0','꺼짐']],test:(x,v)=>x.on===(v==='1')}],
 cols:[{k:'name',l:'이름',t:'two',s:1,sub:r=>`→ ${esc(r.dest)}`},{k:'code',l:'짧은 주소',w:'260px',t:'h',pri:2,h:r=>`<span class="lnk"><code class="tx">${esc(shortUrl(r.code).replace('https://',''))}</code><button class="ib sm" data-act="lcopy" aria-label="주소 복사" title="주소 복사">${ic('copy')}</button></span>`},{k:'at',l:'만든 날',w:'104px',t:'h',s:1,pri:3,h:r=>`<span class="nm">${ymd(r.at)}</span>`},{k:'all',l:'전체 클릭',w:'96px',t:'num',al:'r',s:1},{k:'on',l:'켜짐',w:'74px',t:'sw',act:'ltog',al:'c'}],
 dim:r=>!r.on,
 rowAct:r=>[{k:'c',l:'주소 복사',ic:'copy',run:l=>copy(shortUrl(l.code))},{k:'s',l:'클릭 통계',ic:'chart',run:l=>drawer(PG.links.drawer(l))},{k:'r',l:'이름 바꾸기',ic:'edit',run:linkRename},'-',{k:'d',l:'지우기',ic:'trash',danger:true,run:linkDel}],
 drawer:l=>{const d=l._days,c=l._clicks,mx=d?Math.max(1,...d):1;return{id:l.id,row:l,kind:'추적 링크',title:esc(l.name),pills:l.on?pill('켜짐','ok'):pill('꺼짐','mu'),
  body:`<section>${kv([['짧은 주소',`<code>${esc(shortUrl(l.code))}</code>`],['보낼 곳',`<span class="mono">${esc(l.target)}</span>`],l.utm?['UTM',esc(l.utm)]:null,['만든 날',ymd(l.at)],l.exp?['끝나는 날',ymd(l.exp)]:null,['전체 클릭',n(l.all)]])}<button class="bt sm" data-act="lcopy" style="margin-top:8px">${ic('copy')}<span>주소 복사</span></button></section><section><h3>하루 클릭 · 14일</h3>${l._err?`<p>${esc(l._err)}</p>`:d?`<div class="dbar">${d.map((v,i)=>`<i style="height:${v/mx*100}%" title="${ymd(new Date(today0().getTime()-(13-i)*864e5)).slice(5)} · ${v}"></i>`).join('')}</div><div class="dax"><span>${ymd(new Date(today0().getTime()-13*864e5)).slice(5)}</span><span>오늘</span></div>`:skel(2)}</section><section><h3>최근 클릭</h3>${l._err?'':c?(c.length?c.slice(0,5).map(x=>`<div class="lr"><div class="two"><b>${esc(x.country_code?(CC[x.country_code]||x.country_code):'나라 모름')}</b><small>${esc(refHost(x.referer))}</small></div><span class="nm">${dt(D(x.created_at))}</span></div>`).join(''):'<p>아직 클릭이 없습니다.</p>'):skel(3)}<p class="why">${ic('info')} IP 주소는 화면에 보이지 않고 나라와 앞 페이지만 보여 줍니다.</p></section>`,
  foot:`<button class="bt ghost" data-act="lren">${ic('edit')}<span>이름 바꾸기</span></button><span class="sp"></span><button class="bt ${l.on?'':'pri'}" data-act="ltog">${l.on?'끄기':'켜기'}</button>`,act:{lren(r){linkRename(r)},ltog(r){linkToggle(r)},lcopy(r){copy(shortUrl(r.code))}},
  after(){if(l._days||l._err)return;Promise.all([api(`/admin/links/${l.id}/stats`),api(`/admin/links/${l.id}/clicks`)]).then(([s,c])=>{const m={};(s||[]).forEach(x=>m[x.date]=x.count);const t=today0();l._days=Array.from({length:14},(_,i)=>{const d=new Date(t.getTime()-(13-i)*864e5);return m[ymdISO(d)]||0});l._clicks=c||[];redrawer(l.id,()=>PG.links.drawer(l))},e=>{l._err=errMsg(e,'클릭 기록');redrawer(l.id,()=>PG.links.drawer(l))})}}},
 act:{lnew:linkNew,lcopy(l){l&&copy(shortUrl(l.code))},ltog(l){l&&linkToggle(l)}},
 onRefresh(){(PG.links._r||[]).forEach(l=>{l._days=l._clicks=l._err=null})},
 demoConfirm(){linkNew()}};

/* ── 주간 브리핑 ── */
const WKWHY={chosen:'직접 고름',hangul_name:'한글 이름',pref_en:'영어 설정',default:'기본값',subscriber:'웹 구독 때 고름'};
const EDST={ready:['준비됨','ok'],needs_review:['확인 필요','warn']};
// 다음 월요일 07:00(한국 시간)
const nextMon=()=>{const k=new Date(Date.now()+9*3600e3);let add=(8-k.getUTCDay())%7;if(add===0&&k.getUTCHours()>=7)add=7;const t=new Date(Date.UTC(k.getUTCFullYear(),k.getUTCMonth(),k.getUTCDate()+add));return `${p2(t.getUTCMonth()+1)}.${p2(t.getUTCDate())} 07:00`};
async function wkGet(){const W=PG.weekly;if(W._d&&Date.now()-W._at<30000)return W._d;if(!W._p)W._p=api('/admin/weekly-report/recipients').then(d=>{W._d=d;W._at=Date.now();return d}).finally(()=>{W._p=null});return W._p}
const wkD=()=>PG.weekly._d;
/* 주간 브리핑 미리보기: 이번에 나갈 호와 지난 호를 메일 그대로 (12/18). 다음 호는 실제 호(월 05:00 생성) 전까지 지금 데이터로 미리 만든다 */
const WKP={};let WKT=0;
const wkEd=R=>need('wked',()=>api('/admin/weekly-report/editions'),R,20000);
const WKBLK={sunday:'일요일 오후 5시(한국 시간)부터는 실제 호를 만드는 날이라 미리보기를 만들지 않습니다. 월요일 05:00에 실제 호가 여기에 나옵니다.',cooldown:'방금 만들었습니다. 30분 뒤에 다시 만들 수 있습니다.',building:'지금 만드는 중입니다.'};
function wkTarget(ed,sel){if(!ed)return null;if(sel!=='next'){const e=(ed.editions||[]).find(x=>x.week===sel);return e?{key:e.week,week:e.week,e}:null}
 const N=ed.next||{};if(N.kind==='saved')return{key:N.week,week:N.week,e:(ed.editions||[]).find(x=>x.week===N.week),next:1};
 return N.state==='ready'?{key:'next@'+(N.built_at||''),week:'next',next:1,pv:1}:{next:1,pv:1,none:1}}
function wkLoad(T,lang){const k=T.key+'|'+lang;if(WKP[k])return WKP[k];WKP[k]={busy:1};
 api(`/admin/weekly-report/preview${qs({week:T.week,lang})}`).then(r=>{WKP[k]=r},e=>{WKP[k]={err:errMsg(e,'이 호')}}).finally(()=>{if(CUR==='weekly'&&st('weekly').tab==='pv')render()});return WKP[k]}
function wkPv(pb,P,S){noLeaves();pb.className='pb';clearTimeout(WKT);
 const ed=wkEd(()=>{if(CUR==='weekly'&&st('weekly').tab==='pv')render()}),eE=needErr('wked');
 S.ui.wk=S.ui.wk||'next';S.ui.wl=S.ui.wl||'ko';const lang=S.ui.wl;
 if(ed&&S.ui.wk!=='next'&&!(ed.editions||[]).some(x=>x.week===S.ui.wk))S.ui.wk='next';
 const N=(ed&&ed.next)||{},eds=(ed&&ed.editions)||[];
 const lbl=e=>`${esc(e.week)} · ${e.sent_ko_at?ymd(D(e.sent_ko_at))+' 보냄':esc((EDST[e.status]||[e.status])[0])}`;
 const opts=`<option value="next"${S.ui.wk==='next'?' selected':''}>이번에 나갈 호 · ${nextMon()}</option>`+eds.filter(e=>!(N.kind==='saved'&&N.week===e.week)).map(e=>`<option value="${esc(e.week)}"${S.ui.wk===e.week?' selected':''}>${lbl(e)}</option>`).join('');
 const tool=`<div class="tool">${segHtml(P,S)}<span class="fs"><select data-chg="wksel" aria-label="호 고르기"${ed?'':' disabled'}>${opts}</select>${ic('down')}</span><div class="seg" role="tablist" aria-label="언어판">${['ko','en'].map(l=>`<button role="tab" aria-selected="${lang===l}" data-act="wkl" data-l="${l}">${l==='ko'?'한국어판':'영어판'}</button>`).join('')}</div></div>`;
 const T=wkTarget(ed,S.ui.wk);let note='',body='',head='미리보기',small='',btn='';
 const buildBtn=(l)=>N.can_build?`<button class="bt sm${l?' pri':' ghost'}" data-act="wbuild">${ic('refresh')}<span>${l||'다시 만들기'}</span></button>`:'';
 if(eE)body=`<div class="wke"><div class="note bad">${ic('alert')}<span>${esc(errMsg(eE,'호 목록'))} <button class="lk" data-act="wkr">다시 불러오기</button></span></div></div>`;
 else if(!ed)body=skel(5);
 else if(T&&T.pv&&!T.key){const s=N.state;
  if(s==='building'){WKT=setTimeout(()=>{if(CUR==='weekly'&&st('weekly').tab==='pv'){stale('wked');render()}},10000);
   body=`<div class="wke"><i class="glamp wait" aria-hidden="true"></i><b>다음 호를 지금 데이터로 만드는 중입니다</b><p>기사 고르기, 문구 쓰기, 사진과 편지 그림까지 실제 호와 같은 순서로 만들어서 3~5분쯤 걸립니다. 다 되면 여기에 바로 나옵니다.</p></div>`}
  else body=`<div class="wke">${s==='failed'?`<div class="note bad">${ic('alert')}<span>미리보기를 만들지 못했습니다${N.error?`: ${esc(short(N.error,80))}`:''}</span></div>`:'<b>아직 만든 다음 호 미리보기가 없습니다</b>'}<p>실제 호는 월요일 05:00(한국 시간)에 그때 데이터로 만들어 07:00에 한국어판, 20:00에 영어판을 보냅니다. 그 전에 내용을 보려면 지금 데이터로 미리 만들어 보세요.</p>${N.can_build?buildBtn(s==='failed'?'다시 만들기':'지금 데이터로 미리 만들기'):`<p class="mut">${esc(WKBLK[N.blocked]||'지금은 만들 수 없습니다.')}</p>`}</div>`}
 else if(T){const R=wkLoad(T,lang);
  if(R.busy)body=skel(5);
  else if(R.err)body=`<div class="wke"><div class="note bad">${ic('alert')}<span>${esc(R.err)}</span></div></div>`;
  else{head=esc(R.subject||'(제목 없음)');small=`${n(R.size_kb)}KB`;body=`<div class="frm"><iframe id="wkF" title="주간 브리핑 미리보기" sandbox="allow-popups allow-popups-to-escape-sandbox"></iframe></div>`;
   const ln=lang==='ko'?'한국어판':'영어판',bad=R.status==='needs_review';
   if(R.kind==='preview'){note=`<div class="note${bad?' warn':''}">${ic(bad?'alert':'info')}<span>${dt(D(R.built_at))}에 지금 데이터로 만든 시안입니다. 실제 호는 월요일 05:00에 다시 만들어서 기사가 바뀔 수 있습니다.${bad?' 이대로면 AI가 쓴 기사가 모자라 "확인 필요"로 멈춰 자동으로 나가지 않습니다.':''}</span></div>`;btn=buildBtn()}
   else if(T.next){const sent=R.sent_at;note=`<div class="note${bad?' warn':''}">${ic(bad?'alert':'info')}<span>${esc(R.week)} 실제 호입니다. ${sent?`${ln} ${dt(D(sent))}에 보냈습니다.`:bad?'확인이 필요한 호라 자동으로 보내지 않습니다.':`${ln}은 ${lang==='ko'?'월요일 07:00':'월요일 20:00'}에 나갑니다.`}</span></div>`}
   else note=`<div class="note">${ic('info')}<span>${esc(R.week)} 호 · ${R.sent_at?`${ln} ${dt(D(R.sent_at))}에 보냈습니다`:`${ln}은 보내지 않았습니다`}${T.e?` · 이야기 ${n(T.e.stories)}개`:''}</span></div>`;
   if(R.design==='old')note+=`<div class="note warn">${ic('alert')}<span>${R.letter_error?`새 디자인 "우주에서 온 편지"를 만들지 못해 예전 모양으로 보입니다. 원인: ${esc(short(R.letter_error,90))}`:'이 호는 새 디자인 "우주에서 온 편지"가 들어가기 전에 만들어져 예전 모양으로 보입니다. 새로 만드는 호부터 새 디자인으로 나갑니다.'}</span></div>`}}
 pb.innerHTML=tool+`<div class="wkp">${note}<section class="pnl"><header><h2 title="${head==='미리보기'?'':head}">${head}</h2>${small?`<small>${small}</small>`:''}${btn}</header><div class="in">${body}</div></section></div>`;
 const f=$('#wkF');if(f&&T&&T.key){const R=WKP[T.key+'|'+lang];if(R&&R.html)f.srcdoc=R.html}}
PG.weekly={t:'주간 브리핑',ic:'mail',sub:'매주 월요일 07:00 한국어판, 20:00 영어판(한국 시간)을 자동으로 보냅니다',auto:'자동 갱신 없음',
 actions:[{act:'wtest',l:'테스트 발송',ic:'send',c:'sm'},{act:'wsch',l:'자동 발송',ic:'clock',c:'sm'}],
 onRefresh(){PG.weekly._at=0;stale('wked');for(const k in WKP)delete WKP[k]},
 stats:()=>{const d=wkD();if(!d)return[{l:'받는 사람'},{l:'한국어판'},{l:'영어판'},{l:'다음 발송'}];return[{l:'받는 사람',v:n(d.total),sub:`회원 ${n(d.members)} · 웹 구독 ${n(d.subscribers)}`},{l:'한국어판',v:n(d.ko),f:['ed','ko']},{l:'영어판',v:n(d.en),f:['ed','en']},{l:'다음 발송',v:d.auto_send?nextMon():'꺼짐',tone:d.auto_send?'':'warn',sub:d.auto_send?'월요일 · 한국 시간':'자동 발송이 꺼져 있습니다'}]},
 note:{t:()=>{if(!wkD())return '이번 주 호 정보를 불러오는 중입니다.';const e=wkD().edition;if(!e)return '이번 주 호가 아직 없습니다. 일요일 20:00 UTC(월요일 05:00 한국 시간)에 만듭니다.';const s=EDST[e.status]||[e.status];return `이번 주 호 ${esc(e.week)} · 이야기 ${n(e.stories)}개 · ${esc(s[0])}${e.sent_ko_at?` · 한국어판 보냄 ${dt(D(e.sent_ko_at))}`:''}${e.sent_en_at?` · 영어판 보냄 ${dt(D(e.sent_en_at))}`:''}${e.status==='needs_review'?' · 확인이 필요한 호는 자동으로 보내지 않습니다':''}`}},
 tabs:[
  {k:'pv',l:'미리보기',render(pb,P,S){wkPv(pb,P,S)}},
  {k:'r',l:'받는 사람',unit:'명',load:async()=>{const d=await wkGet();return(d.items||[]).map((r,i)=>({id:'w'+i,email:r.email,name:r.name||'',kind:r.kind,ed:r.lang==='ko'?'ko':'en',lang:r.lang,why:r.lang_reason,ccs:r.follow||[],at:D(r.since)}))},
   search:{ph:'이름 검색',keys:['name']},
   filters:[{k:'ed',l:'언어판',chips:1,o:[['ko','한국어'],['en','영어']]},{k:'kind',l:'구분 전체',o:[['user','회원'],['subscriber','웹 구독']]}],
   cols:[{k:'name',l:'받는 사람',t:'two',get:r=>nick(r.name)==='익명'?'(이름 없음)':nick(r.name),sub:r=>mailx(r.email,'weekly_recipient','')},{k:'kind',l:'구분',w:'88px',get:r=>r.kind==='user'?'회원':'웹 구독'},{k:'ed',l:'언어판',w:'82px',get:r=>r.ed==='ko'?'한국어':'영어'},{k:'ccs',l:'나라',w:'150px',t:'h',pri:2,h:r=>r.ccs.length?r.ccs.map(cc).join(' '):'<span class="mut">—</span>'},{k:'why',l:'언어 정한 이유',w:'120px',pri:3,get:r=>WKWHY[r.why]||r.why||'—'},{k:'at',l:'받기 시작',w:'104px',t:'h',pri:2,h:r=>`<span class="nm">${ymd(r.at)}</span>`}],
   drawer:r=>({id:r.id,row:r,kind:'주간 브리핑 받는 사람',title:esc(nick(r.name)==='익명'?'(이름 없음)':nick(r.name)),pills:pill(r.kind==='user'?'회원':'웹 구독','info',0)+pill(r.ed==='ko'?'한국어판':'영어판','mu',0),body:`<section>${kv([['이메일',mailx(r.email,'weekly_recipient','')],['언어',esc(LANGK[r.lang]||r.lang||'—')],['언어 정한 이유',esc(WKWHY[r.why]||r.why||'—')],['팔로우한 나라',r.ccs.length?r.ccs.map(ccn).join(', '):'—'],['받기 시작',full(r.at)]])}</section><section><p class="why">${ic('info')} 받는 사람 목록은 발송기와 같은 방법으로 뽑습니다. 빼려면 회원이 설정에서 끄거나 메일의 수신 거부를 눌러야 합니다.</p></section>`})},
  {k:'h',l:'발송 기록',unit:'회',load:async()=>{const d=await wkGet();return(d.history||[]).map(h=>({id:h.id,sub:String(h.subject||'').replace(/^WeWantPeace Weekly\s*/,'주간 브리핑 '),at:D(h.created_at),ok:h.sent,fail:h.failed,st:h.status}))},cardT:'sub',
   cols:[{k:'at',l:'보낸 때',w:'120px',t:'date'},{k:'sub',l:'제목'},{k:'ok',l:'보낸 수',w:'90px',t:'num',al:'r'},{k:'fail',l:'실패',w:'80px',t:'h',al:'r',pri:2,h:r=>`<span class="nm" style="color:${r.fail?'var(--bad)':'inherit'}">${n(r.fail)}</span>`},{k:'st',l:'상태',w:'92px',t:'pill',st:1,map:{completed:['완료','ok'],sent:['완료','ok'],failed:['실패','bad'],sending:['보내는 중','warn'],partial:['일부 실패','warn']}}]}],
 act:{wkl(r,a){st('weekly').ui.wl=a.dataset.l;render()},wkr(){stale('wked');render()},
  async wbuild(){try{await api('/admin/weekly-report/preview/build',{method:'POST'});toast('다음 호를 만들기 시작했습니다. 3~5분쯤 걸립니다');st('weekly').ui.wk='next'}catch(e){toast(esc(e.detail&&e.detail.message?e.detail.message:errMsg(e,'미리보기')),{tone:'bad'})}stale('wked');render()},
  wtest(){ask({t:'테스트 메일을 보낼까요?',b:'이번 주 호를 지금 로그인한 관리자 메일로 한국어판·영어판 두 통 보냅니다. 받는 사람 목록에는 영향이 없습니다.',ok:'보내기',then:async()=>{try{const r=await api('/admin/weekly-report/send-test',{method:'POST'});toast(`${esc(r.week||'이번 주')} 호 테스트를 관리자 메일로 보냈습니다`)}catch(e){if(e.status===404)toast('이번 주 호가 아직 없습니다. 월요일 05:00(한국 시간)에 만들어집니다',{tone:'bad'});else fail(e,'테스트 발송')}}})},
  async wsch(){let d=wkD();if(!d){try{d=await wkGet()}catch(e){fail(e,'주간 브리핑');return}}const on=!!d.auto_send;
   ask({t:on?'자동 발송을 끌까요?':'자동 발송을 켤까요?',b:on?'다음 월요일부터 브리핑이 나가지 않습니다. 받는 사람 목록은 그대로 남습니다.':`매주 월요일 07:00에 한국어판 <b>${n(d.ko)}명</b>, 20:00에 영어판 <b>${n(d.en)}명</b>에게 갑니다.`,ok:on?'끄기':'켜기',danger:on,then:async()=>{const body={enabled:!on};try{try{await api('/admin/weekly-report/schedule',{method:'POST',body})}catch(e){if(e.status!==404&&e.status!==405)throw e;await api('/admin/newsletter/schedule',{method:'POST',body})}d.auto_send=!on;PG.weekly._at=0;reload('weekly');if(CUR==='weekly')render();toast(on?'자동 발송을 껐습니다':'자동 발송을 켰습니다')}catch(e){fail(e,'자동 발송')}}})}},
 chg:{wksel(r,a){st('weekly').ui.wk=a.value;render()}},
 demoConfirm(){if(!wkD())return false;PG.weekly.act.wsch()}};

/* ── 소셜 ── */
const SST2={pending_review:['승인 대기','warn'],approved:['올리는 중','info'],published:['게시됨','ok'],rejected:['거절함','mu'],failed:['실패','bad'],partial:['일부 실패','warn']};
const sst2=s=>SST2[s]||[s||'—','mu'];
const PLN={x:'X',threads:'Threads'};
const PPST={published:['올라감','ok'],failed:['실패','bad'],skipped:['건너뜀','mu'],pending:['대기','warn']};
const socRow=p=>{const pl=p.platforms||[];return{id:p.id,type:p.content_type,body:p.body_text||'',tags:p.hashtags||[],lang:p.lang,risk:p.risk_level,st:p.status,at:D(p.created_at),apAt:D(p.approved_at),by:p.approved_by?'운영팀':(p.status==='approved'||p.status==='published'?'자동 승인':null),pub:D(p.published_at),plats:pl,err:pl.filter(x=>x.status==='failed').map(x=>`${PLN[x.platform]||x.platform}: ${x.error_message||'오류'}`).join(' · '),err1:(f=>f.length?`${PLN[f[0].platform]||f[0].platform} 실패${f.length>1?` 외 ${f.length-1}곳`:''}`:'')(pl.filter(x=>x.status==='failed')),cl:p.source_cluster_id}};
const socStats=()=>need('socst',()=>api('/admin/social/stats'),()=>{refreshStats();chrome()},30000);
const socRules=()=>need('socrules',()=>api('/admin/social/auto-approve-rules'),()=>{if(CUR==='social')refreshStats()},60000);
const reS=()=>{stale('socst','todo');reload('social');if(CUR==='social')refreshList();chrome()};
function socPub(p,to){const where=to==='all'?'X와 Threads':PLN[to];ask({t:to==='reject'?'이 글을 거절할까요?':`${where}에 올릴까요?`,b:to==='reject'?'올리지 않고 거절함으로 옮깁니다.':'승인하면 15분 안에 올라가고, 각 서비스에서 지우기 전까지 공개됩니다.',ok:to==='reject'?'거절':'올리기',danger:to==='reject',
 then:async()=>{try{await api(to==='reject'?`/admin/social/${p.id}/reject`:`/admin/social/${p.id}/approve/${to}`,{method:'POST'});closeDrw();reS();toast(to==='reject'?'거절했습니다':`승인했습니다. ${where}에 15분 안에 올라갑니다`)}catch(e){fail(e,'소셜 글')}}})}
const socTypes=Object.entries({daily_movers:'오늘 크게 바뀐 나라',weekly_recap:'주간 요약',kscore_alert:'급상승 알림',spike_alert:'급상승 알림 (급등)'});
const socFetch=(stx)=>async(S,c)=>{const r=await api(`/admin/social${qs({page:c,status:stx||S.f.st||null,content_type:S.f.type||null,q:S.q||null})}`);return{rows:(r.items||[]).map(socRow),total:r.total||0}};
function socChart(box,d){const W=box.clientWidth,H=box.clientHeight,L=34,R=10,T=10,B=24,top=Math.max(5,Math.ceil(Math.max(...d.map(v=>Math.max(v[0],v[1])))/5)*5),x=i=>L+i*(W-L-R)/13,y=v=>T+(H-T-B)*(1-v/top);
 box.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="14일 게시 수">${[0,top/2,top].map(v=>`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="rgba(255,255,255,.08)"/><text x="${L-8}" y="${y(v)+4}" text-anchor="end" fill="#8d99a8" font-size="11">${Math.round(v)}</text>`).join('')}<polyline fill="none" stroke="#7fb2ff" stroke-width="2" points="${d.map((v,i)=>x(i)+','+y(v[0])).join(' ')}"/><polyline fill="none" stroke="#ff6b57" stroke-width="2" stroke-dasharray="4 3" points="${d.map((v,i)=>x(i)+','+y(v[1])).join(' ')}"/>${d.map((v,i)=>(13-i)%(W<520?3:2)?'':`<text x="${x(i)}" y="${H-6}" text-anchor="${i===13?'end':'middle'}" fill="#8d99a8" font-size="11">${ymd(new Date(today0().getTime()-(13-i)*864e5)).slice(5)}</text>`).join('')}</svg>`}
// 14일 추이: 서버 차트 주소가 고장 나 있으면(주소 순서 문제, 서버 수정 PR) 목록을 넘겨 가며 직접 셉니다
async function socTrend(){const t0=today0(),from=new Date(t0.getTime()-13*864e5),d=Array.from({length:14},()=>[0,0]),ix=at=>{const k=new Date(at);k.setHours(0,0,0,0);return Math.round((k-from)/864e5)};
 try{const r=await api('/admin/social/chart-data?days=14');if(r&&Array.isArray(r.daily)){const y=t0.getFullYear();r.daily.forEach(x=>{const[m,dd]=String(x.date).split('/').map(Number);let k=new Date(y,m-1,dd);if(k>t0)k=new Date(y-1,m-1,dd);const i=ix(k);if(i>=0&&i<14){d[i][0]+=x.published||0;d[i][1]+=x.failed||0}});return d}}catch(e){if(e.status&&e.status<500&&e.status!==404&&e.status!==422)throw e}
 for(let page=1;page<=15;page++){const r=await api(`/admin/social?page=${page}`);const it=r.items||[];let old=false;for(const p of it){const at=D(p.created_at);if(!at)continue;if(at<from){old=true;continue}const i=ix(at);if(i<0||i>13)continue;if(p.status==='published')d[i][0]++;else if(p.status==='failed'||p.status==='partial')d[i][1]++}if(old||it.length<20)break}
 return d}
const RULED={daily_movers:'매일 09:00(한국 시간) · 긴장도 변화가 큰 나라',weekly_report:'매주 월요일 · 지난주 요약',kscore_alert:'30분마다 확인 · KScore가 기준을 넘을 때'};
PG.social={t:'소셜',ic:'share',sub:'X와 Threads에 올릴 글을 승인합니다. 자동 승인 규칙에 맞는 글은 사람 확인 없이 올라갑니다',badge:()=>{gTodo();return todoN('social')},auto:'30초마다 자동 갱신',autoMs:30000,needs:['socst','socrules','soctrend'],
 stats:()=>{const s=socStats(),r=socRules();return[{l:'승인 대기',v:s?n(s.pending):null,tone:'warn'},{l:'오늘 게시',v:s?n(s.published_today):null,tone:'ok',sub:s?`이번 주 ${n(s.published_week)}`:''},{l:'실패',v:s?n(s.failed):null,tone:'bad'},{l:'자동 승인 규칙',v:r?`${Object.values(r).filter(Boolean).length} / 3`:null}]},
 tabs:[
  {k:'q',l:'승인 대기',n:()=>{const s=NEED.socst&&NEED.socst.v;return s?s.pending:todoN('social')},unit:'건',empty:'승인할 글이 없습니다',emptyIc:'ok',
   remote:{size:20,key:S=>JSON.stringify(S.f),fetch:socFetch('pending_review')},
   filters:[{k:'type',l:'종류 전체',o:socTypes}],
   bulk:[{k:'a',l:'고른 글 올리기',ic:'send',run:rows=>ask({t:`${rows.length}건을 X와 Threads에 올릴까요?`,b:'승인하면 15분 안에 올라갑니다.',ok:'올리기',then:async()=>{let ok=0;for(const r of rows){try{await api(`/admin/social/${r.id}/approve/all`,{method:'POST'});ok++}catch(e){}}st('social').sel.clear();reS();toast(`${ok}건을 승인했습니다`,{tone:ok<rows.length?'bad':''})}})},{k:'r',l:'거절',c:'ghost',run:rows=>ask({t:`${rows.length}건을 거절할까요?`,ok:'거절',danger:true,then:async()=>{let ok=0;for(const r of rows){try{await api(`/admin/social/${r.id}/reject`,{method:'POST'});ok++}catch(e){}}st('social').sel.clear();reS();toast(`${ok}건을 거절했습니다`)}})}],
   card:(s,S)=>`<div class="card${S.sel.has(s.id)?' sel':''}" data-id="${esc(s.id)}"><div class="ch wr"><input type="checkbox" data-act="sel" aria-label="고르기"${S.sel.has(s.id)?' checked':''}><span class="tg">${esc(SCT[s.type]||s.type)}</span><span class="ttl"></span><span class="meta">${dt(s.at)}${s.lang?' · '+esc(LANGK[s.lang]||s.lang):''}<span class="nlen"> · ${s.body.length}자</span></span></div><p>${esc(s.body)}</p><div class="acts"><button class="bt sm pri" data-act="sall">${ic('send')}<span>둘 다 올리기</span></button><button class="bt sm" data-act="sx">X만</button><button class="bt sm" data-act="sth">Threads만</button><button class="bt sm ghost" data-act="srej">거절</button></div></div>`},
  {k:'all',l:'전체',unit:'건',remote:{size:20,key:S=>JSON.stringify(S.f),fetch:socFetch(null)},filters:[{k:'st',l:'상태 전체',o:Object.keys(SST2).map(k=>[k,SST2[k][0]])},{k:'type',l:'종류 전체',o:socTypes}],search:{ph:'글 내용 검색',keys:['body']},
   cardTitle:r=>esc(SCT[r.type]||r.type),cardMeta:r=>esc(short(r.body,140)),
   cols:[{k:'body',l:'글',t:'two',get:r=>short(r.body,90),sub:r=>`${esc(SCT[r.type]||r.type)}${r.err1?` · <span class="dn">${esc(r.err1)}</span>`:''}`},{k:'st',l:'상태',w:'104px',t:'h',st:1,h:r=>pill(...sst2(r.st))},{k:'by',l:'승인',w:'110px',pri:2,get:r=>r.by||'—'},{k:'at',l:'만든 때',w:'110px',t:'date',pri:2}],
   rowAct:r=>[{k:'o',l:'자세히',ic:'info',run:s=>drawer(PG.social.drawer(s))},r.st==='failed'?{k:'re',l:'다시 시도',ic:'refresh',run:socRetry}:null]},
  {k:'trend',l:'추이',render(pb,P,S){noLeaves();pb.className='pb';const R=()=>{if(CUR==='social'&&st('social').tab==='trend')render()};const d=need('soctrend',socTrend,R,120000),e=needErr('soctrend');
    pb.innerHTML=`<div class="stats">${statsHtml(P,S)}</div><div class="tool">${segHtml(P,S)}<span class="sp"></span><span class="lg"><span><i style="background:#7fb2ff"></i>게시</span><span><i style="background:#ff6b57"></i>실패</span></span></div><section class="pnl" style="flex:1;min-height:0"><header><h2>하루 게시 수 · 14일</h2><small>만든 날 기준</small></header><div class="in" style="display:flex">${e?`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:d?'<div class="chart2" id="sch"></div>':skel(4)}</div></section>`;if(d&&!e)socChart($('#sch'),d)}},
  {k:'rules',l:'자동 승인',render(pb,P,S){noLeaves();pb.className='pb';const R=()=>{if(CUR==='social'&&st('social').tab==='rules')render()};const r=need('socrules',()=>api('/admin/social/auto-approve-rules'),R,60000),e=needErr('socrules');
    pb.innerHTML=`<div class="tool">${segHtml(P,S)}</div><section class="pnl" style="flex:none"><header><h2>자동 승인 규칙</h2><small>켠 종류는 사람 확인 없이 바로 올라갑니다</small></header><div class="in">${e?`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:!r?skel(3):Object.keys(RULED).map(k=>{const lock=k==='kscore_alert';return `<div class="srow"><div><b>${esc(SCT[k])}</b><p class="sd">${RULED[k]}${lock?' · 늘 사람이 승인 (서버에서 고정)':''}</p></div><button class="sw" role="switch" aria-checked="${!!r[k]}" data-act="srule" data-k="${k}" aria-label="${esc(SCT[k])} 자동 승인"${lock?' disabled':''}><i></i></button></div>`}).join('')}</div></section><div class="note warn">${ic('alert')}<span>급상승 알림은 확인 전 보도가 섞일 수 있어 자동 승인을 켤 수 없게 막아 두었습니다.</span></div>`}}],
 drawer:s=>{const pv=s._pv,pend=s.st==='pending_review';return{id:s.id,row:s,kind:esc(SCT[s.type]||s.type),title:'글 미리보기',pills:pill(...sst2(s.st))+(s.lang?pill(LANGK[s.lang]||s.lang,'info',0):''),
  body:`<section><div class="pv2">${[['x','X'],['threads','Threads']].map(([k,l])=>`<div class="post"><div class="ph2"><span class="av">${MARK}</span><b>WeWantPeace</b><small>@wewantpeace · ${l}${pv&&pv[k]?` · ${n(pv[k].char_count)} / ${n(pv[k].max)}자`:''}</small></div><div id="pv${l}">${esc(pv&&pv[k]?pv[k].text:s.body)}</div></div>`).join('')}</div>${s._pvErr?`<p class="why">${ic('info')} 서버 미리보기를 불러오지 못해 글만 보여 줍니다.</p>`:''}</section>${pend?`<section><label class="fld"><span>글 고치기</span><textarea id="sB" rows="5" maxlength="500">${esc(s.body)}</textarea></label><div class="cnt" id="sC">${s.body.length} / 500</div></section>`:''}<section>${kv([['만든 때',full(s.at)],['승인',s.by||'—'],s.pub?['게시',full(s.pub)]:null,s.plats.length?['올린 곳',s.plats.map(x=>`${esc(PLN[x.platform]||x.platform)} ${pill(...(PPST[x.status]||[x.status,'mu']))}`).join(' ')]:null,s.err?['오류',`<span class="dn">${esc(s.err)}</span>`]:null,s.cl?['이슈',`<a class="lk" href="/issues/${esc(s.cl)}" target="_blank" rel="noopener">이슈 열기</a>`]:null])}</section>`,
  foot:pend?`<button class="bt ghost" data-act="srej">거절</button><span class="sp"></span><button class="bt" data-act="ssave">${ic('ok')}<span>고친 글 저장</span></button><button class="bt pri" data-act="sall">${ic('send')}<span>올리기</span></button>`:s.st==='failed'?`<span class="sp"></span><button class="bt pri" data-act="sretry">${ic('refresh')}<span>다시 시도</span></button>`:'',
  act:{sall(r){socPub(r,'all')},srej(r){socPub(r,'reject')},sretry(r){socRetry(r)},
   async ssave(r){const v=$('#sB').value.trim();if(!v){toast('글이 비어 있습니다',{tone:'bad'});return}const was=r.body;try{await api(`/admin/social/${r.id}`,{method:'PATCH',body:{body_text:v}});r.body=v;r._pv=null;touch(r);fitList();drawer(PG.social.drawer(r));toast('고친 글을 저장했습니다',{undo:async()=>{await api(`/admin/social/${r.id}`,{method:'PATCH',body:{body_text:was}});r.body=was;r._pv=null;touch(r);fitList()}})}catch(e){fail(e,'소셜 글')}}},
  after(){if(s._pv||s._pvErr)return;api(`/admin/social/${s.id}/preview`).then(v=>{s._pv=v;redrawer(s.id,()=>PG.social.drawer(s))},()=>{s._pvErr=1;redrawer(s.id,()=>PG.social.drawer(s))})}}},
 act:{sall(s){s&&socPub(s,'all')},sx(s){s&&socPub(s,'x')},sth(s){s&&socPub(s,'threads')},srej(s){s&&socPub(s,'reject')},
  srule(r,a){const k=a.dataset.k,R0=NEED.socrules&&NEED.socrules.v;if(!R0||k==='kscore_alert')return;const on=!R0[k];const f=async()=>{const body={...R0,[k]:on,kscore_alert:false};try{const v=await api('/admin/social/auto-approve-rules',{method:'PUT',body});NEED.socrules.v=v||body;render();toast(`${esc(SCT[k])} 자동 승인을 ${on?'켰':'껐'}습니다`)}catch(e){fail(e,'자동 승인 규칙')}};if(on)ask({t:`${esc(SCT[k])}을(를) 자동 승인할까요?`,b:'이 종류의 글은 사람 확인 없이 바로 X와 Threads에 올라갑니다.',ok:'켜기',then:f});else f()}},
 demoConfirm(){const S=st('social');if(S.tab!=='q'){S.tab='q';render()}const s=(S.vis||[])[0];if(!s)return false;socPub(s,'all')}};
function socRetry(s){ask({t:'다시 올려 볼까요?',b:`지난번 오류: ${esc(s.err||'알 수 없음')}. 실패한 곳에만 다시 올립니다.`,ok:'다시 시도',then:async()=>{try{await api(`/admin/social/${s.id}/retry`,{method:'POST'});closeDrw();reS();toast('다시 올리도록 넣었습니다. 15분 안에 올라갑니다')}catch(e){fail(e,'소셜 글')}}})}
document.addEventListener('input',e=>{if(e.target.id==='sB'){const v=e.target.value,c=$('#sC');if(c){c.textContent=v.length+' / 500';c.classList.toggle('over',v.length>=500)}}});

/* ── 안내서 ── */
const GUIDE={
 '개요':[['dash','오늘 숫자와 수집 상태를 한 화면에 봅니다. 색이 있는 칸을 누르면 그 화면으로 갑니다.','5분마다 갱신됩니다.'],['todo','사람이 볼 것만 모았습니다. 숫자가 0이 될 때까지 위에서부터 처리하면 됩니다.','신고·독자 검증·소셜 승인·오류 소스·영업 문의·새 피드백이 여기에 모입니다.']],
 '사용자':[['users','회원을 찾고 플랜·역할을 바꾸거나 정지·탈퇴 처리를 합니다.','FREE로 바꾸면 이용 중인 구독이 해지됩니다. 스토어 환불은 따로 해야 합니다.'],['subscriptions','유료 회원의 구독 상태와 앱·웹 결제 기록입니다.','플랜 변경은 회원 화면에서 합니다.'],['marketing','마케팅 수신에 동의한 회원에게 메일을 보내고 추천 성과를 봅니다.','CSV 받기와 이메일 보기는 관리자 기록에 남습니다.']],
 '콘텐츠':[['content','게시글을 숨기거나 풀고, 들어온 신고를 처리합니다.','‘처리함’은 신고 상태만 바꿉니다. 글을 내리려면 ‘숨기고 처리’를 누르세요.'],['comments','부적절한 댓글을 숨깁니다. 여러 개를 골라 한 번에 숨길 수 있습니다.',''],['feedbacks','회원이 앱에서 보낸 의견입니다. 읽기만 합니다.',''],['verification','독자가 보낸 기사 링크와 오류 신고를 검토합니다.','받아들인 링크만 출처 목록에 ‘독자 추가’로 붙습니다.']],
 '데이터':[['pipeline','수집부터 알림까지 11단계 상태를 봅니다.','회색은 정상이 아니라 통계를 못 불러왔다는 뜻입니다.'],['issues','클러스터(이슈 묶음)와 개별 이벤트를 고치거나 끕니다.','끄면 공개 화면에서 내려갑니다.'],['sources','RSS·텔레그램·API 소스를 켜고 끄고 등급을 정합니다.','신뢰도는 0~1 사이 값입니다.']],
 '분석':[['kpi','온보딩·결제 전환·체험→유료·7일 유지를 기간별로 봅니다.','주별 스냅샷은 월요일마다 자동으로 남습니다.'],['monitoring','KScore와 긴장도 순위를 보고 다시 계산합니다.','다시 계산은 1~2분 걸립니다.']],
 '운영':[['business','Business 문의를 처리하고 결제 화면 전환을 봅니다.',''],['partners','제휴 후보와 다음 연락일을 관리합니다.','연락일이 지나면 빨갛게 표시됩니다.'],['links','홍보용 짧은 링크와 클릭 수를 봅니다.','화면에는 IP 대신 나라와 앞 페이지만 보입니다.'],['weekly','주간 브리핑 받는 사람과 자동 발송을 관리합니다.','월요일 07:00 한국어판, 20:00 영어판(한국 시간).'],['social','X·Threads에 올릴 글을 승인합니다.','승인한 글은 15분 안에 올라갑니다.'],['newsletter','옛 뉴스레터 편집기입니다. 주간 브리핑으로 바뀌어 쓰지 않습니다.','전체 발송은 막혀 있습니다.'],['weekly-report','옛 KScore 리포트입니다. 주간 브리핑으로 바뀌어 쓰지 않습니다.','전체 발송은 막혀 있습니다.']],
 '시스템':[['settings','점검 모드·가입 허용·공지 띠를 바꾸고 관리자 기기로 테스트 알림을 보냅니다.','저장하기 전까지는 바뀌지 않습니다.'],['logs','관리자가 한 일이 모두 남습니다.','누가 했는지는 역할로만 보입니다.']]};
PG.guide={t:'안내서',ic:'book',sub:'관리 콘솔 화면마다 무엇을 하는 곳인지 정리했습니다',auto:'',
 load:async()=>Object.entries(GUIDE).flatMap(([g,a])=>a.map(([k,d,b])=>({id:k,k,g,d,b,t:PG[k].t}))),unit:'개',
 filters:[{k:'g',l:'묶음 전체',o:Object.keys(GUIDE).map(g=>[g,g])}],
 search:{ph:'화면 이름·설명 검색',keys:['t','d','b']},
 tools:()=>'<span class="hint gk2">Ctrl K 로 화면 이름을 찾아 바로 갈 수 있습니다</span>',
 cols:[{k:'t',l:'화면'}],empty:'맞는 화면이 없습니다',
 card:r=>`<div class="card gd" data-id="${r.k}"><h3>${ic(PG[r.k].ic)}<span>${esc(r.t)}</span><span class="tg">${esc(r.g)}</span></h3><p>${esc(r.d)}</p>${r.b?`<div class="meta">${esc(r.b)}</div>`:''}<div class="acts"><a class="lk" href="${U(r.k)}">${esc(r.t)} 열기${ic('chev')}</a></div></div>`};

/* ── 옛 뉴스레터 ── */
// 서버 초안(data)의 칸을 묶음으로 나눕니다. 묶음에 없는 칸은 '그 밖의 칸'에 모입니다
const NLG=[['호 정보',['vol_number','next_vol_number','issue_date','issue_date_short','issue_datetime','issue_label','issue_label_long','preheader_text']],['첫 화면',['hero_image_url','hero_headline_html','key_stats_line','crisis_countries_count','crisis_prev','crisis_current','crisis_trend','events_24h','events_7d']],['긴장도',['tension_warning_html','tension_table_html','total_conflicts','urgent_count','active_issues_count']],['오늘의 브리핑',['todays_brief_items_html']],['분쟁 이야기',['conflict_stories_html']],['에너지',['energy_section_intro_html','energy_section_html']],['딥다이브',['deep_dive_nav_label','deep_dive_title','deep_dive_section_html']],['나라',['country_name','country_code','country_rank','tension_level','tension_score','tension_level_text','tension_change','prev_tension','streak_text','country_summary']],['나라 이슈·영향',['country_issues_html','country_impact_html']],['알고 계셨나요',['did_you_know_html']],['여행 경보',['travel_advisory_intro_html','travel_advisory_html']],['숫자',['numbers_section_html']],['일정',['calendar_html','next_week_items_html']],['편집자 말',['editors_note_html']],['공유·Pro',['share_headline','share_subtext','mailto_subject','mailto_body','pro_cta_headline_html','pro_cta_subtext']]];
const nlKey=S=>`${S.ui.vol||1}-${S.ui.lang||'kr'}`;
const nlSecs=data=>{const used=new Set(NLG.flatMap(g=>g[1])),rest=Object.keys(data||{}).filter(k=>!used.has(k)&&!k.startsWith('_'));return NLG.map(([s,ks])=>[s,ks.filter(k=>data&&k in data)]).filter(g=>g[1].length).concat(rest.length?[['그 밖의 칸',rest]]:[])};
const OLDN=`<div class="note warn">${ic('alert')}<span>옛 도구입니다. 지금은 <a class="lk" href="${U('weekly')}">주간 브리핑</a>이 매주 자동으로 나갑니다. 이 화면은 지난 호를 보거나 고칠 때만 쓰고, 전체 발송은 막아 두었습니다.</span></div>`;
function oldSend(name){ask({t:'전체 발송은 막혀 있습니다',b:`${name}의 전체 발송은 주간 브리핑과 겹쳐 같은 사람이 메일을 두 번 받게 됩니다. 꼭 보내야 하면 개발팀에 막힘을 풀어 달라고 요청해 주세요. 테스트 발송은 쓸 수 있습니다.`,ok:'알겠습니다'})}
const NLE={};// 고치는 중인 초안: {data, dirty, at}
async function nlRender(S){const k=nlKey(S),E=NLE[k];if(!E)return;E.pv={busy:1};if(CUR==='newsletter')render();try{const r=await api('/admin/newsletter/render',{method:'POST',body:{lang:S.ui.lang||'kr',data:E.data}});E.pv=r}catch(e){E.pv={err:errMsg(e,'미리보기')}}if(CUR==='newsletter'&&nlKey(st('newsletter'))===k)render()}
PG.newsletter={t:'뉴스레터 (옛)',ic:'news',sub:'옛 Vol 편집기. 호와 섹션을 고르고 칸을 고칩니다',auto:'',needs:['nlsch'],
 actions:[{act:'nsave',l:'저장',ic:'ok',c:'sm'},{act:'ntest',l:'테스트 발송',ic:'send',c:'sm'},{act:'nall',l:'전체 발송',ic:'lock',c:'sm ghost'}],
 onRefresh(){const S=st('newsletter'),E=NLE[nlKey(S)];if(E&&!E.dirty)delete NLE[nlKey(S)]},
 render(pb){noLeaves();const S=st('newsletter');S.ui.lang=S.ui.lang||'kr';const sch=need('nlsch',()=>api('/admin/newsletter/schedule'),()=>{if(CUR==='newsletter')render()},300000);
  if(!S.ui.vol&&sch)S.ui.vol=sch.latest_vol||1;if(!S.ui.vol&&needErr('nlsch'))S.ui.vol=1;
  const two=pb.clientWidth>=900,pv=S.ui.nst==='pv';pb.className='pb';
  const key=nlKey(S),E=NLE[key];
  if(S.ui.vol&&!E&&!S.ui.ld){S.ui.ld=key;api(`/admin/newsletter/draft${qs({vol:S.ui.vol,lang:S.ui.lang})}`).then(d=>{NLE[key]={data:d||{},dirty:false};S.ui.err=null},e=>{S.ui.err=errMsg(e,'초안')}).finally(()=>{S.ui.ld=null;if(CUR==='newsletter'){render();const E2=NLE[key];if(E2&&!E2.pv)nlRender(S)}})}
  const secs=E?nlSecs(E.data):[],k=Math.min(S.ui.sec||0,Math.max(0,secs.length-1)),V=secs[k];
  const top=Math.max(S.ui.vol||1,(sch&&sch.latest_vol)||1,(E&&+E.data.vol_number)||1);
  const fld=(f)=>{const v=E.data[f],num=typeof v==='number',long=/_html$/.test(f)||String(v??'').length>80;return `<label class="fld"><span>${esc(f)}</span>${long?`<textarea rows="3" data-inp="nf" data-f="${esc(f)}" spellcheck="false">${esc(v)}</textarea>`:`<input${num?' type="number"':''} value="${esc(v)}" data-inp="nf" data-f="${esc(f)}"${num?' data-num="1"':''}>`}</label>`};
  const ED=!E?`<section class="pnl ed"><header><h2>칸</h2></header><div class="in">${S.ui.err?`<div class="note bad">${ic('alert')}<span>${esc(S.ui.err)} <button class="lk" data-act="nretry">다시 불러오기</button></span></div>`:skel(5)}</div></section>`:`<section class="pnl ed"><header><h2>${esc(V?V[0]:'칸')}</h2><small>칸 ${V?V[1].length:0}개</small></header><div class="in">${V?V[1].map(fld).join(''):'<p class="why">이 초안에는 칸이 없습니다.</p>'}</div></section>`;
  const P0=E&&E.pv;const PV=`<section class="pnl nlp"><header><h2>미리보기</h2><small>${P0&&P0.html?`${n(P0.size_kb)}KB${P0.unresolved&&P0.unresolved.length?` · 빈 칸 ${P0.unresolved.length}개`:''}`:'고친 내용 기준'}</small><button class="bt sm ghost" data-act="npv" style="margin-left:auto">${ic('refresh')}<span>새로 그리기</span></button></header><div class="in"><div class="prev" style="padding:0;height:100%">${!E||!P0||P0.busy?skel(4):P0.err?`<p style="padding:16px">${esc(P0.err)}</p>`:`<iframe id="nlF" title="뉴스레터 미리보기" sandbox style="display:block;width:100%;height:100%;border:0;background:#fff"></iframe>`}</div></div></section>`;
  pb.innerHTML=OLDN+`<div class="tool"><span class="fs"><select data-chg="nvol" aria-label="호">${Array.from({length:Math.min(top,30)},(_,i)=>top-i).map(v=>`<option value="${v}"${v===S.ui.vol?' selected':''}>Vol.${v}${v===((sch&&sch.latest_vol)||0)?' (최근)':''}</option>`).join('')}</select>${ic('down')}</span><div class="seg" role="tablist" aria-label="언어"><button role="tab" aria-selected="${S.ui.lang==='kr'}" data-act="nlang" data-l="kr">한국어</button><button role="tab" aria-selected="${S.ui.lang==='us'}" data-act="nlang" data-l="us">영어</button></div>${secs.length?`<span class="fs"><select data-chg="nsel" aria-label="섹션">${secs.map((g,i)=>`<option value="${i}"${i===k?' selected':''}>${esc(g[0])}</option>`).join('')}</select>${ic('down')}</span>`:''}${two?'':`<div class="seg" role="tablist" aria-label="보기"><button role="tab" aria-selected="${!pv}" data-act="nst" data-s="ed">편집</button><button role="tab" aria-selected="${pv}" data-act="nst" data-s="pv">미리보기</button></div>`}<span class="sp"></span><span class="hint" id="nDirty">${E&&E.dirty?'<span class="warnc">저장 안 된 변경 있음</span>':E?'저장됨':''}</span></div>
  <div class="nl ph${two?' two':''}">${two?ED+PV:pv?PV:ED}</div>`;
  const f=$('#nlF');if(f&&P0&&P0.html)f.srcdoc=P0.html;
 },
 act:{nst(r,a){st('newsletter').ui.nst=a.dataset.s;render()},nlang(r,a){const S=st('newsletter');if(NLE[nlKey(S)]&&NLE[nlKey(S)].dirty){toast('저장하지 않은 변경이 있습니다. 먼저 저장해 주세요',{tone:'bad'});return}S.ui.lang=a.dataset.l;S.ui.sec=0;render()},
  nretry(){const S=st('newsletter');S.ui.err=null;render()},npv(){nlRender(st('newsletter'))},
  async nsave(){const S=st('newsletter'),E=NLE[nlKey(S)];if(!E){toast('초안을 아직 불러오지 못했습니다',{tone:'bad'});return}try{await api('/admin/newsletter/draft',{method:'PUT',body:{vol:S.ui.vol,lang:S.ui.lang,data:E.data}});E.dirty=false;render();toast('저장했습니다');nlRender(S)}catch(e){fail(e,'초안')}},
  ntest(){const S=st('newsletter'),E=NLE[nlKey(S)];if(!E){toast('초안을 아직 불러오지 못했습니다',{tone:'bad'});return}if(E.dirty){toast('저장한 뒤에 테스트를 보내 주세요',{tone:'bad'});return}ask({t:'테스트 메일을 보낼까요?',b:'<b>저장된 내용</b>으로 지금 로그인한 관리자 메일에만 보냅니다.',ok:'보내기',then:async()=>{try{await api('/admin/newsletter/send-test',{method:'POST',body:{lang:S.ui.lang,data:E.data}});toast('테스트를 관리자 메일로 보냈습니다')}catch(e){fail(e,'테스트 발송')}}})},
  nall(){oldSend('뉴스레터')}},
 chg:{nsel(r,a){st('newsletter').ui.sec=+a.value;render()},nvol(r,a){const S=st('newsletter');if(NLE[nlKey(S)]&&NLE[nlKey(S)].dirty){a.value=S.ui.vol;toast('저장하지 않은 변경이 있습니다. 먼저 저장해 주세요',{tone:'bad'});return}S.ui.vol=+a.value;S.ui.sec=0;render()}},
 inp:{nf(r,a){const S=st('newsletter'),E=NLE[nlKey(S)];if(!E)return;const f=a.dataset.f;E.data[f]=a.dataset.num?(a.value===''?null:+a.value):a.value;E.dirty=true;const h=$('#nDirty');if(h)h.innerHTML='<span class="warnc">저장 안 된 변경 있음</span>'}},
 demoConfirm(){PG.newsletter.act.nall()}};

/* ── 옛 KScore 리포트 ── */
const wrGet=R=>need('wrdraft',()=>api('/admin/weekly-report/draft'),R,120000);
PG['weekly-report']={t:'KScore 리포트 (옛)',ic:'report',sub:'옛 주간 KScore 리포트. 미리보기·편집·발송 기록',auto:'',needs:['wrdraft'],
 actions:[{act:'rtest',l:'테스트 발송',ic:'send',c:'sm'},{act:'rall',l:'전체 발송',ic:'lock',c:'sm ghost'}],
 tabs:[
  {k:'pv',l:'미리보기',render(pb,P,S){noLeaves();pb.className='pb';const d=wrGet(()=>{if(CUR==='weekly-report')render()}),e=needErr('wrdraft');
   const iss=d?(d.top_issues||[]).slice(0,10):[];
   pb.innerHTML=OLDN+`<div class="tool">${segHtml(P,S)}</div><section class="pnl" style="flex:1;min-height:0"><header><h2>주간 KScore 리포트</h2><small>${d?`${esc(wkShort(d.week))} · ${n(d.target_count)}명`:''}</small></header><div class="in" style="display:flex">${e?`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:!d?skel(5):`<div class="prev" style="flex:1"><h1>이번 주 KScore 상위 ${iss.length}</h1><p class="pm2">이벤트 ${n(d.stats&&d.stats.total_events)} · 새 이슈 ${n(d.stats&&d.stats.new_clusters)} · 위기 국가 ${n(d.stats&&d.stats.crisis_countries)}</p>${d.editor_note_ko?`<p>${esc(d.editor_note_ko)}</p>`:''}${iss.map(k=>`<p><b>${esc(k.title_ko||k.title)}</b> · ${(+k.kscore||0).toFixed(2)}<br><span class="pm2">${k.country_code?esc(CC[k.country_code]||k.country_code)+' · ':''}이벤트 ${n(k.event_count)} · 심각도 ${n(k.severity)}</span></p>`).join('')||'<p>이번 주 이슈가 없습니다.</p>'}</div>`}</div></section>`;
   const pv=pb.querySelector('.prev');if(pv&&pv.scrollHeight>pv.clientHeight+2){pb.insertAdjacentHTML('beforeend','<div class="pg" id="pgr"></div>');pv.style.overflow='hidden';S.leafName=()=>'미리보기';leafify(pv)}}},
  {k:'ed',l:'편집',render(pb,P,S){noLeaves();pb.className='pb';const d=wrGet(()=>{if(CUR==='weekly-report')render()}),e=needErr('wrdraft');
   if(d&&!S.ui.wr){S.ui.wr={ko:d.editor_note_ko||'',en:d.editor_note_en||'',ids:new Set((d.top_issues||[]).map(x=>x.id))}}const W=S.ui.wr;
   pb.innerHTML=OLDN+`<div class="tool">${segHtml(P,S)}<span class="sp"></span><button class="bt sm" data-act="rsave"${d?'':' disabled'}>${ic('ok')}<span>저장</span></button></div><section class="pnl" style="flex:1;min-height:0"><header><h2>리포트 칸</h2><small>${d?`이슈 ${W.ids.size}개 고름`:''}</small></header><div class="in" id="wrIn" style="display:grid;gap:8px;align-content:start;overflow:hidden">${e?`<div class="note bad">${ic('alert')}<span>${esc(errMsg(e))} <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:!d?skel(4):`<label class="fld"><span>머리말 (한국어)</span><textarea rows="2" id="wrK">${esc(W.ko)}</textarea></label><label class="fld"><span>머리말 (영어)</span><textarea rows="2" id="wrE">${esc(W.en)}</textarea></label><div class="fld"><span>넣을 이슈 (심각도·KScore 순으로 들어갑니다)</span></div>${(d.all_issues||[]).slice(0,20).map(x=>`<label class="chk"><input type="checkbox" data-act="wrpick" data-i="${esc(x.id)}"${W.ids.has(x.id)?' checked':''}><span>${esc(short(x.title_ko||x.title,60))}</span><small class="mut">${(+x.kscore||0).toFixed(2)}</small></label>`).join('')}`}</div></section>`;
   // 칸이 패널보다 길면(이슈 20개) 스크롤 대신 장으로 나눕니다
   const box=$('#wrIn');if(d&&box&&box.scrollHeight>box.clientHeight+2){pb.insertAdjacentHTML('beforeend','<div class="pg" id="pgr"></div>');S.leafName=k=>`리포트 칸 ${k+1}`;leafify(box)}}},
  {k:'h',l:'발송 기록',unit:'회',note:{t:'옛 리포트 발송 기록입니다. 주간 브리핑 발송 기록은 주간 브리핑 화면에 있습니다.',tone:'warn',ic:'alert'},load:async()=>{const r=await api('/admin/weekly-report/history');return(Array.isArray(r)?r:[]).map(h=>({id:h.id,at:D(h.date),sent:h.sent,fail:h.failed,st:h.status}))},cols:[{k:'at',l:'보낸 때',w:'130px',t:'date'},{k:'sent',l:'보낸 수',t:'num',al:'r'},{k:'fail',l:'실패',w:'90px',t:'num',al:'r'},{k:'st',l:'상태',w:'100px',t:'pill',st:1,map:{completed:['완료','ok'],sent:['완료','ok'],failed:['실패','bad'],sending:['보내는 중','warn'],partial:['일부 실패','warn']}}],empty:'보낸 기록이 없습니다'}],
 act:{rtest(){PG.weekly.act.wtest()},rall(){oldSend('KScore 리포트')},wrpick(r,a){const W=st('weekly-report').ui.wr;if(!W)return;const id=a.dataset.i;a.checked?W.ids.add(id):W.ids.delete(id)},
  async rsave(){const S=st('weekly-report'),W=S.ui.wr,d=NEED.wrdraft&&NEED.wrdraft.v;if(!W||!d)return;const K=$('#wrK'),E=$('#wrE');if(K)W.ko=K.value;if(E)W.en=E.value;const ids=(d.all_issues||[]).map(x=>x.id).filter(id=>W.ids.has(id));try{await api('/admin/weekly-report/draft',{method:'PUT',body:{editor_note_ko:W.ko,editor_note_en:W.en,issue_ids:ids}});S.ui.wr=null;stale('wrdraft');render();toast('저장했습니다')}catch(e){fail(e,'리포트 초안')}}},
 demoConfirm(){PG['weekly-report'].act.rall()}};

/* ── 설정 ── */
const setFrom=s=>({maint:!!s.maintenance_mode,signup:s.allow_signup!==false,banner:!!(s.notice_banner&&String(s.notice_banner).trim()),btext:s.notice_banner||'',eff:!!s.effective,pend:Array.isArray(s.pending)?s.pending:null});
const SETL=[['allow_signup','새 가입 받기'],['maintenance_mode','점검 모드'],['notice_banner','공지 띠']];
// 받침이 있으면 '은', 없으면 '는'
const eunN=w=>{const c=w.charCodeAt(w.length-1)-0xAC00;return w+(c>=0&&c<11172&&c%28?'은':'는')};
const setDirty=()=>{const A=PG.settings._w,B=PG.settings._s;return!!(A&&B)&&['maint','signup','banner','btext'].some(k=>A[k]!==B[k])};
PG.settings={t:'설정',ic:'gear',sub:'서비스 운영 스위치와 공지 띠를 바꿉니다. 저장을 눌러야 반영됩니다',auto:'',needs:['settings'],
 onRefresh(){if(!setDirty())PG.settings._s=PG.settings._w=null},
 render(pb){noLeaves();const S=st('settings'),w=pb.clientWidth,ph=w<720||PG.settings._fm==='ph';PG.settings._fm=null;pb.className='pb';
  const v=need('settings',()=>api('/admin/settings'),()=>{if(CUR==='settings')render()},600000),err=needErr('settings');
  if(v&&!PG.settings._s){PG.settings._s=setFrom(v);PG.settings._w={...PG.settings._s}}
  const W=PG.settings._w,fail2=!!err&&!W,load=!W&&!err,off=fail2||load?' disabled':'';const X=W||{maint:false,signup:true,banner:false,btext:''};
  pb.innerHTML=(fail2?`<div class="note bad">${ic('alert')}<span>설정을 불러오지 못했습니다. 기본값으로 덮어쓰지 않도록 저장을 막았습니다. <button class="lk" data-act="retry">다시 불러오기</button></span></div>`:'')+(W&&!W.eff?`<div class="note warn">${ic('info')}<span>${W.pend?(a=>(a?`${eunN(a)} 저장하면 바로 반영됩니다. `:'')+`${eunN(W.pend.map(k=>(SETL.find(x=>x[0]===k)||[k,k])[1]).join('와 '))} 저장은 되지만, 앱·웹 화면에 보이게 하는 작업이 끝나야 보입니다.`)(SETL.filter(([k])=>!W.pend.includes(k)).map(x=>x[1]).join('·')):'지금 서버는 이 설정을 저장만 하고 앱·웹에는 아직 반영하지 않습니다. 서버 수정이 배포되면 이 안내가 사라집니다.'}</span></div>`:'')+(setDirty()?`<div class="dirty">${ic('alert')}<b>저장하지 않은 변경이 있습니다</b><button class="bt sm ghost" data-act="sreset">되돌리기</button><button class="bt sm pri" data-act="ssave2">${ic('ok')}<span>저장</span></button></div>`:'')+`<div class="stgs${ph?' ph':''}" id="stgs">
  <section class="pnl"><header><h2>서비스 운영</h2></header><div class="in"><div class="srow"><div><b>점검 모드</b><p class="sd">켜면 관리자 말고는 앱·웹에 점검 안내만 보입니다</p></div><button class="sw" role="switch" aria-checked="${X.maint}" data-act="sset" data-k="maint" aria-label="점검 모드"${off}><i></i></button></div><div class="srow"><div><b>새 가입 받기</b><p class="sd">끄면 가입 화면이 닫히고, 이미 가입한 회원은 그대로 씁니다</p></div><button class="sw" role="switch" aria-checked="${X.signup}" data-act="sset" data-k="signup" aria-label="새 가입 받기"${off}><i></i></button></div></div></section>
  <section class="pnl"><header><h2>공지 띠</h2><small>앱·웹 맨 위</small></header><div class="in" style="display:grid;gap:10px;align-content:start"><div class="srow"><div><b>공지 띠 보이기</b></div><button class="sw" role="switch" aria-checked="${X.banner}" data-act="sset" data-k="banner" aria-label="공지 띠 보이기"${off}><i></i></button></div><label class="fld"><span>문구 (120자까지)</span><input id="sbT" maxlength="120" value="${esc(X.btext)}" data-chg="btext" placeholder="예: 12월 20일 02:00~03:00(한국 시간) 서버 점검이 있습니다."${off}></label><div class="ban" style="opacity:${X.banner&&X.btext?1:.45}">${esc(X.btext||'공지 문구가 여기에 보입니다')}</div></div></section>
  <section class="pnl"><header><h2>요금</h2></header><div class="in"><div class="srow"><div><b>가격은 이 화면에서 바꾸지 않습니다</b><p class="sd">Pro와 Business 가격은 Google Play Console, App Store Connect, Dodo 관리 화면에서 정합니다. 앱은 스토어가 알려 준 가격을 그대로 보여 줍니다.</p></div></div></div></section>
  <section class="pnl"><header><h2>테스트 알림</h2></header><div class="in" style="display:grid;gap:10px;align-content:start"><label class="fld"><span>제목</span><input id="tpT" value="${esc(S.ui.tpT??'테스트 알림')}" maxlength="60"></label><label class="fld"><span>내용</span><input id="tpB" value="${esc(S.ui.tpB??'관리 콘솔에서 보낸 테스트입니다.')}" maxlength="120"></label><div><button class="bt sm" data-act="tpush">${ic('bell')}<span>테스트 알림 보내기</span></button></div></div></section>
  </div>${ph?'<div class="pg" id="pgr"></div>':''}`;
  if(ph){S.leafName=k=>['서비스 운영','공지 띠','요금','테스트 알림'][S.leaves[k][0]]||'';leafify($('#stgs'))}
  else if(overH(pb)){PG.settings._fm='ph';PG.settings.render(pb)}
 },
 act:{sset(r,a){const W=PG.settings._w;if(!W)return;W[a.dataset.k]=!W[a.dataset.k];render()},sreset(){PG.settings._w={...PG.settings._s};render()},
  ssave2(){const W=PG.settings._w,B=PG.settings._s;if(!W||!B){toast('설정을 먼저 불러와야 저장할 수 있습니다',{tone:'bad'});return}if(W.banner&&!W.btext.trim()){toast('공지 띠를 켜려면 문구를 적어 주세요',{tone:'bad'});return}
   const risky=[];if(W.maint&&!B.maint)risky.push('<b>점검 모드가 켜집니다.</b> 회원은 앱과 웹을 쓸 수 없습니다.');if(!W.signup&&B.signup)risky.push('<b>새 가입이 막힙니다.</b>');
   const f=async()=>{try{const r=await api('/admin/settings',{method:'PATCH',body:{maintenance_mode:W.maint,allow_signup:W.signup,notice_banner:W.banner?W.btext.trim():''}});PG.settings._s=setFrom({...r,effective:r&&r.effective!=null?r.effective:W.eff,pending:r&&r.pending?r.pending:W.pend});PG.settings._w={...PG.settings._s};if(NEED.settings)NEED.settings.v=r;render();toast('설정을 저장했습니다')}catch(e){fail(e,'설정')}};
   if(risky.length)ask({t:'이대로 저장할까요?',b:risky.join('<br>'),ok:'저장',danger:true,then:f});else f()},
  tpush(){const S=st('settings'),t=($('#tpT')||{}).value||'',b=($('#tpB')||{}).value||'';S.ui.tpT=t;S.ui.tpB=b;if(!t.trim()){toast('제목을 적어 주세요',{tone:'bad'});return}
   ask({t:'테스트 알림을 보낼까요?',b:'지금 로그인한 관리자 계정에 등록된 기기에만 갑니다. 회원에게는 가지 않습니다.',ok:'보내기',then:async()=>{try{const r=await api('/admin/test-push',{method:'POST',body:{title:t.trim(),body:b.trim()}});toast(`테스트 알림을 보냈습니다 · ${n(r.sent)} / ${n(r.total_tokens)}대${r.errors&&r.errors.length?` · 실패 ${r.errors.length}대`:''}`,{tone:r.sent?'':'bad'})}catch(e){if(e.status===404)toast('이 관리자 계정에 등록된 기기가 없습니다. 앱에 관리자 계정으로 로그인한 뒤 알림을 켜 주세요',{tone:'bad'});else fail(e,'테스트 알림')}}})}},
 chg:{btext(r,a){const W=PG.settings._w;if(!W)return;W.btext=a.value;render()}},
 demoConfirm(){const W=PG.settings._w;if(!W)return false;W.maint=true;render();PG.settings.act.ssave2()}};

/* ── 관리자 기록(어드민 로그) ── */
const ACT={update_user:'회원 정보 바꿈',delete_user:'탈퇴 처리',email_view:'이메일 봄',hide_post:'게시글 숨김·풀기',handle_report:'신고 처리',hide_comment:'댓글 숨김·풀기',update_source:'소스 고침',update_cluster:'이슈 고침',delete_cluster:'이슈 지움',reprocess_events:'이벤트 다시 처리',retry_raw_events:'원본 이벤트 다시 처리',trigger_orphan_reprocess:'빠진 이벤트 다시 묶음',fix_junk_titles:'깨진 제목 고침',tension_recalculate:'긴장도 다시 계산',trending_recalculate:'KScore 다시 계산',update_settings:'설정 바꿈',update_subscription:'구독 고침',send_marketing_email:'마케팅 메일 보냄',export_marketing_csv:'마케팅 CSV 받음',approve_social:'소셜 글 승인',reject_social:'소셜 글 거절',retry_social:'소셜 글 다시 올림',update_social:'소셜 글 고침',update_auto_approve_rules:'소셜 자동 승인 바꿈',create_partner:'파트너 추가',update_partner:'파트너 고침',delete_partner:'파트너 지움',create_link:'링크 만듦',update_link:'링크 고침',delete_link:'링크 지움',generate_kpi_snapshot:'KPI 스냅샷 만듦',newsletter_auto_send_toggle:'주간 자동 발송 바꿈',weekly_auto_send_toggle:'주간 자동 발송 바꿈',weekly_report_test_send:'주간 브리핑 테스트',weekly_preview_build:'주간 브리핑 미리보기 만듦',weekly_report_send:'주간 브리핑 전체 발송',newsletter_test_send:'옛 뉴스레터 테스트',newsletter_send:'옛 뉴스레터 전체 발송'};
const TGT={user:'회원',post:'게시글',comment:'댓글',report:'신고',cluster:'이슈',source:'소스',link:'링크',partner:'파트너',social_post:'소셜 글',subscription:'구독',payment:'결제',business_inquiry:'영업 문의',weekly_recipient:'주간 브리핑 받는 사람'};
const DETL={before:'바꾸기 전',after:'바꾼 뒤',reason:'사유',plan:'플랜',status:'상태',role:'역할',suspended_until:'정지 끝',suspend_reason:'정지 사유',days:'정지 기간',user_id:'회원 번호',email:'이메일',maintenance_mode:'점검 모드',allow_signup:'새 가입 받기',notice_banner:'공지 띠',pro_price:'Pro 가격',pro_plus_price:'Pro+ 가격',rows:'받은 줄 수',purpose:'목적',is_active:'켜짐',enabled:'켜짐',severity:'심각도',topic:'주제',tier:'등급',confidence:'신뢰도',week:'주',week_start:'주 시작',vol:'호',lang:'언어',platform:'올린 곳',hide_content:'글 숨김',plan_filter:'받는 플랜',subject:'제목',sent:'보낸 수',failed:'실패',count:'건수',country:'나라',name:'이름',title:'제목',body_text:'글',hashtags:'해시태그',daily_movers:'오늘 크게 바뀐 나라',weekly_report:'주간 요약',kscore_alert:'급상승 알림',queued:'대기열에 넣음'};
// 기록 안의 이메일은 가려서 보여 줍니다(원본 데이터 보기에서도)
const MAILRE=/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g;
const maskDeep=v=>typeof v==='string'?v.replace(MAILRE,m=>maskMail(m)):Array.isArray(v)?v.map(maskDeep):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,maskDeep(x)])):v;
const detV=(k,v)=>v==null?'—':typeof v==='boolean'?(v?'켬':'끔'):k==='days'?v+'일':typeof v==='number'?n(v):typeof v==='object'?short(JSON.stringify(v),120):/^(pro|free|business|pro_plus)$/.test(v)?String(v).toUpperCase():String(v);
function detHtml(d){if(!d||typeof d!=='object')return d?`<p>${esc(String(d))}</p>`:'<p class="mut">따로 남긴 내용이 없습니다.</p>';const e=Object.entries(d);if(!e.length)return '<p class="mut">따로 남긴 내용이 없습니다.</p>';
 return `<table class="dtb"><tbody>${e.map(([k,v])=>Array.isArray(v)&&v.length===2&&v.every(x=>x==null||typeof x!=='object')?`<tr${v[0]===v[1]?' class="same"':''}><th>${esc(DETL[k]||k)}</th><td>${v[0]===v[1]?`그대로 <b>${esc(detV(k,v[1]))}</b>`:`${esc(detV(k,v[0]))} <span class="ar">→</span> <b>${esc(detV(k,v[1]))}</b>`}</td></tr>`:`<tr><th>${esc(DETL[k]||k)}</th><td>${esc(detV(k,v))}</td></tr>`).join('')}</tbody></table>`}
const logRow=l=>({id:String(l.id),a:l.action,tt:l.target_type,tid:l.target_id,tgt:l.target_type?`${TGT[l.target_type]||l.target_type}${l.target_id?' #'+String(l.target_id).slice(0,8):''}`:'—',who:l.admin_label||l.admin_role_label||'운영팀 · 관리자',det:maskDeep(l.detail),at:D(l.created_at)});
PG.logs={t:'어드민 로그',ic:'log',sub:'관리자가 한 일이 모두 남습니다. 누가 했는지는 역할로만 보입니다',auto:'자동 갱신 없음',unit:'건',
 remote:{size:20,key:S=>JSON.stringify(S.f),fetch:async(S,c)=>{const r=await api(`/admin/logs${qs({page:c,action:S.f.a||null,date_from:S.f.d?new Date(Date.now()-(+S.f.d)*864e5).toISOString():null})}`);return{rows:(r.items||[]).map(logRow),total:r.total||0}}},
 filters:[{k:'a',l:'작업 전체',o:Object.entries(ACT).filter(([k])=>k!=='weekly_auto_send_toggle')},{k:'d',l:'기간 전체',o:[['1','최근 하루'],['7','최근 7일'],['30','최근 30일']]}],
 cardT:'a',cardN:1,cardMeta:r=>`<span class="nm">${full(r.at)}</span> · ${esc(r.who)}`,
 cols:[{k:'at',l:'시각',w:'170px',t:'h',nocard:1,h:r=>`<span class="nm">${full(r.at)}</span>`},{k:'a',l:'작업',w:'170px',t:'h',h:r=>esc(ACT[r.a]||r.a)},{k:'tgt',l:'대상',wide:1},{k:'who',l:'누가',w:'150px',pri:2,nocard:1}],
 drawer:r=>({id:r.id,row:r,kind:'어드민 로그',title:esc(ACT[r.a]||r.a),pills:pill(r.who,'mu',0),body:`<section>${kv([['시각',full(r.at)],['작업',`${esc(ACT[r.a]||r.a)} <code>${esc(r.a)}</code>`],['대상',r.tt?`${esc(TGT[r.tt]||r.tt)}${r.tid?` <code>${esc(r.tid)}</code>`:''}`:'—'],['누가',esc(r.who)]])}</section><section><h3>자세한 내용</h3>${detHtml(r.det)}<details class="raw"><summary>원본 데이터 보기 (개발용)</summary><pre class="js">${esc(JSON.stringify(r.det,null,2))}</pre></details><p class="why">${ic('info')} 이메일은 가려서 보여 줍니다. 관리자 이름·메일은 기록 화면에 나오지 않습니다.</p></section>`})};

/* ── 시작 ── */
// 자동 갱신: 화면마다 autoMs 가 있으면, 창이 보이고 겹 화면이 닫혀 있고 입력 중이 아닐 때만 다시 받습니다
let AUTOK=null,AUTOT=Date.now();
function autoTick(){const P=PG[CUR];if(AUTOK!==CUR){AUTOK=CUR;AUTOT=Date.now();return}if(!P||!P.autoMs||document.hidden)return;if($('#drw.on,#dlg.on,#cmd.on,#sheet.on,#pop.on'))return;const a=document.activeElement;if(a&&/^(input|textarea|select)$/i.test(a.tagName)&&a.closest('#scr'))return;if(Date.now()-AUTOT<P.autoMs)return;AUTOT=Date.now();freshen(CUR);if(CUR!=='todo'&&CUR!=='dash'){stale('todo');gTodo()}}
let MOUNTED=0;
window.__ad={go,pages:()=>NAV.flatMap(pagesOf),cur:()=>CUR,leaves:()=>{const S=st(CUR);return S.leaves&&S.leaf!=null?{on:true,n:S.leaves.length,k:S.leaf}:{on:false,n:1}},lbox:()=>st(CUR).lbox,leaf:k=>{const S=st(CUR);S.leaf=k;leafShow()},reset:()=>{closeAll();for(const k in ST)delete ST[k];render()}};
window.__adMount=()=>{
 const m=$('#pmark');if(m)m.innerHTML=MARK;
 tick();route();gTodo();
 if(!MOUNTED){MOUNTED=1;setInterval(tick,10000);setInterval(autoTick,5000);
  document.fonts&&document.fonts.ready.then(()=>{if(!$('#scr'))return;const V=view(PG[CUR],st(CUR));if(V.render)render();else if($('#lst'))fitList()})}
};
})();
