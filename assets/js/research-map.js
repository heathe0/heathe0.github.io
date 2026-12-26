/* 연구지도. 데이터: assets/data/research-map-{언어}.json (scripts/build_graph.py 가 생성). 라이브러리: assets/js/d3.min.js (D3 7.9.0, ISC) */
function researchMap(D){
const $=i=>document.getElementById(i),esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const EGO='박대민',TY=['국문 논문','영어 논문','저서·연구서','보고서·북챕터','학술대회 발표','초청 강연','매체 기고','학위논문'];
const SH={'국문 논문':'circle','영어 논문':'hex','저서·연구서':'square','보고서·북챕터':'diamond','학술대회 발표':'triangle','초청 강연':'down','매체 기고':'cross','학위논문':'star'};
const items=D.items,byId=new Map(items.map(d=>[d.id,d]));
const Y0=d3.min(items,d=>d.year),Y1=d3.max(items,d=>d.year),years=d3.range(Y0,Y1+1);
const cite=(d,m)=>(m==='kci'?d.kci:d.gs)||0;
const init=()=>({view:'paper',types:new Set(TY.slice(0,4)),a:Y0,b:Y1,q:'',kw:null,size:'gs',basis:'kw',role:'',award:false,ego:true,dense:false,time:false});
let S=init(),sel=null,hov=null,G={nodes:[],links:[]},adj=new Map(),timer=null;
const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;

const U=D.ui,nm=x=>D.names[x]||x,ty=t=>D.types[t]||t,tx=(k,o={})=>(U[k]||'').replace(/\{(\w)\}/g,(m,c)=>o[c]??'');
/* 주소에 필터 상태를 남긴다 */
const Q0=init();
function toURL(){const q=new URLSearchParams();if(S.view!==Q0.view)q.set('view',S.view);if([...S.types].join()!==[...Q0.types].join())q.set('types',TY.map((t,i)=>S.types.has(t)?i:'').filter(x=>x!=='').join('.'));
  if(S.a!==Y0||S.b!==Y1)q.set('years',S.a+'-'+S.b);for(const k of['q','kw','role'])if(S[k])q.set(k,S[k]);if(S.size!==(S.view==='kw'||S.view==='au'?'count':'gs'))q.set('size',S.size);if(S.basis!=='kw')q.set('basis',S.basis);
  for(const k of['award','dense','time'])if(S[k])q.set(k,1);if(!S.ego)q.set('ego',0);const s=q.toString();try{history.replaceState(null,'',location.pathname+(s?'?'+s:''))}catch(e){}}
function fromURL(){const q=new URLSearchParams(location.search),v=q.get('view');if(['paper','kw','au','all'].includes(v)){S.view=v;S.size=v==='kw'||v==='au'?'count':'gs'}
  if(q.has('types'))S.types=new Set(q.get('types').split('.').filter(x=>x!=='').map(i=>TY[+i]).filter(Boolean));const y=(q.get('years')||'').match(/^(\d{4})-(\d{4})$/);if(y){S.a=Math.max(Y0,Math.min(Y1,+y[1]));S.b=Math.max(S.a,Math.min(Y1,+y[2]))}
  S.q=q.get('q')||'';if(D.kwField[q.get('kw')])S.kw=q.get('kw');if(['단독','제1','교신'].includes(q.get('role')))S.role=q.get('role');if(['gs','kci','count','deg'].includes(q.get('size')))S.size=q.get('size');if(['au','both'].includes(q.get('basis')))S.basis=q.get('basis');
  for(const k of['award','dense','time'])if(q.get(k)==='1')S[k]=true;if(q.get('ego')==='0')S.ego=false}
/* ---- 필터 ---- */
const match=(d,noYear)=>S.types.has(d.t)&&(noYear||d.year>=S.a&&d.year<=S.b)&&(!S.award||d.aw)&&(!S.role||(d.rc||'').includes(S.role))
  &&(!S.kw||(d.kw||[]).includes(S.kw))&&(!S.q||[d.title,d.en,d.venue,...d.au,...d.au.map(nm),...(d.kw||[]),...(d.kw||[]).map(nm)].join(' ').toLowerCase().includes(S.q.toLowerCase()));

/* ---- 연결망: 매개 노드를 지우면 남은 노드끼리 이어진다 ---- */
function build(){
  const F=items.filter(d=>match(d)),N=new Map(),L=new Map();
  const add=(id,o)=>N.get(id)||(N.set(id,{id,n:0,c:0,list:[],...o}),N.get(id));
  const link=(a,b,w,why)=>{const k=a<b?a+'|'+b:b+'|'+a,e=L.get(k)||{source:a,target:b,w:0,why:[]};e.w+=w;e.why.push(why);L.set(k,e)};
  const by=f=>{const m=new Map();F.forEach(d=>f(d).forEach(k=>(m.get(k)||m.set(k,[]).get(k)).push(d)));return m};
  const kws=by(d=>d.kw||[]),aus=by(d=>d.au.filter(a=>S.ego||a!==EGO));
  const item=d=>add(d.id,{k:'item',d,f:d.f,name:d.title,year:d.year});
  const kwN=([k,l])=>{const o=add('k:'+k,{k:'kw',name:nm(k),f:D.kwField[k]||'jai',year:d3.min(l,d=>d.year)});o.list=l;o.n=l.length;return o};
  const auN=([a,l])=>{const o=add('a:'+a,{k:'au',key:a,name:nm(a),year:d3.min(l,d=>d.year)});o.list=l;o.n=l.length;return o};
  if(S.view==='all'){F.forEach(item);for(const e of kws){kwN(e);e[1].forEach(d=>link(d.id,'k:'+e[0],1,''))}for(const e of aus){auN(e);e[1].forEach(d=>link(d.id,'a:'+e[0],1,''))}}
  if(S.view==='paper'){F.forEach(item);
    const pr=(m,ego)=>{for(const[k,l]of m){if(k===EGO)continue;const w=1/Math.log2(1+l.length);for(let i=0;i<l.length;i++)for(let j=i+1;j<l.length;j++)link(l[i].id,l[j].id,w,k)}};
    if(S.basis!=='au')pr(kws);if(S.basis!=='kw')pr(aus)}
  if(S.view==='kw'){for(const e of kws)kwN(e);F.forEach(d=>pairs2(d.kw||[]).forEach(([a,b])=>link('k:'+a,'k:'+b,1,d.title)))}
  if(S.view==='au'){for(const e of aus)auN(e);F.forEach(d=>pairs2(d.au.filter(a=>S.ego||a!==EGO)).forEach(([a,b])=>link('a:'+a,'a:'+b,1,d.title)))}
  let links=[...L.values()],total=links.length;
  if(S.view==='paper'&&!S.dense){const m=new Map();links.forEach(e=>[e.source,e.target].forEach(i=>(m.get(i)||m.set(i,[]).get(i)).push(e)));
    const keep=new Set();for(const l of m.values()){l.sort((x,y)=>y.w-x.w);const cut=l[Math.min(3,l.length)-1].w-1e-9;l.forEach(e=>e.w>=cut&&keep.add(e))}links=links.filter(e=>keep.has(e))}
  const nodes=[...N.values()],deg=new Map();links.forEach(e=>[e.source,e.target].forEach(i=>deg.set(i,(deg.get(i)||0)+1)));
  const st=new Map();links.forEach(e=>[e.source,e.target].forEach(i=>st.set(i,(st.get(i)||0)+e.w)));
  for(const o of nodes){o.deg=deg.get(o.id)||0;o.st=st.get(o.id)||0; /* st: 연결 강도(tie strength) 합 */const m=S.size==='kci'?'kci':'gs';
    o.c=o.k==='item'?cite(o.d,m):d3.sum(o.list,d=>cite(d,m));
    const v=S.size==='deg'?o.deg:S.size==='count'?(o.k==='item'?null:o.n):o.c;
    o.v=v;o.r=v===null?6:o.k==='item'?4+(S.size==='deg'?1.5:2.1)*Math.sqrt(v):4+(S.size==='count'?3:S.size==='deg'?2.4:1.2)*Math.sqrt(v)}
  const pos=new Map(G.nodes.map(o=>[o.id,o]));
  nodes.forEach(o=>{const p=pos.get(o.id);if(p){o.x=p.x;o.y=p.y}});
  adj=new Map(nodes.map(o=>[o.id,new Set]));links.forEach(e=>{adj.get(e.source).add(e.target);adj.get(e.target).add(e.source)});
  G={nodes,links,F,total};
}
const pairs2=a=>a.flatMap((x,i)=>a.slice(i+1).map(y=>[x,y]));

/* ---- 배치 ---- */
const cv=$('cv'),cx=cv.getContext('2d');let W=600,H=500,T=d3.zoomIdentity,auto=true;
const sim=d3.forceSimulation().on('tick',()=>{if(auto)fit();draw()}).stop();
const FK=Object.keys(D.fields),xs=y=>(y-(Y0+Y1)/2)*62;
function run(alpha){
  const t=S.time,sp=S.view==='paper';
  G.nodes.forEach(o=>{if(o.x===undefined){const i=FK.indexOf(o.f),a=(i<0?Math.random()*6:i)/6*2*Math.PI;o.x=Math.cos(a)*180+Math.random()*60;o.y=Math.sin(a)*140+Math.random()*60}o.fx=o.fy=null});
  const mw=d3.max(G.links,e=>e.w)||1;
  sim.nodes(G.nodes).force('link',d3.forceLink(G.links).id(o=>o.id).distance(e=>(sp?46:60)+e.source.r+e.target.r).strength(e=>t?0:S.view==='all'?(e.source.key===EGO||e.target.key===EGO?.015:.25):.12+.45*e.w/mw))
   .force('ch',d3.forceManyBody().strength(t?-12:S.view==='kw'?-420:S.view==='au'?-260:-110).distanceMax(420))
   .force('co',d3.forceCollide(o=>o.r+(o.k==='item'?3:S.view==='kw'?22:9)).iterations(2))
   .force('x',d3.forceX(o=>t?xs(o.year):0).strength(t?1:.05*H/W+.02)).force('y',d3.forceY(o=>t?(FK.indexOf(o.f)-2.5)*(o.f?78:0):0).strength(t?.16:.09));
  if(reduced){sim.alpha(1).stop();sim.tick(260);if(auto)fit();draw()}else sim.alpha(alpha).restart();
}
function fit(){if(!G.nodes.length)return;const p=W<600?30:54,x0=d3.min(G.nodes,o=>o.x-o.r),x1=d3.max(G.nodes,o=>o.x+o.r),y0=d3.min(G.nodes,o=>o.y-o.r),y1=d3.max(G.nodes,o=>o.y+o.r);
  const k=Math.min(1.7,(W-2*p)/(x1-x0||1),(H-2*p-(S.time?20:0))/(y1-y0||1));T=d3.zoomIdentity.translate(W/2-k*(x0+x1)/2,H/2-k*(y0+y1)/2).scale(k);cv.__zoom=T}

/* ---- 그리기 ---- */
let C={};const probe=document.createElement('span');probe.style.display='none';$('kg').append(probe);
function colors(){const g=v=>{probe.style.color=`var(${v})`;return getComputedStyle(probe).color};C={ink:g('--ink'),bg:g('--bg'),ln:g('--ln'),mut:g('--mut')};FK.forEach(f=>C[f]=g('--f-'+f));C.font=getComputedStyle($('kg')).fontFamily}
function shape(c,s,x,y,r){c.beginPath();
  if(s==='square')c.rect(x-r*.88,y-r*.88,r*1.76,r*1.76);
  else if(s==='diamond'){r*=1.22;c.moveTo(x,y-r);c.lineTo(x+r,y);c.lineTo(x,y+r);c.lineTo(x-r,y)}
  else if(s==='triangle'||s==='down'){r*=1.25;const u=s==='down'?-1:1;c.moveTo(x,y-r*u);c.lineTo(x+r*.92,y+r*.62*u);c.lineTo(x-r*.92,y+r*.62*u)}
  else if(s==='cross'){const a=r*.38;r*=1.1;[[-a,-r],[a,-r],[a,-a],[r,-a],[r,a],[a,a],[a,r],[-a,r],[-a,a],[-r,a],[-r,-a],[-a,-a]].forEach(([p,q],i)=>c[i?'lineTo':'moveTo'](x+p,y+q))}
  else if(s==='hex'){r*=1.12;for(let i=0;i<6;i++)c[i?'lineTo':'moveTo'](x+r*Math.cos(i*Math.PI/3),y+r*Math.sin(i*Math.PI/3))}
  else if(s==='star'){for(let i=0;i<10;i++){const q=i%2?r*.55:r*1.3,a=i*Math.PI/5-Math.PI/2;c[i?'lineTo':'moveTo'](x+q*Math.cos(a),y+q*Math.sin(a))}}
  else c.arc(x,y,r,0,7);c.closePath()}
function draw(){
  const dpr=devicePixelRatio||1,f=hov||sel,nb=f&&adj.get(f),on=o=>!f||o.id===f||nb?.has(o.id);
  cx.setTransform(dpr,0,0,dpr,0,0);cx.clearRect(0,0,W,H);
  if(S.time){cx.font='13px '+C.font;cx.textAlign='center';cx.textBaseline='top';let last=-99;years.forEach(y=>{const x=T.applyX(xs(y));if(x<14||x>W-14)return;cx.strokeStyle=C.ln;cx.lineWidth=1;cx.beginPath();cx.moveTo(x,34);cx.lineTo(x,H-26);cx.stroke();if(x-last>38){cx.fillStyle=C.mut;cx.fillText(y,x,H-20);last=x}})}
  const k=T.k,P=o=>[T.applyX(o.x),T.applyY(o.y)],mw=d3.max(G.links,e=>e.w)||1,R=o=>o.r*Math.max(.55,Math.min(1.5,k));
  for(const e of G.links){const h=f&&(e.source.id===f||e.target.id===f);if(S.time&&!h)continue;const[a,b]=P(e.source),[c,d]=P(e.target);
    cx.globalAlpha=f?(h?.9:.1):S.view==='all'?(e.source.key===EGO||e.target.key===EGO?.16:.55):.35+.6*e.w/mw;cx.strokeStyle=h?C.ink:C.mut;cx.lineWidth=h?1.6:S.view==='all'?.7:.6+(S.view==='paper'?1.8:3)*e.w/mw;cx.beginPath();cx.moveTo(a,b);cx.lineTo(c,d);cx.stroke()}
  for(const o of[...G.nodes].sort((a,b)=>b.r-a.r)){const[x,y]=P(o),r=R(o);cx.globalAlpha=on(o)?1:.16;
    if(o.k==='item'){shape(cx,SH[o.d.t],x,y,r);cx.fillStyle=C[o.f]||C.mut;cx.fill();cx.strokeStyle=C.bg;cx.lineWidth=1.3;cx.stroke();if(o.d.aw){cx.beginPath();cx.arc(x,y,r+4,0,7);cx.strokeStyle=C.ink;cx.lineWidth=1.8;cx.stroke()}}
    else{cx.beginPath();cx.arc(x,y,r,0,7);cx.fillStyle=o.k==='kw'?C[o.f]:C.bg;cx.fill();cx.strokeStyle=o.k==='kw'?C.bg:C.ink;cx.lineWidth=o.k==='kw'?1.3:1.8;cx.stroke()}
    if(o.id===sel){cx.beginPath();cx.arc(x,y,r+7,0,7);cx.strokeStyle=C.ink;cx.lineWidth=2.5;cx.stroke()}}
  const pr=o=>o.id===f?1e6:nb?.has(o.id)?1e5+o.r:o.k==='item'?o.r:o.key===EGO?9e4:S.view==='all'?100+o.n:o.r+50;
  let lab=G.nodes.filter(o=>on(o)&&(o.k!=='item'||f||S.view==='paper')).sort((a,b)=>pr(b)-pr(a));const box=[];let cnt=0;const maxI=f?14:Math.round(W/70*Math.max(1,k));
  cx.textAlign='center';cx.textBaseline='top';cx.lineJoin='round';
  for(const o of lab){if(o.k==='item'&&++cnt>maxI)continue;const[x,y]=P(o),r=R(o),big=o.k==='kw'&&S.view!=='paper';let t=o.name;if(o.k==='item'&&t.length>21)t=t.slice(0,20)+'…';
    cx.font=(o.id===f||big?'600 ':'')+(big&&S.view==='kw'?14:13)+'px '+C.font;const w=cx.measureText(t).width/2+3,by=y+r+3,b=[x-w,by,x+w,by+16];
    if(x<0||x>W||y<0||y>H||o.id!==f&&box.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]))continue;box.push(b);
    cx.globalAlpha=1;cx.strokeStyle=C.bg;cx.lineWidth=4;cx.strokeText(t,x,by);cx.fillStyle=C.ink;cx.fillText(t,x,by)}
  cx.globalAlpha=1}

