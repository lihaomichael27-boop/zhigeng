"""v52：以收藏夹为中心的首页（样板 H 第三版定稿）。

- 左栏：收藏夹（含「示例收藏夹」：2026-11-29 真实核查的 16 篇）、新建收藏夹、备份与恢复。
- 主栏：价值句（新用户）或「添加收藏」；一次一篇直接「收藏并整理核查」，一批则「收藏 N 篇」；
  列表按状态筛选，有说法不符的文章直接露出最重要的一条更正和「提醒作者」。
- 右栏：继续上次的整理（草稿或还没核完的整理）；新用户看到批注示例；知乎热榜。
- 收藏（还没整理的链接或正文）存在 localStorage「zhigeng-library-v1」；整理完成后自动从待整理里移走。
- 最近删除（回收站）仍用原来的列表页。
去掉 build_html.py 里 import v52_library 那两行即可撤回。
"""
import json, os

STUDY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'study-2026-11-29.json')

TITLES = {
    0: 'MacBook 备份 iPhone，3 分钟学会！再也不怕照片聊天记录丢失',
    1: '怎么把苹果手机照片备份到电脑？4 种实用快捷方法',
    2: 'iPhone 的图片和视频如何传输到 Windows 电脑？',
    3: 'pip 国内镜像源：Python 安装第三方库（一篇足以、都是干货）',
    4: 'Windows 11 安装神技！一招跳过微软账户登录，轻松用本地账户',
    5: '微软再度作妖，不联网就不给进系统？Win11 最新跳过联网登录方法',
    6: 'XLOOKUP 函数使用教程详解',
    7: '一文搞懂 Excel 函数：XLOOKUP 从新手到大神的进阶指南',
    8: '换新手机，如何把旧手机的微信聊天记录转移到新手机里？',
    9: '20000 字！一文学会 Python 数据分析（一）',
    10: 'pandas 之数据合并：join / merge / concat / append 四种方法总结',
    11: '离线安装扩展（Chrome、Firefox 版）',
    12: 'Chrome 扩展全指南（浏览器必备）',
    13: '2025 年度个税汇算开始办理，有人卡点退了 3 万，你退税了吗？退税时要注意什么？',
    14: 'NodeJS.N.2：nvm 管理多版本 Node.js',
    15: '【保姆级】Python 3.14 下载、安装和环境配置教程（新手小白必看）',
}
# 列表里露出的那一条更正（和计划书里人工复看的 8 处一致）
FIX = {
    7: {'o': 'XLOOKUP 有 5 个参数', 'f': '官方共 6 个，漏了「搜索方式」'},
    13: {'o': '收入明细有异常就发起申诉', 'f': '应先与扣缴单位核实，确有错误且拒不更正再申诉'},
    2: {'o': '支持 USB 3 高速传输的只有 15/16 Pro', 'f': '之后的 Pro 机型也支持'},
    1: {'o': '打开 Internal Storage → DCIM 拷贝照片', 'f': '这条路径只在 Windows 上有，Mac 用「照片」App 导入'},
    5: {'o': '最新版 Win11 必须联网并登录微软账号', 'f': '强制要求先出现在预览版，正式版要按版本确认'},
    14: {'o': '环境变量无需自行配置', 'f': '只有安装程序方式会自动配置，手动安装要自己建'},
}


def clip(v, n):
    t = ' '.join(str(v or '').split())
    return t if len(t) <= n else t[:n - 1] + '…'


def ex_data():
    d, _ = json.JSONDecoder().raw_decode(open(STUDY, encoding='utf-8').read())
    out = []
    for it in d['items']:
        k = it['k']
        checks = []
        for c in it['result']['checks']:
            ev = [{'t': clip(e.get('t'), 60), 'u': e.get('u', '')} for e in (c.get('ev') or [])[:2] if str(e.get('u', '')).startswith('http')]
            checks.append({
                's': c['status'],
                'rv': c.get('kind') not in ('opinion', 'experience', 'hypothesis'),
                'q': clip(c.get('quote'), 150),
                'r': clip(c.get('reason'), 180),
                'a': clip(c.get('alternative'), 150),
                'ev': ev,
            })
        out.append({'id': 'e%d' % k, 'title': TITLES[k], 'src': ('知乎专栏' if it['type'] == 'Article' else '知乎回答') + ' · ' + it['editTime'],
                    'url': it['url'], 'fix': FIX.get(k), 'checks': checks})
    return out


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


