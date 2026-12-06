"""生成知更的 index.html：以 src/original.html（v45 原版）为底，依次套上 v46 改动和 v47–v59 各层脚本。
每处替换都会检查锚点出现次数，对不上就停下报错，不会悄悄生成坏文件。说明见同目录 README.md。"""
import sys, re, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src', 'original.html')
RUNTIME = os.path.join(HERE, 'src', 'zg-runtime.js')
# 输出位置：默认 build/dist/index.html；也可以在命令后面写路径，例如 python3 build/build_html.py index.html
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, 'dist', 'index.html')

s = open(SRC, encoding='utf-8').read()
runtime = open(RUNTIME, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'anchor count {n} != {count}: {old[:90]!r}')
    s = s.replace(old, new)


# ---------------------------------------------------------------- head
rep('<title>知更 · 刘看山收藏助手（v45 知识节点与实验台账完整版）</title>',
    '<title>知更 · 刘看山收藏助手（v46 · 知乎开放平台接入版）</title>\n'
    '<!-- 前端与 server.js 分开部署时，在这里填写服务器地址，例如 https://zhigeng.example.com -->\n'
    '<meta name="zhigeng-api-base" content="">')

CSS = r"""
/* === v46：服务状态、知乎检索、热榜与收藏夹导入 === */
.zg-status-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;min-height:32px;border-radius:999px;font-size:12px;font-weight:600;border:1px solid #ebd7a7;background:var(--zg-warning-bg);color:var(--zg-warning);white-space:nowrap}
.zg-status-chip.online{border-color:#bfe3cf;background:var(--zg-green-bg);color:var(--zg-green)}
.zg-status-chip .dot{width:7px;height:7px;border-radius:50%;background:currentColor;flex-shrink:0}
.zg-hero-status{margin-top:14px}
.zg-service-note .zg-status-chip{margin-right:6px;vertical-align:middle}
.zg-zhihu-results{display:flex;flex-direction:column;gap:10px;margin-top:14px}
.zg-zhihu-result{display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border:1px solid var(--zg-line);border-radius:10px;background:#fbfcfe;cursor:pointer}
.zg-zhihu-result input{margin-top:5px;width:18px;height:18px;accent-color:var(--zg-blue);flex-shrink:0}
.zg-zhihu-result h4{font-size:15px;margin:0 0 4px;line-height:1.5}
.zg-zhihu-result p{font-size:13px;color:var(--zg-text);line-height:1.65}
.zg-zhihu-meta{font-size:12px!important;color:var(--zg-muted)!important;margin-top:4px}
.zg-hot{background:#fff;border:1px solid var(--zg-line);border-radius:12px;padding:20px 24px 16px;margin:0 0 28px}
.zg-hot-head{display:flex;justify-content:space-between;align-items:center;gap:16px;margin:0 0 14px}
.zg-hot-head h2{font-size:20px;line-height:1.4;margin:0}
.zg-hot-head .zg-btn{flex:none}
.zg-hot-sub{margin:4px 0 0;font-size:14px;line-height:1.6;color:var(--zg-muted)}
/* 热榜：编号一列、标题一列；两栏按列排（左 1–10、右 11–20），左右共用行高，每行对齐 */
.zg-hot-list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(var(--zg-hot-rows,10),auto);grid-auto-flow:column;column-gap:48px}
.zg-hot-list li{min-width:0;border-top:1px solid var(--zg-line)}
.zg-hot-item{display:grid;grid-template-columns:28px minmax(0,1fr);column-gap:12px;align-items:baseline;width:100%;height:100%;padding:10px 0;text-align:left;font-size:15px;font-weight:400;line-height:1.6;color:var(--zg-ink)}
.zg-hot-rank{text-align:right;font-size:17px;font-weight:700;line-height:1;font-variant-numeric:tabular-nums;color:var(--zg-muted)}
.zg-hot-rank.top{color:var(--zg-blue)}
.zg-hot-title{min-width:0;overflow-wrap:anywhere}
.zg-hot-item:hover .zg-hot-title{color:var(--zg-blue)}
.zg-hot-item:focus-visible{outline:2px solid var(--zg-blue);outline-offset:-2px;border-radius:4px}
.zg-hot-foot{margin:0;padding-top:12px;border-top:1px solid var(--zg-line);font-size:12.5px;line-height:1.6;color:var(--zg-muted)}
.zg-cap-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0}
.zg-cap{padding:8px 12px;border-radius:8px;background:#f5f7fa;font-size:13px;color:var(--zg-muted)}
.zg-cap.on{background:var(--zg-green-bg);color:var(--zg-green)}
@media(max-width:900px){.zg-hot-list{grid-template-columns:minmax(0,1fr);grid-template-rows:none;grid-auto-flow:row}}
@media(max-width:720px){.zg-hot{padding:16px 16px 12px}.zg-hot-head{flex-direction:column;align-items:flex-start;gap:12px}.zg-hot-head h2{font-size:18px}.zg-hot-item{grid-template-columns:24px minmax(0,1fr);column-gap:10px;padding:9px 0;line-height:1.55}.zg-cap-list{grid-template-columns:1fr}.zg-footer .zg-status-chip{white-space:normal}}
"""
rep('.zg-follow-notice{color:var(--zg-muted);font-size:13px}\n',
    '.zg-follow-notice{color:var(--zg-muted);font-size:13px}\n' + CSS)

# ---------------------------------------------------------------- runtime script
rep("""  root.ZhigengFollowup={create,topicContext,cleanReply,historyOf};
})(typeof globalThis==='undefined'?window:globalThis);

</script>""", """  root.ZhigengFollowup={create,topicContext,cleanReply,historyOf};
})(typeof globalThis==='undefined'?window:globalThis);

</script>
<script>
""" + runtime + """
</script>""")

