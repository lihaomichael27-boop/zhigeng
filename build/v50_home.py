"""v50：首页「打开就能动手」（样板 C 的方向，只改设计与交互，不改功能）。
- 主视觉里直接粘贴链接或正文，实时识别类型；「整理这一篇」把内容作为材料带进现有的整理页。
- 批注样张可以播放核查过程，原文和说明互相高亮。
- 「继续上次的整理」做成清楚的模块；热榜行悬停时提示可找同题回答。
去掉 build_html.py 里 import v50_home 那两行即可撤回。
"""
import re


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


HERO = r'''    const hero=`<section class="zg-intro zg-intro-v48 zg-intro-v50"><div class="zg-intro-copy"><h1>收藏的长文，<br>逐句核对后再用。</h1><p>粘贴一篇知乎收藏，知更按问题整理出答案和步骤，再把每个说法和资料对一遍。</p><div class="zg-quick"><label for="zg-quick-input">粘贴知乎链接或正文</label><textarea id="zg-quick-input" rows="3" placeholder="例如 https://zhuanlan.zhihu.com/p/… 或直接粘贴一段教程">${safe(quickText||'')}</textarea><div class="zg-quick-bar"><span id="zg-quick-hint" class="zg-quick-hint ${quickHint(quickText).cls}" aria-live="polite">${quickHint(quickText).text}</span>${button('整理这一篇','quick-start','','primary')}</div></div><div class="zg-quick-more"><span>没有现成的？</span>${button('先看示例','example','data-key="iphone"','text')}${nativeFolderEntry()}</div><div class="zg-hero-status">${statusChip()}</div></div><figure class="zg-slip" data-active="0" aria-label="核查批注示例"><img src="__ART__" alt="" class="zg-slip-fox"><div class="zg-slip-head"><figcaption>示例：一段旧教程的核查批注</figcaption>${button('播放核查过程','slip-replay','','text')}</div><p class="zg-slip-text">用<del class="zg-mk bad" data-slip="1" tabindex="0">Lightning 至 USB 线</del><ins class="zg-mk-fix" data-slip="1">USB-C 线</ins>把 iPhone 接到 Mac，<mark class="zg-mk ok" data-slip="2" tabindex="0">在访达边栏选中你的 iPhone</mark>，再点「立即备份」。<span class="zg-mk none" data-slip="3" tabindex="0">整个过程大约十分钟</span>。</p><dl class="zg-slip-notes"><div data-slip="1"><dt class="bad">与资料不符</dt><dd>iPhone 15 起改用 USB-C 接口，旧线插不上。</dd></div><div data-slip="2"><dt class="ok">有资料支持</dt><dd>Apple 支持文档写明了这一步。</dd></div><div data-slip="3"><dt class="none">暂无资料支持</dt><dd>没找到能核对的资料，先当参考。</dd></div></dl></figure></section>`;'''

DRAFTS = r'''    const draftsView=drafts.length?`<section class="zg-drafts zg-module" aria-labelledby="zg-drafts-title"><div class="zg-module-head"><h2 id="zg-drafts-title">继续上次的整理</h2><span class="zg-muted">${drafts.length} 份没做完</span></div>${drafts.map(d=>`<div class="zg-draft-row"><div class="zg-draft-main"><strong>${safe(d.editor.title||d.editor.folder||'未命名草稿')}</strong><span>${d.pending?'结果已出，等你确认保存':d.editor.requestId?'处理到一半，可以找回进度':'材料已填，还没开始整理'}</span></div><div class="zg-draft-actions">${button(d.pending?'去确认':'继续','resume',dataId(d.editor.id),'secondary')}${button('删除草稿','delete-draft',dataId(d.editor.id),'text')}</div></div>`).join('')}</section>`:'';'''