FUNCS = r'''
  // ===== v52：收藏夹首页 =====
  const LIB='zhigeng-library-v1',LIB_EXF='__example__',LIB_EX=__LIBEX__;
  const LIB_KIND_LABEL={answer:'待取摘要',question:'待挑选回答',article:'需补正文',zother:'需补正文',web:'待读取',text:'正文'};
  let lib=(()=>{try{const d=JSON.parse(localStorage.getItem(LIB)||'{}');return {items:C.arr(d.items).filter(x=>x&&x.id),exHidden:Boolean(d.exHidden)};}catch{return {items:[],exHidden:false};}})();
  let libText='',libView='',libChosen=false,libFilter='all',libPicked=[],libExpanded=false,libMoveOpen=false;
  function libSave(){try{localStorage.setItem(LIB,JSON.stringify({v:1,items:lib.items,exHidden:lib.exHidden}));return true;}catch{notify('浏览器存储不可用，这次收藏没能保存。');return false;}}
  const libClip=(v,n)=>{const t=C.text(v).replace(/\s+/g,' ').trim();return t.length>n?t.slice(0,n-1)+'…':t;};
  function libNormUrl(u){try{const x=new URL(String(u||'').trim());return (x.hostname.replace(/^www\./,'')+x.pathname.replace(/\/+$/,'')).toLowerCase();}catch{return '';}}
  function libLinkKind(u){const z=zhihuLinkInfo(u);if(!z)return 'web';return z.kind==='other'?'zother':z.kind;}
  function libParse(t){const raw=String(t||''),lines=raw.split(/\n+/).map(x=>x.trim()).filter(Boolean);if(!lines.length)return [];if(lines.every(x=>/^https?:\/\/\S+$/i.test(x)))return lines.slice(0,50).map(u=>({u,k:libLinkKind(u)}));return [{u:'',k:'text',t:raw.trim()}];}
  function libHint(es){
    if(!es.length)return ['知乎回答、问题链接，其他网页链接，或者直接粘贴正文。',''];
    if(es[0].k==='text')return ['正文 '+es[0].t.length+' 字，收藏为一篇','ok'];
    if(es.length===1){const k=es[0].k;return [{answer:'知乎回答：整理时通过开放平台取这条回答的摘要',question:'知乎问题：整理时列出这个问题下的回答摘要供挑选',article:'知乎专栏：开放平台不能按链接读取，整理时用标题检索摘要，或补贴正文',zother:'这个知乎页面不能直接读取，整理时用标题检索，或补贴正文',web:'网页链接：整理时读取公开正文'}[k],(k==='article'||k==='zother')?'warn':'ok'];}
    const c=k=>es.filter(e=>e.k===k).length,a=c('answer')+c('question'),b=c('article')+c('zother'),w=c('web'),parts=[];
    if(a)parts.push(a+' 个知乎回答或问题');if(b)parts.push(b+' 篇专栏需检索标题或补贴正文');if(w)parts.push(w+' 个网页');
    return ['识别到 '+es.length+' 个链接：'+parts.join('，'),b?'warn':'ok'];
  }
  function libPaint(){
    const es=libParse(libText),[h,tone]=libHint(es);
    const hint=document.getElementById('zg-lib-hint');if(hint){hint.textContent=h;hint.className='zg-lib-hint'+(tone?' '+tone:'');}
    const run=document.getElementById('zg-lib-run'),only=document.getElementById('zg-lib-only');
    if(run){run.textContent=es.length>1?'收藏 '+es.length+' 篇':'收藏并整理核查';run.disabled=!es.length;}
    if(only){only.hidden=es.length>1;only.disabled=!es.length;}
  }
  document.addEventListener('input',e=>{if(e.target&&e.target.id==='zg-lib-input'){libText=e.target.value;libPaint();}});
  document.addEventListener('keydown',e=>{if(e.target&&e.target.id==='zg-lib-input'&&(e.metaKey||e.ctrlKey)&&e.key==='Enter'){e.preventDefault();document.getElementById('zg-lib-run')?.click();}});
  function libTitleFor(e){if(e.k==='text')return libClip(e.t,30);return e.u.replace(/^https?:\/\//i,'').replace(/^www\./,'').slice(0,48);}
  function libAdd(es,target){
    const now=C.now(),items=es.map(e=>({id:C.id(),folder:target,kind:e.k,url:e.k==='text'?'':e.u,text:e.k==='text'?e.t:'',title:libTitleFor(e),addedAt:now}));
    lib.items=items.concat(lib.items);return libSave()?items:[];
  }
  function libTarget(){const el=document.getElementById('zg-lib-target');return (el&&el.value)||folder||'我的收藏';}
  function libCollect(run){
    const es=libParse(libText);if(!es.length)return notify('先粘贴链接或正文。');
    const target=libTarget(),items=libAdd(es,target);if(!items.length)return;
    libText='';folder=target;libView='';libChosen=true;libFilter='all';libPicked=[];libExpanded=false;search='';
    if(run&&items.length===1)return libRun(items);
    render();
    const need=items.filter(it=>it.kind==='article'||it.kind==='zother').length;
    notify('已收藏 '+items.length+' 篇到「'+target+'」'+(need?'，其中 '+need+' 篇专栏需要补正文':'')+(items.length>1?'。勾选几篇就能一起整理核查。':'。'));
  }
  function libRun(items){
    items=C.arr(items).filter(Boolean);if(!items.length)return notify('没有可以整理的收藏。');
    if(items.length>20){notify('一次最多整理 20 篇，先带上前 20 篇。');items=items.slice(0,20);}
    const materials=items.map(it=>it.url?C.material({id:C.id(),url:it.url,title:'',text:''}):C.material({id:C.id(),title:it.title.replace(/…$/,''),text:it.text,url:'',reading:{status:'provided',source:'user',complete:false}}));
    if(!openEditor(null,[],{name:items[0].folder||'我的收藏',materials}))return;
    editor.libItems=items.map(it=>it.id);
    if(items.length===1&&!items[0].url)editor.title=items[0].title.replace(/…$/,'');
    persistDraft();render();
    const toRead=editor.materials.filter(m=>m.url&&!C.text(m.text).trim()).map(m=>m.id);
    if(toRead.length)setTimeout(()=>readMaterials(toRead),0);
  }
  function libDone(ed){
    // 回到首页时停在这篇所在的收藏夹，避免刚整理好的结果被之前的筛选挡住
    if(ed){folder=ed.folder||'';libView='';libChosen=true;libFilter='all';libPicked=[];search='';}
    const ids=C.arr(ed&&ed.libItems);if(!ids.length)return;
    lib.items=lib.items.filter(it=>!ids.includes(it.id));libSave();
  }
  function libReconcile(){
    if(!lib.items.length)return;
    const urls=new Set();state.notes.forEach(n=>C.arr(n.materials).forEach(m=>{const u=libNormUrl(m.url);if(u)urls.add(u);}));
    const keep=lib.items.filter(it=>!(it.url&&urls.has(libNormUrl(it.url))));
    if(keep.length!==lib.items.length){lib.items=keep;libSave();}
  }
  function libCounts(checks){const k={ok:0,bad:0,none:0,skip:0};C.arr(checks).forEach(c=>{if(c.reviewable===false||c.rv===false)return;const st=c.status||c.s;if(st==='supported')k.ok++;else if(st==='adjust')k.bad++;else if(st==='unchecked')k.skip++;else k.none++;});return k;}
  function libKind(r){if(r.pending||!r.live)return 'new';if(r.bad)return 'bad';if(r.skip||!(r.ok+r.none))return 'todo';if(r.none)return 'weak';return 'ok';}
  function libPill(r){const k=r.k;return k==='new'?(r.pending&&(r.kind==='article'||r.kind==='zother')?'需补正文':'未整理'):k==='bad'?r.bad+' 处与资料不符':k==='todo'?(r.skip?'还差 '+r.skip+' 处没核':'还没核查'):k==='weak'?r.none+' 处暂无依据':'都有依据';}
  function libFolders(){const own=state.notes.filter(n=>!n.demo);return [...new Set(['我的收藏',...state.folders,...own.map(n=>n.folder||'我的收藏'),...lib.items.map(i=>i.folder||'我的收藏')])].filter(Boolean);}
  function libRows(isEx){
    if(isEx){
      const rank=r=>({bad:0,ok:1,todo:2,weak:3})[r.k]*10+(r.id==='e7'?0:1);
      return LIB_EX.map(e=>{const k=libCounts(e.checks),adj=e.checks.find(c=>c.s==='adjust'&&c.rv!==false);const r={key:'e:'+e.id,ex:true,id:e.id,title:e.title,url:e.url,folder:'',src:e.src,live:true,...k,fix:e.fix||(adj?{o:libClip(adj.q,34),f:libClip(adj.a||adj.r,46)}:null)};r.k=libKind(r);return r;}).sort((a,b)=>rank(a)-rank(b));
    }
    const q=search.trim().toLowerCase();
    const notes=state.notes.filter(n=>!n.demo).slice().sort((a,b)=>(b.updatedAt||'').localeCompare(a.updatedAt||'')).map(n=>{
      const k=libCounts(n.live?.checks),adj=C.arr(n.live?.checks).find(c=>c.status==='adjust'&&c.reviewable!==false),m=C.arr(n.materials).find(x=>x.url)||{};
      const r={key:'n:'+n.id,id:n.id,title:n.title||'未命名整理',url:m.url||'',folder:n.folder||'我的收藏',src:C.arr(n.materials).length+' 篇材料',live:Boolean(n.live),...k,
        fix:adj?{o:libClip(adj.quote||adj.claim,34),f:libClip(adj.alternative||adj.condition||adj.reason,46),check:adj.id}:null,
        when:n.live&&n.updatedAt?String(n.updatedAt).slice(5,10):'',hay:[n.title,n.folder,...C.arr(n.materials).map(x=>x.title)].join(' ')};
      r.k=libKind(r);return r;});
    const pend=lib.items.map(it=>{const r={key:'p:'+it.id,pending:true,id:it.id,kind:it.kind,title:it.title,url:it.url,folder:it.folder||'我的收藏',src:'刚收藏 · '+(LIB_KIND_LABEL[it.kind]||'待整理'),live:false,ok:0,bad:0,none:0,skip:0,hay:[it.title,it.folder,it.url].join(' ')};r.k='new';return r;});
    return pend.concat(notes).filter(r=>(!folder||r.folder===folder)&&(!q||r.hay.toLowerCase().includes(q)));
  }
  function libRow(r,showFolder){
    const picked=libPicked.includes(r.key),total=r.ok+r.bad+r.none+r.skip,w=n=>(total?Math.round(n/total*100):0)+'%';
    const open=r.ex?`data-zg="lib-ex-open" ${dataId(r.id)}`:r.pending?`data-zg="lib-run-one" ${dataId(r.id)}`:`data-zg="note" ${dataId(r.id)}`;
    const meta=[showFolder&&r.folder?r.folder:'',r.src,!r.pending&&r.live&&total?total+' 处关键说法':'',r.when?'核查于 '+r.when:''].filter(Boolean).join(' · ');
    const fix=r.k==='bad'&&r.fix?`<span class="zg-lib-fix"><s>${safe(r.fix.o)}</s><span class="to">${safe(r.fix.f)}</span>${r.bad>1?`<span class="more">另有 ${r.bad-1} 处</span>`:''}<button type="button" class="zg-lib-remind" ${r.ex?`data-zg="lib-ex-remind" ${dataId(r.id)}`:`data-zg="lib-remind" ${dataId(r.id)} data-check="${safe(r.fix.check||'')}"`} aria-label="${safe('给「'+r.title+'」的作者写评论提醒')}">提醒作者</button></span>`:'';
    const run=r.ex?button('查看核查结果','lib-ex-open',dataId(r.id),'text'):r.pending?button(r.kind==='article'||r.kind==='zother'?'补正文':'整理核查','lib-run-one',dataId(r.id),'text'):r.k==='todo'&&r.skip?button('继续核查','lib-continue',dataId(r.id),'text'):button(r.k==='bad'?'看全部更正':'查看结果','note',dataId(r.id),'text');
    const extra=(r.url?`<a class="zg-btn text" href="${safe(r.url)}" target="_blank" rel="noopener noreferrer">打开原文</a>`:'')+(r.pending?button('移除','lib-del-pending',dataId(r.id),'text'):'');
    return `<div class="zg-lib-row${picked?' is-picked':''}" role="listitem"><button type="button" class="zg-lib-ck${picked?' is-on':''}" data-zg="lib-pick" data-key="${safe(r.key)}" aria-pressed="${picked}" aria-label="${safe((picked?'取消选择：':'选择：')+r.title)}"><svg width="13" height="13" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 7.5l2.5 2.5 5.5-6" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><span class="zg-lib-bar" role="img" aria-label="${safe(r.pending||!r.live?'还没整理':r.ok+' 处有资料支持，'+r.bad+' 处与资料不符，'+r.none+' 处暂无资料，'+r.skip+' 处还没核查')}"><span style="width:${w(r.ok)}" class="ok"></span><span style="width:${w(r.bad)}" class="bad"></span><span style="width:${w(r.none)}" class="none"></span></span><div class="zg-lib-rtext"><button type="button" class="zg-lib-title" ${open}>${safe(r.title)}</button>${fix}<span class="zg-lib-metarow"><span class="zg-lib-meta">${safe(meta)}</span><span class="zg-lib-acts">${run}${extra}</span></span></div><span class="zg-lib-pill p-${r.k}">${safe(libPill(r))}</span></div>`;
  }
  function libContinueCard(){
    const drafts=listDrafts().slice().sort((a,b)=>String(b.updatedAt||'').localeCompare(String(a.updatedAt||'')));
    if(drafts.length){const d=drafts[0],e=d.editor,name=e.title||C.arr(e.materials).map(m=>m.title).find(Boolean)||e.folder||'未命名草稿';
      return `<section class="zg-lib-card zg-lib-cont" aria-labelledby="zg-lib-cont-h"><h2 id="zg-lib-cont-h">继续上次的整理</h2><p class="zg-lib-cont-title">${safe(name)}</p><p class="zg-lib-cont-sub">${safe(d.pending?'结果待确认':e.requestId?'可以找回处理进度':'输入草稿')}${drafts.length>1?' · 还有 '+(drafts.length-1)+' 份草稿':''}</p><div class="zg-lib-cont-actions">${button('继续','resume',dataId(e.id),'primary')}${button('删除草稿','delete-draft',dataId(e.id),'text')}</div></section>`;}
    const x=state.notes.filter(n=>!n.demo&&n.live).map(n=>({n,k:libCounts(n.live.checks)})).filter(x=>x.k.skip>0).sort((a,b)=>String(b.n.updatedAt||'').localeCompare(String(a.n.updatedAt||'')))[0];
    if(x){const t=x.k.ok+x.k.bad+x.k.none+x.k.skip,done=t-x.k.skip;
      return `<section class="zg-lib-card zg-lib-cont" aria-labelledby="zg-lib-cont-h"><h2 id="zg-lib-cont-h">继续上次的整理</h2><p class="zg-lib-cont-title">${safe(x.n.title||'未命名整理')}</p><div class="zg-lib-prog-row"><span>已核查 ${done} / ${t} 处关键说法</span><span>还差 ${x.k.skip} 处</span></div><div class="zg-lib-prog" role="progressbar" aria-valuemin="0" aria-valuemax="${t}" aria-valuenow="${done}" aria-label="核查进度"><span style="width:${Math.round(done/t*100)}%"></span></div><div class="zg-lib-cont-actions">${button('继续核查 '+x.k.skip+' 处','lib-continue',dataId(x.n.id),'primary')}${button('先看结果','note',dataId(x.n.id),'text')}</div></section>`;}
    return '';
  }
  function libDemoCard(){
    return `<figure class="zg-lib-card zg-lib-demo" id="zg-lib-demo" aria-labelledby="zg-lib-demo-h"><h2 id="zg-lib-demo-h">核查结果长这样</h2><div class="zg-lib-democap"><span>XLOOKUP 进阶指南里的三处说法</span>${button('播放核查过程','lib-demo-replay','','text')}</div><p class="zg-lib-slip">XLOOKUP 一共有<del class="mk bad">5 个参数</del><ins class="fix">官方共 6 个</ins>。第 4 个参数可以不填，<mark class="mk ok">不填时默认报错</mark>。<span class="mk none">多个条件可以用 &amp; 连起来查</span>。</p><dl class="zg-lib-notes"><div class="n1"><dt class="bad">与资料不符</dt><dd>官方语法共 6 个参数，漏了最后的「搜索方式」。</dd></div><div class="n2"><dt class="ok">有资料支持</dt><dd>Microsoft 支持文档：不填且找不到时返回 #N/A。</dd></div><div class="n3"><dt class="none">暂无资料支持</dt><dd>资料没讲用 &amp; 连接多个条件，先当参考。</dd></div></dl></figure>`;
  }
  function libExModal(id){
    const e=LIB_EX.find(x=>x.id===id);if(!e)return;
    const k=libCounts(e.checks),op=e.checks.filter(c=>c.rv===false);
    const item=c=>`<li><blockquote>${safe(c.q)}</blockquote>${c.s==='adjust'&&c.a?`<p class="zg-lib-exa"><strong>资料怎么说</strong>${safe(c.a)}</p>`:''}${c.r?`<p class="zg-lib-exr">${safe(c.r)}</p>`:''}${c.ev.length?`<p class="zg-lib-exev">依据：${c.ev.map(v=>`<a href="${safe(v.u)}" target="_blank" rel="noopener noreferrer">${safe(v.t||v.u)}</a>`).join('；')}</p>`:''}</li>`;
    const groups=[['adjust','与资料不符','bad'],['unverified','暂无资料支持','none'],['supported','有资料支持','ok'],['unchecked','本轮未核查','skip']];
    const body=`<p class="zg-muted">${safe(e.src)} · 2026-11-29 用知更核查 · 正文是知乎开放平台返回的摘要，不是全文。</p><p class="zg-lib-exsum">${k.ok+k.bad+k.none+k.skip} 处关键说法：${k.ok} 处有资料支持，${k.bad} 处与资料不符，${k.none} 处暂无资料，${k.skip} 处本轮未核查。</p>${groups.map(([s,label,cls])=>{const cs=e.checks.filter(c=>c.rv!==false&&(c.s===s||(s==='unverified'&&!['adjust','supported','unchecked'].includes(c.s))));return cs.length?`<section class="zg-lib-exg ${cls}"><h3>${label} · ${cs.length}</h3><ul>${cs.map(item).join('')}</ul></section>`:'';}).join('')}${op.length?`<section class="zg-lib-exg muted"><h3>作者观点和经验 · ${op.length}</h3><p class="zg-muted">只标归属，不当作事实去核查。</p></section>`:''}`;
    openModal(e.title,body,`${k.bad?button('写评论提醒作者','lib-ex-remind',dataId(id),'secondary'):''}<a class="zg-btn text" href="${safe(e.url)}" target="_blank" rel="noopener noreferrer">打开原文</a>${button('关闭','modal-close','','primary')}`,true);
    modalState={type:'lib-example',id};
  }
  function libExDraft(e){
    const list=e.checks.filter(c=>c.s==='adjust'&&c.rv!==false).slice(0,3);
    const items=list.map((c,i)=>{const v=c.ev[0];return `${list.length>1?(i+1)+'. ':''}原文说：「${libClip(c.q,60)}」\n现在的说法：${libClip(c.a||c.r,120)}${v?'\n依据：'+v.t+' '+v.u:''}`;});
    return `你好，按我查到的资料，文中${list.length>1?'有 '+list.length+' 处':'有一处'}可能需要更新：\n\n${items.join('\n\n')}\n\n供参考，如果我理解有误，欢迎指正。`;
  }
  function libExRemind(id){
    const e=LIB_EX.find(x=>x.id===id);if(!e)return;
    openModal('写评论提醒作者',`<p class="zg-muted">知更只生成草稿，不会替你发表。复制后到原文下面发评论，可以先改成你自己的话。</p><label class="zg-field"><span>评论草稿</span><textarea id="zg-lib-draft" rows="10" readonly>${safe(libExDraft(e))}</textarea></label>`,`${button('复制','lib-ex-copy','','secondary')}${button('复制并打开原文','lib-ex-copy-open',dataId(id),'primary')}`);
    modalState={type:'lib-remind',id};
  }
  async function libCopy(){
    const ta=modal.querySelector('#zg-lib-draft');if(!ta)return false;
    try{await navigator.clipboard.writeText(ta.value);return true;}catch{try{ta.select();return document.execCommand('copy');}catch{return false;}}
  }
  function libAction(action,el,id){
    if(action==='lib-folder'){const f=el.dataset.folder||'';if(f===LIB_EXF){libView=LIB_EXF;folder='';}else{libView='';folder=f;}libChosen=true;libFilter='all';libPicked=[];libExpanded=false;libMoveOpen=false;render();return true;}
    if(action==='lib-tab'){libFilter=el.dataset.k||'all';libPicked=[];libMoveOpen=false;render();return true;}
    if(action==='lib-pick'){const k=el.dataset.key;libPicked=libPicked.includes(k)?libPicked.filter(x=>x!==k):[...libPicked,k];render();return true;}
    if(action==='lib-clear'){libPicked=[];libMoveOpen=false;render();return true;}
    if(action==='lib-expand'){libExpanded=true;render();return true;}
    if(action==='lib-collect'){libCollect(false);return true;}
    if(action==='lib-collect-run'){libCollect(true);return true;}
    if(action==='lib-run-one'){const it=lib.items.find(x=>x.id===id);if(it)libRun([it]);return true;}
    if(action==='lib-run-folder'){libRun(libRows(false).filter(r=>r.pending).map(r=>lib.items.find(x=>x.id===r.id)));return true;}
    if(action==='lib-run-picked'){const its=libPicked.filter(k=>k.startsWith('p:')).map(k=>lib.items.find(x=>x.id===k.slice(2))).filter(Boolean);const skipped=libPicked.length-its.length;if(!its.length){notify(libView===LIB_EXF?'示例收藏夹里的文章已经整理好了，点标题可以看核查结果。':'所选的都已经整理过了，点标题可以看结果。');return true;}libPicked=[];libRun(its);if(skipped)setTimeout(()=>notify('已整理过的 '+skipped+' 篇不会重复整理。'),300);return true;}
    if(action==='lib-move-toggle'){libMoveOpen=!libMoveOpen;render();return true;}
    if(action==='lib-move'){const f=el.dataset.folder;if(!f)return true;let n=0;for(const k of libPicked){if(k.startsWith('p:')){const it=lib.items.find(x=>x.id===k.slice(2));if(it){it.folder=f;n++;}}else if(k.startsWith('n:')){if(updateNote(k.slice(2),x=>{x.folder=f;},'移到收藏夹'))n++;}}libSave();libPicked=[];libMoveOpen=false;render();notify('已把 '+n+' 篇移到「'+f+'」');return true;}
    if(action==='lib-del-pending'){lib.items=lib.items.filter(x=>x.id!==id);libPicked=libPicked.filter(k=>k!=='p:'+id);libSave();render();notify('已从收藏里移除。');return true;}
    if(action==='lib-ex-open'){libExModal(id);return true;}
    if(action==='lib-ex-remind'){libExRemind(id);return true;}
    if(action==='lib-ex-copy'){libCopy().then(ok=>notify(ok?'已复制评论草稿。':'没能自动复制，请手动选中草稿复制。'));return true;}
    if(action==='lib-ex-copy-open'){const e=LIB_EX.find(x=>x.id===id);libCopy().then(ok=>{notify(ok?'已复制评论草稿，到原文下面粘贴发表。':'没能自动复制，请手动选中草稿复制。');});if(e)window.open(e.url,'_blank','noopener');return true;}
    if(action==='lib-ex-hide'){lib.exHidden=true;libSave();if(libView===LIB_EXF)libView='';libChosen=true;libFilter='all';libPicked=[];render();notify('已隐藏示例收藏夹，左栏下方可以重新显示。');return true;}
    if(action==='lib-ex-show'){lib.exHidden=false;libSave();libView=LIB_EXF;folder='';libChosen=true;libFilter='all';libPicked=[];libExpanded=false;render();return true;}
    if(action==='lib-remind'){navigate('#note='+encodeURIComponent(id));if(el.dataset.check)openBackflow(el.dataset.check);return true;}
    if(action==='lib-continue'){navigate('#note='+encodeURIComponent(id));const b=document.querySelector('[data-zg="continue-checks"]');if(b)b.click();else notify('打开整理结果后，点「继续核查」。');return true;}
    if(action==='lib-demo-replay'){const f=document.getElementById('zg-lib-demo');if(f){f.classList.remove('is-play');void f.offsetWidth;f.classList.add('is-play');}return true;}
    return false;
  }
  function home(){
    if(trashMode)return homeLegacy();
    libReconcile();
    const own=state.notes.filter(n=>!n.demo),fresh=!own.length&&!lib.items.length;
    let view=libChosen?libView:(fresh&&!lib.exHidden?LIB_EXF:'');
    if(view===LIB_EXF&&lib.exHidden)view='';
    const isEx=view===LIB_EXF,showBand=isEx||fresh;
    const rows=libRows(isEx);
    const count=k=>rows.filter(r=>k==='all'||r.k===k).length;
    const tabDefs=[['all','全部'],['new','未整理'],['bad','有说法不符'],['todo','还没核完'],['weak','有暂无依据'],['ok','都有依据']];
    if(libFilter!=='all'&&!count(libFilter))libFilter='all';
    const tabs=tabDefs.filter(([k])=>k==='all'||k===libFilter||count(k)>0).map(([k,label])=>`<button type="button" role="tab" class="zg-lib-tab${libFilter===k?' is-on':''}" data-zg="lib-tab" data-k="${k}" aria-selected="${libFilter===k}">${label} ${count(k)}</button>`).join('');
    const shown=rows.filter(r=>libFilter==='all'||r.k===libFilter),folded=isEx&&libFilter==='all'&&!libExpanded&&shown.length>8,visible=folded?shown.slice(0,8):shown;
    const folders=libFolders(),fcount=f=>own.filter(n=>(n.folder||'我的收藏')===f).length+lib.items.filter(i=>(i.folder||'我的收藏')===f).length;
    const railBtn=(label,value,n,on,extra='')=>`<button type="button" class="zg-lib-fd${on?' is-on':''}" data-zg="lib-folder" data-folder="${safe(value)}" aria-current="${on?'page':'false'}"><span>${label}${extra}</span><span class="n">${n}</span></button>`;
    const rail=`<nav class="zg-lib-rail" aria-label="收藏夹"><p class="zg-lib-label">收藏夹</p>${railBtn('全部收藏','',own.length+lib.items.length,!isEx&&!folder)}${folders.map(f=>railBtn(safe(f),f,fcount(f),!isEx&&folder===f)).join('')}${button('＋ 新建收藏夹','new-folder','','text zg-lib-newf')}${nativeFolderEntry()}${lib.exHidden?'':`<div class="zg-lib-sep" role="presentation"></div>${railBtn('示例收藏夹','__example__',LIB_EX.length,isEx,'<span class="zg-lib-tag">示例</span>')}`}<div class="zg-lib-foot"><p>收藏和整理结果保存在这个浏览器里，换设备不会同步。</p><div>${own.length?button('备份','backup','','text'):''}${button('恢复备份','import-backup','','text')}${state.trash.length?button('最近删除','toggle-trash','','text'):''}${lib.exHidden?button('显示示例收藏夹','lib-ex-show','','text'):''}</div></div></nav>`;
    const es=libParse(libText),[hint,tone]=libHint(es),target=folder&&!isEx?folder:'我的收藏';
    const add=`<section class="zg-lib-add" aria-label="添加收藏">${showBand?`<div class="zg-lib-hero"><h1>收藏的长文，<br>逐句核对后再用。</h1><p>把知乎收藏收进来，知更按问题整理出答案和步骤，再把每个说法和资料对一遍。</p></div>`:`<div class="zg-lib-sechead"><h2>添加收藏</h2><span>一次一篇或一批，每行一个链接</span></div>`}<div class="zg-lib-box"><label class="zg-lib-sr" for="zg-lib-input">粘贴链接或正文</label><textarea id="zg-lib-input" rows="3" placeholder="粘贴知乎回答、问题链接或正文；一次收藏多篇时，每行放一个链接">${safe(libText)}</textarea><div class="zg-lib-addbar"><span id="zg-lib-hint" class="zg-lib-hint${tone?' '+tone:''}" role="status">${safe(hint)}</span><label class="zg-lib-target">放进<select id="zg-lib-target">${folders.map(f=>`<option value="${safe(f)}"${f===target?' selected':''}>${safe(f)}</option>`).join('')}</select></label><button type="button" class="zg-btn secondary" data-zg="lib-collect" id="zg-lib-only"${es.length>1?' hidden':''}${es.length?'':' disabled'}>只收藏</button><button type="button" class="zg-btn primary" data-zg="lib-collect-run" id="zg-lib-run"${es.length?'':' disabled'}>${es.length>1?'收藏 '+es.length+' 篇':'收藏并整理核查'}</button></div></div><div class="zg-lib-status">${statusChip()}</div></section>`;
    let head;
    if(isEx){head=`<div class="zg-lib-fhead"><div><div class="zg-lib-ftitle"><h2>示例收藏夹</h2><span class="zg-lib-tag">示例</span></div><p class="zg-lib-fsum">${LIB_EX.length} 篇真实知乎收藏 · ${count('bad')} 篇有说法与资料不符 · ${count('ok')} 篇全部说法都有依据</p></div>${button('看 XLOOKUP 的核查结果','lib-ex-open',dataId('e7'),'primary')}</div><div class="zg-lib-exnote"><span>2026 年 11 月 29 日用知更整理核查的真实结果，正文来自知乎开放平台摘要。作者观点和个人经验只标归属、不计入。</span>${button('隐藏示例','lib-ex-hide','','text')}</div>`;}
    else{const pend=rows.filter(r=>r.pending).length,k={bad:count('bad'),todo:count('todo')},name=folder||'全部收藏';
      head=`<div class="zg-lib-fhead"><div><div class="zg-lib-ftitle"><h2>${safe(name)}</h2></div><p class="zg-lib-fsum">${rows.length?rows.length+' 篇'+(k.bad?' · '+k.bad+' 篇有说法与资料不符':'')+(pend?' · '+pend+' 篇还没整理':'')+(k.todo?' · '+k.todo+' 篇还没核完':''):search?'没有匹配的收藏':'还没有收藏'}</p></div><div class="zg-lib-factions">${own.length+lib.items.length>6||search?`<label class="zg-lib-search"><span class="zg-lib-sr">搜索收藏</span><input data-input="search" value="${safe(search)}" placeholder="搜索标题或收藏夹"></label>`:''}${folder&&own.some(n=>n.folder===folder)?button('学习这个收藏夹','learn-filtered-folder','','text'):''}${button(pend?'整理核查未整理的 '+Math.min(pend,20)+' 篇':'没有未整理的收藏','lib-run-folder',pend?'':'disabled','primary')}</div></div>`;}
    const pickedRows=rows.filter(r=>libPicked.includes(r.key));
    const selbar=pickedRows.length?`<div class="zg-lib-selwrap"><div class="zg-lib-selbar" role="region" aria-label="已选操作"><strong>已选 ${pickedRows.length} 篇</strong>${button('整理核查所选 '+pickedRows.length+' 篇','lib-run-picked','','primary')}${isEx?'':button('移到收藏夹','lib-move-toggle',`aria-expanded="${libMoveOpen}"`,'secondary')}${button('取消选择','lib-clear','','secondary')}</div>${libMoveOpen&&!isEx?`<div class="zg-lib-menu" role="group" aria-label="选择目标收藏夹"><span>移到</span>${folders.filter(f=>f!==folder).map(f=>`<button type="button" class="zg-lib-chip" data-zg="lib-move" data-folder="${safe(f)}">${safe(f)}</button>`).join('')}</div>`:''}</div>`:'';
    const empty=!isEx&&!rows.length?`<div class="zg-lib-empty"><p class="t">${search?'没有匹配的收藏':own.length+lib.items.length?'这个收藏夹还是空的':'还没有自己的收藏'}</p><p>把链接或正文粘贴到上面的输入框，一次可以收藏一批。收藏以后，勾选几篇一起整理核查。</p>${button(lib.exHidden?'显示示例收藏夹':'先看示例收藏夹','lib-ex-show','','secondary')}</div>`:'';
    const list=`<section class="zg-lib-list" aria-label="${safe(isEx?'示例收藏夹':folder||'全部收藏')}">${head}${rows.length?`<div class="zg-lib-tabs" role="tablist" aria-label="按状态筛选">${tabs}</div>`:''}${selbar}<div role="list">${visible.map(r=>libRow(r,!isEx&&!folder)).join('')}</div>${folded?button('显示全部 '+shown.length+' 篇','lib-expand','','secondary zg-lib-more'):''}${empty}</section>`;
    const alerts=location.hash==='#zhihu-folder'?'<p class="zg-alert" role="status">已返回知更，请选择知乎公开收藏夹继续。</p>':location.hash==='#zhihu-folder-auth-failed'?'<p class="zg-alert" role="status">知乎授权未完成，可以重新连接或手动添加。</p>':'';
    const cont=libContinueCard();
    const aside=`<aside class="zg-lib-aside">${cont?`<div class="zg-lib-a-cont">${cont}</div>`:`<div class="zg-lib-a-demo">${libDemoCard()}</div>`}<div class="zg-lib-a-hot">${hotPanel()}</div></aside>`;
    return `<div class="zg-lib-wrap"><div class="zg-lib" data-v52>${rail}<div class="zg-lib-main">${alerts}${add}${list}${showBand?'':homeNodeBanner()}</div>${aside}</div></div>`;
  }
'''