# 追问区说明随模式变化
rep('<small>发送时会将此主题引用的材料和最近对话交给 DeepSeek。对话仅保存在此浏览器。</small>',
    "<small>${esc(root.ZhigengTransport?.followupNotice?.()||'对话仅保存在此浏览器。')}</small>")

# ---------------------------------------------------------------- api(): 交给运行时
start = s.index('  async function api(path,input,signal,options={}){\n    await new Promise(r=>setTimeout(r,40));')
end_marker = "    throw Error('当前离线预览暂不支持接口：'+path);\n  }\n"
end = s.index(end_marker, start) + len(end_marker)
s = s[:start] + ("  // v46：由运行时决定发往知更服务器还是离线演示引擎；页面里不再伪造任何检索、核查或云端结果。\n"
                 "  async function api(path,input,signal,options={}){return ZhigengTransport.call(path,input,signal,options);}\n") + s[end:]
assert 'local-extractive-preview' not in s

# ---------------------------------------------------------------- 状态标签与服务说明
rep('<div class="zg-service-note">点击开始后，所选正文、目标和环境会发送给站点接入的 DeepSeek；关键论断按需查询公开资料。为中断恢复，含引用的阶段输出和结果会在服务器暂存，有效期 24 小时。正文来源与外部核查依据分别保留。</div>',
    '<div class="zg-service-note">${serviceNote()}</div>')
rep('<footer class="zg-footer"><span>知更 · 收藏整理与关键内容核查</span>',
    '<footer class="zg-footer"><span>知更 · 收藏整理与关键内容核查 · ${statusChip()}</span>')
rep("${button('看看真实案例','examples','','text')}</div></div><img",
    "${button('看看真实案例','examples','','text')}</div><div class=\"zg-hero-status\">${statusChip()}</div></div><img")
rep('${homeNodeBanner()}', '${homeNodeBanner()}\n      ${hotPanel()}')

# 继续核查：只有能联网核查时才显示
rep("waiting.length&&!note.demo?button('继续核查 '+waiting.length+' 项','continue-checks','','secondary'):''",
    "waiting.length&&!note.demo?(ZhigengTransport.info().modelReady&&ZhigengTransport.info().zhihuReady?button('继续核查 '+waiting.length+' 项','continue-checks','','secondary'):button('待联网核查 '+waiting.length+' 项','service-info','','secondary')):''")
rep("return notify('补充条件后点击“分析、整理并核查”；本次优先核对选中的内容。');",
    "return notify(ZhigengTransport.info().modelReady&&ZhigengTransport.info().zhihuReady?'补充条件后点击“分析、整理并核查”；本次优先核对选中的内容。':'当前不能联网核查：可以先补充使用环境，或粘贴官方资料作为材料，再重新整理。');")
rep("return notify('已准备下一批待核内容，确认材料和条件后开始。');",
    "return notify(ZhigengTransport.info().zhihuReady?'已准备下一批待核内容，确认材料和条件后开始。':'当前不能联网核查；补充材料后重新整理也只会更新原句定位。');")

# 云空间与分享：如实说明保存位置
rep('无需 ChatGPT 登录。', '无需登录。')
rep('<div id="zg-error" class="zg-error" role="alert"></div><section class="zg-cloud-section">',
    '<div id="zg-error" class="zg-error" role="alert"></div>${cloudModeNotice()}<section class="zg-cloud-section">')
rep("openModal('分享前确认内容',`<p>任何持有链接的人都能阅读",
    "openModal('分享前确认内容',`${ZhigengTransport.info().online?'':'<p class=\"zg-alert\">离线演示模式：这个链接只能在当前浏览器打开，不能发给别人。需要真正的只读分享请部署 server.js。</p>'}<p>任何持有链接的人都能阅读")

# 代码实测：真正的隔离沙箱
rep('<p class="zg-alert">仅支持 ES5 JavaScript 纯计算：var、函数、循环、数组与 console.log。没有网络、文件、浏览器、Node 或安装包能力。Python、设备操作与其他环境仍需另行实测。</p>',
    '<p class="zg-alert">只运行纯计算的 JavaScript（变量、函数、循环、数组与 console.log）。代码在浏览器的隔离沙箱（Web Worker）里执行：没有网络、页面、存储、文件或安装包能力，超过 3 秒自动停止。Python、设备操作与其他环境仍需另行实测。</p>')

# 查找补充依据：不能联网时如实说明，并支持手动粘贴依据
old_search = """function searchEvidence(id){const n=current(),c=n?.live?.checks.find(c=>c.id===id);if(!c)return;openModal('查找补充依据',`<p>只填写公开主题、产品、版本和操作，不要填写私人信息。结果需读取核对并确认纳入。</p><label class="zg-field"><span>检索词</span><input id="zg-source-query" value="${safe(c.query||c.claim||c.quote)}" maxlength="240"></label><div id="zg-modal-job"></div><div id="zg-source-results"></div>`,button('关闭','modal-close')+button('查找资料','source-search','','primary'),true);modalState={type:'source',checkId:id,kind:c.type,noteId:n.id};}"""
new_search = """function searchEvidence(id){const n=current(),c=n?.live?.checks.find(c=>c.id===id);if(!c)return;const info=ZhigengTransport.info();openModal('查找补充依据',`${info.zhihuReady?'<p>只填写公开主题、产品、版本和操作，不要填写私人信息。结果来自知乎开放平台（全网搜索 + 知乎搜索），是摘要片段，需读取核对并确认纳入。</p>':`<p class="zg-alert">${info.online?'服务器还没有配置知乎开放平台 Access Secret，暂时不能联网检索。':'当前是离线演示模式，不能联网检索。'}不会显示任何模拟结果。可以在下方手动粘贴官方资料原文。</p>`}<label class="zg-field"><span>检索词</span><input id="zg-source-query" value="${safe(c.query||c.claim||c.quote)}" maxlength="240"></label><div id="zg-modal-job"></div><div id="zg-source-results"></div><details class="zg-batch" ${info.zhihuReady?'':'open'}><summary>手动粘贴一段依据原文</summary><label class="zg-field"><span>资料标题</span><input id="zg-manual-src-title" maxlength="200" placeholder="例如：pandas 2.0.0 发行说明"></label><label class="zg-field"><span>原文链接（选填）</span><input id="zg-manual-src-url" maxlength="2000" placeholder="https://…"></label><label class="zg-field"><span>原文片段（逐字粘贴）</span><textarea id="zg-manual-src-text" rows="4"></textarea></label>${button('作为材料纳入','source-manual-admit','','secondary')}</details>`,button('关闭','modal-close')+(info.zhihuReady?button('查找资料','source-search','','primary'):''),true);modalState={type:'source',checkId:id,kind:c.type,noteId:n.id};}"""
rep(old_search, new_search)

