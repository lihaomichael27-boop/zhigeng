"""v53：收藏夹做成封面流（样板 I 定稿）。

- 首页左栏的收藏夹列表换成一排立着的渐变封面：中间一张正对着，盖一层半透明卡片，显示这个收藏夹的
  几篇收藏和核查状态；两边斜着排开，竖写收藏夹名。最后一张是「新建收藏夹」，示例收藏夹也在这排里。
- 切换：点封面、左右箭头、圆点、按住拖动（跟手，松手按速度吸附）、触控板横向滑动、键盘 ← →。
- 封面区域是一个常驻的元素：页面重新渲染时把它原样挂回去，所以转动不会被打断；
  落定 0.26 秒后才切换下面的列表，卡片在看不见时换内容再淡入。
- 原来左栏底部的备份、恢复备份、最近删除、显示示例收藏夹、从知乎收藏夹导入，移到列表下面。
去掉 build_html.py 里 import v53_coverflow 那两行即可撤回（回到 v52 的左栏）。
"""


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


FUNCS = r'''
  // ===== v53：收藏夹封面流 =====
  const CF_COLORS=[['#2F6BFF','#22C55E'],['#7C3AED','#EC4899'],['#2563EB','#22D3EE'],['#6D28D9','#F43F5E'],['#F97316','#EF4444'],['#FB923C','#2563EB']];
  let cfEl=null,cfDeck=null,cfCard=null,cfCovers=[],cfKeys='',cfPos=0,cfDragging=false,cfTimer=null,cfWheelTimer=null,cfDrag=null,cfDragAt=0,cfNewMode=false,cfKeyFocus=false,cfShownKey='';
  const cfClamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
  function cfRgba(h,a){const n=parseInt(h.slice(1),16);return `rgba(${n>>16},${(n>>8)&255},${n&255},${a})`;}
  function libCurrentView(){const own=state.notes.filter(n=>!n.demo),fresh=!own.length&&!lib.items.length;let v=libChosen?libView:(fresh&&!lib.exHidden?LIB_EXF:'');if(v===LIB_EXF&&lib.exHidden)v='';return v;}
  function cfSelectedKey(){if(cfNewMode)return 'new';return libCurrentView()===LIB_EXF?'ex':'f:'+(folder||'');}
  function cfBuildCovers(){
    const own=state.notes.filter(n=>!n.demo),fcount=f=>own.filter(n=>(n.folder||'我的收藏')===f).length+lib.items.filter(i=>(i.folder||'我的收藏')===f).length;
    const list=[{key:'f:',kind:'all',value:'',name:'全部收藏',count:own.length+lib.items.length}];
    libFolders().forEach(f=>list.push({key:'f:'+f,kind:'folder',value:f,name:f,count:fcount(f)}));
    if(!lib.exHidden)list.push({key:'ex',kind:'ex',value:LIB_EXF,name:'示例收藏夹',count:LIB_EX.length});
    list.push({key:'new',kind:'new',value:'',name:'新建收藏夹',count:''});
    return list;
  }
  function cfRowsFor(cov){
    if(cov.kind==='ex')return libRows(true);
    if(cov.kind==='new')return [];
    const sf=folder,ss=search;folder=cov.value;search='';
    try{return libRows(false);}finally{folder=sf;search=ss;}
  }
  function cfMake(){
    cfEl=document.createElement('div');cfEl.className='zg-cf';
    cfEl.innerHTML=`<div class="zg-cf-stage" tabindex="0" role="group" aria-roledescription="封面流" aria-label="收藏夹，用左右方向键切换"><div class="zg-cf-deck"></div></div><button type="button" class="zg-cf-arrow l" data-cf="prev" aria-label="上一个收藏夹">‹</button><button type="button" class="zg-cf-arrow r" data-cf="next" aria-label="下一个收藏夹">›</button><div class="zg-cf-dots" role="tablist" aria-label="选择收藏夹"></div><p class="zg-cf-cap" aria-live="polite"></p>`;
    const stage=cfEl.querySelector('.zg-cf-stage');cfDeck=cfEl.querySelector('.zg-cf-deck');
    stage.addEventListener('pointerdown',e=>{if(e.button!==0)return;cfDrag={x:e.clientX,pos:cfPos,lastX:e.clientX,lastT:performance.now(),v:0,moved:false,id:e.pointerId};});
    stage.addEventListener('pointermove',e=>{const g=cfDrag;if(!g)return;const dx=e.clientX-g.x;if(!g.moved&&Math.abs(dx)<6)return;if(!g.moved){g.moved=true;clearTimeout(cfTimer);cfTimer=null;try{stage.setPointerCapture(g.id);}catch{}}const now=performance.now(),dt=Math.max(1,now-g.lastT);g.v=0.8*((e.clientX-g.lastX)/dt)+0.2*g.v;g.lastX=e.clientX;g.lastT=now;const n=cfCovers.length;let p=g.pos-dx/cfStepPx();if(p<0)p*=0.35;if(p>n-1)p=n-1+(p-(n-1))*0.35;cfPos=p;cfDragging=true;cfUpdate();});
    const up=()=>{const g=cfDrag;cfDrag=null;if(!g||!g.moved)return;cfDragAt=Date.now();const sp=Math.abs(g.v);cfGo(cfPos+cfClamp(-Math.sign(g.v)*Math.max(0,sp-0.4)*120/cfStepPx(),-1.5,1.5));};
    stage.addEventListener('pointerup',up);stage.addEventListener('pointercancel',up);
    stage.addEventListener('wheel',e=>{const dx=Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:0;if(!dx)return;e.preventDefault();clearTimeout(cfWheelTimer);clearTimeout(cfTimer);cfTimer=null;const n=cfCovers.length;cfPos=cfClamp(cfPos+dx/cfStepPx(),-0.35,n-1+0.35);cfDragging=true;cfUpdate();cfWheelTimer=setTimeout(()=>cfGo(cfPos),140);},{passive:false});
    stage.addEventListener('keydown',e=>{const n=Math.round(cfPos);if(e.key==='ArrowLeft'){e.preventDefault();cfKeyFocus=true;cfGo(n-1);}else if(e.key==='ArrowRight'){e.preventDefault();cfKeyFocus=true;cfGo(n+1);}else if(e.key==='Home'){e.preventDefault();cfKeyFocus=true;cfGo(0);}else if(e.key==='End'){e.preventDefault();cfKeyFocus=true;cfGo(cfCovers.length-1);}});
    stage.addEventListener('blur',()=>{cfKeyFocus=false;});
    cfEl.addEventListener('click',e=>{const b=e.target.closest('[data-cf]');if(!b)return;const k=b.dataset.cf,n=Math.round(cfPos);if(k==='prev')cfGo(n-1);else if(k==='next')cfGo(n+1);else if(k==='dot')cfGo(Number(b.dataset.i));});
  }
  function cfStepPx(){return cfEl&&cfEl.clientWidth<720?110:170;}
  function cfBuildPanels(){
    // 颜色跟着收藏夹名走：新增收藏夹时别的封面不变色
    const hue=c=>{if(c.kind==='all')return CF_COLORS.at(0);if(c.kind==='ex')return CF_COLORS.at(5);let h=0;for(const ch of c.name)h=(h*31+ch.codePointAt(0))>>>0;return CF_COLORS.at(1+h%4);};
    cfDeck.innerHTML=cfCovers.map((c,i)=>{const col=hue(c);
      const action=c.kind==='new'?`data-zg="lib-cf-new"`:`data-zg="lib-folder" data-folder="${safe(c.value)}"`;
      return `<button type="button" class="zg-cf-slab${c.kind==='new'?' is-new':''}" ${action} data-i="${i}"><span class="zg-cf-layer side" style="${c.kind==='new'?'':`--c1:${col[0]};--c2:${col[1]};--c0:${cfRgba(col[1],0)}`}"></span><span class="zg-cf-layer front" style="${c.kind==='new'?'':`background:linear-gradient(110deg,${col[0]},${col[1]});box-shadow:0 40px 70px -30px ${cfRgba(col[1],0.6)}`}"></span><span class="zg-cf-name">${safe(c.name)}${c.count!==''?`<span class="n">${c.count}</span>`:''}</span></button>`;}).join('')+'<div class="zg-cf-card" aria-live="polite"></div>';
    cfCard=cfDeck.querySelector('.zg-cf-card');
    cfEl.querySelector('.zg-cf-dots').innerHTML=cfCovers.map((c,i)=>`<button type="button" role="tab" class="zg-cf-dot" data-cf="dot" data-i="${i}" aria-label="${safe(c.name)}"></button>`).join('');
  }
  // 位置连续：|d| 在 0–1 之间从正面平滑转到侧面，拖动时每一帧都跟手
  function cfUpdate(){
    if(!cfEl)return;
    const narrow=cfEl.clientWidth>0&&cfEl.clientWidth<720,W=narrow?300:520,gap=narrow?20:90,step=narrow?22:74,maxSide=narrow?2:3,near=Math.round(cfPos);
    cfDeck.classList.toggle('is-dragging',cfDragging);
    [...cfDeck.querySelectorAll('.zg-cf-slab')].forEach((el,i)=>{
      const d=i-cfPos,a=Math.abs(d),sg=d<0?-1:1,t=Math.min(1,a);
      const tx=a<=1?sg*(W/2+gap)*t:sg*(W/2+gap+(a-1)*step),tz=a<=1?40-130*t:-90-(a-1)*40,ry=-sg*72*t;
      const op=a<=1?1:cfClamp(1-(a-1)*0.14,0,1)*cfClamp(maxSide+1-a,0,1);
      el.style.transform=`translate(-50%,-50%) translate3d(${tx.toFixed(1)}px,0,${tz.toFixed(1)}px) rotateY(${ry.toFixed(2)}deg)`;
      el.style.opacity=op.toFixed(3);el.style.pointerEvents=op>0.05?'auto':'none';
      el.classList.toggle('is-left',d<0);el.classList.toggle('is-right',d>=0);
      el.setAttribute('aria-current',i===near?'true':'false');
      el.setAttribute('aria-label',i===near?'当前：'+cfCovers[i].name:'切换到「'+cfCovers[i].name+'」');
      el.tabIndex=-1;
      const side=el.querySelector('.side'),front=el.querySelector('.front'),name=el.querySelector('.zg-cf-name');
      side.style.opacity=el.classList.contains('is-new')?'1':t.toFixed(3);
      side.style.setProperty('--dir',d<0?'90deg':'270deg');
      front.style.opacity=el.classList.contains('is-new')?'0':(1-t).toFixed(3);
      name.style.opacity=cfClamp(a*1.4-0.2,0,1).toFixed(3);
    });
    [...cfEl.querySelectorAll('.zg-cf-dot')].forEach((b,i)=>{b.classList.toggle('is-on',i===near);b.setAttribute('aria-selected',String(i===near));});
    const cap=cfEl.querySelector('.zg-cf-cap');if(cap)cap.textContent=`第 ${near+1} / ${cfCovers.length} 个 · ${cfCovers[near]?.name||''}　拖动、滑动或 ← → 切换`;
    cfEl.querySelector('[data-cf="prev"]').disabled=near<=0;cfEl.querySelector('[data-cf="next"]').disabled=near>=cfCovers.length-1;
    if(cfCard){const settled=!cfDragging&&!cfTimer&&Math.abs(cfPos-cfCovers.findIndex(c=>c.key===cfShownKey))<0.001;
      cfCard.style.opacity=settled?'1':cfDragging?String(Math.max(0,1-Math.abs(cfPos-cfCovers.findIndex(c=>c.key===cfShownKey))*3)):'0';
      cfCard.style.transform=settled?'translate3d(0,0,80px)':'translate3d(0,8px,80px) scale(.985)';}
  }
  function cfRenderCard(key){
    const cov=cfCovers.find(c=>c.key===key);if(!cov||!cfCard)return;cfShownKey=key;
    if(cov.kind==='new'){cfCard.className='zg-cf-card is-new';cfCard.innerHTML=`<div class="zg-cf-top"><span>新建</span></div><h2>新建收藏夹</h2><p class="zg-cf-sum">给一类收藏起个名字，例如「Excel 函数」。建好后它会出现在这排封面里。</p><div class="zg-cf-foot">${button('新建收藏夹','new-folder','','primary')}</div>`;return;}
    const rows=cfRowsFor(cov),cnt=k=>rows.filter(r=>r.k===k).length;
    const sum=rows.length?rows.length+' 篇'+(cnt('bad')?' · '+cnt('bad')+' 篇有说法与资料不符':'')+(cnt('new')?' · '+cnt('new')+' 篇还没整理':'')+(cnt('ok')?' · '+cnt('ok')+' 篇都有依据':''):'还没有收藏';
    const prev=rows.slice(0,3).map(r=>`<div class="zg-cf-prow"><span class="t">${safe(r.title)}</span><span class="zg-cf-pp p-${r.k}">${safe(libPill(r))}</span></div>`).join('');
    const kicker=cov.kind==='ex'?'2026-11-29 真实核查结果':cov.kind==='all'?'所有收藏':'收藏夹';
    cfCard.className='zg-cf-card';
    cfCard.innerHTML=`<div class="zg-cf-top"><span>${kicker}</span>${cov.kind==='ex'?'<span class="zg-cf-tag">示例</span>':''}</div><h2>${safe(cov.name)}</h2><p class="zg-cf-sum">${safe(sum)}</p><div class="zg-cf-prows">${prev}</div><div class="zg-cf-foot">${button('看下面的列表','lib-cf-open','','zg-cf-open')}<span class="zg-cf-hint">拖动、滑动或 ← → 切换</span></div>`;
  }
  // 落到第 i 张：封面立刻转过去；卡片先淡出，0.26 秒后切换收藏夹并重新渲染（封面元素原样保留）
  function cfGo(i){
    if(!cfCovers.length)return;
    const a=cfClamp(Math.round(i),0,cfCovers.length-1),cov=cfCovers[a];
    clearTimeout(cfTimer);cfTimer=null;cfPos=a;cfDragging=false;
    if(cov.key===cfShownKey&&cov.key===cfSelectedKey()){cfUpdate();return;}
    cfTimer=setTimeout(()=>{cfTimer=null;cfApply(cov);},260);
    cfUpdate();
  }
  function cfApply(cov){
    if(cov.kind==='new'){cfNewMode=true;cfRenderCard('new');cfUpdate();return;}
    cfNewMode=false;
    if(cov.kind==='ex'){libView=LIB_EXF;folder='';}else{libView='';folder=cov.value;}
    libChosen=true;libFilter='all';libPicked=[];libExpanded=false;libMoveOpen=false;
    render();
  }
  // 每次渲染后把常驻的封面挂回占位处
  function cfMount(){
    const slot=host.querySelector('#zg-cf-slot');
    if(!slot)return;
    if(!cfEl)cfMake();
    const covers=cfBuildCovers(),keys=covers.map(c=>c.key+'|'+c.count).join(',');
    cfCovers=covers;
    slot.replaceWith(cfEl);
    if(keys!==cfKeys){cfKeys=keys;cfBuildPanels();cfShownKey='';}
    if(!cfTimer&&!cfDragging){
      const target=Math.max(0,cfCovers.findIndex(c=>c.key===cfSelectedKey()));
      if(cfNewMode&&target===0&&!cfCovers.some(c=>c.key==='new'))cfNewMode=false;
      cfPos=target;cfRenderCard(cfCovers[target].key);
    }
    cfUpdate();
    if(cfKeyFocus)cfEl.querySelector('.zg-cf-stage').focus({preventScroll:true});
  }
'''

