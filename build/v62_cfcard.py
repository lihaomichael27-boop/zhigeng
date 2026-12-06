"""v62：首页收藏夹封面照样板 O 升级（封面流的样子和切换方式不变，下面的列表也不变）。

1. 每个收藏夹可以自定义封面颜色：中间卡片右上角「颜色」，任意取色，两侧竖条和中间大卡一起变；
   「恢复默认」改回原来的配色。颜色浅时卡片上的文字自动换成深色。颜色存在浏览器的 zhigeng-cf-colors-v1 里。
2. 中间卡片按收藏顺序列出收藏夹里的全部文章：默认露出前 3 篇，更多的在卡片里往下滚动。
3. 每篇标出对应的知识节点状态（可靠结论 / 差一步 / 草稿 / 单篇线索 / 工具清单 / 未整理），
   点一下跳到知识节点页并定位到那张卡；示例收藏夹的文章没有知识节点，标核查状态，点开看核查结果；
   还没整理的点一下开始整理。
去掉 build_html.py 里 import v62_cfcard 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v62 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


HELPERS = r'''  // ===== v62：封面颜色、文章列表、知识节点状态 =====
  const CF_COLOR_KEY='zhigeng-cf-colors-v1';
  function cfColors(){try{const v=JSON.parse(localStorage.getItem(CF_COLOR_KEY)||'{}');return v&&typeof v==='object'?v:{};}catch{return {};}}
  function cfColorOf(key){const v=cfColors()[key];return /^#[0-9a-f]{6}$/i.test(v||'')?v.toLowerCase():'';}
  function cfSaveColor(key,v){const m=cfColors();if(v)m[key]=v;else delete m[key];try{localStorage.setItem(CF_COLOR_KEY,JSON.stringify(m));}catch{}}
  function cfMix(h,w){const n=parseInt(h.slice(1),16),c=[n>>16,(n>>8)&255,n&255].map(v=>Math.round(v+(255-v)*w));return '#'+c.map(v=>v.toString(16).padStart(2,'0')).join('');}
  function cfLum(h){const n=parseInt(h.slice(1),16);return [n>>16,(n>>8)&255,n&255].map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}).reduce((s,v,i)=>s+v*[0.2126,0.7152,0.0722][i],0);}
  function cfIsLight(col){return (cfLum(col[0])+cfLum(col[1]))/2>0.45;}
  function cfPairFor(c){
    const cc=cfColorOf(c.key);if(cc)return [cc,cfMix(cc,.38)];
    if(c.kind==='all')return CF_COLORS.at(0);if(c.kind==='ex')return CF_COLORS.at(5);
    let h=0;for(const ch of c.name)h=(h*31+ch.codePointAt(0))>>>0;return CF_COLORS.at(1+h%4);
  }
  function cfNodeMap(){
    const m=new Map();
    try{
      const cat=C.buildKnowledgeCatalog(state.notes.filter(n=>!n.demo),state.nodeState,{includeDemo:false});
      const rank=n=>n.level==='L3'?5:n.subStatus==='quasi_l3'?4:n.level==='L2'?3:n.level==='L1'?2:1;
      [...C.arr(cat.l3Visible),...C.arr(cat.l3Archived),...C.arr(cat.quasiL3),...C.arr(cat.l2Visible),...C.arr(cat.l1Clues),...C.arr(cat.indexes)].forEach(n=>{const o=m.get(n.noteId);if(!o||rank(n)>rank(o))m.set(n.noteId,n);});
    }catch{}
    return m;
  }
  function cfRowState(r,nodes){
    if(r.ex)return {k:r.k,label:libPill(r),action:`data-zg="lib-ex-open" ${dataId(r.id)}`,hint:'点一下看核查结果'};
    if(r.pending)return {k:'new',label:'未整理',action:`data-zg="lib-run-one" ${dataId(r.id)}`,hint:'点一下开始整理核查'};
    const n=nodes.get(r.id);
    if(n){
      const st=n.level==='L3'?['ok','可靠结论']:n.subStatus==='quasi_l3'?['near','差一步']:n.level==='L2'?['draft','草稿']:n.level==='L1'?['clue','单篇线索']:['clue','工具清单'];
      return {k:'n-'+st[0],label:st[1],action:`data-zg="nodes-focus" data-node-key="${safe(n.key)}" data-demo=""`,hint:'点一下跳到它的知识节点'};
    }
    return {k:r.live?r.k:'new',label:r.live?libPill(r):'未整理',action:`data-zg="note" ${dataId(r.id)}`,hint:'点一下打开整理结果'};
  }
  function cfApplyColorLive(key){
    const i=cfCovers.findIndex(c=>c.key===key);if(i<0||!cfDeck)return;
    const cov=cfCovers[i],col=cfPairFor(cov),light=cfIsLight(col),el=cfDeck.querySelectorAll('.zg-cf-slab')[i];
    if(el&&cov.kind!=='new'){
      const side=el.querySelector('.side'),front=el.querySelector('.front');
      side.style.setProperty('--c1',col[0]);side.style.setProperty('--c2',col[1]);side.style.setProperty('--c0',cfRgba(col[1],0));
      front.style.background=`linear-gradient(110deg,${col[0]},${col[1]})`;front.style.boxShadow=`0 40px 70px -30px ${cfRgba(col[1],0.6)}`;
      el.classList.toggle('is-light',light);
    }
    if(cfCard&&cfShownKey===key){
      cfCard.classList.toggle('is-light',light);
      const cur=cfColorOf(key)||col[0];
      cfCard.querySelectorAll('.zg-cf-colorbtn .dot').forEach(d=>{d.style.background=cur;});
      cfCard.querySelectorAll('.zg-cf-pop .hex').forEach(h=>{h.textContent=cur;});
      const inp=cfCard.querySelector('[data-cf-color]');if(inp&&inp.value.toLowerCase()!==cur)inp.value=cur;
    }
  }
'''

CARD = r'''  function cfRenderCard(key){
    const cov=cfCovers.find(c=>c.key===key);if(!cov||!cfCard)return;cfShownKey=key;
    if(cov.kind==='new'){cfCard.className='zg-cf-card is-new';cfCard.innerHTML=`<div class="zg-cf-top"><span>新建</span></div><h2>新建收藏夹</h2><p class="zg-cf-sum">给一类收藏起个名字，例如「basketball」。建好后可以点「颜色」给它挑一个封面颜色。</p><div class="zg-cf-foot">${button('新建收藏夹','new-folder','','primary')}</div>`;return;}
    const rows0=cfRowsFor(cov);
    const rows=cov.kind==='ex'?rows0.slice().sort((a,b)=>LIB_EX.findIndex(e=>e.id===a.id)-LIB_EX.findIndex(e=>e.id===b.id)):rows0;
    const nodes=cov.kind==='ex'?new Map():cfNodeMap();
    const states=rows.map(r=>cfRowState(r,nodes));
    let sum;
    if(!rows.length)sum='0 篇';
    else if(cov.kind==='ex'){const cnt=k=>rows.filter(r=>r.k===k).length;sum=rows.length+' 篇'+(cnt('bad')?' · '+cnt('bad')+' 篇有说法与资料不符':'')+(cnt('ok')?' · '+cnt('ok')+' 篇都有依据':'');}
    else{const by=l=>states.filter(s=>s.label===l).length,bad=rows.filter(r=>r.k==='bad').length;sum=[rows.length+' 篇',...['可靠结论','差一步','草稿','单篇线索','未整理'].filter(l=>by(l)).map(l=>l+' '+by(l)),...(bad?[bad+' 篇有说法与资料不符']:[])].join(' · ');}
    const items=rows.map((r,i)=>{const st=states[i];return `<button type="button" class="zg-cf-prow" role="listitem" ${st.action} aria-label="${safe(r.title+'，'+st.label+'。'+st.hint)}"><span class="i" aria-hidden="true">${i+1}</span><span class="t">${safe(r.title)}</span><span class="zg-cf-pp p-${st.k}">${safe(st.label)}</span></button>`;}).join('');
    const col=cfPairFor(cov),light=cfIsLight(col),cur=cfColorOf(cov.key)||col[0];
    const kicker=cov.kind==='ex'?'2026-11-29 真实核查结果 · 示例':cov.kind==='all'?'所有收藏':'收藏夹';
    cfCard.className='zg-cf-card'+(light?' is-light':'');
    cfCard.innerHTML=`<div class="zg-cf-top"><span>${kicker}</span><button type="button" class="zg-cf-colorbtn" data-cf="color" aria-expanded="false" aria-label="${safe('修改「'+cov.name+'」的封面颜色')}"><span class="dot" style="background:${cur}"></span>颜色</button><div class="zg-cf-pop" hidden><label for="zg-cf-color">「${safe(cov.name)}」的封面颜色</label><input id="zg-cf-color" type="color" value="${cur}" data-cf-color="${safe(cov.key)}"><div class="row"><span class="hex">${cur}</span><button type="button" class="tiny" data-cf="color-reset" data-key="${safe(cov.key)}">恢复默认</button></div><p>颜色浅时，卡片上的文字会自动换成深色。颜色保存在这个浏览器里。</p></div></div><h2>${safe(cov.name)}</h2><p class="zg-cf-sum">${safe(sum)}</p>${rows.length?`<div class="zg-cf-plist" role="list" aria-label="${safe('「'+cov.name+'」里的文章，按收藏顺序')}">${items}</div>${rows.length>3?`<p class="zg-cf-more">在卡片里往下滚，还有 ${rows.length-3} 篇</p>`:''}`:`<div class="zg-cf-empty"><strong>还没有收藏</strong><span>在上面粘贴链接，收藏时放进「${safe(cov.name)}」。</span></div>`}<div class="zg-cf-foot">${button('看下面的列表','lib-cf-open','','zg-cf-open')}<span class="zg-cf-hint">${cov.kind==='ex'?'点文章看核查结果':'点文章 → 跳到它的知识节点'}</span></div>`;
  }
'''

CSS = r'''
<style id="zg-v62">
/* === v62：封面卡片放下文章列表、颜色可改 === */
.zg-cf-stage{height:500px}
.zg-cf-slab{height:412px}
.zg-cf-card{height:378px;margin:-199px 0 0 -234px;gap:9px;padding:20px 22px 18px}
.zg-cf-arrow{top:250px}
.zg-cf-top{position:relative}
.zg-cf-colorbtn{pointer-events:auto;display:inline-flex;align-items:center;gap:7px;min-height:32px;padding:0 12px 0 6px;border-radius:999px;border:1px solid rgba(255,255,255,.55);background:rgba(255,255,255,.18);color:inherit;font:inherit;font-size:13px;cursor:pointer}
.zg-cf-colorbtn:hover{background:rgba(255,255,255,.3)}
.zg-cf-colorbtn .dot{width:18px;height:18px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.12)}
.zg-cf-pop{pointer-events:auto;position:absolute;right:0;top:40px;z-index:9;width:250px;box-sizing:border-box;padding:14px;border-radius:12px;background:#fff;color:var(--zg-ink);box-shadow:0 18px 40px -12px rgba(16,24,40,.35);display:flex;flex-direction:column;gap:10px;font-size:13px;text-align:left}
.zg-cf-pop[hidden]{display:none}
.zg-cf-pop label{font-weight:600}
.zg-cf-pop input[type=color]{width:100%;height:44px;border:1px solid var(--zg-line);border-radius:8px;padding:2px;background:#fff;cursor:pointer}
.zg-cf-pop .row{display:flex;justify-content:space-between;align-items:center;gap:8px}
.zg-cf-pop .hex{font-family:"SF Mono",Menlo,Consolas,monospace;color:var(--zg-muted)}
.zg-cf-pop .tiny{border:0;background:transparent;color:var(--zg-blue);font:inherit;font-size:13px;min-height:32px;padding:0 4px;cursor:pointer}
.zg-cf-pop p{margin:0;color:var(--zg-muted);line-height:1.6}
.zg-cf-plist{pointer-events:auto;display:flex;flex-direction:column;gap:6px;height:146px;overflow-y:auto;padding-right:6px;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.6) transparent;overscroll-behavior:contain}
.zg-cf-card .zg-cf-prow{flex:none;width:100%;min-height:44px;box-sizing:border-box;border:0;text-align:left;font:inherit;font-size:13.5px;color:inherit;cursor:pointer;padding:0 10px}
.zg-cf-card .zg-cf-prow:hover{background:rgba(255,255,255,.3)}
.zg-cf-prow .i{flex:none;width:18px;font-size:12px;opacity:.8;text-align:right}
.zg-cf-pp.p-n-ok{color:var(--zg-green)}.zg-cf-pp.p-n-near{color:var(--zg-blue)}.zg-cf-pp.p-n-draft{color:var(--zg-warning)}.zg-cf-pp.p-n-clue{color:#5D6B7E}
.zg-cf-pp.p-new{color:#5D6B7E;box-shadow:inset 0 0 0 1px #DCE2EA}
.zg-cf-more{margin:0;font-size:12.5px;opacity:.88}
.zg-cf-empty{height:146px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;gap:6px;padding:0 16px;border-radius:10px;border:1px dashed rgba(255,255,255,.6);font-size:14px}
.zg-cf-empty strong{font-size:15px}
.zg-cf-card.is-light{color:var(--zg-ink);background:rgba(255,255,255,.34);border-color:rgba(255,255,255,.7)}
.zg-cf-card.is-light h2{color:var(--zg-ink);text-shadow:none}
.zg-cf-card.is-light .zg-cf-top,.zg-cf-card.is-light .zg-cf-sum,.zg-cf-card.is-light .zg-cf-hint{color:rgba(25,42,60,.85)}
.zg-cf-card.is-light .zg-cf-colorbtn{border-color:rgba(25,42,60,.25);background:rgba(255,255,255,.55)}
.zg-cf-card.is-light .zg-cf-prow{background:rgba(255,255,255,.6)}
.zg-cf-card.is-light .zg-cf-prow:hover{background:rgba(255,255,255,.85)}
.zg-cf-card.is-light .zg-cf-plist{scrollbar-color:rgba(25,42,60,.35) transparent}
.zg-cf-card.is-light .zg-cf-empty{border-color:rgba(25,42,60,.3)}
.zg-cf-slab.is-light .zg-cf-name{color:rgba(25,42,60,.9);text-shadow:none}
@container (max-width:720px){
  .zg-cf-stage{height:430px}
  .zg-cf-slab{width:300px;height:352px}
  .zg-cf-card{width:278px;height:322px;margin:-171px 0 0 -139px;padding:14px;gap:7px}
  .zg-cf-plist,.zg-cf-empty{height:98px}
  .zg-cf-card .zg-cf-prow:nth-child(n+2){display:flex}
  .zg-cf-pop{width:224px}
}
</style>
'''


def apply(s):
    s = rep(s, '  function cfMake(){', HELPERS + '  function cfMake(){')
    s = rep(s, "const hue=c=>{if(c.kind==='all')return CF_COLORS.at(0);if(c.kind==='ex')return CF_COLORS.at(5);let h=0;for(const ch of c.name)h=(h*31+ch.codePointAt(0))>>>0;return CF_COLORS.at(1+h%4);};",
            "const hue=cfPairFor;")
    s = rep(s, "return `<button type=\"button\" class=\"zg-cf-slab${c.kind==='new'?' is-new':''}\" ${action} data-i=\"${i}\">",
            "return `<button type=\"button\" class=\"zg-cf-slab${c.kind==='new'?' is-new':''}${c.kind!=='new'&&cfIsLight(col)?' is-light':''}\" ${action} data-i=\"${i}\">")
    # 中间卡片：整段换掉
    start = s.find('  function cfRenderCard(key){')
    end = s.find('  // 落到第 i 张：', start)
    if start < 0 or end < 0 or s.count('  function cfRenderCard(key){') != 1 or end - start > 4000:
        sys.exit('v62 anchor: cfRenderCard')
    s = s[:start] + CARD + s[end:]
    # 颜色弹层、输入框里不触发拖动和方向键切换
    s = rep(s, "stage.addEventListener('pointerdown',e=>{if(e.button!==0)return;cfDrag=",
            "stage.addEventListener('pointerdown',e=>{if(e.button!==0)return;if(e.target.closest('.zg-cf-pop,.zg-cf-colorbtn,.zg-cf-plist,input'))return;cfDrag=")
    s = rep(s, "stage.addEventListener('keydown',e=>{const n=Math.round(cfPos);",
            "stage.addEventListener('keydown',e=>{if(e.target.closest('input,.zg-cf-pop'))return;const n=Math.round(cfPos);")
    s = rep(s, "cfEl.addEventListener('click',e=>{const b=e.target.closest('[data-cf]');if(!b)return;const k=b.dataset.cf,n=Math.round(cfPos);",
            "cfEl.addEventListener('click',e=>{const b=e.target.closest('[data-cf]');if(!b)return;const k=b.dataset.cf,n=Math.round(cfPos);"
            "if(k==='color'){const pop=b.parentElement.querySelector('.zg-cf-pop');if(pop){pop.hidden=!pop.hidden;b.setAttribute('aria-expanded',String(!pop.hidden));if(!pop.hidden)pop.querySelector('input')?.focus();}return;}"
            "if(k==='color-reset'){cfSaveColor(b.dataset.key,'');cfApplyColorLive(b.dataset.key);return;}")
    s = rep(s, "stage.addEventListener('blur',()=>{cfKeyFocus=false;});",
            "stage.addEventListener('blur',()=>{cfKeyFocus=false;});\n    cfEl.addEventListener('input',e=>{const inp=e.target.closest('[data-cf-color]');if(!inp)return;cfSaveColor(inp.dataset.cfColor,inp.value);cfApplyColorLive(inp.dataset.cfColor);});\n    cfEl.addEventListener('keydown',e=>{if(e.key==='Escape'){const pop=cfEl.querySelector('.zg-cf-pop:not([hidden])');if(pop){pop.hidden=true;cfEl.querySelector('.zg-cf-colorbtn')?.setAttribute('aria-expanded','false');cfEl.querySelector('.zg-cf-colorbtn')?.focus();}}});")
    # 跳到知识节点时，卡片如果在收起的「进阶」里，先展开再滚过去
    s = rep(s, "setTimeout(()=>document.getElementById('node-'+focusedNodeKey)?.scrollIntoView?.({behavior:'smooth',block:'center'}),60);return;}",
            "setTimeout(()=>{const card=document.getElementById('node-'+focusedNodeKey);card?.closest('details')?.setAttribute('open','');card?.scrollIntoView?.({behavior:'smooth',block:'center'});},60);return;}")
    return rep(s, '</head>', CSS + '</head>')