# ---------------------------------------------------------------- 示例：两份独立材料
old_fill_start = s.index("      if(action==='fill-demo-article'&&editor){")
_fill_tail = "return notify('已填入示例收藏并勾选确认范围！直接点右下角「分析、整理并核查」即可查看效果。');\n      }"
old_fill_end = s.index(_fill_tail, old_fill_start) + len(_fill_tail)
new_fill = """      if(action==='fill-demo-article'&&editor){
        const demoNote=C.material({
          id:C.id(),
          title:'pandas 2.0+ 升级后 DataFrame.append 报错迁移记录',
          url:'',
          author:'示例笔记（演示用，非真实知乎回答）',
          text:'在 pandas 2.0 及更高版本中，DataFrame.append 已被正式移除，直接运行旧教程里的 df.append(row) 会抛出 AttributeError。应当改用 pd.concat([df, new_df], ignore_index=True) 来合并数据行。需要注意的是，不要在万行循环里反复调用 pd.concat，否则会产生大量内存复制导致变慢；循环场景应先收集到 Python 列表最后一次性合并。',
          reading:{status:'provided',complete:false,notices:['已确认按现有正文范围处理。']},
          readingConfirmed:true
        });
        const official=C.material({
          id:C.id(),
          title:'pandas 2.0.0 发行说明（What’s new in 2.0.0）节选',
          url:'https://pandas.pydata.org/docs/whatsnew/v2.0.0.html',
          author:'pandas 官方文档',
          text:'Removal of prior version deprecations/changes\\nRemoved deprecated Series.append(), DataFrame.append(), use concat() instead (GH 35407)',
          reading:{status:'excerpt',complete:false,contentScope:'excerpt',notices:['官方发行说明中的一行原文节选。']},
          readingConfirmed:true
        });
        editor.title='pandas 升级后 append 报错怎么改写？';
        editor.goal='pandas 升级后 append 报错怎么改写？';
        editor.folder='Python 编程';
        editor.environment='Python 3.11 + pandas 2.2';
        editor.materials=[demoNote,official];
        editor.selected=[demoNote.id,official.id];
        persistDraft();render();
        return notify('已填入两份示例材料（一篇笔记 + 一行官方发行说明原文）。点右下角「分析、整理并核查」即可查看效果。');
      }"""
s = s[:old_fill_start] + new_fill + s[old_fill_end:]
rep("${!editor.noteId?button('一键填入示例文章试试（免复制粘贴）','fill-demo-article','','secondary'):''}",
    "${!editor.noteId?button('一键填入示例材料试试（免复制粘贴）','fill-demo-article','','secondary'):''}")

# ---------------------------------------------------------------- 知识节点库：演示模式与个人笔记分开
rep("if(action==='nodes'){focusedNodeKey='';return navigate('#nodes');}",
    "if(action==='nodes'){focusedNodeKey='';demoNodeMode=!C.buildKnowledgeCatalog(state.notes,state.nodeState).summary.totalQuestionNodes;return navigate('#nodes');}")
rep("if(action==='nodes-focus'){if(el.dataset.demo==='1')demoNodeMode=true;",
    "if(action==='nodes-focus'){demoNodeMode=el.dataset.demo==='1';")
rep("if(action==='node-check-open')return openNodeIndependenceModal(el.dataset.nodeKey,el.dataset.demo==='1');",
    "if(action==='node-check-open'){if(el.dataset.demo!==undefined)demoNodeMode=el.dataset.demo==='1';return openNodeIndependenceModal(el.dataset.nodeKey,el.dataset.demo==='1');}")
rep("if(action==='node-supplement-open')return openNodeSupplementModal(el.dataset.nodeKey,el.dataset.demo==='1');",
    "if(action==='node-supplement-open'){if(el.dataset.demo!==undefined)demoNodeMode=el.dataset.demo==='1';return openNodeSupplementModal(el.dataset.nodeKey,el.dataset.demo==='1');}")

# 问题卡与节点卡：缺第 2 份来源时，去知乎找同题回答
rep("""      :'';
    return `<div class="zg-card-maturity">""",
    """      :'';
    const sourceBtn=!note.demo&&meta.level&&meta.objectType==='question_card'&&meta.potentialSourceCount<2?button('去知乎找同题回答','zhihu-second',`data-note-id="${safe(note.id)}" data-index="${index}"`,'text'):'';
    return `<div class="zg-card-maturity">""")
rep('<div class="zg-actions">${primaryBtn}', '<div class="zg-actions">${primaryBtn}${sourceBtn}')
rep("        ${button('查看原笔记','node-open-note'",
    "        ${!n.demo&&n.level&&n.objectType==='question_card'&&n.potentialSourceCount<2?button('去知乎找同题回答','zhihu-second',`data-note-id=\"${safe(n.noteId)}\" data-index=\"${n.topicIndex}\"`,'text'):''}\n        ${button('查看原笔记','node-open-note'")

# 实验台账：标明种子来源，并能把问题带到知乎重新取证
rep('此处仅供查阅和选题参考，不会混入你的个人笔记。</span>',
    '此处仅供查阅和选题参考，不会混入你的个人笔记。种子链接来自团队此前整理的短视频（抖音）收藏；可点「去知乎找同题回答」把问题带到知乎重新取证。</span>')