FUNCS = r'''
  // v50：首页粘贴框与批注样张的交互
  var quickText='';
  function quickHint(v){
    const t=String(v||'').trim();
    if(!t)return {text:'支持知乎回答、专栏文章链接，也可以直接粘贴正文。',cls:''};
    if(/^https?:\/\/\S+$/i.test(t))return /(^|\.)zhihu\.com\//i.test(t.replace(/^https?:\/\//i,''))?{text:'识别为知乎链接，下一步确认材料后整理。',cls:'is-ok'}:{text:'识别为网页链接，下一步读取公开正文后整理。',cls:'is-ok'};
    return {text:'正文 '+t.length+' 字，下一步确认材料后整理。',cls:'is-ok'};
  }
  function paintQuickHint(warn){
    const h=document.getElementById('zg-quick-hint');if(!h)return;
    const q=warn?{text:'先粘贴一篇知乎链接或正文。',cls:'is-warn'}:quickHint(quickText);
    h.textContent=q.text;h.className='zg-quick-hint '+q.cls;
  }
  function quickStart(){
    const v=String(quickText||'').trim();
    if(!v){paintQuickHint(true);document.getElementById('zg-quick-input')?.focus();return;}
    const single=/^https?:\/\/\S+$/i.test(v);
    const m=C.material({id:C.id(),title:'',text:single?'':v,url:single?v:''});
    if(openEditor(null,[],{name:folder||'我的收藏',materials:[m]})===false)return;
    quickText='';
  }
  function slipReplay(el){
    const fig=el.closest('.zg-slip');if(!fig||fig.dataset.reveal!=null)return;
    if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches){fig.dataset.active='1';return;}
    fig.dataset.reveal='0';fig.dataset.active='0';
    [1,2,3].forEach((n,i)=>setTimeout(()=>{
      if(!fig.isConnected)return;
      fig.dataset.reveal=String(n);fig.dataset.active=String(n);
      if(n===3)setTimeout(()=>{if(fig.isConnected)delete fig.dataset.reveal;},800);
    },500+i*800));
  }
  document.addEventListener('input',e=>{if(e.target&&e.target.id==='zg-quick-input'){quickText=e.target.value;paintQuickHint();}});
  document.addEventListener('keydown',e=>{if(e.target&&e.target.id==='zg-quick-input'&&e.key==='Enter'&&(e.metaKey||e.ctrlKey)){e.preventDefault();quickStart();}});
  const slipFocus=e=>{const s=e.target&&e.target.closest&&e.target.closest('.zg-slip [data-slip]');if(!s)return;const fig=s.closest('.zg-slip');if(fig&&fig.dataset.reveal==null)fig.dataset.active=s.dataset.slip;};
  document.addEventListener('mouseover',slipFocus);
  document.addEventListener('focusin',slipFocus);
  document.addEventListener('mouseout',e=>{const fig=e.target&&e.target.closest&&e.target.closest('.zg-slip');if(fig&&!fig.contains(e.relatedTarget)&&fig.dataset.reveal==null)fig.dataset.active='0';});
'''