/* ---- 팝업·상세 ---- */
const cit=d=>[d.gs!=null?`Scholar ${d.gs}`:'',d.kci!=null?`KCI ${d.kci}`:''].filter(Boolean).join(', ');
function info(d,full){const r=(a,b)=>b?`<dt>${a}</dt><dd>${b}</dd>`:'';
  return`<h3>${esc(d.title)}</h3>${d.en?`<div class="mut">${esc(d.en)}</div>`:''}<dl>${r(U.d_kind,esc(ty(d.t))+(d.role?', '+esc(d.role):''))}${r(U.d_au,esc(d.au.map(nm).join(', ')))}${r(U.d_year,d.forth?U.forth:esc(d.date||d.year))}${r(U.d_venue,esc(d.venue))}${r(U.d_cite,cit(d))}${r(U.d_if,esc(d.impact))}${r(U.d_kw,esc((d.kw||[]).map(nm).join(', ')))}${r(U.d_aw,d.aw&&`<span class="aw">${d.aw.map(esc).join('<br>')}</span>`)}${r(U.d_pj,d.pj&&d.pj.map(esc).join('<br>'))}</dl>${full?`<div class="row">${d.kciUrl?`<a href="${esc(d.kciUrl)}" target="_blank" rel="noopener">KCI</a>`:''}${d.doi?`<a href="https://doi.org/${esc(d.doi)}" target="_blank" rel="noopener">DOI</a>`:''}</div>`:''}`}