rep("            ${button('用这个问题新建我的整理','v05-to-draft'",
    "            ${button('去知乎找同题回答','zhihu-search-open',`data-query=\"${safe(item.question)}\"`,'text')}\n            ${button('用这个问题新建我的整理','v05-to-draft'")

# 刷新页面时，节点库默认显示自己的笔记；没有笔记时才进入演示工作台
rep("try {state=readStore();} catch(e) {state=C.emptyStore();storageError='当前浏览器的旧数据无法读取，未覆盖原数据。请先导出原始备份或恢复已有备份。';}",
    "try {state=readStore();} catch(e) {state=C.emptyStore();storageError='当前浏览器的旧数据无法读取，未覆盖原数据。请先导出原始备份或恢复已有备份。';}\n  try{demoNodeMode=!C.buildKnowledgeCatalog(state.notes,state.nodeState).summary.totalQuestionNodes;}catch{demoNodeMode=true;}")

# ---------------------------------------------------------------- 新增功能函数（放在 guidePage 之前，共享应用内的工具函数）
NEW_FUNCS = r"""
  // === v46：服务状态、知乎开放平台检索、热榜发现与收藏夹导入 ===
  let hotList=null,hotLoading=false,folderImport=null;
  function statusChip(){const i=ZhigengTransport.info();return `<button type="button" class="zg-status-chip ${i.online&&i.modelReady?'online':''}" data-zg="service-info" title="查看服务状态与能力"><span class="dot" aria-hidden="true"></span>${safe(i.label)}</button>`;}
  function serviceNote(){
    const i=ZhigengTransport.info();
    if(!i.online)return `${statusChip()}离线演示模式：分析只在此浏览器里按原文逐句定位、分组并标出待核原句，不调用模型、不联网核查，也不会生成任何依据。部署 server.js 并配置密钥后，可使用完整的 AI 整理与核查。`;
    if(!i.modelReady)return `${statusChip()}已连接知更服务器，但服务器还没有配置模型密钥：本轮分析改用离线逐句定位，不调用模型、不联网核查。`;
    return `${statusChip()}点击开始后，所选正文、目标和环境会发送到知更服务器，由 ${safe(i.status.modelProvider||'服务器接入的模型')} 整理${i.zhihuReady?'，并用知乎开放平台（全网搜索、知乎搜索）检索依据核对关键论断，每轮最多深入核查 '+safe(String(i.status.budget?.maxChecksPerRound||6))+' 项':'；服务器未配置知乎开放平台，本轮不会联网核查'}。为中断恢复，结果在服务器内存暂存 24 小时。密钥只在服务器，不进入浏览器。`;
  }
  function cloudModeNotice(){
    const i=ZhigengTransport.info();
    if(!i.online)return '<p class="zg-alert">离线演示模式：这里的云空间与分享只是本机模拟，恢复码和分享链接只在当前浏览器有效，不能跨设备。需要跨设备请部署 server.js，或用首页的「备份」导出 JSON。</p>';
    if(i.status.capabilities?.cloudSync==='local-only')return '<p class="zg-alert">当前线上部署运行在云函数上，实例之间不共享内存，所以云空间与分享只保存在当前浏览器：恢复码和分享链接只在这个浏览器有效。换设备请用首页的「备份」导出 JSON。</p>';
    return i.status.capabilities?.cloudSync==='server-file'?'':'<p class="zg-alert">云空间与只读分享保存在知更服务器的内存里（不写数据库）；服务重启后会清空，请同时用「备份」导出 JSON。</p>';
  }
  function serviceModal(){
    const i=ZhigengTransport.info(),st=i.status,cap=st.capabilities||{};
    const item=(on,label)=>`<div class="zg-cap ${on?'on':''}">${on?'✓':'—'} ${safe(label)}</div>`;
    openModal('服务状态与能力',`<p>${i.online?'页面已连接知更服务器。':'当前是离线演示模式：页面直接在浏览器里运行，没有连接知更服务器。'}</p><div class="zg-cap-list">${item(i.modelReady,'AI 整理与追问（'+(i.modelReady?st.modelProvider:'未配置模型')+'）')}${item(i.zhihuReady,'知乎搜索 / 全网搜索核查依据')}${item(Boolean(i.online&&cap.zhihuHot),'知乎热榜发现问题')}${item(Boolean(i.online&&cap.zhihuSearch),'去知乎找同题回答（第 2 份来源）')}${item(Boolean(i.online&&cap.zhihuCollectionSync),'知乎收藏夹导入')}${item(Boolean(i.online&&cap.zhihuOAuth),'知乎账号授权（OAuth）')}${item(true,'代码实测（浏览器隔离沙箱）')}${item(Boolean(i.online&&cap.cloudSync!=='local-only'),'跨设备云空间与只读分享')}${item(true,'离线逐句定位与同源检测')}${item(true,'知识节点库 L1→L4（保存在本机）')}</div>${i.online?'<p id="zg-daily" class="zg-muted"></p>':''}${i.zhihuReady?`<div id="zg-quota"></div>${button('查询知乎开放平台剩余额度（不消耗额度）','quota-load','','text')}`:''}<details ${i.online?'':'open'}><summary>如何开启完整能力</summary><ol><li>把 <code>index.html</code> 与 <code>server.js</code> 放在同一目录（Node.js 18+，零依赖）。</li><li>设置环境变量：<code>LLM_API_KEY</code>（DeepSeek 或其他 OpenAI 兼容模型）、<code>ZHIHU_ACCESS_SECRET</code>（知乎开放平台个人中心生成）。</li><li>运行 <code>node server.js</code>，用浏览器打开 <code>http://127.0.0.1:8787</code>。</li></ol><p class="zg-muted">密钥只放在服务器。离线演示模式不会伪造检索结果、核查依据或云端记录。</p></details>`,button('关闭','modal-close'),true);
    if(i.online)fillDaily();
  }
  async function fillDaily(){const box=modal.querySelector('#zg-daily');if(!box)return;try{const s=await ZhigengTransport.refreshStatus();const d=s?.budget?.daily;if(!d)return;box.textContent=`本站今日已用：模型 ${d.model.used}/${d.model.limit||'不限'} 次 · 知乎开放平台 ${d.zhihu.used}/${d.zhihu.limit||'不限'} 次（北京时间 0 点重置；用完后如实提示，不会返回替代内容）。`;}catch{/* 状态刷新失败时不显示 */}}
  async function loadQuota(){const box=modal.querySelector('#zg-quota');if(!box)return;box.innerHTML='<p class="zg-muted" role="status">正在查询额度…</p>';try{const r=await api('/api/zhihu/quota');const rows=Array.isArray(r.data)?r.data:Array.isArray(r.data?.Items)?r.data.Items:null;const cell='style="padding:4px 8px;border-bottom:1px solid #e8e8e8;text-align:left"';box.innerHTML=`<p class="zg-muted">读取于 ${safe(date(r.retrievedAt))}（知乎开放平台账号额度）</p>`+(rows&&rows.length?`<table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th ${cell}>接口</th><th ${cell}>剩余</th><th ${cell}>已用 / 总量</th></tr></thead><tbody>${rows.map(q=>`<tr><td ${cell}>${safe(String(q.APIName??q.apiName??q.APIID??q.apiId??''))}</td><td ${cell}>${safe(String(q.RemainingQuota??q.remainingQuota??q.Remaining??''))}</td><td ${cell}>${safe(String(q.TotalUsed??q.totalUsed??''))} / ${safe(String(q.TotalQuota??q.totalQuota??q.Limit??''))}</td></tr>`).join('')}</tbody></table>`:`<pre>${safe(JSON.stringify(r.data,null,2).slice(0,4000))}</pre>`);}catch(e){box.innerHTML=`<p class="zg-error">${safe(e.message)}</p>`;}}
  function hotPanel(){
    const i=ZhigengTransport.info();if(!i.zhihuReady)return '';
    const ok=Boolean(hotList&&!hotList.error),items=ok?C.arr(hotList.items):[];
    // 说明放在标题下面（点之前就能看到），来源和读取时间放在列表末尾
    const sub=hotLoading?'<p class="zg-hot-sub" role="status">正在读取知乎热榜…</p>':ok?(items.length?'<p class="zg-hot-sub">点一个问题，知更会用知乎搜索找同题回答，勾选后作为材料整理和核查。</p>':''):'<p class="zg-hot-sub">点「加载今日热榜」后才会调用知乎开放平台，避免浪费额度。</p>';
    // 编号单独一列、和标题第一行对齐；两栏共用行（--zg-hot-rows），左栏 1–10、右栏 11–20
    const list=items.length?`<ol class="zg-hot-list" role="list" style="--zg-hot-rows:${Math.ceil(items.length/2)}">${items.map((h,idx)=>`<li><button type="button" class="zg-hot-item" data-zg="zhihu-hot-pick" data-index="${idx}"><span class="zg-hot-rank${idx<3?' top':''}" aria-hidden="true">${idx+1}</span><span class="zg-hot-title">${safe(h.title)}</span></button></li>`).join('')}</ol>`:'<p class="zg-muted">这次热榜没有返回问题，稍后点「刷新热榜」再试。</p>';
    const body=hotLoading?'':hotList?.error?`<p class="zg-error">${safe(hotList.error)}</p>`:ok?`${list}<p class="zg-hot-foot">热榜来自知乎开放平台，读取于 ${safe(date(hotList.retrievedAt))}${hotList.cached?'（命中缓存，没有重复消耗额度）':''}。</p>`:'';
    return `<section class="zg-hot" aria-label="知乎热榜"><div class="zg-hot-head"><div><h2>从今天的知乎热榜挑一个问题开始整理</h2>${sub}</div>${button(ok?'刷新热榜':'加载今日热榜','zhihu-hot-load','','secondary')}</div>${body}</section>`;
  }
  async function loadHot(){if(hotLoading)return;hotLoading=true;render();try{const r=await api('/api/zhihu/hot?limit=20');hotList={items:C.arr(r.items).slice(0,20),retrievedAt:r.retrievedAt,cached:r.cached};}catch(e){hotList={items:[],error:e.message};}finally{hotLoading=false;if(!location.hash||location.hash==='#')render();}}
  function zhihuQuestionIds(note){return [...new Set(C.arr(note?.materials).map(m=>String(m.url||'').match(/zhihu\.com\/(?:question|qus)\/(\d+)/)?.[1]).filter(Boolean))];}
  function openZhihuSearch({query='',purpose='new',noteId='',questionId=''}={}){
    const i=ZhigengTransport.info();
    const q=String(query).replace(/[？?]\s*$/,'').slice(0,100);
    if(!i.zhihuReady){
      openModal('去知乎找同题回答',`<p class="zg-alert">${i.online?'服务器还没有配置知乎开放平台 Access Secret（ZHIHU_ACCESS_SECRET），暂时不能检索。':'当前是离线演示模式，不能调用知乎开放平台检索。'}这里不会显示任何模拟结果。</p><p>可以手动粘贴另一位作者的回答或官方文档作为第 2 份材料；两份来源彼此独立时，这张卡就能进入「只差一步」。</p>`,button('关闭','modal-close')+button('手动粘贴另一篇','zhihu-manual-add','','primary'));
      modalState={type:'zhihu-search',purpose,noteId,results:[],query:q,questionId};return;
    }
    openModal('去知乎找同题回答',`<p class="zg-muted">用知乎开放平台检索${purpose==='second'?'同一问题下其他作者的回答，补第 2 份独立来源':'这个问题的回答与资料'}。结果是检索摘要，不是全文；接口返回什么就展示什么。</p><div class="zg-url-row"><label class="zg-field"><span>检索词</span><input id="zg-zs-query" maxlength="100" value="${safe(q)}"></label><label class="zg-field" style="flex:0 0 170px"><span>范围</span><select id="zg-zs-scope"><option value="zhihu">知乎站内</option><option value="global">全网（含官方文档）</option>${questionId&&i.status.capabilities?.zhihuQuestionAnswers?'<option value="question">同一问题下的回答</option>':''}</select></label>${button('检索','zhihu-search-run','','primary')}</div><div id="zg-modal-job"></div><div id="zg-zs-results"></div><label class="zg-check"><input type="checkbox" id="zg-zs-confirm" checked><span>我知道这些是检索摘要片段，按现有片段整理（之后可以补全文）</span></label>`,button('取消','modal-close')+button(purpose==='second'?'加入这篇笔记':'用所选结果新建整理','zhihu-search-add','','primary'),true);
    modalState={type:'zhihu-search',purpose,noteId,results:[],query:q,questionId};
    if(q.length>=2)setTimeout(()=>runZhihuSearch(),0);
  }
  async function runZhihuSearch(){
    if(job)return;const ctx=modalState;if(ctx?.type!=='zhihu-search')return;
    const q=modal.querySelector('#zg-zs-query')?.value.trim()||'',scope=modal.querySelector('#zg-zs-scope')?.value||'zhihu';
    if(q.length<2&&scope!=='question')return modalError('检索词至少 2 个字。');
    ctx.query=q;const task=startJob('正在调用知乎开放平台检索');
    try{
      const path=scope==='question'?'/api/zhihu/question-answers?questionId='+encodeURIComponent(ctx.questionId):'/api/zhihu/search?scope='+scope+'&count=8&q='+encodeURIComponent(q);
      const r=await api(path,null,task.controller.signal);
      if(job!==task||modalState!==ctx)return;endJob(task);
      ctx.results=C.arr(r.items).filter(it=>it.summary||it.url);
      const box=modal.querySelector('#zg-zs-results');
      if(box)box.innerHTML=ctx.results.length?`<div class="zg-zhihu-results">${ctx.results.map((it,idx)=>`<label class="zg-zhihu-result"><input type="checkbox" data-zs-pick="${idx}" ${idx<2?'checked':''}><div><h4>${it.url?link(it.title,it.url):safe(it.title)}</h4><p>${safe(it.summary||'（接口没有返回摘要，纳入后请补正文）')}</p><p class="zg-zhihu-meta">${[it.author&&('作者 '+it.author),it.voteUpCount?('赞同 '+it.voteUpCount):'',it.editTime,it.host].filter(Boolean).map(safe).join(' · ')}</p></div></label>`).join('')}</div><p class="zg-muted">${safe(r.notice||'检索摘要片段，不是全文。')}${r.cached?' 命中 5 分钟缓存，没有重复消耗额度。':''}</p>`:'<p>没有检索到结果，换个说法试试。</p>';
    }catch(e){if(job===task){endJob(task);modalError(e.message||'检索失败。');}}
  }
  function addZhihuResults(){
    const ctx=modalState;if(ctx?.type!=='zhihu-search')return;
    const picked=[...modal.querySelectorAll('[data-zs-pick]:checked')].map(el=>ctx.results[Number(el.dataset.zsPick)]).filter(Boolean);
    if(!picked.length)return modalError('请至少勾选一条结果。');
    const confirmed=Boolean(modal.querySelector('#zg-zs-confirm')?.checked);
    const materials=picked.map(it=>C.material({id:C.id(),title:it.title,url:it.url,author:it.author,publishedAt:it.editTime||'',text:it.summary||'',origin:'zhihu-open-platform',reading:{status:it.summary?'excerpt':'provided',complete:false,contentScope:'excerpt',notices:['来自知乎开放平台检索的摘要片段，不是全文；可补全文后重新整理。'],retrievedAt:C.now()},readingConfirmed:confirmed&&Boolean(it.summary)}));
    const note=ctx.noteId?state.notes.find(n=>n.id===ctx.noteId):null;
    closeModal();
    if(note){if(!openEditor(note,materials))return;editor.selected=[...new Set([...editor.selected,...materials.map(m=>m.id)])];persistDraft();render();return notify('已加入 '+materials.length+' 份知乎检索摘要。点「分析、整理并核查」后，它们会作为新的来源参与判断。');}
    if(openEditor(null,[],{name:'知乎发现',materials})){editor.goal=ctx.query||'';editor.title=ctx.query||'';persistDraft();render();notify('已用 '+materials.length+' 份检索结果新建整理，可以再补材料后开始分析。');}
  }
  function addManualMaterial(noteId){
    const n=noteId?state.notes.find(x=>x.id===noteId):null;closeModal();
    const m=blankMaterial();
    if(n){if(!openEditor(n,[m]))return;editor.selected=[...new Set([...editor.selected,m.id])];persistDraft();render();return notify('已在材料清单末尾加了一篇空白材料：粘贴另一位作者的回答或官方文档正文即可。');}
    openEditor(null);
  }
  function admitManualEvidence(){
    const ctx=modalState,n=state.notes.find(x=>x.id===ctx?.noteId);if(!n)return;
    const title=modal.querySelector('#zg-manual-src-title')?.value.trim()||'',address=modal.querySelector('#zg-manual-src-url')?.value.trim()||'',body=modal.querySelector('#zg-manual-src-text')?.value.trim()||'';
    if(!body)return modalError('请粘贴依据原文。');
    if(address&&!C.url(address))return modalError('链接格式无效，请使用完整的 http 或 https 链接。');
    const m=C.material({id:C.id(),title:title||(address?new URL(address).hostname:'手动补充的依据'),url:address,text:body,origin:'manual-evidence',reading:{status:'excerpt',complete:false,contentScope:'excerpt',notices:['用户手动粘贴的依据片段，请核对上下文。']},readingConfirmed:true});
    closeModal();if(!openEditor(n,[m]))return;editor.selected=[...new Set([...editor.selected,m.id])];persistDraft();render();notify('已把这段依据作为材料加入；重新整理后，它会作为独立来源参与判断。');
  }
  function secondSource(noteId,index){
    const note=state.notes.find(n=>n.id===noteId),topic=note?.live?.topics?.[index];
    if(!note||!topic)return notify('没有找到这张问题卡，请先打开对应笔记。');
    openZhihuSearch({query:C.questionLabel(topic),purpose:'second',noteId,questionId:zhihuQuestionIds(note)[0]||''});
  }
  async function openZhihuFolders(onImport){
    folderImport={onImport,lists:[],items:[],token:'',title:'',paging:null};
    openModal('从知乎收藏夹导入',`<div id="zg-zf-body"><p class="zg-muted" role="status">正在读取你的知乎收藏夹…</p></div>`,button('取消','modal-close')+button('导入所选内容','zf-import','','primary'),true);
    try{const r=await api('/api/zhihu/favorites/lists');if(!folderImport)return;folderImport.lists=C.arr(r.items);paintFolders();}catch(e){paintFolderError(e);}
  }
  function paintFolderError(e){const body=modal.querySelector('#zg-zf-body');if(!body)return;body.innerHTML=`<p class="zg-alert">${safe(e.message||'读取失败。')}</p>${e.code==='ZHIHU_OAUTH_REQUIRED'?button('连接知乎账号','zf-connect','','primary'):''}<p class="zg-muted">也可以直接粘贴正文，或用「去知乎找同题回答」取得检索摘要。</p>`;}
  function paintFolders(){const body=modal.querySelector('#zg-zf-body'),f=folderImport;if(!body||!f)return;body.innerHTML=f.lists.length?`<p>选择一个收藏夹：</p><div class="zg-menu">${f.lists.map(l=>button(safe(l.title)+(l.count?' · '+l.count+' 条':''),'zf-folder',`data-token="${safe(l.token)}" data-title="${safe(l.title)}"`)).join('')}</div>`:'<p>接口没有返回收藏夹。</p>';}
  async function loadFolderItems(token,title,more=false){
    const f=folderImport;if(!f||!token)return;
    if(!more){f.items=[];f.token=token;f.title=title||'知乎收藏夹';f.paging=null;}
    const body=modal.querySelector('#zg-zf-body');if(body&&!more)body.innerHTML='<p class="zg-muted" role="status">正在读取收藏内容…</p>';
    try{
      const offset=more?(f.paging?.nextOffset??f.items.length):0;
      const r=await api('/api/zhihu/favorites/items?token='+encodeURIComponent(token)+'&offset='+offset+'&limit=20');
      if(folderImport!==f)return;
      f.items=[...f.items,...C.arr(r.items)];f.paging=r.paging||null;
      const box=modal.querySelector('#zg-zf-body');
      if(box)box.innerHTML=`<p><strong>${safe(f.title)}</strong> · 勾选要整理的内容（接口返回的摘要，不是全文）</p><div class="zg-zhihu-results">${f.items.map((it,idx)=>`<label class="zg-zhihu-result"><input type="checkbox" data-zf-pick="${idx}" ${idx<5?'checked':''}><div><h4>${it.url?link(it.title,it.url):safe(it.title)}</h4><p>${safe(it.summary||'（没有摘要，导入后请补正文）')}</p><p class="zg-zhihu-meta">${[it.author,it.contentType,it.editTime].filter(Boolean).map(safe).join(' · ')}</p></div></label>`).join('')}</div><div class="zg-actions">${f.paging&&!f.paging.isEnd?button('加载更多','zf-more','','text'):''}${button('返回收藏夹列表','zf-back','','text')}</div>`;
    }catch(e){paintFolderError(e);}
  }
  function importFolderItems(){
    const f=folderImport;if(!f?.items?.length)return modalError('请先选择收藏夹并勾选内容。');
    const picked=[...modal.querySelectorAll('[data-zf-pick]:checked')].map(el=>f.items[Number(el.dataset.zfPick)]).filter(Boolean);
    if(!picked.length)return modalError('请至少勾选一条。');
    const materials=picked.map(it=>({id:C.id(),title:it.title,url:it.url,author:it.author,publishedAt:it.editTime||'',text:it.summary||'',origin:'zhihu-favorites',reading:{status:it.summary?'excerpt':'provided',complete:false,contentScope:'excerpt',notices:['来自知乎收藏夹接口的摘要片段，不是全文。']}}));
    const onImport=f.onImport;folderImport=null;closeModal();onImport({name:f.title||'知乎收藏夹',materials});
  }
  window.ZhigengNativeFolder={open:({onImport})=>openZhihuFolders(onImport)};

"""
rep('  function guidePage(){return', NEW_FUNCS + '  function guidePage(){return')