CSS = r'''<style id="zg-v50">
/* v50 首页：打开就能动手 */
.zg-intro.zg-intro-v50{padding-top:16px;padding-bottom:48px}
.zg-intro-v50 .zg-intro-copy>p{margin-bottom:0}
.zg-quick{display:flex;flex-direction:column;gap:8px;margin:22px 0 0;max-width:560px}
.zg-quick label{font-size:14px;font-weight:600;color:var(--zg-ink)}
.zg-quick textarea{width:100%;box-sizing:border-box;min-height:104px;resize:vertical;border:1.5px solid var(--zg-line);border-radius:10px;padding:14px 16px;font:inherit;font-size:16px;line-height:1.7;color:var(--zg-ink);background:#fff;transition:border-color .16s,box-shadow .16s}
.zg-quick textarea:hover{border-color:#B7C0CC}
.zg-quick textarea:focus{outline:none;border-color:var(--zg-blue);box-shadow:0 0 0 4px rgba(29,91,214,.12)}
.zg-quick-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.zg-quick-hint{font-size:13.5px;line-height:1.5;color:var(--zg-muted);transition:color .16s}
.zg-quick-hint.is-ok{color:var(--zg-green)}
.zg-quick-hint.is-warn{color:var(--zg-danger)}
.zg-quick .zg-btn.primary{min-height:46px;padding:0 22px}
.zg-quick-more{display:flex;align-items:center;flex-wrap:wrap;gap:4px;margin-top:12px;font-size:14px;color:var(--zg-muted)}
.zg-intro-v50 .zg-hero-status{margin-top:14px}
/* 批注样张：播放与联动高亮 */
.zg-slip-head{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px 12px;margin-bottom:8px}
.zg-slip-head figcaption{margin:0;flex:1 1 auto;white-space:nowrap}
.zg-slip-head .zg-btn.text{min-height:36px;padding:0 10px;margin-left:-10px;font-size:13.5px}
.zg-slip [data-slip]{transition:box-shadow .16s,background-color .2s,opacity .25s,color .25s}
.zg-slip .zg-mk{border-radius:3px;cursor:default}
.zg-slip-notes>div{border-radius:6px;padding:2px 6px;margin:0 -6px}
.zg-slip[data-active="1"] .zg-mk[data-slip="1"],.zg-slip[data-active="2"] .zg-mk[data-slip="2"],.zg-slip[data-active="3"] .zg-mk[data-slip="3"]{box-shadow:0 0 0 2px var(--zg-blue)}
.zg-slip[data-active="1"] .zg-slip-notes>div[data-slip="1"],.zg-slip[data-active="2"] .zg-slip-notes>div[data-slip="2"],.zg-slip[data-active="3"] .zg-slip-notes>div[data-slip="3"]{background:#F2F5FA}
.zg-slip[data-reveal="0"] .zg-mk[data-slip],.zg-slip[data-reveal="1"] .zg-mk[data-slip="2"],.zg-slip[data-reveal="1"] .zg-mk[data-slip="3"],.zg-slip[data-reveal="2"] .zg-mk[data-slip="3"]{background:none!important;text-decoration:none!important;color:inherit!important;box-shadow:none!important}
.zg-slip[data-reveal="0"] .zg-mk-fix,.zg-slip[data-reveal="0"] .zg-slip-notes>div,.zg-slip[data-reveal="1"] .zg-slip-notes>div[data-slip="2"],.zg-slip[data-reveal="1"] .zg-slip-notes>div[data-slip="3"],.zg-slip[data-reveal="2"] .zg-slip-notes>div[data-slip="3"]{opacity:0}
/* 模块：继续上次的整理 */
.zg-module{background:#fff;border-radius:6px;box-shadow:var(--zg-sheet);padding:22px 28px 10px;margin:0 0 28px;border:0}
.zg-module-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin:0 0 8px}
.zg-module-head h2{margin:0;font-size:20px;line-height:1.4}
.zg-drafts.zg-module{display:block}
.zg-draft-row{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:14px 0;border-top:1px solid var(--zg-line);flex-wrap:wrap}
.zg-draft-main{display:flex;flex-direction:column;gap:3px;min-width:0;flex:1 1 320px}
.zg-draft-main strong{font-family:var(--zg-serif);font-size:17px;font-weight:600;line-height:1.5;color:var(--zg-ink)}
.zg-draft-main span{font-size:13.5px;color:var(--zg-muted)}
.zg-draft-actions{display:flex;align-items:center;gap:6px;flex:none}
/* 热榜：悬停提示可以直接找同题回答 */
@media (hover:hover){
  .zg-hot-item{position:relative;padding-right:96px}
  .zg-hot-item::after{content:'找同题回答';position:absolute;right:0;top:50%;transform:translate(-4px,-50%);font-size:12.5px;color:var(--zg-blue);background:#fff;border:1px solid var(--zg-line);border-radius:999px;padding:3px 10px;opacity:0;transition:opacity .16s,transform .16s}
  .zg-hot-item:hover::after,.zg-hot-item:focus-visible::after{opacity:1;transform:translate(0,-50%)}
}
@media(max-width:760px){
  .zg-quick{margin-top:18px}
  .zg-quick textarea{min-height:96px;font-size:15px}
  .zg-quick-bar{flex-direction:column;align-items:stretch}
  .zg-quick .zg-btn.primary{width:100%}
  .zg-module{padding:18px 18px 6px}
  .zg-draft-actions{width:100%;justify-content:flex-start}
}
@media (prefers-reduced-motion:reduce){.zg-slip [data-slip],.zg-quick textarea,.zg-hot-item::after{transition:none}}
</style>
'''


def apply(s):
    # 主视觉：沿用 v48 的狐狸插图
    start = s.index('    const hero=`<section class="zg-intro zg-intro-v48">')
    end = s.index('</section>`;', start) + len('</section>`;')
    old = s[start:end]
    art = re.search(r'<img src="([^"]+)" alt="" class="zg-slip-fox">', old).group(1)
    s = s[:start] + HERO.replace('__ART__', art) + s[end:]
    # 继续上次的整理
    d0 = s.index('    const draftsView=drafts.length?`<section class="zg-drafts">')
    d1 = s.index("</section>`:'';", d0) + len("</section>`:'';")
    s = s[:d0] + DRAFTS + s[d1:]
    # 交互函数放在 home 前（同一作用域）
    s = rep(s, '\n  function home(){', FUNCS + '\n  function home(){')
    # 动作
    s = rep(s, "if(action==='new')return openEditor(", "if(action==='quick-start')return quickStart();\n      if(action==='slip-replay')return slipReplay(el);\n      if(action==='new')return openEditor(")
    # 重新渲染时保住粘贴框的光标
    s = rep(s, "function render(){\n    let body;const hash=location.hash;",
            "function render(){\n    const zq=document.activeElement&&document.activeElement.id==='zg-quick-input'?[document.activeElement.selectionStart,document.activeElement.selectionEnd]:null;\n    let body;const hash=location.hash;")
    s = rep(s, "    if(followup){\n      if(hash.startsWith('#draft=')&&pending)followup.mount(host",
            "    if(zq){const q=document.getElementById('zg-quick-input');if(q){q.focus();try{q.setSelectionRange(zq[0],zq[1]);}catch{}}}\n    if(followup){\n      if(hash.startsWith('#draft=')&&pending)followup.mount(host")
    s = rep(s, '</head>', CSS + '</head>')
    return s