function group(o){const y=d3.extent(o.list,d=>d.year),c=d3.rollups(o.list,v=>v.length,d=>d.t);
  return`<h3>${esc(o.name)}</h3><dl><dt>${U.d_kind}</dt><dd>${o.k==='kw'?U.n_kw+', '+esc(D.fields[o.f]):U.n_au}</dd><dt>${U.d_n}</dt><dd>${tx('sum',{n:o.n,k:c.map(([t,n])=>esc(ty(t))+' '+n).join(', ')})}</dd><dt>${U.d_span}</dt><dd>${y[0]===y[1]?y[0]:y.join('–')}</dd><dt>${U.d_csum}</dt><dd>${d3.sum(o.list,d=>cite(d,S.size))}</dd></dl>`}
const node=id=>G.nodes.find(o=>o.id===id);
function side(){const o=sel&&node(sel);
  if(!o){const ts=S.view==='au',val=o=>ts?o.st:o.v??o.c,top=G.nodes.slice().sort((a,b)=>val(b)-val(a)||b.n-a.n).slice(0,8);
    $('side').innerHTML=`<h3>${U.side_h}</h3><p class="mut">${U.side_p}</p><p style="margin-top:12px;font-weight:600">${ts?U.top_st:U.top}</p>${ts?`<p class="mut">${U.p_st}</p>`:''}<ul>${top.map(o=>`<li><button data-id="${esc(o.id)}">${esc(o.name)} <span class="mut">${val(o)}</span></button></li>`).join('')}</ul>`;return}
  let h=o.k==='item'?info(o.d,true):group(o);
  if(o.k!=='item')h+=`<ul>${o.list.slice().sort((a,b)=>b.year-a.year).map(d=>`<li><button data-item="${esc(d.id)}">${d.year} ${esc(d.title)}</button></li>`).join('')}</ul>`;
  else{const e=G.links.filter(e=>e.source.id===sel||e.target.id===sel).sort((a,b)=>b.w-a.w);
    if(S.view==='paper'&&e.length)h+=`<p style="margin-top:10px;font-weight:600">${U.linked}</p><ul>${e.map(e=>{const p=e.source.id===sel?e.target:e.source;return`<li><button data-id="${esc(p.id)}">${p.year} ${esc(p.name)}<br><span class="mut">${tx('shared',{k:esc([...new Set(e.why)].map(nm).join(', '))})}</span></button></li>`}).join('')}</ul>`}
  $('side').innerHTML=`<button id="unsel" style="float:right;min-height:32px;padding:0 10px;margin:0 0 6px 8px">${U.close}</button>`+h;$('side').scrollTop=0}