# 使用教程：补充两种运行模式
rep('<section class="zg-alert"><h2>遇到这些情况怎么办</h2>',
    '<section class="zg-alert" style="background:var(--zg-blue-bg);color:var(--zg-ink)"><h2>两种运行模式</h2><p><strong>离线演示模式</strong>（直接打开 HTML，或没有连接服务器）：按原文逐句定位、分组、检测同源转载并标出待核原句；追问只在原文里检索；不调用模型、不联网，也不会伪造检索结果。知识节点库、20 秒双源确认、经验规律等流程都能完整走通，结论会标为「仅原帖整理 · 未外部核实」。</p><p><strong>在线模式</strong>（由 server.js 托管并配置密钥）：模型生成主题笔记与答案；知乎开放平台的全网搜索与知乎搜索为关键论断检索依据，引文必须逐字对应检索到的资料才会标为「资料支持」；还可以用知乎热榜发现问题、用「去知乎找同题回答」补第 2 份独立来源、导入知乎收藏夹（需按官方授权配置）。点页面底部的状态标签可查看当前能力。</p></section><section class="zg-alert"><h2>遇到这些情况怎么办</h2>')

# ---------------------------------------------------------------- 点击处理：新增动作
rep("      if(action==='node-more-open')return openNodeMoreModal(el.dataset.nodeKey);",
    """      if(action==='service-info')return serviceModal();
      if(action==='quota-load')return loadQuota();
      if(action==='zhihu-hot-load')return loadHot();
      if(action==='zhihu-hot-pick'){const h=hotList?.items?.[Number(el.dataset.index)];if(h)openZhihuSearch({query:h.title,purpose:'new'});return;}
      if(action==='zhihu-search-open')return openZhihuSearch({query:el.dataset.query||'',purpose:'new'});
      if(action==='zhihu-second')return secondSource(el.dataset.noteId,Number(el.dataset.index));
      if(action==='zhihu-search-run')return runZhihuSearch();
      if(action==='zhihu-search-add')return addZhihuResults();
      if(action==='zhihu-manual-add')return addManualMaterial(modalState?.noteId);
      if(action==='source-manual-admit')return admitManualEvidence();
      if(action==='zf-folder')return loadFolderItems(el.dataset.token,el.dataset.title);
      if(action==='zf-more')return loadFolderItems(folderImport?.token,folderImport?.title,true);
      if(action==='zf-back')return paintFolders();
      if(action==='zf-import')return importFolderItems();
      if(action==='zf-connect'){location.href=(document.querySelector('meta[name="zhigeng-api-base"]')?.content||'').replace(/\\/+$/,'')+'/auth/zhihu/start';return;}
      if(action==='node-more-open')return openNodeMoreModal(el.dataset.nodeKey);""")