CSS = r'''
<style id="zg-v52">
/* === v52：收藏夹首页 === */
.zg-main:has(.zg-lib){max-width:1400px}
.zg-lib-wrap{container-type:inline-size}
.zg-lib{display:grid;grid-template-columns:224px minmax(0,1fr) 320px;grid-template-areas:"rail main aside";align-items:start;background:#fff;border-radius:14px;box-shadow:0 1px 2px rgba(16,24,40,.05),0 24px 48px -32px rgba(16,24,40,.25);overflow:hidden;color:var(--zg-text)}
.zg-lib-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.zg-lib-rail{grid-area:rail;align-self:stretch;box-sizing:border-box;padding:22px 12px;background:#F8FAFC;border-right:1px solid #E4E8EE;display:flex;flex-direction:column;gap:4px;min-width:0}
.zg-lib-label{margin:0 10px 8px;font-size:12.5px;color:#7A8698}
.zg-lib-fd{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;border:0;background:transparent;font:inherit;font-size:15px;color:var(--zg-text);text-align:left;padding:0 10px;min-height:40px;border-radius:8px;cursor:pointer}
.zg-lib-fd:hover{background:#EEF2F7}.zg-lib-fd.is-on{background:#E6EEFC;color:var(--zg-ink);font-weight:600}
.zg-lib-fd>span:first-child{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:inline-flex;align-items:center;gap:8px}
.zg-lib-fd .n{font-size:13px;color:#7A8698;font-weight:400}
.zg-lib-rail .zg-btn{justify-content:flex-start}
.zg-lib-newf{color:var(--zg-blue)}
.zg-lib-tag{display:inline-flex;align-items:center;font-size:12px;font-weight:500;line-height:1;padding:4px 7px;border-radius:6px;background:#EEF1F5;color:#5D6B7E}
.zg-lib-sep{height:1px;background:#E4E8EE;margin:10px 10px}
.zg-lib-foot{margin-top:auto;padding:18px 10px 0;font-size:12.5px;line-height:1.7;color:#7A8698}
.zg-lib-foot p{margin:0 0 4px}.zg-lib-foot div{display:flex;flex-wrap:wrap;gap:0 4px}.zg-lib-foot .zg-btn{min-height:30px;padding:0 6px;font-size:12.5px}
.zg-lib-main{grid-area:main;min-width:0;box-sizing:border-box;padding:24px 28px 28px;display:flex;flex-direction:column;gap:24px}
.zg-lib-aside{grid-area:aside;align-self:stretch;min-width:0;box-sizing:border-box;padding:20px 16px;border-left:1px solid #E4E8EE;background:#F8FAFC;display:flex;flex-direction:column;gap:16px}
.zg-lib-add{display:flex;flex-direction:column;gap:12px}
.zg-lib-hero{display:flex;flex-direction:column;gap:10px;margin-bottom:4px}
.zg-lib-hero h1{margin:0;font-family:var(--zg-serif);font-size:32px;line-height:1.3;color:var(--zg-ink);font-weight:700;letter-spacing:0}
.zg-lib-hero p{margin:0;font-size:15px;line-height:1.75;color:var(--zg-muted);max-width:560px}
.zg-lib-sechead{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}
.zg-lib-sechead h2{margin:0;font-size:16px;color:var(--zg-ink)}.zg-lib-sechead span{font-size:13px;color:#7A8698}
.zg-lib-box{border:1.5px solid #DCE2EA;border-radius:12px;padding:6px;background:#fff;transition:border-color .16s,box-shadow .16s}
.zg-lib-box:focus-within{border-color:var(--zg-blue);box-shadow:0 0 0 4px rgba(29,91,214,.10)}
.zg-lib-box textarea{display:block;width:100%;box-sizing:border-box;border:0;resize:vertical;font:inherit;font-size:15px;line-height:1.7;padding:10px 12px;min-height:76px;color:var(--zg-ink);background:transparent}
.zg-lib-box textarea:focus{outline:none}
.zg-lib-addbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:6px 6px 4px 12px;border-top:1px dashed #E4E8EE}
.zg-lib-addbar [hidden]{display:none!important}
.zg-lib-hint{flex:1 1 260px;font-size:13.5px;line-height:1.6;color:#7A8698}.zg-lib-hint.ok{color:var(--zg-green)}.zg-lib-hint.warn{color:var(--zg-warning)}
.zg-lib-target{display:inline-flex;align-items:center;gap:8px;font-size:13.5px;color:var(--zg-muted)}
.zg-lib-target select{min-height:38px;border:1px solid #DCE2EA;border-radius:8px;background:#fff;font:inherit;font-size:14px;color:var(--zg-ink);padding:0 10px;max-width:180px}
.zg-lib-status{display:flex;justify-content:flex-start}
.zg-lib-fhead{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap}
.zg-lib-ftitle{display:flex;align-items:center;gap:10px}
.zg-lib-ftitle h2{margin:0;font-family:var(--zg-serif);font-size:26px;line-height:1.3;color:var(--zg-ink)}
.zg-lib-fsum{margin:4px 0 0;font-size:14px;color:var(--zg-muted)}
.zg-lib-factions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.zg-lib-search input{min-height:38px;border:1px solid #DCE2EA;border-radius:8px;font:inherit;font-size:14px;padding:0 10px;width:180px}
.zg-lib-exnote{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:10px 14px;border-radius:10px;background:#F4F7FB;font-size:13.5px;line-height:1.7;color:var(--zg-muted)}
.zg-lib-exnote span{flex:1 1 320px}
.zg-lib-list{display:flex;flex-direction:column;gap:14px}
.zg-lib-tabs{border-bottom:1px solid #E4E8EE;display:flex;flex-wrap:wrap}
.zg-lib-tab{border:0;background:transparent;font:inherit;font-size:14px;color:var(--zg-muted);padding:0 2px 10px;margin-right:22px;cursor:pointer;border-bottom:2px solid transparent;white-space:nowrap}
.zg-lib-tab:hover{color:var(--zg-ink)}.zg-lib-tab.is-on{color:var(--zg-ink);font-weight:600;border-bottom-color:var(--zg-ink)}
.zg-lib-row{display:flex;align-items:center;gap:14px;padding:14px 10px;border-top:1px solid #EEF1F5;border-radius:10px}
.zg-lib-row:hover{background:#F8FAFC}.zg-lib-row.is-picked{background:#F2F6FE}
.zg-lib-ck{flex:none;width:22px;height:22px;border-radius:6px;border:1.5px solid #B7C0CC;background:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
.zg-lib-ck svg{opacity:0}.zg-lib-ck.is-on{background:var(--zg-blue);border-color:var(--zg-blue)}.zg-lib-ck.is-on svg{opacity:1}
.zg-lib-bar{flex:none;display:flex;width:60px;height:6px;border-radius:999px;overflow:hidden;background:#EEF1F5}
.zg-lib-bar .ok{background:#7CC79A}.zg-lib-bar .bad{background:#E58F84}.zg-lib-bar .none{background:#E3B341}
.zg-lib-rtext{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px;align-items:flex-start}
.zg-lib-title{border:0;background:transparent;padding:0;margin:0;font-family:var(--zg-serif);font-size:16.5px;line-height:1.5;color:var(--zg-ink);text-align:left;cursor:pointer;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.zg-lib-title:hover{color:var(--zg-blue)}
.zg-lib-fix{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;font-size:13.5px;line-height:1.6}
.zg-lib-fix s{color:#7A8698;text-decoration-color:var(--zg-danger);text-decoration-thickness:1.5px}
.zg-lib-fix .to{color:var(--zg-danger)}.zg-lib-fix .more{font-size:12.5px;color:#7A8698}
.zg-lib-remind{border:0;background:transparent;font:inherit;font-size:13px;color:var(--zg-blue);padding:0 6px;min-height:28px;border-radius:6px;cursor:pointer}
.zg-lib-remind:hover{background:#EEF4FF}
.zg-lib-meta{font-size:12.5px;color:#7A8698}
.zg-lib-metarow{display:flex;flex-wrap:wrap;align-items:center;gap:2px 10px;min-height:30px}
.zg-lib-acts{display:inline-flex;gap:2px;opacity:0;transition:opacity .14s}
.zg-lib-row:hover .zg-lib-acts,.zg-lib-row:focus-within .zg-lib-acts{opacity:1}
.zg-lib-acts .zg-btn{min-height:30px;padding:0 8px;font-size:13px}
.zg-lib-pill{flex:none;font-size:12.5px;padding:3px 9px;border-radius:999px;white-space:nowrap}
.zg-lib-pill.p-bad{background:#FBE3DF;color:var(--zg-danger)}.zg-lib-pill.p-todo{background:#FDF1CF;color:var(--zg-warning)}.zg-lib-pill.p-weak{background:#EEF1F5;color:#5D6B7E}.zg-lib-pill.p-ok{background:#E3F5EA;color:var(--zg-green)}.zg-lib-pill.p-new{background:#fff;color:#5D6B7E;box-shadow:inset 0 0 0 1px #DCE2EA}
.zg-lib-more{align-self:center}
.zg-lib-selwrap{display:flex;flex-direction:column;gap:8px}
.zg-lib-selbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:10px 12px 10px 16px;border-radius:12px;background:var(--zg-ink);color:#fff}
.zg-lib-selbar strong{margin-right:auto;font-size:14.5px}
.zg-lib-selbar .zg-btn.secondary{background:transparent;border-color:rgba(255,255,255,.3);color:#fff}
.zg-lib-menu{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:10px 12px;border:1px solid #DCE2EA;border-radius:10px;background:#fff}
.zg-lib-menu span{font-size:13px;color:var(--zg-muted);margin-right:4px}
.zg-lib-chip{border:1px solid #DCE2EA;background:#fff;border-radius:999px;font:inherit;font-size:13.5px;color:var(--zg-text);padding:0 12px;min-height:34px;cursor:pointer}
.zg-lib-chip:hover{border-color:var(--zg-blue);color:var(--zg-blue)}
.zg-lib-empty{display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;padding:34px 16px;border:1.5px dashed #DCE2EA;border-radius:14px;color:var(--zg-muted);font-size:14px;line-height:1.7}
.zg-lib-empty p{margin:0;max-width:440px}.zg-lib-empty .t{font-family:var(--zg-serif);font-size:20px;color:var(--zg-ink)}
.zg-lib-card{background:#fff;border-radius:12px;box-shadow:0 1px 2px rgba(16,24,40,.06),0 10px 24px -18px rgba(16,24,40,.3);padding:18px;display:flex;flex-direction:column;gap:12px;margin:0}
.zg-lib-card h2{margin:0;font-size:16px;color:var(--zg-ink)}
.zg-lib-cont-title{margin:0;font-family:var(--zg-serif);font-size:17px;line-height:1.55;color:var(--zg-ink)}
.zg-lib-cont-sub{margin:0;font-size:13px;color:var(--zg-muted)}
.zg-lib-cont-actions{display:flex;gap:8px;flex-wrap:wrap}
.zg-lib-prog-row{display:flex;justify-content:space-between;gap:8px;font-size:13px;color:var(--zg-muted)}
.zg-lib-prog{height:6px;border-radius:999px;background:#E4E8EE;overflow:hidden}.zg-lib-prog span{display:block;height:100%;background:var(--zg-blue);border-radius:999px}
.zg-lib-democap{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-top:-6px;font-size:13px;color:var(--zg-muted)}
.zg-lib-democap .zg-btn{min-height:32px;padding:0 8px;font-size:13px}
.zg-lib-slip{margin:0;font-family:var(--zg-serif);font-size:16px;line-height:2;color:var(--zg-ink)}
.zg-lib-slip .mk{font:inherit;padding:1px 2px;border-radius:3px;background:transparent;color:inherit;text-decoration:none}
.zg-lib-slip .mk.bad{text-decoration:line-through;text-decoration-color:var(--zg-danger);text-decoration-thickness:2px;color:#5D6B7E}
.zg-lib-slip .mk.ok{background:linear-gradient(transparent 52%,var(--zg-mark-ok) 52%)}
.zg-lib-slip .mk.none{text-decoration:underline dotted var(--zg-warning);text-decoration-thickness:2px;text-underline-offset:6px}
.zg-lib-slip .fix{color:var(--zg-danger);font-family:var(--zg-sans);font-size:14px;margin:0 4px;text-decoration:none}
.zg-lib-notes{margin:0;display:flex;flex-direction:column;gap:6px;border-top:1px dashed #DCE2EA;padding-top:10px;font-size:13.5px;line-height:1.6}
.zg-lib-notes div{display:flex;flex-direction:column}.zg-lib-notes dt{font-weight:600}.zg-lib-notes dd{margin:0;color:var(--zg-text)}
.zg-lib-notes dt.bad{color:var(--zg-danger)}.zg-lib-notes dt.ok{color:var(--zg-green)}.zg-lib-notes dt.none{color:var(--zg-warning)}
@keyframes zgLibStrike{from{text-decoration-color:transparent;color:inherit}}
@keyframes zgLibMark{from{background-size:0 100%}to{background-size:100% 100%}}
@keyframes zgLibUnder{from{text-decoration-color:transparent}}
@keyframes zgLibIn{from{opacity:0;transform:translateY(-3px)}}
.zg-lib-demo.is-play .mk.bad{animation:zgLibStrike .4s .5s both}
.zg-lib-demo.is-play .fix{animation:zgLibIn .3s .8s both}
.zg-lib-demo.is-play .mk.ok{background-repeat:no-repeat;animation:zgLibMark .5s 1.3s both}
.zg-lib-demo.is-play .mk.none{animation:zgLibUnder .4s 2.1s both}
.zg-lib-demo.is-play .n1{animation:zgLibIn .3s .8s both}.zg-lib-demo.is-play .n2{animation:zgLibIn .3s 1.6s both}.zg-lib-demo.is-play .n3{animation:zgLibIn .3s 2.4s both}
.zg-lib-a-hot .zg-hot{margin:0;padding:18px 16px 10px;border-radius:12px;box-shadow:0 1px 2px rgba(16,24,40,.06),0 10px 24px -18px rgba(16,24,40,.3)}
.zg-lib-a-hot .zg-hot-list{grid-template-columns:1fr!important;grid-template-rows:none!important;grid-auto-flow:row!important;column-gap:0}
.zg-lib-a-hot .zg-hot-list li:nth-child(n+9){display:none}
.zg-lib-exsum{margin:0 0 6px;font-size:14px;color:var(--zg-ink)}
.zg-lib-exg{margin-top:14px}.zg-lib-exg h3{margin:0 0 8px;font-size:15px}
.zg-lib-exg.bad h3{color:var(--zg-danger)}.zg-lib-exg.ok h3{color:var(--zg-green)}.zg-lib-exg.none h3{color:var(--zg-warning)}.zg-lib-exg.skip h3,.zg-lib-exg.muted h3{color:var(--zg-muted)}
.zg-lib-exg ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.zg-lib-exg li{padding:10px 12px;border-radius:10px;background:#F8FAFC;font-size:14px;line-height:1.7}
.zg-lib-exg blockquote{margin:0 0 4px;font-family:var(--zg-serif);color:var(--zg-ink)}
.zg-lib-exg.bad blockquote{text-decoration:line-through;text-decoration-color:var(--zg-danger)}
.zg-lib-exa{margin:0;color:var(--zg-danger)}.zg-lib-exa strong{margin-right:8px}
.zg-lib-exr{margin:0;color:var(--zg-muted)}.zg-lib-exev{margin:0;font-size:13px}
#zg-lib-draft{width:100%;box-sizing:border-box;font:inherit;font-size:14px;line-height:1.7}
/* 平板：右栏拆开，「继续上次的整理」到列表上方，示例与热榜到列表下方 */
@container (max-width:1100px){
  .zg-lib{grid-template-columns:200px minmax(0,1fr);grid-template-areas:"rail cont" "rail main" "rail demo" "rail hot"}
  .zg-lib-aside{display:contents}
  .zg-lib-a-cont{grid-area:cont;padding:22px 28px 0}
  .zg-lib-a-demo{grid-area:demo;padding:0 28px 20px}
  .zg-lib-a-hot{grid-area:hot;padding:0 28px 28px}
}
/* 手机：收藏夹变成顶部横滑的一排，单栏 */
@container (max-width:720px){
  .zg-lib{grid-template-columns:minmax(0,1fr);grid-template-areas:"rail" "cont" "main" "demo" "hot";border-radius:12px}
  .zg-lib-rail{flex-direction:row;align-items:center;overflow-x:auto;padding:10px 12px;border-right:0;border-bottom:1px solid #E4E8EE;gap:6px}
  .zg-lib-rail .zg-lib-fd{flex:none;width:auto;white-space:nowrap;min-height:36px;border:1px solid #DCE2EA;border-radius:999px;background:#fff;gap:6px}
  .zg-lib-rail .zg-lib-fd.is-on{border-color:var(--zg-blue);background:#EEF4FF}
  .zg-lib-rail .zg-btn{flex:none;white-space:nowrap}
  .zg-lib-label,.zg-lib-sep,.zg-lib-foot{display:none}
  .zg-lib-main{padding:18px 16px 22px;gap:18px}
  .zg-lib-a-cont{padding:16px 16px 0}.zg-lib-a-demo{padding:0 16px 16px}.zg-lib-a-hot{padding:0 16px 18px}
  .zg-lib-hero h1{font-size:25px}
  .zg-lib-ftitle h2{font-size:22px}
  .zg-lib-fhead .zg-btn.primary{width:100%}
  .zg-lib-row{flex-wrap:wrap;align-items:flex-start;gap:10px 12px;padding:14px 4px}
  .zg-lib-bar{display:none}
  .zg-lib-rtext{flex:1 1 calc(100% - 40px)}
  .zg-lib-pill{margin-left:34px}
  .zg-lib-acts{opacity:1}
  .zg-lib-selwrap{position:sticky;bottom:10px;z-index:3}
}
@media (hover:none){.zg-lib-acts{opacity:1}}
@media (prefers-reduced-motion:reduce){.zg-lib-demo.is-play *{animation:none!important}.zg-lib-box,.zg-lib-acts{transition:none}}
</style>
'''