$('side').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='unsel')sel=null;else if(b.dataset.id)sel=b.dataset.id;
  else if(b.dataset.item){sel=b.dataset.item;if(!node(sel)){S.view='paper';S.size='gs';auto=true;update(.8);return}}side();draw()};
const hit=(ev)=>{const[x,y]=d3.pointer(ev,cv);let best=null,bd=1e9;for(const o of G.nodes){const dx=T.applyX(o.x)-x,dy=T.applyY(o.y)-y,d=Math.hypot(dx,dy)-o.r*Math.max(.55,Math.min(1.5,T.k));if(d<6&&d<bd){bd=d;best=o}}return best};
const tip=$('tip'),tw=document.createElement('div');tw.className='kg';tw.append(tip);document.body.append(tw);
cv.addEventListener('pointermove',ev=>{if(ev.pointerType==='touch'||ev.buttons)return;const o=hit(ev),id=o?.id||null;cv.style.cursor=o?'pointer':'grab';
  if(id!==hov){hov=id;draw();tip.hidden=!o;if(o)tip.innerHTML=o.k==='item'?info(o.d):group(o)}
  if(o){const b=tip.getBoundingClientRect();let x=ev.clientX+16,y=ev.clientY+16;if(x+b.width>innerWidth-8)x=ev.clientX-b.width-14;if(y+b.height>innerHeight-8)y=Math.max(8,innerHeight-b.height-8);tip.style.left=Math.max(8,x)+'px';tip.style.top=y+'px'}});
