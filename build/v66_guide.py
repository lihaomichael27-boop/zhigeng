"""v66：使用教程页重写 + 新手指引（示例模式、我的知乎各一套）。

1. 「使用教程」页照现在的产品重写：四步（开始与收藏 → 看核查结果 → 提醒原作者 → 用好知识节点）
   + 常见问题；原来的详细说明（整理范围、核查规则、两种运行模式、备份）收进默认折叠的「进阶说明」。
   页面顶部有「开始新手指引」（我的知乎模式下旁边还有「切到示例模式看看」）。
2. 新手指引：每步一张小卡片贴在要介绍的位置旁边，目标处有一圈蓝色描边，不整屏遮罩。
   - 示例模式（第一次进入时出现一次）：① 收藏夹封面卡片 ② 打开 iPhone 那篇，指着「核对后需要更正」
     ③ 知识节点页的可靠结论卡 ④ 顶部的模式切换。
   - 我的知乎（第一次进入时出现一次）：① 粘贴链接的输入框 ② 收藏夹封面 ③ 顶部「知识节点」 ④ 模式切换。
   前几步各有一个「试一试」小任务（粘贴一个链接 / 换一个收藏夹 / 点开核查细节 / 点知乎高赞回答），
   做到了就打勾、下一步按钮跳动提示；不做也能直接点下一步。「下一步 / 上一步 / 跳过指引」，Esc 也能关；
   看过（或跳过）就记在 zhigeng-tour-v1 / zhigeng-tour-own-v1，不再弹。
去掉 build_html.py 里 import v66_guide 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v66 anchor {n} != {count}: {old[:90]!r}")
    return s.replace(old, new)


GUIDE = r'''function guidePage(){return `<article class="zg-guide zg-guide2"><p class="zg-kicker">知更使用教程</p><h1>四步看懂知更</h1><p class="zg-lead">知更把你在知乎收藏的回答里的关键说法，逐条对照资料核查，告诉你哪句有依据、哪句要更正、哪句只是个人经验；核对过的结论沉淀成知识节点，下次直接拿来用。</p>
<div class="zg-guide-tour"><div><strong>第一次来？</strong><span>${ZG_DEMO?'跟着指引点一遍示例，看懂知更能帮你做什么。':'跟着指引一步步做完第一次整理核查，每一步都会告诉你下一步点哪里。'}</span></div><span class="zg-guide-tour-acts">${ZG_DEMO?'':button('切到示例模式看看','tour-start-demo','','text')}${button('开始新手指引','tour-start','','primary')}</span></div>
<ol class="zg-guide-steps">
<li><h2>选择开始方式，把收藏放进来</h2><p>第一次打开时选「以示例模式开始」，不用登录就能看到整理好的案例；想用自己的收藏，选「连接自己的知乎」。页面顶部的「我的知乎 / 示例模式」随时可以切换，两边的数据互不影响。</p><p>收藏可以从知乎收藏夹导入：点「连接知乎账号导入收藏」，登录后点「从知乎收藏夹导入」。也可以在首页粘贴知乎回答链接、问题链接或正文，点「收藏并整理核查」。</p></li>
<li><h2>看核查结果</h2><p>打开一篇整理好的收藏，从上往下依次是：</p><ul><li><strong>一行总结</strong>：有没有说法和资料对不上，有几处。</li><li><strong>答案步骤</strong>：每一步在什么条件下做、做完应该看到什么，标出「本步有资料支持」或「本步暂无资料支持」；点编号可以看资料出处。</li><li><strong>风险提示</strong>：查不到资料、因人而异、或只是个人经验的说法。点「查看思考过程」看原因，点「继续核查这一条」再查一次。</li><li><strong>核对后需要更正</strong>：写错的原话被划掉，下面是按资料改好的写法。</li><li><strong>追问</strong>：在最下面直接提问，回答只根据这几篇收藏和已经查到的资料。</li></ul></li>
<li><h2>提醒原作者</h2><p>在「核对后需要更正」里点「写评论提醒作者」，知更会生成一段附带依据的评论草稿。点「复制并打开原文」，到知乎原回答下面粘贴发表即可。知更不会替你发布，要不要提醒由你决定。</p></li>
<li><h2>用好知识节点</h2><p>顶部的「知识节点」汇总所有核对过的结论：</p><ul><li><strong>可靠结论</strong>：有两处独立资料都对得上，可以放心用。</li><li><strong>差一步</strong>：再确认两处来源不是互相抄的，就能升为可靠结论。</li><li><strong>草稿</strong>：结论已经成形，但内容还不完整，或者资料还不够。</li><li><strong>单篇线索</strong>：只来自一篇收藏，先当线索参考。</li></ul><p>每张卡片上的「知乎高赞回答」会列出同一问题下的高赞回答，按赞同数排序。看到好的回答，可以直接收藏，或者补进这个知识节点，让结论更可靠。</p></li>
</ol>
<section class="zg-guide-faq"><h2>常见问题</h2><dl><dt>第一次打开很慢？</dt><dd>网站用的是免费服务器，长时间没人访问会休眠，第一次打开可能要等半分钟到一分钟。</dd><dt>笔记存在哪里？</dt><dd>不用注册，默认保存在当前浏览器里。要换设备继续看或分享给别人，点页面底部的「跨设备与分享」。</dd><dt>「暂无资料支持」是说它错了吗？</dt><dd>不是。只是这一轮没找到能引用的资料原文，知更不会把「没找到」当成对或错，用之前请自己确认。</dd><dt>示例点乱了怎么办？</dt><dd>在示例模式下点顶部切换按钮旁边的 ↺，恢复成初始状态。</dd></dl></section>
<details class="zg-guide-adv"><summary>进阶说明：整理范围、核查规则、两种运行模式、备份与恢复</summary>${guideLegacy()}</details>
<div class="zg-actions zg-guide-end">${button('添加我的第一篇文章','new','','primary')}${button('打开体验测试记录表','open-test-guide','','secondary')}</div></article>`;}
  function guideLegacy(){return `<div class="zg-guide-legacy">'''

TOUR = r'''  // ===== v66：新手指引 —— 每一步是一件要做的事，做完自动提示下一件（两种模式各一套）=====
  const ZG_TOUR_KEYS={demo:'zhigeng-tour-v1',own:'zhigeng-tour-own-v1'};
  const zgQ=s=>[...document.querySelectorAll(s)].find(e=>e.getBoundingClientRect().width>0)||null;
  const zgOwnLatest=()=>state.notes.filter(n=>!n.demo).sort((a,b)=>String(b.updatedAt||'').localeCompare(String(a.updatedAt||'')))[0]||null;
  const zgOnOwnNote=()=>{const m=location.hash.match(/^#note=(.+)$/);if(!m)return false;const n=state.notes.find(x=>x.id===decodeURIComponent(m[1]));return Boolean(n&&!n.demo);};
  const zgAnalyzing=()=>Boolean(pending)||editor?.operation?.status==='running'||/正在理解材料|正在继续未完成/.test(job?.label||'');
  const zgGoDraft=()=>{if(editor)navigate('#draft='+editor.id);else navigate('');};
  const zgThink=root=>Boolean(document.querySelector(root+' [data-zg="j-think"][aria-expanded="true"]'));
  const ZG_TOUR_OWN=[
    {sel:'#zg-lib-input',go:()=>navigate(''),title:'先放进一篇知乎收藏',
      body:'把你收藏的知乎回答链接粘贴到这个框里；问题链接、专栏文章，或者直接粘贴正文也可以。',
      task:'复制一个知乎回答链接，粘贴进框里。',done:'识别到了，下一步开始整理。',auto:true,
      check:()=>Boolean(document.querySelector('#zg-lib-input')?.value.trim())},
    {sel:'#zg-lib-run',go:()=>navigate(''),title:'点「收藏并整理核查」',
      body:'知更会把这篇存进收藏夹，再去知乎读取全文。',
      task:'点右边的「收藏并整理核查」。',done:'已经收好，正在读取原文。',auto:true,
      check:()=>location.hash.startsWith('#draft=')},
    {sel:'[data-zg="analyze"]',go:zgGoDraft,title:'确认材料，开始整理核查',
      body:'原文会列在这一页，读取要几秒；如果弹出窗口让你确认是哪条回答，勾好后点「用所选结果新建整理」。',
      task:'原文读好后，点页面下方的「分析、整理并核查」。',done:'开始整理核查了。',auto:true,
      check:zgAnalyzing},
    {sel:()=>zgQ('[data-zg="confirm-analysis"]')||zgQ('#zg-job'),go:zgGoDraft,title:'等它整理完，确认保存',
      body:'整理核查一般要 1–2 分钟，期间可以离开这一页。完成后会先给你看结果草稿，没问题再保存。',
      wait:()=>!pending&&job?'正在整理核查，完成后这里会提示你…':'',
      task:'整理完成后，点页面底部的「确认保存笔记」。',done:'保存好了，来看核查结果。',auto:true,
      check:zgOnOwnNote},
    {sel:()=>zgQ('.zg-j-banner')||zgQ('main h1'),go:()=>{const n=zgOwnLatest();if(n)navigate('#note='+encodeURIComponent(n.id));},title:'看核查结果',
      body:'顶部一行告诉你结论：几处说法和资料对不上、几处没找到资料。「核对后需要更正」里，划掉的是原文写法，下面是核对后应该怎么写。',
      task:'点开任意一处「查看核查细节」，看看依据是什么。',done:'这里列着查到的资料原文和适用条件。',
      check:()=>zgOnOwnNote()&&zgThink('main')},
    {sel:()=>zgQ('.zg-j-fix-foot [data-zg="author-note"]')||zgQ('.zg-card-maturity [data-zg="hot-answers"]')||zgQ('header [data-zg="nodes"]'),title:'接下来可以做',
      list:['有说法要更正：点「写评论提醒作者」，知更写好附带依据的评论，你复制后发到知乎原文下。','点「知乎高赞回答」，看同一问题下大家怎么说，好的回答可以一键收藏。','顶部「知识节点」汇总了所有核对过的结论，以后遇到同样的问题直接拿来用。']}
  ];
  const ZG_TOUR=[
    {sel:'[data-zg="note"][data-id="demo-note-iphone"]',go:()=>navigate('#note=demo-note-iphone'),goLabel:'直接打开',goAlways:true,title:'打开一篇核查结果',
      body:'示例里都是真实知乎收藏的核查结果。先看「iPhone 备份」这篇，它有一处说法和资料对不上。',
      task:'在收藏列表里点开这篇，或者点「直接打开」。',done:'打开了。',auto:true,
      check:()=>location.hash.startsWith('#note=')},
    {sel:'.zg-j-fixes',go:()=>navigate('#note=demo-note-iphone'),title:'看哪里需要更正',
      body:'划掉的是收藏里的原话，下面是对照资料后应该怎么写。',
      task:'点「查看核查细节」，看看是根据什么资料改的。',done:'这里能看到资料原文、适用条件和可以采纳的写法。',
      check:()=>zgThink('.zg-j-fixes')},
    {sel:'.zg-j-fix-foot [data-zg="author-note"]',go:()=>navigate('#note=demo-note-iphone'),title:'提醒原作者',
      body:'觉得原作者应该知道？知更会写好一条附带依据链接的评论，你复制后打开原文，自己决定发不发。',
      task:'点「写评论提醒作者」。',done:'评论写好了，复制后就能发到知乎原文下。看完关掉窗口，点「下一步」。',
      check:()=>Boolean(document.querySelector('#zg-backflow-text'))},
    {sel:'header [data-zg="nodes"]',title:'去知识节点',
      body:'核对过的结论都会汇总到「知识节点」：两处独立资料都对得上的标为「可靠结论」，以后遇到同样的问题直接拿来用。',
      task:'点顶部的「知识节点」。',done:'到了。',auto:true,
      check:()=>location.hash==='#nodes'},
    {sel:'.zg-node-card.l3 [data-zg="hot-answers"]',go:()=>navigate('#nodes'),title:'看看大家怎么说',
      body:'每张卡片都能看同一问题下的知乎高赞回答，好的回答可以一键收藏，或者补进这个知识节点。',
      task:'点任意一张卡片上的「知乎高赞回答」。',done:'看到好的回答，可以直接收藏或补进节点。',
      check:()=>modalState?.type==='hot-answers'||Boolean(modal.open&&/高赞回答/.test(modal.querySelector('h2')?.textContent||''))},
    {sel:'.zg-mode-opt[data-mode="own"]',title:'开始用你自己的收藏',
      body:'示例怎么点都不会动到你自己的数据。准备好了，点「我的知乎」，粘贴自己的知乎链接，知更会一步步带你做完第一次整理核查。'}
  ];
  const ZG_TOUR_START={
    own:()=>zgOnOwnNote()?4:pending||editor?.operation?.status==='running'?3:location.hash.startsWith('#draft=')?2:0,
    demo:()=>location.hash==='#note=demo-note-iphone'?1:location.hash==='#nodes'?4:0
  };
  const ZG_TOUR_ICON={try:'<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M8 9V4.5a1.5 1.5 0 0 1 3 0V9l3.6.9a1.8 1.8 0 0 1 1.3 2.1l-.8 4a2 2 0 0 1-2 1.6H9.4a2 2 0 0 1-1.6-.8L5 12.9a1.4 1.4 0 0 1 2-1.9l1 1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',ok:'<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.5" fill="currentColor"/><path d="M6.2 10.3l2.5 2.4 5-5.1" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',wait:'<span class="zg-tour-spin" aria-hidden="true"></span>'};
  let zgTour=null;
  function zgTourDone(kind){try{return localStorage.getItem(ZG_TOUR_KEYS[kind])==='done';}catch{return true;}}
  function zgTourMark(kind){try{localStorage.setItem(ZG_TOUR_KEYS[kind],'done');}catch{}}
  function zgTourTarget(st){return typeof st.sel==='function'?st.sel():zgQ(st.sel);}
  function zgTourStart(kind){
    kind=kind||(ZG_DEMO?'demo':'own');if(kind==='demo'&&!ZG_DEMO)return;
    zgTourStop(false);
    const ring=document.createElement('div');ring.className='zg-tour-ring';ring.setAttribute('aria-hidden','true');ring.hidden=true;
    const card=document.createElement('div');card.className='zg-tour';card.setAttribute('role','dialog');card.setAttribute('aria-modal','false');card.setAttribute('aria-labelledby','zg-tour-t');card.setAttribute('aria-describedby','zg-tour-b');
    document.body.append(ring,card);
    const place=()=>{if(zgTour&&!zgTour.raf)zgTour.raf=requestAnimationFrame(()=>{if(zgTour){zgTour.raf=0;zgTourPlace();}});};
    const key=e=>{if(e.key==='Escape'&&zgTour&&!modal.open){e.preventDefault();zgTourStop(true);notify('已退出新手指引。随时可以在「使用教程」里重新开始。');}};
    card.addEventListener('click',e=>{const b=e.target.closest('[data-tour]');if(!b||!zgTour)return;const k=b.dataset.tour,st=zgTour.steps[zgTour.i];
      if(k==='skip'){zgTourStop(true);notify('已退出新手指引。随时可以在「使用教程」里重新开始。');return;}
      if(k==='go'){if(job&&!zgAnalyzing())return notify('请先等当前操作完成。');st.go?.();setTimeout(()=>{if(zgTour)zgTour.scrolled=false;},60);return;}
      if(zgTour.i>=zgTour.steps.length-1){zgTourStop(true);notify('指引结束。随时可以在「使用教程」里再看一遍。');return;}
      zgTourGo(zgTour.i+1);});
    window.addEventListener('scroll',place,true);window.addEventListener('resize',place);document.addEventListener('keydown',key);
    const steps=kind==='demo'?ZG_TOUR:ZG_TOUR_OWN;
    zgTour={i:0,kind,steps,card,ring,raf:0,poll:0,timer:0,place,key,scrolled:false,done:false};
    zgTourGo(Math.max(0,Math.min(steps.length-1,ZG_TOUR_START[kind]?.()||0)),true);
  }
  function zgTourTask(st,mode){
    if(mode==='done')return `<span class="zg-tour-ico">${ZG_TOUR_ICON.ok}</span><span class="zg-tour-tt"><strong>做到了！</strong>${safe(st.done)}</span>`;
    if(mode)return `<span class="zg-tour-ico">${ZG_TOUR_ICON.wait}</span><span class="zg-tour-tt">${safe(mode)}</span>`;
    return `<span class="zg-tour-ico">${ZG_TOUR_ICON.try}</span><span class="zg-tour-tt"><strong>现在做：</strong>${safe(st.task)}</span>`;
  }
  function zgTourGo(i,first){
    if(!zgTour)return;const steps=zgTour.steps,st=steps[i],last=i===steps.length-1;
    zgTour.i=i;zgTour.scrolled=false;zgTour.done=false;zgTour.waitText='';
    if(zgTour.poll){clearInterval(zgTour.poll);zgTour.poll=0;}if(zgTour.timer){clearTimeout(zgTour.timer);zgTour.timer=0;}
    if(last)zgTourMark(zgTour.kind);
    zgTour.card.innerHTML=`<div class="zg-tour-top"><p class="zg-tour-step">${last?'新手指引 · 最后一步':`新手指引 · 第 ${i+1} 步，共 ${steps.length} 步`}</p><span class="zg-tour-dots" aria-hidden="true">${steps.map((_,k)=>`<i class="${k<i?'past':k===i?'now':''}"></i>`).join('')}</span></div><h3 id="zg-tour-t">${safe(st.title)}</h3>${st.body?`<p id="zg-tour-b">${safe(st.body)}</p>`:''}${st.list?`<ul class="zg-tour-list"${st.body?'':' id="zg-tour-b"'}>${st.list.map(t=>`<li>${safe(t)}</li>`).join('')}</ul>`:''}${st.task?`<p class="zg-tour-task" role="status">${zgTourTask(st,'')}</p>`:''}<div class="zg-tour-acts"><button type="button" class="zg-tour-skip" data-tour="skip">退出指引</button>${st.go?`<button type="button" class="zg-tour-btn zg-tour-go" data-tour="go" hidden>${safe(st.goLabel||'带我去')}</button>`:''}<button type="button" class="zg-tour-btn${st.task?'':' primary'}" data-tour="next">${last?'完成':st.task?'跳过这步':'下一步'}</button></div><span class="zg-tour-arrow" aria-hidden="true"></span>`;
    zgTour.card.classList.remove('is-in');void zgTour.card.offsetWidth;zgTour.card.classList.add('is-in');
    const base=st.init?st.init():null;
    const finish=()=>{
      if(!zgTour||zgTour.i!==i||zgTour.done)return;zgTour.done=true;
      const box=zgTour.card.querySelector('.zg-tour-task');if(box){box.classList.add('is-done');box.innerHTML=zgTourTask(st,'done');}
      const nb=zgTour.card.querySelector('[data-tour="next"]');if(nb){nb.textContent=last?'完成':'下一步';nb.classList.add('primary','is-ready');}
      zgTourPlace();
      if(st.auto&&!last)zgTour.timer=setTimeout(()=>{if(zgTour&&zgTour.i===i)zgTourGo(i+1);},1300);
    };
    const tick=()=>{
      if(!zgTour||zgTour.i!==i)return;
      if(st.check&&!zgTour.done){let ok=false;try{ok=st.check(base);}catch{}if(ok){finish();return;}}
      if(st.wait&&!zgTour.done){const w=st.wait()||'';if(w!==zgTour.waitText){zgTour.waitText=w;const box=zgTour.card.querySelector('.zg-tour-task');if(box)box.innerHTML=zgTourTask(st,w);}}
      const t=zgTourTarget(st);
      if(t&&!zgTour.scrolled){zgTour.scrolled=true;const r=t.getBoundingClientRect(),H=innerHeight,small=innerWidth<640;
        if(r.top<8||r.bottom>H*(small?.5:1)-8){const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;if(small){t.scrollIntoView({block:'start'});scrollBy(0,-Math.round(H*.2));}else t.scrollIntoView({block:'center',behavior:rm?'auto':'smooth'});}}
      zgTourPlace();
    };
    zgTour.poll=setInterval(tick,250);setTimeout(tick,60);setTimeout(()=>zgTourPlace(),480);
    if(first)setTimeout(()=>zgTour?.card.querySelector('[data-tour="next"]')?.focus({preventScroll:true}),90);
  }
  function zgTourPlace(){
    if(!zgTour)return;const st=zgTour.steps[zgTour.i],card=zgTour.card,ring=zgTour.ring;
    const t=zgTourTarget(st),W=innerWidth,H=innerHeight,r=t?t.getBoundingClientRect():null;
    const vis=Boolean(r&&r.width>0&&r.bottom>0&&r.top<H);
    const gb=card.querySelector('[data-tour="go"]');if(gb)gb.hidden=zgTour.done||!(st.goAlways||!t);
    if(vis){const p=6,top=Math.max(4,r.top-p),bottom=Math.min(H-4,r.bottom+p);ring.hidden=false;ring.style.left=(r.left-p)+'px';ring.style.top=top+'px';ring.style.width=(r.width+p*2)+'px';ring.style.height=Math.max(0,bottom-top)+'px';}else ring.hidden=true;
    if(W<640){card.dataset.side='none';card.style.left='12px';card.style.right='12px';card.style.top='auto';card.style.bottom='12px';return;}
    card.style.right='auto';card.style.bottom='auto';
    const cw=card.offsetWidth,ch=card.offsetHeight;let side='none',top=H-ch-24,left=(W-cw)/2;
    if(vis){
      // 上下放得下就放上下；目标太高放不下时贴在它左右两边，不压住目标
      const cy=Math.max(Math.max(0,r.top),Math.min(Math.min(H,r.bottom),r.top+r.height/2));
      if(H-r.bottom>ch+30){side='top';top=r.bottom+18;}else if(r.top>ch+30){side='bottom';top=r.top-ch-18;}
      else if(W-r.right>cw+40){side='left';left=r.right+18;}else if(r.left>cw+40){side='right';left=r.left-cw-18;}
      else{top=Math.max(16,H-ch-24);}
      if(side==='left'||side==='right'){
        top=Math.max(16,Math.min(H-ch-16,cy-ch/2));
        card.style.setProperty('--ay',Math.round(Math.max(24,Math.min(ch-24,cy-top)))+'px');
      }else{
        left=Math.max(16,Math.min(W-cw-16,r.left+r.width/2-cw/2));
        card.style.setProperty('--ax',Math.round(Math.max(24,Math.min(cw-24,r.left+r.width/2-left)))+'px');
      }
    }
    card.dataset.side=side;card.style.left=Math.round(left)+'px';card.style.top=Math.round(top)+'px';
  }
  function zgTourStop(done){
    const kind=zgTour?.kind;
    if(zgTour){if(zgTour.poll)clearInterval(zgTour.poll);if(zgTour.timer)clearTimeout(zgTour.timer);window.removeEventListener('scroll',zgTour.place,true);window.removeEventListener('resize',zgTour.place);document.removeEventListener('keydown',zgTour.key);if(zgTour.raf)cancelAnimationFrame(zgTour.raf);zgTour.card.remove();zgTour.ring.remove();zgTour=null;}
    if(done&&kind)zgTourMark(kind);
  }
'''

CSS = r'''
<style id="zg-v66">
/* === v66：使用教程页 === */
.zg-guide2{max-width:820px;padding:44px 52px 40px}
.zg-guide2 h1{font-family:var(--zg-serif);font-size:32px;margin:10px 0 12px}
.zg-guide2 .zg-lead{font-size:17px;line-height:1.8;margin:0 0 22px}
.zg-guide-tour{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;padding:16px 20px;border-radius:12px;background:#EEF3FF;margin-bottom:10px}
.zg-guide-tour div{display:flex;flex-direction:column;gap:2px;font-size:15px;color:var(--zg-text)}
.zg-guide-tour strong{font-size:16px;color:var(--zg-ink)}
.zg-guide-tour .zg-btn{margin:0}
.zg-guide-tour-acts{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px}
.zg-guide2 .zg-guide-steps{list-style:none;margin:0;padding:0;counter-reset:zgg}
.zg-guide2 .zg-guide-steps>li{position:relative;padding:24px 0 22px 48px;border-top:1px solid var(--zg-line);counter-increment:zgg}
.zg-guide2 .zg-guide-steps>li:before{content:counter(zgg);position:absolute;left:0;top:22px;font:700 26px/1.2 var(--zg-serif);color:var(--zg-blue)}
.zg-guide2 .zg-guide-steps h2{margin:0 0 8px;font-size:20px;color:var(--zg-ink)}
.zg-guide2 .zg-guide-steps p{margin:0 0 8px;font-size:15.5px;line-height:1.8}
.zg-guide2 .zg-guide-steps ul{margin:0 0 8px;padding-left:20px}
.zg-guide2 .zg-guide-steps ul li{padding:3px 0;font-size:15.5px;line-height:1.75;color:var(--zg-text)}
.zg-guide-faq{margin-top:8px;padding-top:22px;border-top:2px solid var(--zg-ink)}
.zg-guide-faq h2{margin:0 0 12px;font-size:20px}
.zg-guide-faq dl{margin:0;display:grid;gap:12px}
.zg-guide-faq dt{font-weight:600;color:var(--zg-ink)}
.zg-guide-faq dd{margin:2px 0 0;color:var(--zg-text);line-height:1.75}
.zg-guide-adv{margin-top:24px;border-top:1px solid var(--zg-line)}
.zg-guide-adv>summary{min-height:48px;display:flex;align-items:center;cursor:pointer;font-size:15px;color:var(--zg-text)}
.zg-guide-legacy{padding:6px 0 0;font-size:14.5px}
.zg-guide-legacy h2{font-size:17px}
.zg-guide-end{margin-top:22px;gap:10px}
.zg-guide-end .zg-btn{margin-top:0}
@media (max-width:720px){.zg-guide2{padding:24px 18px}.zg-guide2 h1{font-size:26px}.zg-guide2 .zg-guide-steps>li{padding-left:38px}}
/* === v66：新手指引 === */
.zg-tour-ring{position:fixed;z-index:950;border:2px solid var(--zg-blue);border-radius:14px;box-shadow:0 0 0 6px rgba(40,85,219,.16);pointer-events:none;transition:left .35s ease,top .35s ease,width .35s ease,height .35s ease;animation:zgTourPulse 1.8s ease-in-out infinite}
.zg-tour-ring[hidden]{display:none}
.zg-tour{position:fixed;z-index:951;width:340px;box-sizing:border-box;padding:18px 20px 16px;border-radius:14px;background:#fff;color:var(--zg-ink);box-shadow:0 24px 60px -18px rgba(16,24,40,.45),0 0 0 1px rgba(16,24,40,.06);font-size:15px}
.zg-tour.is-in{animation:zgTourIn .35s cubic-bezier(.2,.9,.3,1.2)}
.zg-tour-top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 6px}
.zg-tour-step{margin:0;font-size:12.5px;font-weight:600;color:var(--zg-blue)}
.zg-tour-dots{display:inline-flex;gap:5px}
.zg-tour-dots i{width:7px;height:7px;border-radius:999px;background:#DCE2EA;transition:width .3s,background-color .3s}
.zg-tour-dots i.past{background:#9DB3EE}
.zg-tour-dots i.now{width:20px;background:var(--zg-blue)}
.zg-tour-task{display:flex;align-items:flex-start;gap:8px;margin:12px 0 0!important;padding:10px 12px;border-radius:10px;background:#F2F5FB;font-size:14px;line-height:1.65;color:var(--zg-text)}
.zg-tour-task strong{color:var(--zg-ink)}
.zg-tour-ico{flex:none;display:inline-flex;margin-top:2px;color:var(--zg-blue)}
.zg-tour-task:not(.is-done) .zg-tour-ico:not(:has(.zg-tour-spin)){animation:zgTourTap 1.4s ease-in-out infinite}
.zg-tour-task.is-done{background:var(--zg-green-bg,#E7F5EC);animation:zgTourDone .45s cubic-bezier(.3,1.5,.5,1)}
.zg-tour-task.is-done .zg-tour-ico{color:var(--zg-green)}
.zg-tour-task.is-done strong{color:var(--zg-green)}
.zg-tour-btn.primary.is-ready{animation:zgTourReady 1.2s ease-in-out 3}
.zg-tour h3{margin:0 0 6px;font-size:18px;line-height:1.45}
.zg-tour p#zg-tour-b{margin:0;line-height:1.75;color:var(--zg-text)}
.zg-tour-acts{display:flex;align-items:center;gap:8px;margin-top:14px}
.zg-tour-skip{margin-right:auto;border:0;background:none;padding:0 2px;min-height:40px;font:inherit;font-size:14px;color:var(--zg-muted);cursor:pointer}
.zg-tour-skip:hover{color:var(--zg-ink)}
.zg-tour-btn{min-height:40px;padding:0 14px;border-radius:8px;border:1px solid #DCE2EA;background:#fff;font:inherit;font-size:14px;color:var(--zg-ink);cursor:pointer}
.zg-tour-btn.primary{background:var(--zg-blue);border-color:var(--zg-blue);color:#fff;font-weight:600}
.zg-tour-go{border-color:var(--zg-blue);color:var(--zg-blue);font-weight:600}
.zg-tour-go[hidden]{display:none}
.zg-tour-list{margin:8px 0 0;padding:0 0 0 18px;font-size:14.5px;line-height:1.7;color:var(--zg-text)}
.zg-tour-list li{margin:4px 0}
.zg-tour-list li::marker{color:var(--zg-blue)}
.zg-tour-spin{width:16px;height:16px;border-radius:50%;border:2px solid #C9D6F2;border-top-color:var(--zg-blue);animation:zgTourSpin .9s linear infinite}
@keyframes zgTourSpin{to{transform:rotate(360deg)}}
.zg-tour button:focus-visible{outline:2px solid var(--zg-blue);outline-offset:2px}
.zg-tour-arrow{position:absolute;width:14px;height:14px;background:#fff;transform:rotate(45deg);left:calc(var(--ax,170px) - 7px);display:none;box-shadow:-1px -1px 0 rgba(16,24,40,.06)}
.zg-tour[data-side="top"] .zg-tour-arrow{display:block;top:-7px}
.zg-tour[data-side="bottom"] .zg-tour-arrow{display:block;bottom:-7px;box-shadow:1px 1px 0 rgba(16,24,40,.06)}
.zg-tour[data-side="left"] .zg-tour-arrow,.zg-tour[data-side="right"] .zg-tour-arrow{display:block;top:calc(var(--ay,60px) - 7px)}
.zg-tour[data-side="left"] .zg-tour-arrow{left:-7px;box-shadow:-1px 1px 0 rgba(16,24,40,.06)}
.zg-tour[data-side="right"] .zg-tour-arrow{left:auto;right:-7px;box-shadow:1px -1px 0 rgba(16,24,40,.06)}
@keyframes zgTourTap{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes zgTourDone{0%{transform:scale(.96)}60%{transform:scale(1.03)}100%{transform:scale(1)}}
@keyframes zgTourReady{0%,100%{box-shadow:0 0 0 0 rgba(40,85,219,.45)}50%{box-shadow:0 0 0 7px rgba(40,85,219,0)}}
@keyframes zgTourIn{from{opacity:0;transform:translateY(8px) scale(.97)}to{opacity:1;transform:none}}
@keyframes zgTourPulse{0%,100%{box-shadow:0 0 0 6px rgba(40,85,219,.16)}50%{box-shadow:0 0 0 10px rgba(40,85,219,.08)}}
@media (max-width:640px){.zg-tour{width:auto}}
@media (prefers-reduced-motion:reduce){.zg-tour-ring,.zg-tour.is-in,.zg-tour-task,.zg-tour-ico,.zg-tour-btn.is-ready,.zg-tour-spin{animation:none!important;transition:none}}
</style>
'''


def apply(s):
    # 1) 使用教程页：新内容 + 原来的详细说明收进「进阶说明」
    s = rep(s, 'function guidePage(){return `<article class="zg-guide"><p class="zg-kicker">知更使用教程</p><h1>从一篇新文章开始</h1><p class="zg-lead">正文交给模型理解，疑点对应原句，修改由你确认。</p>', GUIDE)
    s = rep(s, "${button('添加我的第一篇文章','new','','primary')}<p>${button('打开体验测试记录表','open-test-guide','','secondary')}</p></article>`;}",
            "</div>`;}")
    # 2) 新手指引
    s = rep(s, "  // 示例模式默认停在第一个主题收藏夹，封面两边都有收藏夹", TOUR + "  // 示例模式默认停在第一个主题收藏夹，封面两边都有收藏夹")
    s = rep(s, "    if(msg)setTimeout(()=>{notify(msg);",
            "    const tourNow=ZG_DEMO?(flag==='tour'||(flag==='demo'&&!zgTourDone('demo'))):(ZG_MODE==='own'&&(flag==='tour'||(flag!=='reset'&&!zgTourDone('own')&&!location.hash)));\n"
            "    if(tourNow)setTimeout(()=>{if(!modal.open&&!document.getElementById('zg-onboard'))zgTourStart();},450);\n"
            "    else if(msg)setTimeout(()=>{notify(msg);")
    s = rep(s, "      if(action==='mode-switch'){zgSwitchMode(el.dataset.mode);return;}",
            "      if(action==='tour-start'){navigate('');setTimeout(()=>zgTourStart(),120);return;}\n"
            "      if(action==='tour-start-demo'){persistDraft();zgVeil('正在进入示例模式…');zgSetMode('demo','tour');setTimeout(zgReload,560);return;}\n"
            "      if(action==='mode-switch'){zgSwitchMode(el.dataset.mode);return;}")
    # 开场选了「连接自己的知乎」（没接通登录、不跳转）时，关掉选择页后直接开始「我的知乎」指引
    s = rep(s, "setTimeout(()=>{done();notify(pick==='own'?",
            "setTimeout(()=>{done();if(pick==='own'&&!zgTourDone('own')){zgTourStart('own');return;}notify(pick==='own'?")
    return rep(s, '</head>', CSS + '</head>')