CSS = r'''
<style id="zg-v53">
/* === v53：收藏夹封面流 === */
.zg-lib.zg-lib-cf{grid-template-columns:minmax(0,1fr) 320px;grid-template-areas:"add add" "cf cf" "main aside"}
.zg-lib-cf .zg-lib-rail{display:none}
.zg-lib-cf .zg-lib-add{grid-area:add;padding:24px 28px 4px}
.zg-cf-band{grid-area:cf;min-width:0;position:relative}
.zg-lib-cf .zg-lib-aside{border-top:1px solid #E4E8EE}
.zg-lib-cf .zg-lib-main{border-top:1px solid #E4E8EE}
.zg-cf{position:relative;padding:4px 0 10px}
.zg-cf-stage{position:relative;height:410px;perspective:1400px;perspective-origin:50% 45%;outline:none;touch-action:pan-y;user-select:none;-webkit-user-select:none;cursor:grab;overflow:hidden}
.zg-cf-stage:active{cursor:grabbing}
.zg-cf-stage:focus-visible{box-shadow:inset 0 0 0 2px var(--zg-blue)}
.zg-cf-deck{position:absolute;inset:0;transform-style:preserve-3d}
.zg-cf-slab{position:absolute;left:50%;top:50%;width:520px;height:330px;border:0;padding:0;margin:0;background:none;border-radius:8px;cursor:pointer;transform-origin:50% 50%;transition:transform .8s cubic-bezier(.16,1,.3,1),opacity .6s cubic-bezier(.16,1,.3,1);will-change:transform,opacity;backface-visibility:hidden;font:inherit;color:#fff}
.zg-cf-slab:focus-visible{outline:3px solid var(--zg-blue);outline-offset:4px}
.zg-cf-layer{position:absolute;inset:0;border-radius:8px;transition:opacity .6s cubic-bezier(.16,1,.3,1);will-change:opacity}
.zg-cf-layer.side{background:linear-gradient(var(--dir,90deg),var(--c1) 0%,var(--c2) 62%,var(--c0) 100%)}
.zg-cf-slab.is-new .zg-cf-layer.side{background:rgba(255,255,255,.96);border:2px dashed rgba(29,91,214,.45);box-sizing:border-box}
.zg-cf-name{position:absolute;top:24px;bottom:24px;writing-mode:vertical-rl;font-size:15px;font-weight:600;letter-spacing:.08em;color:rgba(255,255,255,.95);text-shadow:0 1px 8px rgba(0,0,0,.18);transition:opacity .45s ease;display:flex;align-items:center;gap:8px}
.zg-cf-name .n{font-size:12px;font-weight:500;opacity:.85}
.zg-cf-slab.is-left .zg-cf-name{left:20px}.zg-cf-slab.is-right .zg-cf-name{right:20px}
.zg-cf-slab.is-new .zg-cf-name{color:var(--zg-blue);text-shadow:none}
.zg-cf-deck.is-dragging .zg-cf-slab,.zg-cf-deck.is-dragging .zg-cf-layer,.zg-cf-deck.is-dragging .zg-cf-name{transition:none}
.zg-cf-card{position:absolute;left:50%;top:50%;width:468px;height:294px;margin:-159px 0 0 -234px;box-sizing:border-box;padding:22px 24px 20px;border-radius:12px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.38);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#fff;display:flex;flex-direction:column;gap:10px;z-index:5;opacity:0;transition:opacity .3s ease,transform .55s cubic-bezier(.16,1,.3,1);will-change:opacity,transform;pointer-events:none}
.zg-cf-card .zg-btn,.zg-cf-card button{pointer-events:auto}
.zg-cf-deck.is-dragging .zg-cf-card{transition:opacity .12s linear}
.zg-cf-top{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:13px;color:rgba(255,255,255,.9)}
.zg-cf-tag{font-size:12px;font-weight:600;padding:3px 8px;border-radius:999px;background:rgba(255,255,255,.22)}
.zg-cf-card h2{margin:0;font-family:var(--zg-serif);font-size:26px;line-height:1.25;font-weight:700;color:#fff;text-shadow:0 1px 10px rgba(0,0,0,.15)}
.zg-cf-sum{margin:0;font-size:13.5px;color:rgba(255,255,255,.92)}
.zg-cf-prows{display:flex;flex-direction:column;gap:6px}
.zg-cf-prow{display:flex;align-items:center;gap:10px;padding:7px 10px;border-radius:8px;background:rgba(255,255,255,.16);font-size:13.5px}
.zg-cf-prow .t{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.zg-cf-pp{flex:none;font-size:12px;font-weight:600;padding:2px 8px;border-radius:999px;background:#fff}
.zg-cf-pp.p-bad{color:var(--zg-danger)}.zg-cf-pp.p-todo{color:var(--zg-warning)}.zg-cf-pp.p-weak,.zg-cf-pp.p-new{color:#5D6B7E}.zg-cf-pp.p-ok{color:var(--zg-green)}
.zg-cf-foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:10px}
.zg-cf-card .zg-cf-open{background:#fff;color:var(--zg-ink);border-color:#fff;min-height:38px}
.zg-cf-hint{font-size:12.5px;color:rgba(255,255,255,.85)}
.zg-cf-card.is-new{background:#fff;border:1px solid #DCE2EA;color:var(--zg-ink);backdrop-filter:none;-webkit-backdrop-filter:none}
.zg-cf-card.is-new h2{color:var(--zg-ink);text-shadow:none}.zg-cf-card.is-new .zg-cf-sum,.zg-cf-card.is-new .zg-cf-top{color:var(--zg-muted)}
.zg-cf-arrow{position:absolute;top:205px;margin-top:-22px;width:44px;height:44px;border-radius:50%;border:1px solid #DCE2EA;background:rgba(255,255,255,.92);color:var(--zg-ink);font-size:22px;line-height:1;cursor:pointer;z-index:20;display:inline-flex;align-items:center;justify-content:center;box-shadow:0 6px 18px -10px rgba(16,24,40,.4)}
.zg-cf-arrow:hover{border-color:var(--zg-blue);color:var(--zg-blue)}.zg-cf-arrow[disabled]{opacity:.35;cursor:default}
.zg-cf-arrow.l{left:20px}.zg-cf-arrow.r{right:20px}
.zg-cf-dots{display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap}
.zg-cf-dot{border:0;padding:0;width:8px;height:8px;border-radius:999px;background:#C9D1DC;cursor:pointer;transition:width .5s cubic-bezier(.16,1,.3,1),background .3s ease}
.zg-cf-dot.is-on{width:26px;background:var(--zg-blue)}
.zg-cf-cap{text-align:center;font-size:12.5px;color:#7A8698;margin:8px 0 0}
.zg-lib-list.zg-lib-in{animation:zgLibIn2 .5s both cubic-bezier(.16,1,.3,1)}
@keyframes zgLibIn2{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.zg-lib-tools{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;padding-top:14px;border-top:1px dashed #E4E8EE;font-size:12.5px;color:#7A8698}
.zg-lib-tools p{margin:0 6px 0 0}.zg-lib-tools .zg-btn{min-height:30px;padding:0 8px;font-size:12.5px}
@container (max-width:1100px){
  .zg-lib.zg-lib-cf{grid-template-columns:minmax(0,1fr);grid-template-areas:"add" "cf" "cont" "main" "demo" "hot"}
  .zg-lib-cf .zg-lib-main{border-top:0}
}
@container (max-width:720px){
  .zg-lib.zg-lib-cf{grid-template-areas:"add" "cf" "cont" "main" "demo" "hot"}
  .zg-lib-cf .zg-lib-add{padding:18px 16px 4px}
  .zg-cf-stage{height:320px}
  .zg-cf-slab{width:300px;height:250px}
  .zg-cf-card{width:270px;height:226px;margin:-123px 0 0 -135px;padding:16px;gap:8px}
  .zg-cf-card h2{font-size:20px}
  .zg-cf-prow:nth-child(n+2),.zg-cf-hint{display:none}
  .zg-cf-arrow{display:none}
}
@media (prefers-reduced-motion:reduce){.zg-cf-slab,.zg-cf-layer,.zg-cf-name,.zg-cf-card,.zg-cf-dot{transition:none}.zg-lib-list.zg-lib-in{animation:none}}
</style>
'''