cv.addEventListener('pointerleave',()=>{hov=null;tip.hidden=true;draw()});
const zoom=d3.zoom().scaleExtent([.2,6]).filter(e=>e.type==='wheel'?e.ctrlKey||e.metaKey:e.touches?e.touches.length>1:!e.button).on('zoom',e=>{T=e.transform;if(e.sourceEvent)auto=false;draw()});
d3.select(cv).call(d3.drag().container(cv).filter(e=>!e.touches&&!e.button).subject(ev=>{const o=hit(ev.sourceEvent);return o&&{o,x:T.applyX(o.x),y:T.applyY(o.y)}}).on('start',()=>{tip.hidden=true})
  .on('drag',ev=>{const o=ev.subject.o;auto=false;o.fx=T.invertX(ev.x);o.fy=T.invertY(ev.y);if(sim.alpha()<.1)sim.alpha(.25).restart()})
  .on('end',ev=>{const o=ev.subject.o;o.fx=o.fy=null})).call(zoom).on('dblclick.zoom',null);
cv.addEventListener('click',ev=>{const o=hit(ev);sel=o?o.id:null;side();draw()});
const zb=k=>{auto=false;zoom.scaleBy(d3.select(cv),k)};$('zi').onclick=()=>zb(1.35);$('zo').onclick=()=>zb(1/1.35);$('zf').onclick=()=>{auto=true;fit();draw()};