def apply(s):
    libex = json.dumps(ex_data(), ensure_ascii=False, separators=(',', ':'))
    funcs = FUNCS.replace('__LIBEX__', libex)
    s = rep(s, '\n  function home(){', funcs + '\n  function homeLegacy(){')
    # 整理确认保存后，把这次带进来的收藏从「待整理」里移走
    s = rep(s, "localStorage.removeItem(DRAFTS+editor.id);editor=null;pending=null;navigate('#note='+encodeURIComponent(id));notify('已确认并保存到此浏览器。');",
            "localStorage.removeItem(DRAFTS+editor.id);libDone(editor);editor=null;pending=null;navigate('#note='+encodeURIComponent(id));notify('已确认并保存到此浏览器。');")
    # 新首页的操作
    s = rep(s, "if(action==='note')return navigate('#note='+encodeURIComponent(id));",
            "if(action.startsWith('lib-')&&libAction(action,el,id))return;\n      if(action==='note')return navigate('#note='+encodeURIComponent(id));")
    # 新建收藏夹后直接切到这个收藏夹
    s = rep(s, "if(commit(s=>{s.folders=[...new Set([...s.folders,name])];})){folder=name;closeModal();render();}return;}",
            "if(commit(s=>{s.folders=[...new Set([...s.folders,name])];})){folder=name;libChosen=true;libView='';closeModal();render();}return;}")
    s = rep(s, '</head>', CSS + '</head>')
    return s