def apply(s):
    s = rep(s, '\n  function libAction(action,el,id){', FUNCS + '\n  function libAction(action,el,id){')
    # 点封面（或测试里直接点收藏夹）时走封面流的转场
    s = rep(s, "    if(action==='lib-folder'){const f=el.dataset.folder||'';if(f===LIB_EXF){libView=LIB_EXF;folder='';}else{libView='';folder=f;}libChosen=true;libFilter='all';libPicked=[];libExpanded=false;libMoveOpen=false;render();return true;}",
            "    if(action==='lib-folder'){if(Date.now()-cfDragAt<300)return true;const f=el.dataset.folder||'';const i=cfCovers.findIndex(c=>c.kind!=='new'&&(f===LIB_EXF?c.kind==='ex':c.value===f&&c.kind!=='ex'));if(cfEl&&cfEl.isConnected&&i>=0){cfGo(i);return true;}if(f===LIB_EXF){libView=LIB_EXF;folder='';}else{libView='';folder=f;}cfNewMode=false;libChosen=true;libFilter='all';libPicked=[];libExpanded=false;libMoveOpen=false;render();return true;}\n"
            "    if(action==='lib-cf-new'){if(Date.now()-cfDragAt<300)return true;cfGo(cfCovers.length-1);return true;}\n"
            "    if(action==='lib-cf-open'){const l=host.querySelector('.zg-lib-list');if(l){l.scrollIntoView({behavior:'smooth',block:'start'});setTimeout(()=>l.querySelector('.zg-lib-title, .zg-lib-tab')?.focus({preventScroll:true}),400);}return true;}")
    # 首页布局：去掉左栏，收藏夹封面流放在添加收藏下面；工具移到列表下面
    s = rep(s, "    return `<div class=\"zg-lib-wrap\"><div class=\"zg-lib\" data-v52>${rail}<div class=\"zg-lib-main\">${alerts}${add}${list}${showBand?'':homeNodeBanner()}</div>${aside}</div></div>`;",
            "    const tools=`<div class=\"zg-lib-tools\"><p>收藏和整理结果保存在这个浏览器里，换设备不会同步。</p>${own.length?button('备份','backup','','text'):''}${button('恢复备份','import-backup','','text')}${state.trash.length?button('最近删除','toggle-trash','','text'):''}${lib.exHidden?button('显示示例收藏夹','lib-ex-show','','text'):''}${nativeFolderEntry()}</div>`;\n"
            "    return `<div class=\"zg-lib-wrap\"><div class=\"zg-lib zg-lib-cf\" data-v52>${add}<section class=\"zg-cf-band\" aria-label=\"收藏夹\"><div id=\"zg-cf-slot\"></div></section><div class=\"zg-lib-main\">${alerts}${list.replace('class=\"zg-lib-list\"','class=\"zg-lib-list zg-lib-in\"')}${tools}${showBand?'':homeNodeBanner()}</div>${aside}</div></div>`;")
    # 新建收藏夹后离开「新建」封面
    s = rep(s, "folder=name;libChosen=true;libView='';closeModal();render();}return;}",
            "folder=name;libChosen=true;libView='';cfNewMode=false;closeModal();render();}return;}")
    # 每次渲染后挂回封面
    s = rep(s, "</footer>`;", "</footer>`;cfMount();")
    s = rep(s, '</head>', CSS + '</head>')
    return s