/* ---- 시계열 ---- */
function hist(){const el=$('hist'),w=el.clientWidth,h=92,x=d3.scaleBand(years,[0,w]).padding(.18),c=d3.rollup(items.filter(d=>match(d,true)),v=>v.length,d=>d.year),m=d3.max(c.values())||1,y=d3.scaleLinear([0,m],[0,56]);
  const st=w<500?4:w<800?3:2;
  el.innerHTML=`<svg height="${h}" viewBox="0 0 ${w} ${h}">${years.map(Y=>{const n=c.get(Y)||0,i=Y>=S.a&&Y<=S.b;return`<rect x="${x(Y)}" y="${72-y(n)}" width="${x.bandwidth()}" height="${y(n)}" fill="${i?'var(--ink)':'var(--ln)'}"/>${n&&x.bandwidth()>13?`<text class="m" x="${x(Y)+x.bandwidth()/2}" y="${68-y(n)}" text-anchor="middle">${n}</text>`:''}${(Y1-Y)%st?'':`<text class="m" x="${x(Y)+x.bandwidth()/2}" y="88" text-anchor="middle">${w<500?"’"+String(Y).slice(2):Y}</text>`}`}).join('')}<rect class="hit" x="0" y="0" width="${w}" height="${h}" fill="transparent" style="cursor:ew-resize;touch-action:pan-y"/></svg>`;
  const at=e=>years[Math.max(0,Math.min(years.length-1,Math.floor(d3.pointer(e,el)[0]/w*years.length)))];
  const r=el.querySelector('.hit');r.onpointerdown=e=>{stop();const s=at(e);const mv=e=>{const q=at(e);const a=Math.min(s,q),b=Math.max(s,q);if(a!==S.a||b!==S.b){S.a=a;S.b=b;$('range').textContent=S.a+'–'+S.b;el.querySelectorAll('rect:not(.hit)').forEach((n,i)=>n.setAttribute('fill',years[i]>=a&&years[i]<=b?'var(--ink)':'var(--ln)'))}};
    const up=()=>{removeEventListener('pointermove',mv);removeEventListener('pointerup',up);auto=true;update(.5)};addEventListener('pointermove',mv);addEventListener('pointerup',up);S.a=null;mv(e)};
  $('range').textContent=S.a===S.b?S.a:S.a+'–'+S.b}
function matrix(){const F=items.filter(d=>match(d,true)&&d.kw),K=d3.rollups(F.flatMap(d=>d.kw.map(k=>[k,d.year])),v=>d3.rollup(v,q=>q.length,q=>q[1]),q=>q[0]).filter(([k])=>!S.kw||k===S.kw);
  const f=k=>FK.indexOf(D.kwField[k]??'jai');K.sort((a,b)=>f(a[0])-f(b[0])||d3.min(a[1].keys())-d3.min(b[1].keys()));
  const ys=d3.extent(F,d=>d.year),yy=F.length?d3.range(ys[0],ys[1]+1):years,cl=y=>Math.max(yy[0],Math.min(yy.at(-1),y));const el=$('mx'),w=el.clientWidth,L=Math.min(w*(w<560?.57:.42),Math.max(...K.map(([k])=>[...nm(k)].reduce((a,c)=>a+(c.charCodeAt(0)>255?13:7.2),0)),90)+14),rh=25,h=K.length*rh+26,x=d3.scalePoint(yy,[L+12,w-14]),m=d3.max(K,k=>d3.max(k[1].values()))||1,r=d3.scaleSqrt([0,m],[0,Math.max(5,Math.min(11.5,x.step()*.6))]);
  el.innerHTML=`<svg height="${h}" viewBox="0 0 ${w} ${h}"><rect x="${x(cl(S.a))-11}" y="0" width="${x(cl(S.b))-x(cl(S.a))+22}" height="${h-22}" fill="var(--soft)"/>${K.map(([k,c],i)=>{const y=i*rh+13,e=d3.extent(c.keys()),col=`var(--f-${FK[f(k)]})`;return`<g class="r" data-k="${esc(k)}"><rect x="0" y="${y-12}" width="${L}" height="${rh}" fill="transparent"/><text x="${L-6}" y="${y+4}" text-anchor="end"${w<560?' style="font-size:12px"':''}>${esc(nm(k))}</text><line x1="${x(e[0])}" x2="${x(e[1])}" y1="${y}" y2="${y}" stroke="${col}" stroke-opacity=".35"/>${[...c].map(([Y,n])=>`<circle cx="${x(Y)}" cy="${y}" r="${r(n)}" fill="${col}"><title>${esc(nm(k))} ${Y}: ${n}</title></circle>`).join('')}</g>`}).join('')}${yy.map(Y=>(yy.at(-1)-Y)%(w<560?4:2)?'':`<text class="m" x="${x(Y)}" y="${h-4}" text-anchor="middle">${w<800?"’"+String(Y).slice(2):Y}</text>`).join('')}</svg>`}