# 启动：取得服务状态后刷新状态标签；从知乎授权返回时打开收藏夹
rep("api('/api/status').then(status=>{statusInfo=status;if(!job&&!modal.open&&((pending&&location.hash.startsWith('#draft='))||!location.hash||['#workspace','#zhihu-folder','#zhihu-folder-auth-failed'].includes(location.hash)))render();}).catch(()=>{});",
    "api('/api/status').then(status=>{statusInfo=status;const typing=document.activeElement?.matches?.('input,textarea,select');if(!job&&!modal.open&&!typing)render();if(location.hash==='#zhihu-folder'&&status?.capabilities?.zhihuCollectionSync&&window.ZhigengNativeFolder&&!modal.open)window.ZhigengNativeFolder.open({onImport:acceptNativeFolder});}).catch(()=>{});")

# v47：界面改版（一条主线、统一核查状态、先给答案、少确认）
sys.dont_write_bytecode = True  # 运行时不在 build 里留下 __pycache__ 文件夹
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v47_ui
s = v47_ui.apply(s)
# v48：批注本主题（单独一层，去掉这两行即可撤回）
import v48_theme
s = v48_theme.apply(s)
# v49：回到知乎（评论草稿；去掉这两行即可撤回）
import v49_backflow
s = v49_backflow.apply(s)
# v50：首页「打开就能动手」——暂不上线，等收藏夹首页（样板 H）定稿后替换
# import v50_home
# s = v50_home.apply(s)
# v51：知乎链接改走开放平台摘要（去掉这两行即可撤回）
import v51_zhihulink
s = v51_zhihulink.apply(s)
# v52：以收藏夹为中心的首页（去掉这两行即可撤回）
import v52_library
s = v52_library.apply(s)
# v53：收藏夹封面流（去掉这两行即可撤回）
import v53_coverflow
s = v53_coverflow.apply(s)
# v54：知乎 OAuth 登录与收藏夹/近期收藏导入（去掉这两行即可撤回）
import v54_oauth
s = v54_oauth.apply(s)
# v55：浅蓝白小眼睛知更鸟矢量品牌 Logo（去掉这两行即可撤回）
import v55_logo
s = v55_logo.apply(s)
# v56：结果页视觉层，照「样板 J · 结果页」的排版与节奏（去掉这两行即可撤回）
import v56_ui
s = v56_ui.apply(s)
# v57：导航改名、收藏列表精简、知识节点页收成状态方块（去掉这两行即可撤回）
import v57_ui
s = v57_ui.apply(s)
# v58：全项目命名统一，我的整理→收藏、结论库→知识节点（去掉这两行即可撤回）
import v58_naming
s = v58_naming.apply(s)
# v59：补回精简时藏掉的功能（待整理可移除、知识节点卡露出结论与「查看原笔记」）（去掉这两行即可撤回）
import v59_fix
s = v59_fix.apply(s)
# v60：结果页改成样板 J 的结构：需要更正、风险提示（思考过程收起）（去掉这两行即可撤回）
import v60_resultj
s = v60_resultj.apply(s)
# v61：知识节点页改成样板 N 的布局（去掉这两行即可撤回）
import v61_nodesn
s = v61_nodesn.apply(s)
# v62：首页收藏夹封面照样板 O：自定义颜色、文章列表、对应知识节点（去掉这两行即可撤回）
import v62_cfcard
s = v62_cfcard.apply(s)
# v63：开场选择页（示例模式 / 连接自己的知乎）+ 顶部模式切换 + 示例数据（去掉这两行即可撤回）
import v63_mode
s = v63_mode.apply(s)
# v64：结果页按样板 J（PDF 版）重排：步骤 → 风险提示 → 核对后需要更正 → 追问（去掉这两行即可撤回）
import v64_resultpdf
s = v64_resultpdf.apply(s)
# v65：同一问题下的高赞回答（知识节点卡和结果页的知识节点条；去掉这两行即可撤回）
import v65_hotanswers
s = v65_hotanswers.apply(s)
# v66：使用教程页重写 + 示例模式的新手指引（带「试一试」小任务；去掉这两行即可撤回）
import v66_guide
s = v66_guide.apply(s)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(s)
print('written', OUT, len(s))
