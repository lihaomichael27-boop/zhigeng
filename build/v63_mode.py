"""v63：开场选择页 + 示例模式 + 顶部的模式切换。

1. 第一次打开网站（还没选过模式），整页蒙一层半透明遮罩，中间两张大卡片二选一：
   「以示例模式开始」/「连接自己的知乎」。卡片有悬停、选中、进入和离开的动画；
   键盘 ← → 选择、回车确认。地址后面加 #welcome 可以随时再打开这一页（路演时用）。
2. 示例模式用另一套浏览器存储（zhigeng-demo-*），预先放好 7 个收藏夹：
   6 篇带知识节点的整理笔记（可靠结论 3、差一步 1、草稿、单篇线索），
   加上示例收藏夹里 16 篇真实核查结果，按主题分到各个收藏夹里。你自己的数据完全不动。
3. 顶部「我的知乎 / 示例模式」切换按钮，点一下来回切换；示例模式下旁边有「恢复初始示例」。
去掉 build_html.py 里 import v63_mode 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v63 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


MODE_CONST = (
    "  const ZG_MODE_KEY='zhigeng-mode-v1',ZG_MODE=(()=>{try{const v=localStorage.getItem(ZG_MODE_KEY);return v==='demo'||v==='own'?v:'';}catch{return '';}})(),ZG_DEMO=ZG_MODE==='demo';\n"
    "  const ZG_CF_KEY=ZG_DEMO?'zhigeng-demo-cf-colors-v1':'zhigeng-cf-colors-v1';\n"
    "  const C=ZhigengCore, PAGE_ID=ZhigengCore.id(), STORE=ZG_DEMO?'zhigeng-demo-notes-v1':'zhigeng-liukanshan-notes-v1', DRAFTS=ZG_DEMO?'zhigeng-demo-draft-v2:':'zhigeng-workspace-draft-v2:';"
)

FUNCS = r'''  // ===== v63：示例模式的数据、开场选择页、模式切换 =====
  const ZG_DEMO_FOLDERS=['数码设备排障','Python 编程','办公与效率','电脑系统与软件','图像设计','地图与信息设计','日常好奇与工具箱'];
  const ZG_DEMO_PLACE={e0:'数码设备排障',e1:'数码设备排障',e2:'数码设备排障',e8:'数码设备排障',e3:'Python 编程',e9:'Python 编程',e10:'Python 编程',e15:'Python 编程',e6:'办公与效率',e7:'办公与效率',e4:'电脑系统与软件',e5:'电脑系统与软件',e11:'电脑系统与软件',e12:'电脑系统与软件',e14:'电脑系统与软件',e13:'日常好奇与工具箱'};
  const ZG_DEMO_COLORS={'f:数码设备排障':'#2855db','f:Python 编程':'#1f8a5b','f:办公与效率':'#f2c14e','f:电脑系统与软件':'#6d28d9','f:地图与信息设计':'#0e8a9e'};
  function zgDemoPlace(id){return ZG_DEMO_PLACE[id]||'日常好奇与工具箱';}
  // 示例模式里，示例收藏夹的 16 篇真实核查结果按主题放进各个收藏夹（点开仍是原来的核查结果）
  function zgDemoExRows(){if(!ZG_DEMO)return [];return libRows(true).map(r=>({...r,folder:zgDemoPlace(r.id),when:'11-29',hay:[r.title,zgDemoPlace(r.id),r.src].join(' ')}));}
  function zgDemoExCount(f){return ZG_DEMO?LIB_EX.filter(e=>!f||zgDemoPlace(e.id)===f).length:0;}
  function zgDemoSeed(){
    const fx=C.demoKnowledgeFixture(),t0=Date.parse('2026-12-05T10:00:00Z');
    const notes=fx.notes.map((n,i)=>{const o={...n,demo:false};delete o.legacyRecord;o.createdAt=o.updatedAt=new Date(t0-i*3600e3).toISOString();return o;});
    const store=C.normalizeStore({notes,nodeState:fx.nodeState,folders:ZG_DEMO_FOLDERS,revision:1},resolveLegacy);
    store.schemaVersion=C.VERSION;
    localStorage.setItem(STORE,JSON.stringify(store));
    lib={items:[],exHidden:true};libSave();
    try{localStorage.setItem(ZG_CF_KEY,JSON.stringify(ZG_DEMO_COLORS));}catch{}
    state=readStore();demoNodeMode=false;
  }
  if(ZG_DEMO&&!storageError&&!localStorage.getItem(STORE)){try{zgDemoSeed();}catch(e){console.warn('示例数据没能准备好',e);}}
  function zgDemoCounts(){
    const per={};ZG_DEMO_FOLDERS.forEach(f=>{per[f]=0;});
    C.demoKnowledgeFixture().notes.forEach(n=>{per[n.folder]=(per[n.folder]||0)+1;});
    LIB_EX.forEach(e=>{const f=zgDemoPlace(e.id);per[f]=(per[f]||0)+1;});
    return {per,articles:Object.values(per).reduce((a,b)=>a+b,0),folders:ZG_DEMO_FOLDERS.length};
  }
  function zgModeSwitch(){
    const reset=ZG_DEMO?`<button type="button" class="zg-mode-reset" data-zg="demo-reset" aria-label="把示例恢复成初始状态" title="把示例恢复成初始状态"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.3 8.6a4.8 4.8 0 1 0 1.4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M3.4 1.9v3h3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></button>`:'';
    return `<div class="zg-modewrap"><div class="zg-mode${ZG_DEMO?' is-demo':''}" role="group" aria-label="切换数据：我的知乎或示例模式"><button type="button" class="zg-mode-opt" data-zg="mode-switch" data-mode="own" aria-pressed="${!ZG_DEMO}">我的知乎</button><button type="button" class="zg-mode-opt" data-zg="mode-switch" data-mode="demo" aria-pressed="${ZG_DEMO}"><span class="dot" aria-hidden="true"></span>示例模式</button></div>${reset}</div>`;
  }
  function zgSetMode(mode,flag){try{localStorage.setItem(ZG_MODE_KEY,mode);if(flag)sessionStorage.setItem('zhigeng-mode-switched',flag);}catch{}}
  function zgReload(){if(location.hash)location.replace(location.pathname+location.search);else location.reload();}
  function zgVeil(text){const v=document.createElement('div');v.className='zg-ob zg-ob-veil';v.innerHTML=`<div class="zg-ob-loader" role="status"><span class="zg-ob-stack" aria-hidden="true"><i></i><i></i><i></i></span><p>${safe(text)}</p></div>`;document.body.appendChild(v);requestAnimationFrame(()=>v.classList.add('is-in'));return v;}
  function zgSwitchMode(mode){
    if(mode!=='demo'&&mode!=='own')return;
    const cur=ZG_DEMO?'demo':'own';
    if(mode===cur){notify(mode==='demo'?'现在就是示例模式。':'现在看的就是你自己的知乎收藏。');return;}
    persistDraft();zgVeil(mode==='demo'?'正在进入示例模式…':'正在回到我的知乎…');zgSetMode(mode,mode);setTimeout(zgReload,560);
  }
  function zgDemoReset(){
    if(!ZG_DEMO)return;
    editor=null;pending=null;
    [STORE,LIB,ZG_CF_KEY,CLOUD,SHARES].forEach(k=>{try{localStorage.removeItem(k);}catch{}});
    try{for(let i=localStorage.length-1;i>=0;i--){const k=localStorage.key(i);if(k&&k.startsWith(DRAFTS))localStorage.removeItem(k);}}catch{}
    closeModal();zgVeil('正在恢复示例…');try{sessionStorage.setItem('zhigeng-mode-switched','reset');}catch{}setTimeout(zgReload,480);
  }
  function zgOAuthReady(){try{const i=ZhigengTransport.info(),st=i.status||{};return Boolean(i.online&&st.capabilities?.zhihuOAuth&&!st.zhihuAuthorized);}catch{return false;}}
  function zgOnboardOpen(){
    if(document.getElementById('zg-onboard'))return;
    const k=zgDemoCounts(),logo=document.querySelector('.zg-brand img')?.getAttribute('src')||'';
    const slab=(cls,f)=>`<span class="zg-ob-slab ${cls}"><b>${safe(f)}</b><em>${k.per[f]||0} 篇</em></span>`;
    const check='<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 7.4l2.6 2.6 5.4-6" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const el=document.createElement('div');el.className='zg-ob';el.id='zg-onboard';
    el.innerHTML=`<div class="zg-ob-panel" role="dialog" aria-modal="true" aria-labelledby="zg-ob-title" aria-describedby="zg-ob-sub"><div class="zg-ob-body">
      <header class="zg-ob-head"><p class="zg-ob-brand">${logo?`<img src="${safe(logo)}" alt="" width="28" height="28">`:''}知更 · 刘看山收藏助手</p><h2 id="zg-ob-title">你想怎么开始？</h2><p class="zg-ob-sub" id="zg-ob-sub">选一种方式进入。之后随时可以在页面顶部切换，两边的数据互不影响。</p></header>
      <div class="zg-ob-opts" role="radiogroup" aria-labelledby="zg-ob-title">
        <button type="button" class="zg-ob-opt" role="radio" aria-checked="false" data-ob="demo" tabindex="0"><span class="zg-ob-art demo" aria-hidden="true">${slab('s1','Python 编程')}${slab('s2','办公与效率')}${slab('s3','数码设备排障')}<span class="zg-ob-chip c1">可靠结论</span><span class="zg-ob-chip c2">2 处与资料不符</span></span><span class="zg-ob-radio" aria-hidden="true">${check}</span><span class="zg-ob-t">以示例模式开始</span><span class="zg-ob-d">已经放好 ${k.folders} 个收藏夹、${k.articles} 篇知乎收藏，核查结果和知识节点都整理好了。适合先看看知更能做什么，也适合路演展示。</span><span class="zg-ob-tags"><i>不用登录</i><i>打开就能看</i></span></button>
        <button type="button" class="zg-ob-opt" role="radio" aria-checked="false" data-ob="own" tabindex="-1"><span class="zg-ob-art own" aria-hidden="true"><svg viewBox="0 0 320 170" width="100%" height="100%" preserveAspectRatio="xMidYMid meet"><path class="link" d="M118 86 C150 52 170 120 202 86" fill="none" stroke-width="2.4" stroke-linecap="round"/><g class="acct"><rect x="40" y="46" width="78" height="80" rx="16" fill="#fff"/><circle cx="79" cy="74" r="12" fill="#cfd8e6"/><path d="M58 112c3-13 12-19 21-19s18 6 21 19" fill="#cfd8e6"/></g><g class="fold"><rect x="210" y="62" width="76" height="58" rx="10" fill="#9fb4e8"/><path d="M202 62a8 8 0 0 1 8-8h22l8 9h38a8 8 0 0 1 8 8v47a8 8 0 0 1-8 8h-68a8 8 0 0 1-8-8z" fill="#2855db"/><rect x="214" y="82" width="44" height="5" rx="2.5" fill="#fff" opacity=".85"/><rect x="214" y="94" width="30" height="5" rx="2.5" fill="#fff" opacity=".6"/></g><text x="79" y="146" text-anchor="middle">知乎账号</text><text x="244" y="146" text-anchor="middle">你的收藏夹</text></svg></span><span class="zg-ob-radio" aria-hidden="true">${check}</span><span class="zg-ob-t">连接自己的知乎</span><span class="zg-ob-d">登录知乎账号，导入你自己的收藏夹，从零开始整理核查。笔记只保存在这个浏览器里。</span><span class="zg-ob-tags"><i>用你自己的收藏</i><i>随时可以切到示例</i></span></button>
      </div>
      <footer class="zg-ob-foot"><span class="zg-ob-hint">用 ← → 选择，回车确认</span><button type="button" class="zg-ob-go" disabled>先选一种方式</button></footer>
    </div><div class="zg-ob-loading" role="status"><span class="zg-ob-stack" aria-hidden="true"><i></i><i></i><i></i></span><p>正在打开示例收藏…</p></div></div>`;
    document.body.appendChild(el);host.inert=true;document.body.classList.add('zg-ob-lock');
    const opts=[...el.querySelectorAll('.zg-ob-opt')],go=el.querySelector('.zg-ob-go'),loadMsg=el.querySelector('.zg-ob-loading p');let pick='';
    const label=()=>pick==='demo'?(ZG_DEMO?'继续看示例':'进入示例模式'):(zgOAuthReady()?'去知乎登录':(ZG_DEMO?'回到我的知乎':'进入我的知乎'));
    const select=(key,focus)=>{pick=key;el.classList.add('has-pick');opts.forEach(o=>{const on=o.dataset.ob===key;o.classList.toggle('is-on',on);o.setAttribute('aria-checked',String(on));o.tabIndex=on?0:-1;if(on&&focus)o.focus();});go.disabled=false;go.textContent=label();};
    const done=()=>{el.remove();host.inert=false;document.body.classList.remove('zg-ob-lock');};
    const confirm=()=>{
      if(!pick||el.classList.contains('is-leaving'))return;
      const cur=ZG_DEMO?'demo':'own';el.classList.add('is-leaving');
      if(pick==='own'&&zgOAuthReady()){zgSetMode('own','');el.classList.add('go-reload');loadMsg.textContent='正在打开知乎登录…';setTimeout(()=>{location.href=(document.querySelector('meta[name="zhigeng-api-base"]')?.content||'').replace(/\/+$/,'')+'/auth/zhihu/start';},560);return;}
      if(pick!==cur){zgSetMode(pick,pick);el.classList.add('go-reload');loadMsg.textContent=pick==='demo'?'正在打开示例收藏…':'正在回到我的知乎…';setTimeout(zgReload,620);return;}
      zgSetMode(pick,'');el.classList.add('is-closing');
      setTimeout(()=>{done();notify(pick==='own'?'已进入你自己的知乎收藏。在上面粘贴知乎链接就能收藏、整理核查；知乎账号登录接通后，这里会出现「连接知乎账号导入收藏」。':'继续看示例。');(host.querySelector('#zg-lib-input')||host.querySelector('.zg-brand'))?.focus?.({preventScroll:true});},420);
    };
    opts.forEach(o=>{o.addEventListener('click',()=>{if(!el.classList.contains('is-leaving'))select(o.dataset.ob,false);});o.addEventListener('dblclick',()=>{select(o.dataset.ob,false);confirm();});});
    go.addEventListener('click',confirm);
    el.addEventListener('keydown',e=>{
      const opt=e.target.closest&&e.target.closest('.zg-ob-opt');
      if(opt&&['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();const i=opts.indexOf(opt),n=opts[(i+(e.key==='ArrowLeft'||e.key==='ArrowUp'?opts.length-1:1))%opts.length];select(n.dataset.ob,true);return;}
      if(opt&&e.key==='Enter'&&pick===opt.dataset.ob){e.preventDefault();confirm();return;}
      if(e.key==='Tab'){const f=[opts.find(o=>o.tabIndex===0)||opts[0],...(go.disabled?[]:[go])];const i=f.indexOf(document.activeElement);e.preventDefault();f[(i+(e.shiftKey?f.length-1:1)+f.length)%f.length].focus();}
    });
    requestAnimationFrame(()=>{el.classList.add('is-in');setTimeout(()=>opts[0].focus({preventScroll:true}),60);});
  }
  // 示例模式默认停在第一个主题收藏夹，封面两边都有收藏夹
  function zgDemoStart(){if(ZG_DEMO&&!location.hash&&!libChosen){folder=ZG_DEMO_FOLDERS[0];libChosen=true;}}
  function zgOnboardBoot(){
    let flag='';try{flag=sessionStorage.getItem('zhigeng-mode-switched')||'';sessionStorage.removeItem('zhigeng-mode-switched');}catch{}
    const msg={demo:'已进入示例模式：收藏夹、核查结果和知识节点都是预先整理好的，怎么点都不会动到你自己的数据。页面顶部可以随时切回「我的知乎」。',own:'已回到你自己的知乎收藏，示例里的改动不会带过来。',reset:'示例已经恢复成初始状态。'}[flag];
    if(msg)setTimeout(()=>{notify(msg);if(flag!=='reset'){document.body.classList.add('zg-mode-pulse');setTimeout(()=>document.body.classList.remove('zg-mode-pulse'),2600);}},250);
    const want=location.hash==='#welcome';
    if(want)history.replaceState(null,'',location.pathname+location.search);
    if(want||(!ZG_MODE&&!location.hash.startsWith('#share=')))zgOnboardOpen();
  }
'''

CSS = r'''
<style id="zg-v63">
/* === v63：顶部模式切换 === */
.zg-modewrap{display:flex;align-items:center;gap:6px}
.zg-mode{position:relative;display:inline-grid;grid-template-columns:1fr 1fr;align-items:center;padding:3px;border-radius:999px;background:#eef1f6;border:1px solid var(--zg-line);isolation:isolate}
.zg-mode::before{content:"";position:absolute;z-index:-1;top:3px;bottom:3px;left:3px;width:calc(50% - 3px);border-radius:999px;background:#fff;box-shadow:0 1px 2px rgba(16,24,40,.08),0 6px 14px -6px rgba(16,24,40,.25);transition:transform .45s cubic-bezier(.3,1.35,.5,1),background-color .35s}
.zg-mode.is-demo::before{transform:translateX(100%);background:var(--zg-ink)}
.zg-mode-opt{display:inline-flex;align-items:center;justify-content:center;gap:6px;border:0;background:none;font:inherit;font-size:13.5px;min-height:38px;padding:0 16px;border-radius:999px;color:var(--zg-muted);cursor:pointer;white-space:nowrap;transition:color .3s}
.zg-mode-opt:hover{color:var(--zg-ink)}
.zg-mode-opt[aria-pressed=true]{color:var(--zg-ink);font-weight:600;cursor:default}
.zg-mode.is-demo .zg-mode-opt[aria-pressed=true]{color:#fff}
.zg-mode-opt:focus-visible,.zg-mode-reset:focus-visible{outline:2px solid var(--zg-blue);outline-offset:2px}
.zg-mode-opt .dot{display:none;width:7px;height:7px;border-radius:50%;background:#5ee39a;box-shadow:0 0 0 0 rgba(94,227,154,.6);animation:zgModeDot 2s ease-out infinite}
.zg-mode.is-demo .zg-mode-opt .dot{display:inline-block}
.zg-mode-reset{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:50%;border:1px solid var(--zg-line);background:#fff;color:var(--zg-muted);cursor:pointer;transition:color .2s,transform .4s}
.zg-mode-reset:hover{color:var(--zg-ink);transform:rotate(-90deg)}
body.zg-mode-pulse .zg-mode{animation:zgModePulse 1.2s ease-in-out 2}
@keyframes zgModeDot{70%{box-shadow:0 0 0 6px rgba(94,227,154,0)}100%{box-shadow:0 0 0 0 rgba(94,227,154,0)}}
@keyframes zgModePulse{0%{box-shadow:0 0 0 0 rgba(40,85,219,.5)}100%{box-shadow:0 0 0 14px rgba(40,85,219,0)}}
@media (max-width:720px){.zg-mode-opt{padding:0 11px;font-size:12.5px;min-height:40px}.zg-mode-reset{width:40px;height:40px}.zg-modewrap{order:3;width:100%;justify-content:center}}

/* === v63：开场选择页 === */
body.zg-ob-lock{overflow:hidden}
.zg-ob{position:fixed;inset:0;z-index:1000;display:grid;place-items:center;padding:24px;box-sizing:border-box;background:rgba(17,28,45,.5);-webkit-backdrop-filter:blur(12px) saturate(1.1);backdrop-filter:blur(12px) saturate(1.1);opacity:0;transition:opacity .35s ease}
.zg-ob.is-in{opacity:1}
.zg-ob.is-closing{opacity:0;transition-duration:.4s}
.zg-ob-panel{position:relative;width:min(880px,100%);max-height:calc(100vh - 48px);overflow:auto;box-sizing:border-box;border-radius:24px;background:#fff;box-shadow:0 40px 120px -30px rgba(10,20,40,.6);transform:translateY(32px) scale(.95);opacity:0;transition:transform .65s cubic-bezier(.2,.9,.25,1.12),opacity .4s ease}
.zg-ob.is-in .zg-ob-panel{transform:none;opacity:1}
.zg-ob.is-closing .zg-ob-panel{transform:translateY(12px) scale(.95);opacity:0}
.zg-ob-body{padding:40px 44px 30px;transition:opacity .3s ease .18s,transform .3s ease .18s}
.zg-ob.go-reload .zg-ob-body{opacity:0;transform:scale(.97)}
.zg-ob-head{text-align:center;margin-bottom:28px}
.zg-ob-brand{display:inline-flex;align-items:center;gap:8px;margin:0;font-size:13.5px;color:var(--zg-muted)}
.zg-ob-head h2{font-family:var(--zg-serif);font-size:34px;line-height:1.3;margin:12px 0 8px;color:var(--zg-ink);letter-spacing:.02em}
.zg-ob-sub{margin:0;font-size:15px;line-height:1.7;color:var(--zg-muted)}
.zg-ob-opts{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.zg-ob-opt{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:0 0 22px;text-align:left;border-radius:18px;border:1.5px solid var(--zg-line);background:#fff;font:inherit;color:var(--zg-ink);cursor:pointer;overflow:hidden;transition:transform .4s cubic-bezier(.2,.9,.3,1.25),box-shadow .35s,border-color .25s,opacity .3s}
.zg-ob.is-in .zg-ob-opt{animation:zgObRise .7s cubic-bezier(.2,.9,.3,1.15) .12s backwards}
.zg-ob.is-in .zg-ob-opt+.zg-ob-opt{animation-delay:.22s}
.zg-ob-opt:hover{transform:translateY(-6px);border-color:#b5c3e6;box-shadow:0 24px 48px -24px rgba(25,42,60,.5)}
.zg-ob-opt:focus-visible{outline:3px solid rgba(40,85,219,.45);outline-offset:3px}
.zg-ob-opt.is-on{border-color:var(--zg-blue);transform:translateY(-4px);box-shadow:0 0 0 5px rgba(40,85,219,.15),0 26px 52px -24px rgba(40,85,219,.6)}
.zg-ob.has-pick .zg-ob-opt:not(.is-on){opacity:.62;transform:scale(.975)}
.zg-ob.has-pick .zg-ob-opt:not(.is-on):hover{opacity:.92;transform:translateY(-3px)}
.zg-ob.is-leaving .zg-ob-opt.is-on{transform:translateY(-6px) scale(1.03)}
.zg-ob-art{position:relative;display:block;width:100%;height:172px;overflow:hidden}
.zg-ob-art.demo{background:radial-gradient(120% 90% at 50% 0%,#e6edff,#f6f8fc 70%)}
.zg-ob-art.own{background:radial-gradient(120% 90% at 50% 0%,#e3f5ec,#f6f8fc 70%)}
.zg-ob-slab{position:absolute;left:50%;top:50%;width:150px;height:96px;margin:-44px 0 0 -75px;box-sizing:border-box;padding:12px 14px;border-radius:12px;display:flex;flex-direction:column;justify-content:space-between;color:#fff;box-shadow:0 16px 30px -14px rgba(16,24,40,.55);transition:transform .55s cubic-bezier(.2,.9,.3,1.3)}
.zg-ob-slab b{font-size:14px;font-weight:700}
.zg-ob-slab em{font-style:normal;font-size:12px;opacity:.9}
.zg-ob-slab.s1{background:linear-gradient(120deg,#1f8a5b,#5cc08d);transform:translateX(-62px) rotate(-10deg)}
.zg-ob-slab.s2{background:linear-gradient(120deg,#f2c14e,#f7da8f);color:var(--zg-ink);transform:translateX(62px) rotate(10deg)}
.zg-ob-slab.s3{z-index:2;background:linear-gradient(120deg,#2855db,#6f8ff0);transform:translateY(-4px)}
.zg-ob-opt:hover .zg-ob-slab.s1,.zg-ob-opt.is-on .zg-ob-slab.s1{transform:translateX(-96px) translateY(6px) rotate(-15deg)}
.zg-ob-opt:hover .zg-ob-slab.s2,.zg-ob-opt.is-on .zg-ob-slab.s2{transform:translateX(96px) translateY(6px) rotate(15deg)}
.zg-ob-opt:hover .zg-ob-slab.s3,.zg-ob-opt.is-on .zg-ob-slab.s3{transform:translateY(-14px) scale(1.05)}
.zg-ob-chip{position:absolute;z-index:3;font-size:12px;font-weight:600;padding:4px 10px;border-radius:999px;background:#fff;box-shadow:0 6px 16px -8px rgba(16,24,40,.4);opacity:0;transform:translateY(8px) scale(.9);transition:opacity .35s,transform .45s cubic-bezier(.3,1.5,.5,1)}
.zg-ob-chip.c1{left:20px;top:16px;color:var(--zg-green)}
.zg-ob-chip.c2{right:18px;bottom:14px;color:var(--zg-danger);transition-delay:.08s}
.zg-ob-opt:hover .zg-ob-chip,.zg-ob-opt.is-on .zg-ob-chip{opacity:1;transform:none}
.zg-ob-art.own svg{display:block}
.zg-ob-art.own text{font-size:12.5px;fill:#5d6b7e;font-family:var(--zg-sans)}
.zg-ob-art.own .link{stroke:#9aa8bd;stroke-dasharray:7 7;animation:zgObDash 1.1s linear infinite paused}
.zg-ob-art.own .acct,.zg-ob-art.own .fold{transition:transform .5s cubic-bezier(.2,.9,.3,1.3);transform-box:fill-box;transform-origin:center}
.zg-ob-opt:hover .zg-ob-art.own .link,.zg-ob-opt.is-on .zg-ob-art.own .link{animation-play-state:running}
.zg-ob-opt.is-on .zg-ob-art.own .link{stroke:var(--zg-blue)}
.zg-ob-opt:hover .zg-ob-art.own .acct,.zg-ob-opt.is-on .zg-ob-art.own .acct{transform:translateX(10px) rotate(-4deg)}
.zg-ob-opt:hover .zg-ob-art.own .fold,.zg-ob-opt.is-on .zg-ob-art.own .fold{transform:translateX(-10px) rotate(4deg)}
.zg-ob-radio{position:absolute;z-index:4;top:14px;right:14px;width:28px;height:28px;box-sizing:border-box;border-radius:50%;background:#fff;border:1.5px solid #c6d0de;display:grid;place-items:center;transition:background-color .2s,border-color .2s}
.zg-ob-radio svg{transform:scale(0);transition:transform .35s cubic-bezier(.3,1.7,.5,1)}
.zg-ob-opt.is-on .zg-ob-radio{background:var(--zg-blue);border-color:var(--zg-blue);animation:zgObPop .45s cubic-bezier(.3,1.6,.5,1)}
.zg-ob-opt.is-on .zg-ob-radio svg{transform:scale(1)}
.zg-ob-t{padding:6px 22px 0;font-size:21px;font-weight:700;line-height:1.4}
.zg-ob-d{padding:0 22px;font-size:14.5px;line-height:1.75;color:var(--zg-text,#3b4a5c)}
.zg-ob-tags{display:flex;flex-wrap:wrap;gap:6px;padding:2px 22px 0}
.zg-ob-tags i{font-style:normal;font-size:12.5px;padding:3px 10px;border-radius:999px;background:#f1f4f9;color:#44546a}
.zg-ob-opt.is-on .zg-ob-tags i{background:#e8eeff;color:var(--zg-blue)}
.zg-ob-foot{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:26px}
.zg-ob-hint{font-size:13px;color:var(--zg-muted)}
.zg-ob-go{min-height:50px;min-width:180px;padding:0 30px;border-radius:999px;border:0;background:var(--zg-ink);color:#fff;font:inherit;font-size:16px;font-weight:600;cursor:pointer;transition:transform .3s cubic-bezier(.3,1.5,.5,1),background-color .3s,opacity .3s,box-shadow .3s}
.zg-ob-go:disabled{opacity:.32;cursor:not-allowed}
.zg-ob-go:not(:disabled){background:var(--zg-blue);box-shadow:0 14px 28px -12px rgba(40,85,219,.75);animation:zgObPop .4s cubic-bezier(.3,1.6,.5,1)}
.zg-ob-go:not(:disabled):hover{transform:translateY(-2px)}
.zg-ob-go:focus-visible{outline:3px solid rgba(40,85,219,.45);outline-offset:3px}
.zg-ob-loading{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:16px;opacity:0;visibility:hidden;transition:opacity .3s ease .3s}
.zg-ob.go-reload .zg-ob-loading{opacity:1;visibility:visible}
.zg-ob-loading p,.zg-ob-loader p{margin:0;font-size:16px;font-weight:600;color:var(--zg-ink)}
.zg-ob-stack{display:flex;gap:8px;align-items:flex-end;height:44px}
.zg-ob-stack i{display:block;width:24px;height:34px;border-radius:6px;background:linear-gradient(120deg,#2855db,#6f8ff0);animation:zgObBounce .9s ease-in-out infinite}
.zg-ob-stack i:nth-child(2){background:linear-gradient(120deg,#1f8a5b,#5cc08d);animation-delay:.12s}
.zg-ob-stack i:nth-child(3){background:linear-gradient(120deg,#f2c14e,#f7da8f);animation-delay:.24s}
.zg-ob-veil .zg-ob-loader{display:grid;justify-items:center;gap:14px;padding:28px 40px;border-radius:20px;background:#fff;box-shadow:0 30px 80px -30px rgba(10,20,40,.6);transform:scale(.92);transition:transform .45s cubic-bezier(.2,.9,.3,1.3)}
.zg-ob-veil.is-in .zg-ob-loader{transform:none}
@keyframes zgObRise{from{opacity:0;transform:translateY(22px) scale(.97)}}
@keyframes zgObPop{0%{transform:scale(.8)}60%{transform:scale(1.08)}100%{transform:scale(1)}}
@keyframes zgObDash{to{stroke-dashoffset:-28}}
@keyframes zgObBounce{0%,100%{transform:translateY(0)}45%{transform:translateY(-12px)}}
@media (max-width:680px){
  .zg-ob{padding:12px;align-items:end}
  .zg-ob-panel{max-height:calc(100vh - 24px);border-radius:20px}
  .zg-ob-body{padding:26px 18px 18px}
  .zg-ob-head{margin-bottom:18px}
  .zg-ob-head h2{font-size:26px}
  .zg-ob-opts{grid-template-columns:1fr;gap:12px}
  .zg-ob-art{height:104px}
  .zg-ob-opt{gap:8px;padding-bottom:16px}
  .zg-ob-tags{display:none}
  .zg-ob-slab{width:120px;height:76px;margin:-34px 0 0 -60px}
  .zg-ob-t{font-size:18px}
  .zg-ob-d{font-size:14px}
  .zg-ob-hint{display:none}
  .zg-ob-foot{position:sticky;bottom:-18px;z-index:5;margin:14px -18px -18px;padding:12px 18px 18px;background:linear-gradient(rgba(255,255,255,0),#fff 28%)}
  .zg-ob-go{width:100%}
}
@media (prefers-reduced-motion:reduce){
  .zg-ob,.zg-ob *,.zg-mode::before,.zg-mode,.zg-mode-reset{animation:none!important;transition:none!important}
  .zg-ob-panel{transform:none}
}
</style>
'''


def apply(s):
    s = rep(s, "  const C=ZhigengCore, PAGE_ID=ZhigengCore.id(), STORE='zhigeng-liukanshan-notes-v1', DRAFTS='zhigeng-workspace-draft-v2:';", MODE_CONST)
    s = rep(s, "const CLOUD='zhigeng-cloud-space-v1',SHARES='zhigeng-shares-v1',DEMO_NODES='zhigeng-demo-nodes-v1';",
            "const CLOUD=ZG_DEMO?'zhigeng-demo-cloud-space-v1':'zhigeng-cloud-space-v1',SHARES=ZG_DEMO?'zhigeng-demo-shares-v1':'zhigeng-shares-v1',DEMO_NODES='zhigeng-demo-nodes-v1';")
    s = rep(s, "const LIB='zhigeng-library-v1',", "const LIB=ZG_DEMO?'zhigeng-demo-library-v1':'zhigeng-library-v1',")
    s = rep(s, "const CF_COLOR_KEY='zhigeng-cf-colors-v1';", "const CF_COLOR_KEY=ZG_CF_KEY;")
    s = rep(s, "  let libText='',libView='',libChosen=false,", FUNCS + "  let libText='',libView='',libChosen=false,")
    s = rep(s, "    return pend.concat(notes).filter(r=>(!folder||r.folder===folder)&&(!q||r.hay.toLowerCase().includes(q)));",
            "    return pend.concat(notes,zgDemoExRows()).filter(r=>(!folder||r.folder===folder)&&(!q||r.hay.toLowerCase().includes(q)));")
    s = rep(s, "own.length+lib.items.length", "own.length+lib.items.length+zgDemoExCount('')", 4)
    s = rep(s, "+lib.items.filter(i=>(i.folder||'我的收藏')===f).length", "+lib.items.filter(i=>(i.folder||'我的收藏')===f).length+zgDemoExCount(f)", 2)
    s = rep(s, "<span>刘看山收藏助手</span></button><nav>", "<span>刘看山收藏助手</span></button>${zgModeSwitch()}<nav>")
    s = rep(s, "      if(action==='home')return navigate('');",
            "      if(action==='mode-switch'){zgSwitchMode(el.dataset.mode);return;}\n"
            "      if(action==='demo-reset'){if(!ZG_DEMO)return;openModal('把示例恢复成初始状态？','<p>示例模式里的改动会清掉：新收藏、整理结果、知识节点的调整和封面颜色，都回到预先整理好的样子。你自己的知乎收藏不受影响。</p>',button('先不恢复','modal-close')+button('恢复初始示例','demo-reset-confirm','','primary'));return;}\n"
            "      if(action==='demo-reset-confirm'){zgDemoReset();return;}\n"
            "      if(action==='home')return navigate('');")
    s = rep(s, "  render();\n  api('/api/status').then(status=>{transportBooted=true;",
            "  zgDemoStart();\n  render();\n  zgOnboardBoot();\n  api('/api/status').then(status=>{transportBooted=true;")
    s = rep(s, "  window.addEventListener('hashchange',()=>{if(!job)render();});",
            "  window.addEventListener('hashchange',()=>{if(location.hash==='#welcome'){history.replaceState(null,'',location.pathname+location.search);zgOnboardOpen();}if(!job)render();});")
    return rep(s, '</head>', CSS + '</head>')