$('mx').onclick=e=>{const g=e.target.closest('.r');if(g){S.kw=S.kw===g.dataset.k?null:g.dataset.k;auto=true;update(.6)}};
function kci(){const el=$('kci'),E=Object.entries(D.kciYear).map(([y,n])=>[+y,n]),w=el.clientWidth,h=170,x=d3.scaleBand(E.map(e=>e[0]),[0,Math.min(w,820)]).padding(.22),y=d3.scaleLinear([0,d3.max(E,e=>e[1])],[0,125]);
  el.innerHTML=`<svg height="${h+30}" viewBox="0 -30 ${w} ${h+30}"><text x="0" y="-12" style="font-size:16px;font-weight:600">${tx('total',{n:d3.sum(E,e=>e[1])})}</text>${E.map(([Y,n])=>`<rect x="${x(Y)}" y="${148-y(n)}" width="${x.bandwidth()}" height="${y(n)}" fill="var(--f-news)"/><text x="${x(Y)+x.bandwidth()/2}" y="${143-y(n)}" text-anchor="middle">${n}</text><text class="m" x="${x(Y)+x.bandwidth()/2}" y="165" text-anchor="middle">${w<560?"’"+String(Y).slice(2):Y}</text>`).join('')}</svg>`;
  $('kciNote').textContent=U.p_kci}

const TONE=['var(--ink)','var(--f-ai)','var(--f-news)','var(--f-cul)','var(--f-chain)','var(--f-jai)','var(--mut)','var(--f-gov)'];
function pubCite(){const m=S.size==='kci'?'kci':'gs',F=items.filter(d=>match(d,true)&&cite(d,m)),el=$('pc'),w=el.clientWidth,h=210,t=TY.filter(t=>F.some(d=>d.t===t));
  if(!F.length){el.innerHTML='';$('pcNote').textContent=U.none_c;return}
  const e=d3.extent(F,d=>d.year),ys=d3.range(e[0],e[1]+1),x=d3.scaleBand(ys,[0,w]).padding(.2),R=d3.rollup(F,v=>d3.sum(v,d=>cite(d,m)),d=>d.year,d=>d.t),tot=y=>d3.sum(R.get(y)?.values()||[]),y=d3.scaleLinear([0,d3.max(ys,tot)],[0,160]);
  el.innerHTML=`<svg height="${h+30}" viewBox="0 -30 ${w} ${h+30}"><text x="0" y="-12" style="font-size:16px;font-weight:600">${tx('total',{n:d3.sum(F,d=>cite(d,m))})}</text>${ys.map((Y,i)=>{let b=188;const c=x(Y)+x.bandwidth()/2,n=tot(Y);return t.map(k=>{const v=R.get(Y)?.get(k)||0;if(!v)return'';b-=y(v);return`<rect x="${x(Y)}" y="${b}" width="${x.bandwidth()}" height="${y(v)}" fill="${TONE[TY.indexOf(k)]}" opacity="${Y>=S.a&&Y<=S.b?1:.25}"><title>${Y} ${esc(ty(k))}: ${v}</title></rect>`}).join('')+(n&&x.bandwidth()>13?`<text x="${c}" y="${b-5}" text-anchor="middle">${n}</text>`:'')+((ys.at(-1)-Y)%(w<560?3:1)?'':`<text class="m" x="${c}" y="206" text-anchor="middle">${w<760?"’"+String(Y).slice(2):Y}</text>`)}).join('')}</svg>`;
  $('pcNote').textContent=U['s_'+m];
  $('pcKey').innerHTML=t.map(k=>`<span><i style="background:${TONE[TY.indexOf(k)]}"></i>${esc(ty(k))} ${d3.sum(F.filter(d=>d.t===k),d=>cite(d,m))}</span>`).join('')}
/* ---- 화면 갱신 ---- */
const WHAT={paper:()=>tx('w_paper',{x:U['x_'+S.basis],y:U['y_'+S.basis]})+(S.dense?'':' '+U.w_strong),kw:()=>U.w_kw,au:()=>U.w_au,all:()=>U.w_all};
function update(a=.7){build();if(sel&&!node(sel))sel=null;hov=null;tip.hidden=true;
  document.querySelectorAll('#views button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===S.view));document.querySelectorAll('#types button').forEach(b=>b.setAttribute('aria-pressed',S.types.has(b.dataset.t)));
  for(const k of['award','ego','dense','time'])$(k).setAttribute('aria-pressed',k==='ego'?!S.ego:S[k]);for(const k of['size','basis','role','q'])if($(k).value!==S[k])$(k).value=S[k];
  $('basisL').hidden=S.view!=='paper';$('basisL').style.display=$('dense').style.display=S.view==='paper'?'':'none';$('ego').style.display=S.view==='au'||S.view==='all'?'':'none';
  $('what').textContent=WHAT[S.view]();$('cnt').innerHTML=G.nodes.length?tx('counts',{n:G.nodes.length,m:G.links.length+(G.total>G.links.length?` / ${G.total}`:'')})+(S.kw?' · '+tx('kwon',{k:esc(nm(S.kw))}):''):U.empty;
  $('key').innerHTML=FK.map(f=>`<span><i style="background:var(--f-${f})"></i>${esc(D.fields[f])}</span>`).join('')+'<span><i style="border:2px solid var(--ink)"></i>'+U.ring+'</span>';
  side();hist();matrix();pubCite();run(a);toURL()}
function stop(){if(timer){clearInterval(timer);timer=null;$('play').textContent=U.play}}
const mini=t=>`<svg width="12" height="12" viewBox="-7 -7 14 14" aria-hidden="true"><path fill="currentColor" d="${({circle:'M-6,0a6,6 0 1,0 12,0a6,6 0 1,0-12,0',hex:'M6,0L3,5.2L-3,5.2L-6,0L-3-5.2L3-5.2Z',square:'M-5-5H5V5H-5Z',diamond:'M0-7L7,0L0,7L-7,0Z',triangle:'M0-6L6,5H-6Z',down:'M0,6L6-5H-6Z',cross:'M-2-6H2V-2H6V2H2V6H-2V2H-6V-2H-2Z',star:'M0-7L2-2L7-2L3,1L5,6L0,3L-5,6L-3,1L-7-2L-2-2Z'})[SH[t]]}"/></svg>`;
$('types').innerHTML=TY.map(t=>`<button data-t="${t}">${mini(t)}${esc(ty(t))} ${items.filter(d=>d.t===t).length}</button>`).join('');
$('types').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.types.has(b.dataset.t)?S.types.delete(b.dataset.t):S.types.add(b.dataset.t);auto=true;update()};
$('views').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.view=b.dataset.v;S.size=S.view==='kw'||S.view==='au'?'count':'gs';sel=null;auto=true;update(1)};
for(const k of['size','basis','role'])$(k).onchange=e=>{S[k]=e.target.value;auto=true;update(.5)};
let qt;$('q').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{S.q=e.target.value.trim();auto=true;update(.5)},220)};
for(const k of['award','ego','dense','time'])$(k).onclick=()=>{S[k]=!S[k];auto=true;update(.9)};
$('reset').onclick=()=>{stop();S=init();sel=null;auto=true;update(1)};
$('play').onclick=()=>{if(timer)return stop();S.a=Y0;S.b=Y0;$('play').textContent=U.stop;auto=true;update(.4);timer=setInterval(()=>{if(S.b>=Y1)return stop();S.b++;update(.35)},900)};
const size=()=>{const b=$('net').getBoundingClientRect(),d=devicePixelRatio||1;W=b.width;H=b.height;cv.width=W*d;cv.height=H*d;colors();if(auto)fit();draw()};
size();let lw=0;new ResizeObserver(()=>{size();const w=$('hist').clientWidth;if(w!==lw){lw=w;hist();matrix();pubCite();kci()}}).observe($('kg'));
new MutationObserver(()=>{colors();draw()}).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{colors();draw()});
fromURL();update(1);kci();document.fonts?.ready.then(()=>{colors();draw()});
}
