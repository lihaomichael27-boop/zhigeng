"""v47 界面改版：一条主线、精简术语、统一核查状态、先给答案、少确认、修反例重复。

由 build_html.py 在写出 index.html 之前调用 apply(s)。每处替换都要求锚点恰好出现指定次数，
锚点对不上就直接报错，避免悄悄漏改。
"""
import re


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise AssertionError(f'v47 锚点出现 {n} 次（应为 {count} 次）：{old[:80]!r}')
    return s.replace(old, new)


def replace_between(s, start, end, new):
    """把从 start 开头到 end 结尾（含 end）的整段换成 new。两个锚点都必须唯一。"""
    if s.count(start) != 1:
        raise AssertionError(f'v47 起点锚点出现 {s.count(start)} 次：{start[:80]!r}')
    i = s.index(start)
    j = s.find(end, i)
    if j < 0 or s.count(end) != 1:
        raise AssertionError(f'v47 终点锚点出现 {s.count(end)} 次：{end[:80]!r}')
    return s[:i] + new + s[j + len(end):]


def replace_fn(s, name, new_body):
    """整段替换界面脚本里的顶层函数（两个空格缩进的 function name(…）。"""
    marker = '\n  function ' + name + '('
    if s.count(marker) != 1:
        raise AssertionError(f'v47 函数 {name} 出现 {s.count(marker)} 次')
    i = s.index(marker) + 1
    ends = [x for x in (s.find('\n  function ', i + 5), s.find('\n  async function ', i + 5)) if x != -1]
    j = min(ends)
    return s[:i] + new_body.strip('\n') + s[j:]


# ---------------------------------------------------------------- 首页

HOME = r'''
  function home(){
    const all=trashMode?state.trash:state.notes;
    const notes=all.filter(n=>(!folder||n.folder===folder)&&(!search||[n.title,n.folder,n.personalNotes,...n.materials.map(m=>m.title)].join(' ').toLowerCase().includes(search.toLowerCase()))).slice().sort((a,b)=>(b.updatedAt||'').localeCompare(a.updatedAt||''));
    const folders=[...new Set([...state.folders,...state.notes.map(n=>n.folder)])];
    const drafts=listDrafts();
    const fresh=!trashMode&&!state.notes.length&&!search&&!folder;
    const alerts=location.hash==='#zhihu-folder'?'<p class="zg-alert" role="status">已返回知更，请选择知乎公开收藏夹继续。</p>':location.hash==='#zhihu-folder-auth-failed'?'<p class="zg-alert" role="status">知乎授权未完成，可以重新连接或手动添加。</p>':'';
    const hero=`<section class="zg-intro"><div><p class="zg-kicker">知乎收藏整理助手</p><h1>把收藏的长文，<br>整理成能放心用的答案。</h1><p>粘贴一篇收藏的文章或回答，知更按问题整理出答案和步骤，并逐句核对资料：</p><p class="zg-tone-row"><span class="zg-tone ok">有资料支持</span><span class="zg-tone bad">与资料不符</span><span class="zg-tone none">暂无资料支持</span></p><div class="zg-actions">${button('整理一篇收藏','new','','primary')}${button('先看示例（30 秒）','example','data-key="iphone"','secondary')}${nativeFolderEntry()}</div><div class="zg-hero-status">${statusChip()}</div></div><img src="__HERO_ART__" alt="小狐狸在收藏夹旁阅读" class="zg-hero-art"></section>`;
    const draftsView=drafts.length?`<section class="zg-drafts"><strong>继续上次的整理</strong>${drafts.map(d=>`<div>${button(safe(d.editor.title||d.editor.folder||'未命名草稿')+(d.pending?' · 结果待确认':d.editor.requestId?' · 可找回处理进度':' · 输入草稿'),'resume',dataId(d.editor.id),'text')}${button('删除草稿','delete-draft',dataId(d.editor.id),'text')}</div>`).join('')}</section>`:'';
    const steps=`<section class="zg-how" aria-label="怎么用"><ol class="zg-steps"><li><strong>粘贴收藏</strong><span>知乎文章、回答或其他长文；讲同一件事的几篇可以放在一起。</span></li><li><strong>按问题整理</strong><span>每张问题卡先给答案和步骤，原句出处附在后面。</span></li><li><strong>逐句核对</strong><span>关键说法逐条查资料，标出有没有资料支持。</span></li></ol></section>`;
    const list=notes.length?`<div class="zg-note-list">${notes.map(n=>`<article class="zg-note-row"><div><span class="zg-kicker">${safe(n.folder)}</span><h3>${trashMode?safe(n.title):`<button data-zg="note" ${dataId(n.id)}>${safe(n.title)}</button>`}</h3><p>${n.materials.length} 篇材料 · v${n.version} · ${n.live?'已整理':'待整理'}${n.needsRecheck&&n.live?' · 内容有变化，待复核':''}</p></div>${trashMode?button('恢复','restore-note',dataId(n.id)):button('打开笔记','note',dataId(n.id),'text')}</article>`).join('')}</div>`:`<div class="zg-empty"><h3>${search||folder?'没有匹配的笔记':trashMode?'最近删除为空':'还没有笔记'}</h3><p>${search||folder?'试试其他关键词或收藏夹。':trashMode?'删除的笔记会暂存在这里供恢复。':'整理一篇收藏后会出现在这里。'}</p></div>`;
    const library=`<section class="zg-library${fresh?' compact':''}"><div class="zg-section-title"><div><p class="zg-kicker">保存在这个浏览器</p><h2>${trashMode?'最近删除':'我的整理'} <span class="zg-count">${all.length}</span></h2></div><div class="zg-actions">${!fresh&&!trashMode?button('按收藏夹整理','choose-folder','','text'):''}${!fresh?button('备份','backup','','text'):''}${button('恢复备份','import-backup','','text')}${!fresh||state.trash.length?button(trashMode?'返回笔记':'最近删除','toggle-trash','','text'):''}</div></div>${fresh?'<p class="zg-muted zg-library-empty">还没有整理过的收藏。整理结果只保存在这个浏览器里，可以随时备份或恢复。</p>':`<div class="zg-filters"><label class="zg-search"><span>搜索</span><input data-input="search" aria-label="搜索我的整理" value="${safe(search)}" placeholder="笔记名称、收藏夹或材料标题"></label><label class="zg-select-label"><span>收藏夹</span><select data-input="folder" aria-label="筛选收藏夹"><option value="">全部收藏夹</option>${folders.map(f=>`<option ${folder===f?'selected':''} value="${safe(f)}">${safe(f)}</option>`).join('')}</select></label>${button('新建收藏夹','new-folder','','text')}${folder&&!trashMode?button('学习这个收藏夹','learn-filtered-folder','','secondary'):''}</div>${list}`}</section>`;
    const exampleList=examples().slice().sort((a,b)=>Number(Boolean(b.live?.solutionExample))-Number(Boolean(a.live?.solutionExample)));
    const examplesView=`<section id="zg-examples" class="zg-examples"><div class="zg-section-title"><div><p class="zg-kicker">示例</p><h2>看看整理好的样子</h2></div><span class="zg-muted">预置的知乎真实材料</span></div><div class="zg-example-grid">${exampleList.map(e=>`<button class="zg-example" data-zg="example" data-key="${safe(e.key)}"><span class="zg-kicker">${safe(e.category)}</span><strong>${safe(e.title)}</strong><span>${safe(e.teaser)}</span><small${e.live?.solutionExample?' class="zg-example-full"':''}>${e.live?.solutionExample?'含完整步骤与核查结果 →':'查看原句整理 →'}</small></button>`).join('')}</div></section>`;
    return fresh?`${alerts}${hero}${draftsView}${steps}${examplesView}${hotPanel()}${library}`:`${alerts}${hero}${draftsView}${library}${homeNodeBanner()}${hotPanel()}${examplesView}`;
  }
'''

HOME_NODE_BANNER = r'''
  function homeNodeBanner(){
    const cat=C.buildKnowledgeCatalog(state.notes,state.nodeState);
    const s=cat.summary;
    if(!s.totalQuestionNodes&&!s.indexCount)return '';
    return `<section class="zg-node-banner" aria-label="结论库进度"><div class="zg-node-banner-copy"><strong>我的结论库</strong><p>${s.quasiL3Count?`有 ${s.quasiL3Count} 张卡只差一步：对照两处来源，确认不是互相转载，就能升为可靠结论。`:'所有笔记里的问题卡按可信程度汇总：单篇线索、草稿、可靠结论。'}</p><div class="zg-node-pills"><span class="zg-pill l3">可靠结论 · ${s.l3Count}</span>${s.quasiL3Count?`<span class="zg-pill quasi">只差一步 · ${s.quasiL3Count}</span>`:''}<span class="zg-pill l2">草稿 · ${s.l2Count}</span><span class="zg-pill l1">单篇线索 · ${s.l1Count}</span>${s.l4Count?`<span class="zg-pill l4">经验规律 · ${s.l4Count}</span>`:''}</div></div><div class="zg-actions">${button(s.quasiL3Count?'去完成升级':'打开结论库','nodes','','secondary')}</div></section>`;
  }
'''

# ---------------------------------------------------------------- 结果页

READING_SCOPE_VIEW = r'''
  function readingScopeView(note){
    const affected=C.readingScope(note).filter(m=>m.issues.length);
    if(!affected.length)return '';
    return `<details class="zg-scope-note" aria-label="本次阅读范围"><summary>有 ${affected.length} 份材料只读到部分内容，相关结论只按已读部分整理</summary>${affected.map(m=>`<p><strong>${safe(m.title)}</strong>：${safe(m.issues.join('；'))}</p>`).join('')}<p>涉及未读部分的结论需要补充资料，模型不会自行补全。</p></details>`;
  }
'''

STATUS_LABEL = r'''
  function statusLabel(check){if(check.reviewable===false)return ({opinion:'作者观点',experience:'个人经验',hypothesis:'作者假设'})[check.kind]||'保留作者归属';if(check.status==='supported')return '有资料支持';if(check.status==='adjust')return '与资料不符';if(check.status==='unchecked')return '本轮未核查';return '暂无资料支持';}
  function statusTone(check){if(check.reviewable===false)return 'author';return ({supported:'ok',adjust:'bad',unchecked:'skip'})[check.status]||'none';}
  function answerReady(s,t){
    if(s.mode==='source_excerpt'||C.partialKnowledge(s,t))return false;
    if(s.mode==='source_grounded_reviewed')return s.grounding?.status==='supported';
    if(C.sourceExplanation(s)||s.mode==='retrieved_explanation')return false;
    return s.status==='supported'||C.arr(s.steps).length>0;
  }
  function adviceTitle(note,s,fallback){
    const topic=C.arr(note.live?.topics).find(t=>t.id===s.topicId);
    const title=C.text(s.title).trim();
    const norm=value=>C.text(value).replace(/[\s，。,.!！?？:：;；“”"'‘’（）()、\-–—|｜_]/gu,'').toLowerCase();
    const same=[topic?C.questionLabel(topic):'',note.title].some(other=>norm(other)&&norm(other)===norm(title));
    return title&&!['按原文回答','这次问题的答案','核查后的答案'].includes(title)&&!same?title:fallback;
  }
  function cardVerdictData(note,t,checks,mine,historical){
    if(historical)return {tone:'skip',head:'历史结果',body:'这是旧版本的整理，结论需要按当前材料重新核查。'};
    const paragraphs=C.arr(t.sections).flatMap(section=>C.arr(section.paragraphs));
    const ids=new Set([...C.arr(t.checkIds),...mine.flatMap(s=>C.arr(s.checkIds))]);
    const related=checks.filter(c=>ids.has(c.id)||paragraphs.some(p=>C.relatedChecks(p,[c]).length));
    const reviewable=related.filter(c=>c.reviewable!==false);
    const count=status=>reviewable.filter(c=>c.status===status).length;
    const bad=count('adjust'),ok=count('supported'),skipped=count('unchecked'),weak=reviewable.length-bad-ok-skipped;
    const plans=mine.filter(s=>s.mode!=='source_excerpt'&&s.mode!=='retrieved_explanation'&&!C.sourceExplanation(s));
    const steps=plans.flatMap(s=>C.arr(s.steps));
    const stepOk=steps.filter(step=>step.status==='supported').length;
    const partial=plans.some(s=>C.partialKnowledge(s,t)&&s.status==='supported');
    const answerOk=plans.some(s=>s.status==='supported'&&!C.partialKnowledge(s,t));
    const rest=skipped+weak,tail=rest?`；另有 ${rest} 处说法还没有核实`:'';
    const explain=t.expectedFormat==='explanation',unit=explain?'个要点':'个步骤';
    if(bad)return {tone:'bad',head:'有说法与资料不符',body:`${bad} 处说法和资料对不上，下方标出了依据和更正，照做前先看。`};
    if(steps.length&&stepOk===steps.length)return {tone:'ok',head:explain?'有资料支持':'可以照做',body:`${steps.length===1?(explain?'这一点有资料支持':'这个步骤有资料支持'):steps.length+' '+unit+'都有资料支持'}${tail}。`};
    if(steps.length&&stepOk)return {tone:'warn',head:explain?'部分有资料支持':'部分可以照做',body:`${steps.length} ${unit}中 ${stepOk} 个有资料支持，${explain?'其余内容先当作参考':'其余步骤照做前先自己确认'}。`};
    if(steps.length)return {tone:'warn',head:explain?'暂无资料支持':'先别直接照做',body:explain?'这些要点还没有找到资料支持，先当作参考。':'步骤还没有找到资料支持，先当作参考，照做前自己确认。'};
    if(answerOk||ok&&!rest)return {tone:'ok',head:'有资料支持',body:answerOk?(ok?`答案有资料支持，核对了 ${ok} 处关键说法${tail}。`:'答案有资料支持。'):ok===1?'关键说法有资料支持。':`${ok} 处关键说法都有资料支持。`};
    if(partial||ok)return {tone:'warn',head:'部分有资料支持',body:ok?`${ok} 处说法有资料支持，另有 ${rest} 处还没有资料支持或没有核查。`:'答案只有一部分找到资料支持，其余内容先当作参考。'};
    if(skipped&&!weak)return {tone:'skip',head:'本轮未核查',body:`${skipped} 处关键说法还没有核查，内容按收藏原文整理${ZhigengTransport.info().online?'':'（离线演示不联网核查）'}。`};
    if(weak)return {tone:'warn',head:'暂无资料支持',body:'关键说法还没有找到资料支持，先当作线索阅读。'};
    return {tone:'skip',head:'按原文整理',body:'内容按收藏原文整理，还没有逐句核查。'};
  }
  function verdictView(v){return `<p class="zg-card-verdict ${v.tone}"><strong>${v.head}</strong><span>${v.body}</span></p>`;}
  function cardVerdict(note,t,checks,mine,historical){return verdictView(cardVerdictData(note,t,checks,mine,historical));}
'''

CURRENT_STEP = r'''
  function currentStep(note,step,registry,conditions,explain=false){
    const supported=step.status==='supported';
    const references=solutionReferences(step,registry);
    const body=`<h4>${safe(step.title||'操作步骤')}</h4><p class="zg-step-instruction">${safe(displayParagraph(step.instruction,note.materials))}</p>${solutionStepCondition(step,conditions)}${step.expectedResult?`<p class="zg-step-expected"><strong>${explain?'读完应明白':'完成时应看到'}</strong> ${safe(step.expectedResult)}</p>`:''}`;
    if(supported)return `<li id="solution-step-${safe(step.id)}">${body}<div class="zg-solution-meta"><span class="zg-solution-supported">${explain?'有资料支持':'本步有资料支持'}</span>${references}</div>${solutionHasExecution(note,step)?`<p class="zg-step-execution">${safe(solutionExecution(note,step,false))}</p>`:''}</li>`;
    const excerpts=C.auditedStepExcerpts(step);
    const reason=step.bindingCoverage?.reason;
    return `<li id="solution-step-${safe(step.id)}" class="zg-step-unsupported">${body}<div class="zg-solution-meta"><span class="zg-badge none">${excerpts.length?'部分有资料支持':'暂无资料支持'}</span>${references}</div>${excerpts.length||reason?`<details class="zg-step-why"><summary>${excerpts.length?'查看资料里能确认的部分':'为什么暂无资料支持'}</summary>${excerpts.map(e=>`<figure class="zg-original-line"><blockquote>${safe(e.quote)}</blockquote><figcaption>${link(e.title,e.url)}</figcaption></figure>`).join('')}${reason?`<p class="zg-muted">${safe(reason)}</p>`:''}</details>`:''}</li>`;
  }
'''

READING_BODY = r'''
  function readingBody(note,preview=false){
    const result=note.live;
    if(!result)return `<div class="zg-empty"><h2>材料已保留，还没有生成主题笔记</h2>${!preview?button('开始分析这些材料','edit',dataId(note.id),'primary'):''}</div>`;
    const historical=Boolean(note.analysisRuleNotice||note.importedAt||!preview&&note.needsRecheck);
    const registry=C.sourceRegistry(note),rendered=new Set(),topics=C.arr(result.topics);
    const checks=C.arr(result.checks).map(c=>({...c,evidence:C.arr(c.evidence),alternativeEvidence:C.arr(c.alternativeEvidence)}));
    const solutions=C.arr(result.solutions);
    const multi=topics.length>1;
    const bare=value=>C.text(value).replace(/[？?\s]+$/u,'').replace(/\s*[-–—_|｜]\s*(?:知乎专栏|知乎日报|知乎)\s*$/u,'').replace(/[？?\s]+$/u,'').trim();
    const topicViews=topics.map((t,index)=>{
      const hasGrounded=C.arr(t.sections).some(section=>C.arr(section.paragraphs).some(p=>p.grounding?.status==='supported'));
      const sections=C.arr(t.sections).map(section=>`<section class="zg-section"><h3>${safe(section.heading)}</h3>${C.arr(section.paragraphs).map(p=>lessonParagraph(p,note,registry,checks,rendered,preview,historical,hasGrounded)).join('')}</section>`).join('');
      const mine=solutions.filter(s=>s.topicId===t.id);
      const groups=C.cardOrigins(t,note.materials);
      const sourceCount=groups.reduce((n,g)=>n+g.materials.length,0);
      const lead=!historical&&C.text(t.question)?mine.filter(s=>revealsAdvice(s,t)&&(preview||!C.solutionState(note,s).historical)):[];
      const hasExcerpt=lead.some(s=>s.mode==='source_excerpt');
      const partialOnly=mine.some(s=>C.partialKnowledge(s,t))&&!lead.length;
      const firstQuotes=!historical&&partialOnly&&!hasGrounded?C.topicExcerptRefs(t,note.materials,checks):[];
      const sourceFirst=excerptAnswer(note,firstQuotes,registry);
      const relatedIssues=checks.some(c=>checkedOriginal(c,historical)&&C.arr(t.items).some(ref=>ref.materialId===c.materialId));
      const more=sections||originalLines(t.items,note,[]);
      const checkedParts=hasExcerpt&&!historical&&!mine.some(s=>C.partialKnowledge(s,t)&&s.status==='supported')?excerptChecks(t,checks):'';
      const leadView=topicAdvice(note,lead,registry,historical,preview);
      const rest=topicAdvice(note,mine.filter(s=>!lead.includes(s)),registry,historical,preview);
      const answered=!historical&&mine.some(s=>(preview||!C.solutionState(note,s).historical)&&answerReady(s,t));
      const paraCount=C.arr(t.sections).reduce((n,section)=>n+C.arr(section.paragraphs).length,0);
      const main=(sourceFirst||hasExcerpt||answered)&&!relatedIssues&&more?`<details class="zg-card-extra"><summary>原文要点${paraCount?`（${paraCount} 段）`:''}和逐句核查</summary>${more}</details>`:more;
      const verdict=cardVerdictData(note,t,checks,mine,historical);
      const fromTitle=!multi&&C.text(note.title).trim()&&note.materials.some(m=>bare(m.title)&&bare(m.title)===bare(C.questionLabel(t)));
      const label=fromTitle?C.text(note.title).trim():C.questionLabel(t);
      const solo=!preview&&!multi&&label===C.text(note.title).trim();
      return `<details class="zg-topic zg-question-card${solo?' solo':''}" id="topic-${index}"${index===0?' open':''}><summary><h2>${safe(label)}</h2><span class="zg-card-status ${verdict.tone}">${safe(verdict.head)}</span><span class="zg-card-count">${sourceCount} 篇收藏${groups.some(g=>g.shared)?' · 含同源材料':''}</span></summary><div class="zg-card-body"><div class="zg-topic-heading">${verdictView(verdict)}${!preview&&!note.demo?button('调整主题','topic-edit',`data-index="${index}"`,'text'):''}</div>${leadView}${historical?'':rest}${sourceFirst}${checkedParts}${main}${historical?rest:''}${cardSources(groups,t,registry)}${!preview?topicNodeStrip(note,t,index):''}<div data-card-chat></div></div></details>`;
    }).join('');
    const other=checks.filter(c=>!rendered.has(c.id));
    const leftovers=[...solutions.filter(s=>!topics.some(t=>t.id===s.topicId)),...(!solutions.length?legacySolutions(note):[])];
    const coverage=result.coverage;
    const notices=C.arr(result.notices);
    const supportedParagraphs=C.paragraphs(result).some(p=>p.grounding?.status==='supported');
    const noAnswer=!supportedParagraphs&&!solutions.length;
    const heading=multi||noAnswer?`<header class="zg-lesson-heading">${multi?`<p class="zg-kicker">${note.demo?'示例 · 收藏整理':'收藏学习笔记'}</p><h2>这些收藏回答了 ${topics.length} 个问题</h2><p>点开问题看答案和步骤，原文和核查记录在每张卡的下方。</p>`:''}${noAnswer?'<p>这版结果还没有形成可用解法，先阅读可定位的收藏原句。</p>':''}</header>`:'';
    const summary=[coverage?`已核查 ${coverage.checkedChecks??0}/${coverage.totalChecks??checks.length} 项关键内容`:'',notices.length?`${notices.length} 条说明`:''].filter(Boolean).join(' · ');
    return `${heading}${readingScopeView(note)}<div class="zg-reading-layout"><div class="zg-note-content">${topicViews}${other.length?`<details class="zg-unattached" id="zg-unattached"><summary>其他核查记录（${other.length}）</summary>${other.map(c=>checkView(note,c,preview)).join('')}</details>`:''}${leftovers.length?`<details><summary>查看未归入当前主题的历史方案</summary>${leftovers.map(s=>solutionView(note,s,registry,{historical:true,readOnly:true})).join('')}</details>`:''}${note.adoptions.length?`<section class="zg-adopted"><h2>已确认纳入的补充</h2>${note.adoptions.map(a=>`<article><p>${safe(a.alternative)}</p><p class="zg-muted">适用条件 · ${safe(a.condition||'待补充')}</p>${a.evidence.map(e=>link(e.title,e.url)).join(' · ')}</article>`).join('')}</section>`:''}</div></div><details class="zg-coverage zg-notices"><summary>整理说明${summary?' · '+summary:''}</summary><p>${note.demo?'预置材料与文档核对示例。':'依据收藏原文整理。'}${coverage?`本轮提取出 ${coverage.totalChecks??checks.length} 项关键内容，已处理 ${coverage.checkedChecks??0} 项，其中有资料支持或与资料不符 ${checks.filter(c=>['adjust','supported'].includes(c.status)).length} 项，另有 ${coverage.pendingChecks??0} 项尚未检查。`:''}</p>${coverage?C.arr(coverage.materials).map(m=>`<p>${safe(m.title||m.materialId||m.id)} · ${safe(m.status||m.reason||'本次提交的文字范围')}</p>`).join(''):''}${notices.map(n=>`<p>${safe(n)}</p>`).join('')}</details>`;
  }
'''

CHECK_VIEW = r'''
  function checkView(note,c,preview,inline=false){const record=note.executions.slice().reverse().find(r=>r.checkId===c.id&&r.type!=='user-reported'),userRecord=note.executions.slice().reverse().find(r=>r.checkId===c.id&&r.type==='user-reported'),stale=record&&record.contextFingerprint!==C.analysisFingerprint(note);const adopted=note.adoptions.some(a=>a.checkId===c.id&&a.alternative===c.alternative);const historical=Boolean(note.analysisRuleNotice)||!preview&&Boolean(note.needsRecheck||note.importedAt);const invalid=checkedOriginal(c,historical);const cls=historical||c.reviewable===false?'neutral':invalid?'danger':c.status==='supported'?'supported':'warning';const lines=[c.applicability&&c.applicability!=='not_relevant'?`<span>适用性 · ${safe(applicabilityLabel(c))}</span>`:'',c.type==='tutorial'&&record?`<span>最近一次代码实测 · ${safe(stale?'条件已变，需重新实测':executionLabel(record))}${record.imported?'（导入记录）':''}</span><span>仅对应记录中的代码与输入，不代表原步骤已通过。</span>`:'',c.type==='tutorial'&&userRecord?`<span>用户记录 · 未由系统验证${userRecord.contextFingerprint!==C.analysisFingerprint(note)?' · 条件已变，仅作历史参考':''}</span>`:'',c.alternative?`<span>采纳 · ${adopted?'已确认补充':'尚未采纳替代'}</span>`:''].join('');const original=C.text(c.quote).trim()&&C.text(c.claim).trim()&&C.text(c.claim).trim()!==C.text(c.quote).trim();return `<aside class="zg-annotation ${cls}${inline?' inline':''}" id="check-${safe(c.id)}"><div class="zg-annotation-heading"><span>${c.type==='knowledge'?'知识核查':'教程检查'}</span><strong>${historical?'历史记录 · ':''}${safe(statusLabel(c))}</strong></div>${!inline||invalid?`<blockquote>${invalid?'<mark class="zg-invalid-source">'+safe(c.quote)+'</mark>':safe(c.claim||c.quote)}</blockquote>`:''}<p>${safe(c.reason||'尚未形成可回查的判断。')}</p>${lines?`<div class="zg-status-lines">${lines}</div>`:''}${c.condition?`<p class="zg-condition"><strong>条件</strong> ${safe(c.condition)}</p>`:''}${conditionDetails(c)}<details><summary>核查依据（${c.evidence.length}）</summary>${original||!inline?`<p class="zg-muted">收藏原句</p><blockquote>${safe(c.quote)}</blockquote>`:''}${c.evidence.length?c.evidence.map(e=>`<div class="zg-evidence">${link(e.title,e.url)}${e.quote?`<blockquote>${safe(e.quote)}</blockquote>`:'<p>历史参考链接，本轮未取得原文。</p>'}<small>${e.retrievedAt?'读取于 '+safe(date(e.retrievedAt)):''}</small></div>`).join(''):'<p>尚未取得可引用的独立外部原文。</p>'}</details>${c.alternative&&(historical||invalid)?`${historical?'<details class="zg-historical-solutions"><summary>历史替代做法 · 需按当前条件重新核查</summary>':''}<div class="zg-alternative"><strong>${c.type==='knowledge'?'可考虑的更正表述':'可考虑的替代做法'}</strong><p>${safe(c.alternative)}</p>${c.alternativeEvidence.map(e=>`<details><summary>${safe(e.title)}</summary><blockquote>${safe(e.quote)}</blockquote>${link('打开依据',e.url)}</details>`).join('')}${!historical&&!preview&&!note.demo&&!adopted&&c.alternativeEvidence.length?button('预览采纳这项补充','adopt',dataId(c.id),'primary'):''}</div>${historical?'</details>':''}`:''}${!preview&&!note.demo?`<div class="zg-actions">${button(C.arr(c.missingConditions).length||c.applicability==='needs_context'?'补条件／重新核查':'重新核查','recheck',dataId(c.id),'text')}${button('查找补充依据','search-evidence',dataId(c.id),'text')}${c.type==='tutorial'?button('测试这段代码','execute',dataId(c.id),'text')+button('记录我的实测','manual-test',dataId(c.id),'text'):''}${button('反馈问题','feedback',dataId(c.id),'text')}</div>`:''}</aside>`;}
'''

LESSON_PARAGRAPH = r'''
  function lessonParagraph(p,note,registry,checks,rendered,preview,historical,hasGrounded){
    const related=C.relatedChecks(p,checks),issues=related.filter(c=>checkedOriginal(c,historical));
    const unseen=related.filter(c=>!rendered.has(c.id));unseen.forEach(c=>rendered.add(c.id));
    const supported=p.grounding?.status==='supported';
    const text=displayParagraph(p.text,note.materials);
    const citations=originalRefs(p.citations,registry);
    const issueLabel=issues.length?'<p class="zg-issue-caption">这段收藏有一处需按下面的批注调整</p>':'';
    const raw=supported?'':originalLines(p.citations,note,issues);
    const readableQuotes=hasGrounded&&!issues.length?`<details><summary>查看这一段的收藏原句</summary>${raw}</details>`:raw;
    const body=supported
      ?`<p class="zg-lesson-prose" id="paragraph-${safe(p.id)}">${markOriginal(text,issues)}</p>`
      :`<div class="zg-source-reading" id="paragraph-${safe(p.id)}">${readableQuotes}<details><summary>查看尚需核对的归纳</summary><p>${safe(text)}</p>${p.grounding?.reason?`<p class="zg-muted">${safe(p.grounding.reason)}</p>`:''}</details></div>`;
    const flagged=unseen.filter(c=>checkedOriginal(c,historical)).map(c=>checkView(note,c,preview));
    const quiet=unseen.filter(c=>!checkedOriginal(c,historical));
    const rows=quiet.map(c=>`<details class="zg-inline-review"><summary><span class="zg-badge ${statusTone(c)}">${safe(statusLabel(c))}</span>${safe(c.claim||c.quote)}</summary>${checkView(note,c,preview,true)}</details>`);
    const tally=Object.entries(quiet.reduce((m,c)=>{const k=statusLabel(c);m[k]=(m[k]||0)+1;return m;},{})).map(([k,n])=>`${n} 处${k}`).join('、');
    const remarks=flagged.join('')+(rows.length>1?`<details class="zg-review-group"><summary>本段核查了 ${rows.length} 处说法：${safe(tally)}</summary>${rows.join('')}</details>`:rows.join(''));
    return `<div class="zg-lesson-paragraph">${issueLabel}${body}${citations?`<div class="zg-citations">原文出处 ${citations}</div>`:''}${remarks}</div>`;
  }
'''

# ---------------------------------------------------------------- 添加材料页

MATERIAL_CARD = r'''
  function materialCard(m,i){const selected=editor.selected.includes(m.id);const reading=m.reading||{},rangeNotices=materialReadingNotices(m);const typed=userTyped(m);const showConfirm=!reading.complete&&!typed;const label=reading.status==='failed'?'读取失败，请补正文':typed?(m.text.trim()?'已粘贴正文':'等待正文'):reading.status==='loading'?'正在读取':reading.complete?'已读取正文':reading.status==='read'||reading.status==='excerpt'?'只取得部分文字':m.text?'已提供正文或摘录':'等待正文';const scope=reading.contentScope&&!typed?'取得范围：'+(({body:'已定位正文区域',excerpt:'公开摘录',unknown:'正文范围尚未确认'})[reading.contentScope]||'正文范围尚未确认')+'，不等于原网页全部内容。':'';const notes=[...rangeNotices,scope].filter(Boolean);return `<article class="zg-material" data-material="${safe(m.id)}"><div class="zg-material-top"><label class="zg-check"><input type="checkbox" data-select="${safe(m.id)}" ${selected?'checked':''}><strong>材料 ${i+1}</strong></label>${button('移除','remove-material',dataId(m.id),'text')}</div><div class="zg-url-row"><label class="zg-field"><span>原文链接（可选）</span><input data-material-field="url" data-id="${safe(m.id)}" value="${safe(m.url)}" placeholder="粘贴链接，或直接在下方粘贴正文"></label>${button('读取正文','read-material',dataId(m.id))}</div><label class="zg-field"><span>标题</span><input data-material-field="title" data-id="${safe(m.id)}" value="${safe(m.title)}" placeholder="材料标题" maxlength="200"></label><label class="zg-field"><span>正文或摘录 <small>${m.text.length.toLocaleString()} 字</small></span><textarea data-material-field="text" data-id="${safe(m.id)}" rows="${m.text.length>1800?8:5}" placeholder="粘贴完整正文，保留必要的条件、代码与上下文。">${safe(m.text)}</textarea></label><div class="zg-material-status ${reading.status==='failed'?'warning':''}"><span>${safe(label)}</span>${link('查看原网页',m.url)}</div><p class="zg-muted zg-reading-notice"${notes.length?'':' hidden'}>${safe(notes.join(' '))}</p>${C.arr(reading.missingTypes).length?`<p class="zg-warning-text">需补充或核对：${safe(reading.missingTypes.map(type=>({image:'图片内容',media:'音视频内容',table:'表格结构',dynamic:'动态内容',truncated:'截断部分'})[type]||type).join('、'))}。${safe(C.arr(reading.omissions).map(item=>item.reason).filter(Boolean).join(' '))}</p>`:''}${showConfirm||reading.status==='failed'?button('补正文，保留链接','supplement',dataId(m.id),'text'):''}<label class="zg-check zg-confirm-reading"${showConfirm?'':' hidden'}><input type="checkbox" data-reading-confirm="${safe(m.id)}" ${showConfirm&&rangeConfirmed(m)?'checked':''}>我已检查这份正文／摘录的范围，按现有内容整理</label></article>`;}
  // v46：由运行时决定发往知更服务器还是离线演示引擎；页面里不再伪造任何检索、核查或云端结果。
'''

MATERIAL_NOTICES = r'''
  function materialReadingNotices(material){
    const generic=new Set(['正文已编辑，请重新确认范围。','链接已编辑，请确认正文与新链接对应。','已确认按现有正文范围处理。','请确认按现有正文范围处理。','用户提供的正文或摘录，未自动确认全文范围。']);
    return C.arr(material.reading?.notices).filter(message=>!generic.has(message));
  }
'''

SERVICE_NOTE = r'''
  function serviceNote(){
    const i=ZhigengTransport.info();
    if(i.connecting)return `${statusChip()}<span>正在连接知更服务器。服务器空闲一段时间后会休眠，第一次打开可能要等十几秒到一分钟。</span>`;
    if(!i.online)return `${statusChip()}<span>离线演示：只在这个浏览器里按原文整理、定位原句，不调用模型，也不联网核查。</span><details class="zg-service-more"><summary>怎么开启完整功能</summary><p>部署 server.js 并配置密钥后，可以使用完整的 AI 整理与联网核查。</p></details>`;
    if(!i.modelReady)return `${statusChip()}<span>已连接知更服务器，但还没有配置模型密钥：本轮改用离线整理，不调用模型、不联网核查。</span>`;
    return `${statusChip()}<span>由 ${safe(i.status.modelProvider||'服务器接入的模型')} 整理${i.zhihuReady?'，并用知乎开放平台检索资料、核对关键说法':'；服务器未配置知乎开放平台，本轮不联网核查'}。</span><details class="zg-service-more"><summary>数据怎么处理</summary><p>所选正文、目标和环境会发送到知更服务器${i.zhihuReady?`，每轮最多深入核查 ${safe(String(i.status.budget?.maxChecksPerRound||6))} 项`:''}。为了中断后能恢复，结果在服务器内存暂存 24 小时。密钥只在服务器，不进入浏览器。</p></details>`;
  }
'''

USER_TYPED = r'''  function userTyped(m){const r=m.reading||{};return !r.complete&&(r.source==='user'||r.status==='provided'&&!m.url);}
'''

PROBE = r"""  let mode = 'offline', serverStatus = null, probePromise = null, connecting = false;
  const apiUrl = path => (API_BASE || '') + path;
  const canReachServer = () => API_BASE ? /^https?:/i.test(API_BASE) : typeof location !== 'undefined' && /^https?:$/.test(location.protocol);
  // 一次探测：'ok' 连上知更服务器；'absent' 确认这里没有知更服务器；'retry' 超时、断网或服务器还在启动，值得再试。
  async function probeOnce(ms) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), ms);
    try {
      const r = await fetch(apiUrl('/api/status'), { cache: 'no-store', headers: { Accept: 'application/json' }, signal: controller.signal, credentials: API_BASE ? 'include' : 'same-origin' });
      if (r.ok && (r.headers.get('content-type') || '').includes('json')) {
        const json = await r.json();
        if (json && json.server === 'zhigeng') { serverStatus = json; return 'ok'; }
        return 'absent';
      }
      return r.status >= 500 || r.status === 408 || r.status === 429 ? 'retry' : 'absent';
    } catch { return 'retry'; }
    finally { clearTimeout(timer); }
  }
  function probe(force) {
    if (probePromise && !force) return probePromise;
    if (!canReachServer()) { probePromise = Promise.resolve(mode); return probePromise; }
    connecting = true;
    probePromise = (async () => {
      try {
        const waits = [8000, 15000, 20000, 25000];
        for (let i = 0; i < waits.length; i++) {
          const result = await probeOnce(waits[i]);
          if (result === 'ok') { mode = 'server'; break; }
          if (result === 'absent') break;
          if (i < waits.length - 1) await new Promise(resolve => setTimeout(resolve, 1500));
        }
      } finally { connecting = false; }
      return mode;
    })();
    return probePromise;
  }
  // 之前没连上：回到这个页面或网络恢复时再连一次，并通知界面更新状态。
  function reconnect() {
    if (mode === 'server' || connecting || !canReachServer()) return Promise.resolve(mode);
    const pending = probe(true);
    try { root.dispatchEvent(new Event('zhigeng:transport')); } catch { /* 非浏览器环境 */ }
    return pending;
  }
  try {
    root.addEventListener('online', () => { reconnect(); });
    root.document.addEventListener('visibilitychange', () => { if (root.document.visibilityState === 'visible') reconnect(); });
  } catch { /* 非浏览器环境 */ }
"""

# ---------------------------------------------------------------- 样式

CSS = r'''
<style id="zg-v47">
.zg-tone,.zg-badge{display:inline-block;border-radius:999px;font-weight:600;white-space:nowrap}
.zg-tone{padding:0 8px;margin:0 3px;font-size:.86em;line-height:1.7}
.zg-badge{padding:1px 8px;font-size:12px;line-height:1.7;margin-right:8px;vertical-align:1px}
.zg-tone.ok,.zg-badge.ok{background:var(--zg-green-bg);color:var(--zg-green)}
.zg-tone.bad,.zg-badge.bad{background:var(--zg-danger-bg);color:var(--zg-danger)}
.zg-tone.none,.zg-badge.none{background:var(--zg-warning-bg);color:var(--zg-warning)}
.zg-badge.skip{background:#eef1f5;color:var(--zg-muted)}
.zg-badge.author{background:var(--zg-blue-bg);color:var(--zg-blue)}
.zg-intro h1{line-height:1.25}
.zg-intro p.zg-tone-row{margin:10px 0 0;display:flex;flex-wrap:wrap;gap:8px}
.zg-tone-row .zg-tone{margin:0;font-size:13px;padding:2px 10px}
.zg-how{margin:4px 0 8px}
.zg-steps{list-style:none;counter-reset:zgstep;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;padding:0;margin:0}
.zg-steps li{counter-increment:zgstep;position:relative;background:#fff;border-radius:12px;padding:16px 18px 16px 54px;box-shadow:0 0 0 1px rgba(36,57,81,.07);line-height:1.6}
.zg-steps li::before{content:counter(zgstep);position:absolute;left:18px;top:17px;width:24px;height:24px;border-radius:50%;background:var(--zg-blue-bg);color:var(--zg-blue);font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center}
.zg-steps strong{display:block;font-size:15px;color:var(--zg-ink);margin-bottom:2px}
.zg-steps span{font-size:14px;color:var(--zg-muted)}
.zg-library.compact{margin-top:28px}
.zg-library-empty{margin:-8px 0 8px;font-size:14px}
.zg-example small.zg-example-full{color:var(--zg-green);font-weight:600}
.zg-card-body .zg-topic-heading{align-items:center;gap:8px;margin:14px 0 18px}
.zg-card-verdict{flex:1 1 320px;display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;margin:0;padding:10px 14px;border-radius:10px;border-left:3px solid #c5cfdb;background:#f4f6f9;font-size:14px;line-height:1.65;color:var(--zg-text)}
.zg-card-verdict strong{white-space:nowrap;color:var(--zg-muted)}
.zg-card-verdict.ok{background:var(--zg-green-bg);border-left-color:var(--zg-green)}
.zg-card-verdict.ok strong{color:var(--zg-green)}
.zg-card-verdict.bad{background:var(--zg-danger-bg);border-left-color:var(--zg-danger)}
.zg-card-verdict.bad strong{color:var(--zg-danger)}
.zg-card-verdict.warn{background:var(--zg-warning-bg);border-left-color:#d9a43a}
.zg-card-verdict.warn strong{color:var(--zg-warning)}
.zg-inline-review>summary .zg-badge{font-size:11.5px}
.zg-scope-note{margin:4px 0 20px;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-scope-note>summary{cursor:pointer;color:var(--zg-warning);width:fit-content;max-width:100%}
.zg-scope-note p{margin:6px 0 0 18px}
.zg-demo-note{margin:14px 0 4px;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-demo-note strong{display:inline-block;margin-right:8px;padding:0 8px;border-radius:999px;background:var(--zg-blue-bg);color:var(--zg-blue);font-size:12px}
.zg-step-unsupported .zg-step-instruction{color:var(--zg-text)}
.zg-step-why{margin-top:6px;font-size:13px}
.zg-step-why>summary{cursor:pointer;color:var(--zg-muted);width:fit-content}
.zg-confirm-reading[hidden],.zg-reading-notice[hidden]{display:none!important}
.zg-status-chip.pending .dot{background:#d9a43a;animation:zgPulse 1.1s ease-in-out infinite}
@keyframes zgPulse{0%,100%{opacity:1}50%{opacity:.25}}
.zg-service-note>span{vertical-align:middle}
.zg-service-more{margin-top:2px}
.zg-service-more>summary{cursor:pointer;width:fit-content;color:var(--zg-muted);font-size:12.5px}
.zg-service-more p{margin:4px 0 0}
.zg-eval-tools{position:relative;font-size:14px}
.zg-eval-tools>summary{cursor:pointer;list-style:none;color:var(--zg-muted);padding:9px 6px;white-space:nowrap}
.zg-eval-tools>summary::-webkit-details-marker{display:none}
.zg-eval-tools>summary::after{content:" ▾"}
.zg-eval-body{display:flex;flex-direction:column;align-items:flex-start;gap:6px;position:absolute;right:0;top:100%;z-index:6;min-width:220px;padding:12px;background:#fff;border:1px solid var(--zg-line);border-radius:10px;box-shadow:0 10px 28px rgba(25,42,60,.12)}
.zg-reading-layout{grid-template-columns:minmax(0,1fr)!important;gap:0;margin-top:8px}
.zg-question-card>summary .zg-card-status{display:inline-flex;align-items:center;gap:6px;padding:2px 10px;border-radius:999px;font-size:12.5px;font-weight:600;white-space:nowrap;background:#eef1f5;color:var(--zg-muted)}
.zg-question-card>summary .zg-card-status::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.zg-question-card>summary .zg-card-status.ok{background:var(--zg-green-bg);color:var(--zg-green)}
.zg-question-card>summary .zg-card-status.bad{background:var(--zg-danger-bg);color:var(--zg-danger)}
.zg-question-card>summary .zg-card-status.warn{background:var(--zg-warning-bg);color:var(--zg-warning)}
.zg-question-card[open]>summary .zg-card-status{display:none}
.zg-question-card.solo>summary{display:none}
.zg-question-card.solo>.zg-card-body{padding-top:4px}
.zg-card-body{padding:0 22px 20px}
.zg-card-body>.zg-topic-advice,.zg-card-body>.zg-lesson-answer{margin:0 0 16px}
.zg-topic-advice>h3,.zg-lesson-answer>h3{font-size:17px;line-height:1.5}
.zg-lesson-answer>p{font-size:16.5px;line-height:1.85;color:var(--zg-ink)}
.zg-card-extra,.zg-card-sources{margin-top:12px;border-top:1px solid var(--zg-line);padding-top:4px}
.zg-card-extra>summary,.zg-card-sources>summary{cursor:pointer;padding:10px 0;font-size:14px;font-weight:600;color:var(--zg-text)}
.zg-card-extra[open]>summary{margin-bottom:6px}
.zg-card-extra .zg-section h3{font-size:16px;margin:14px 0 10px}
.zg-card-maturity{background:none;border:0;border-top:1px dashed #d3dce7;border-radius:0;padding:14px 0 2px;margin:14px 0 2px}
.zg-card-maturity .zg-node-pills{margin-top:0;align-items:center}
.zg-strip-label{font-size:12px;font-weight:700;color:var(--zg-muted);letter-spacing:.02em}
.zg-annotation.inline{margin-top:6px}
.zg-review-group{margin-top:6px}
.zg-review-group>summary{cursor:pointer;width:fit-content;max-width:100%;font-size:13px;color:var(--zg-muted);padding:4px 0}
.zg-review-group[open]>summary{margin-bottom:4px}
.zg-review-group>.zg-inline-review{margin-left:14px}
.zg-coverage.zg-notices{margin-top:20px;border-top:1px solid var(--zg-line);padding:6px 0 0;font-size:13px}
.zg-coverage.zg-notices>summary{cursor:pointer;padding:8px 0;color:var(--zg-muted)}
.zg-coverage.zg-notices p{margin:6px 0;line-height:1.7}
.zg-unattached>summary{cursor:pointer;font-weight:600;padding:10px 0}
.zg-follow-heading label{min-width:0;max-width:100%}
.zg-follow-heading select{max-width:100%;min-width:0;text-overflow:ellipsis}
@media (max-width:760px){
  .zg-card-body{padding:0 14px 16px}
  .zg-follow-heading label{width:100%}
  .zg-follow-heading select{width:100%}
  .zg-question-card>summary{flex-wrap:wrap;row-gap:6px}
  .zg-question-card>summary h2{flex:1 1 calc(100% - 32px);order:0}
  .zg-question-card>summary::after{order:1}
  .zg-question-card>summary .zg-card-status,.zg-question-card>summary .zg-card-count{order:2}
  .zg-steps{grid-template-columns:1fr;gap:10px}
  .zg-steps li{padding:14px 16px 14px 50px}
  .zg-steps li::before{left:16px;top:15px}
  .zg-card-verdict{flex-basis:100%}
  .zg-eval-body{position:static;box-shadow:none;margin-top:4px}
}
</style>
'''


def apply(s):
    # 1. 首页：一条主线（整理一篇收藏 → 示例），新用户与老用户各自的顺序
    art = re.search(r'<img src="(data:image/svg\+xml;base64,[A-Za-z0-9+/=]+)" alt="小狐狸在收藏夹旁阅读" class="zg-hero-art">', s)
    if not art:
        raise AssertionError('v47：找不到首页插图')
    s = replace_fn(s, 'home', HOME.replace('__HERO_ART__', art.group(1)))
    s = replace_fn(s, 'homeNodeBanner', HOME_NODE_BANNER)

    # 2. 术语：知识节点库 → 结论库；评测功能收进「评测工具」
    s = rep(s, "const nodeBtnLabel='知识节点库'", "const nodeBtnLabel='结论库'")
    s = rep(s, '返回知识节点库', '返回结论库')
    s = rep(s, "${item(true,'知识节点库 L1→L4（保存在本机）')}", "${item(true,'结论库（保存在本机）')}")
    s = rep(s, '<h2>在「知识节点库」沉淀可靠判断与个人模型</h2><p>点击顶栏“知识节点库”，', '<h2>在「结论库」沉淀可靠结论与经验规律</h2><p>点击顶栏“结论库”，')
    s = rep(s, '知识节点库、20 秒双源确认', '结论库、20 秒双源确认')
    s = rep(s, "${button('在节点库查看','nodes-focus'", "${button('在结论库查看','nodes-focus'")
    s = rep(s, "button('返回节点库首页'", "button('返回结论库首页'")
    s = rep(s, "${nodeTab==='v05'&&emptyOwnCheck()?button('返回结论库首页'", "${nodeTab==='v05'?button('返回结论库首页'")
    s = rep(s, '点顶栏<strong>「知识节点库」</strong>', '点顶栏<strong>「结论库」</strong>')
    s = rep(s, '切换到标签栏最后的<strong>「实验样本台账 (57)」</strong>', '在结论库右上角打开<strong>「评测工具 → 实验样本台账」</strong>')
    s = rep(s, "'知更演示节点手册':'知更个人知识节点手册'", "'知更示例结论库':'知更结论库'")
    s = rep(s, "notify('知识节点手册 Markdown 已导出。')", "notify('结论库 Markdown 已导出。')")

    s = replace_between(s, '<p class="zg-kicker">跨收藏夹汇总 · 帮你筛掉互抄洗稿与纯清单</p>',
        "${s.totalQuestionNodes||s.l4Count?button('导出手册 (.md)','export-nodes-md','','text'):''}",
        '<p class="zg-kicker">跨收藏夹汇总</p>\n'
        '          <h1>我的结论库</h1>\n'
        '          <p>所有笔记里的问题卡自动汇总到这里，按可信程度分成：单篇线索 → 草稿 → 可靠结论。攒够 3 条可靠结论，可以总结成自己的经验规律。</p>\n'
        '        </div>\n'
        '        <div class="zg-actions">\n'
        "          ${button(ctx.isDemo?'退出示例，回到我的笔记':'用示例体验升级流程','toggle-node-demo','','secondary')}\n"
        "          ${s.totalQuestionNodes||s.l4Count?button('导出 Markdown','export-nodes-md','','text'):''}\n"
        "          <details class=\"zg-eval-tools\" ${expertNodeView||nodeTab==='v05'?'open':''}><summary>评测工具</summary><div class=\"zg-eval-body\"><label class=\"zg-expert-toggle\" title=\"切换直白用语或实验规范编码（L1-L4 / E0-E4）\"><input type=\"checkbox\" data-toggle-expert=\"1\" ${expertNodeView?'checked':''}><span>显示专业编码</span></label>${button('实验基准对照','node-benchmark','','text')}${typeof ZhigengExperimentV05!=='undefined'?button('实验样本台账（57）','open-v05-ledger','','text'):''}</div></details>")
    s = replace_between(s, '<strong>当前正在「演示工作台」模式：</strong>',
        "${button('切回我的真实笔记','toggle-node-demo','','secondary')}",
        "<strong>示例模式：</strong>下面是预置的真实案例（iPhone 备份、Excel 公式、Pillow 升级、Photoshop 水印），可以随便点按钮体验升级流程，不会改动你的笔记。</span><div class=\"zg-actions\">${button('重置示例','reset-node-demo','','text')}${button('回到我的笔记','toggle-node-demo','','secondary')}")
    s = replace_between(s, '<h2>你的笔记库里还没有已分析的问题卡</h2>',
        "${button('去添加第一篇收藏','new','','text')}",
        "<h2>结论库还是空的</h2>\n"
        "        <p>整理过的问题卡会自动汇总到这里。可以先整理一篇收藏，或者用示例体验一遍升级流程。</p>\n"
        "        <div class=\"zg-actions\" style=\"justify-content:center\">${button('整理一篇收藏','new','','primary')}${button('用示例体验','toggle-node-demo','','secondary')}")
    s = rep(s, "            ${typeof ZhigengExperimentV05!=='undefined'?tabBtn('v05',", "            ${nodeTab==='v05'&&typeof ZhigengExperimentV05!=='undefined'?tabBtn('v05',")
    s = rep(s, "tabBtn('l2',`待补全草稿 (", "tabBtn('l2',`草稿 (")
    s = rep(s, '`待补全草稿 ${s.l2Count} 张`', '`草稿 ${s.l2Count} 张`')
    s = rep(s, '只差一步 · 花 20 秒核对双源即可升入可靠判断 L3（', '只差一步：核对两处来源（')
    s = rep(s, '结论、适用条件和反例都已经齐了！只需你并排看一眼两处出处确认不是互相抄袭，就能正式收入可靠结论库。', '结论、适用条件和反例都齐了。并排看一眼两处出处，确认不是互相转载，就能升为可靠结论。')
    s = rep(s, '可直接照做的可靠结论（${l3List.length} / 精选上限 ${q.L3} 张）', '可靠结论（${l3List.length} / 上限 ${q.L3} 张）')
    s = rep(s, "'＋ 用可靠判断提炼 L4 个人模型'", "'＋ 总结一条经验规律'")
    s = rep(s, '先点上方「20秒核对双源并升入 L3」即可完成第一张升级。', '先点上方「核对两处来源」完成第一张升级。')
    s = rep(s, "'＋ 提炼个人决策模型'", "'＋ 总结经验规律'", count=2)
    s = rep(s, '<h2>待补全草稿（${l2DraftList.length} 张 · 上限 ${q.L2} 张）</h2><p class="zg-muted">已有初步整理，按卡片提示补一句“什么时候管用／不适用”或补充第二处独立资料即可升级。</p>',
        '<h2>草稿（${l2DraftList.length} 张 · 上限 ${q.L2} 张）</h2><p class="zg-muted">已有初步整理。按卡片提示补一句适用条件或反例，或者补第二处独立资料，就能升级。</p>')
    s = rep(s, '目前没有其他待补全草稿。', '目前没有其他草稿。')
    s = rep(s, "'20秒核对双源并升入 L3'", "'核对两处来源（20 秒）'")
    s = rep(s, '卡片诚实留在「待补全草稿」。', '卡片留在「草稿」。')
    s = rep(s, "    if(n.contested)return '待补全草稿 · 存在说法冲突';\n    if(n.stale)return '待补全草稿 · 超过一年未复查';\n    if(n.level==='L2')return '待补全草稿';",
        "    if(n.contested)return '草稿 · 存在说法冲突';\n    if(n.stale)return '草稿 · 超过一年未复查';\n    if(n.level==='L2')return n.coverageCount<6||/^升为可靠结论还差/.test(n.nextAction||'')?'草稿 · 待补全':'草稿 · 待复核';")
    s = rep(s, "primaryAction=n.missingSlots.some(s=>['condition','counterexample','alternative'].includes(s.key))",
        "primaryAction=n.refinedCount<3||n.missingSlots.some(s=>['condition','counterexample','alternative'].includes(s.key))")

    # 3. 统一核查状态 + 卡片顶部总结；修「已齐 8/8 项」与「待补全草稿」的矛盾
    s = replace_fn(s, 'statusLabel', STATUS_LABEL)
    s = rep(s, "supported?'回答有资料支持':'回答仍待核实'", "supported?'回答有资料支持':'回答暂无资料支持'")
    s = rep(s, "step.status==='supported'?'本步有资料支持':'本步仍待核实，暂勿直接照做'", "step.status==='supported'?'本步有资料支持':'本步暂无资料支持，照做前先确认'")
    s = rep(s, "step.status==='supported'?'本步有资料支持':'本步仍待核实'].filter(Boolean)", "step.status==='supported'?'本步有资料支持':'本步暂无资料支持'].filter(Boolean)")
    s = rep(s, "'核查结论':({supported:'资料支持',adjust:c.type==='knowledge'?'存在反证':'当前条件需调整',unchecked:'本轮未核查',unverified:'证据不足／待核'})[c.status]||''",
        "'核查结论':({supported:'有资料支持',adjust:'与资料不符',unchecked:'本轮未核查',unverified:'暂无资料支持'})[c.status]||''")
    s = rep(s, "${step.status==='supported'?'资料支持':'待核'}；未据此判定已实测。", "${step.status==='supported'?'有资料支持':'暂无资料支持'}；未据此判定已实测。")
    s = rep(s, '<span class="zg-pill">已齐 ${meta.coverageCount}/8 项</span>', '<span class="zg-pill">完整度 ${meta.coverageCount}/8</span>')
    s = rep(s, "if (evidenceLevel === 'E2') gaps.push('检索候选尚未读取原文核实');",
        "if (evidenceLevel === 'E2') gaps.push('检索候选尚未读取原文核实');\n"
        "        if (refinedCount < 3) gaps.push(`经核查的要点（当前 ${refinedCount}/3）`);\n"
        "        if (qualityFlag === 'repost-only') gaps.push('一份不是转载的独立来源');\n"
        "        if (independenceStatus === 'shared') gaps.push('另一份独立来源（现有来源已标为同源）');\n"
        "        if (evidenceLevel === 'E0') gaps.push('收藏原文或外部资料（目前只有个人备注）');")
    s = rep(s, "nextAction = gaps.length ? '升入可靠判断还需补充：' + gaps.join('、') + '。' : '继续补充一条失效边界或独立来源即可进入最终复核。';",
        "nextAction = gaps.length ? '升为可靠结论还差：' + gaps.join('、') + '。' : '内容要素已齐，等待复核。';")
    s = rep(s, "nextAction = '内容要素已齐！花 20 秒并排核对两条来源不是互相转载/洗稿，即可升为可靠判断 L3。';",
        "nextAction = '内容要素已齐。花 20 秒对照两处来源，确认不是互相转载，就能升为可靠结论。';")
    s = rep(s, "nextAction = '已具备独立双源印证与正反边界，可直接用于日常决策或组装 L4 个人模型。';",
        "nextAction = '已有两处独立来源印证，适用条件和反例也写清了，可以放心使用。';")
    s = rep(s, "nextAction = '目前仅有单篇说法或少量摘录，默认折叠备查；遇到同问题的第 2 篇独立资料时可一键合并。';",
        "nextAction = '目前只有一篇说法，先收着备查；找到同一问题的第 2 篇独立资料后可以合并升级。';")
    # 逐步有资料支持的步骤也算作核查过的要点，与卡片顶部「N 个步骤都有资料支持」口径一致
    s = rep(s, "      topicSolutions.filter(s => s.status === 'supported' || s.grounding?.status === 'supported' || s.grounding?.status === 'quoted').length +\n      topicChecks.filter(c => ['supported', 'adjust'].includes(c.status)).length +",
        "      topicSolutions.filter(s => s.status === 'supported' || s.grounding?.status === 'supported' || s.grounding?.status === 'quoted').length +\n      topicSolutions.flatMap(s => arr(s.steps)).filter(st => st.status === 'supported').length +\n      topicChecks.filter(c => ['supported', 'adjust'].includes(c.status)).length +")

    # 6. 结论库卡片「注意避坑（反例）」不再重复「怎么办／结论」：只取含失效信号的单句，并排除已显示在结论里的句子
    s = rep(s, """    const counterexampleTexts = [
      ...topicChecks.filter(c => c.status === 'adjust').map(c => c.reason || c.quote),
      ...[allSolutionText, allParagraphText].filter(t => /(?:不适用|失效|报错|中断|移除|缺少|无法|反例|例外|不能|不要|拉宽|压扁|翻车|不成立|未必)/u.test(t)),
      text(override?.manualCounterexample)
    ].map(s => text(s).trim()).filter(Boolean);
    const hasCounterexample = counterexampleTexts.length > 0;""", r"""    const counterexamplePattern = /(?:不适用|失效|报错|中断|移除|缺少|无法|反例|例外|不能|不要|拉宽|压扁|翻车|不成立|未必)/u;
    const claimShown = text(claimPreview).slice(0, 260).replace(/\s+/g, '');
    const counterexampleSentences = [allSolutionText, allParagraphText]
      .flatMap(t => text(t).replace(/([。！？；!?;])/g, '$1\n').split(/\n+/))
      .map(s => s.trim())
      .filter(s => s.length >= 4 && counterexamplePattern.test(s));
    const counterexampleTexts = [
      text(override?.manualCounterexample),
      ...topicChecks.filter(c => c.status === 'adjust').map(c => c.reason || c.quote),
      ...counterexampleSentences.filter(s => !claimShown.includes(s.replace(/\s+/g, '')))
    ].map(s => text(s).trim()).filter(Boolean);
    const hasCounterexample = counterexampleTexts.length > 0 || counterexampleSentences.length > 0;
    if (hasCounterexample && !counterexampleTexts.length) {
      const quoted = citedRefs
        .flatMap(r => text(r.quote).replace(/([。！？；!?;])/g, '$1\n').split(/\n+/))
        .map(s => s.trim())
        .filter(s => s.length >= 4 && counterexamplePattern.test(s) && !claimShown.includes(s.replace(/\s+/g, '')));
      if (quoted.length) counterexampleTexts.push(quoted[0]);
    }""")

    # 4. 结果页：先答案和步骤，警告收成小字，步骤正文直接显示
    s = replace_fn(s, 'readingScopeView', READING_SCOPE_VIEW)
    s = replace_fn(s, 'currentStep', CURRENT_STEP)
    s = rep(s, '依原顺序列出有依据的操作和原句。标有缺口的步骤需补充依据后再执行。', '按原文顺序列出步骤。标「暂无资料支持」的步骤，照做前先自己确认。')
    s = replace_fn(s, 'readingBody', READING_BODY)
    s = rep(s, "'<div class=\"zg-alert\">这是真实材料的预置展示，未调用本轮模型。可点“用这些材料分析”体验实际分析与核查。</div>'",
        "'<p class=\"zg-demo-note\"><strong>示例</strong>知乎真实材料的预置整理，没有调用模型。点「用这些材料分析」可以实际跑一遍。</p>'")

    # 5. 添加材料页：自己粘贴的正文不再要求勾选确认；说明压成一行
    s = rep(s, "<h1>${editor.noteId?'更新收藏笔记':'添加收藏内容'}</h1><p>可加入知乎文章、单条回答或粘贴正文。先看原文整理，再检查适用条件。</p><div class=\"zg-actions\" style=\"margin-top:10px\">${!editor.noteId?button('一键填入示例材料试试（免复制粘贴）','fill-demo-article','','secondary'):''}</div>",
        "<h1>${editor.noteId?'更新收藏笔记':'整理一篇收藏'}</h1><p>把收藏的正文粘贴到下面就能开始，也可以填原文链接让知更读取。讲同一件事的几篇材料可以放在一起整理。</p><div class=\"zg-actions\" style=\"margin-top:10px\">${!editor.noteId?button('没有现成材料？填入示例试试','fill-demo-article','','secondary'):''}</div>")
    s = replace_fn(s, 'materialCard', MATERIAL_CARD)
    s = replace_fn(s, 'materialReadingNotices', MATERIAL_NOTICES)
    s = replace_fn(s, 'serviceNote', SERVICE_NOTE)
    s = rep(s, '  function rangeConfirmed(material){\n', USER_TYPED + '  function rangeConfirmed(material){\n')
    s = rep(s, "if(materials.some(m=>!m.reading?.complete&&!rangeConfirmed(m)))throw Error(", "if(materials.some(m=>!m.reading?.complete&&!rangeConfirmed(m)&&!userTyped(m)))throw Error(")
    s = rep(s, "if(['text','url'].includes(target.dataset.materialField)){m.readingConfirmed=false;m.reading={status:'provided',complete:false,notices:[target.dataset.materialField==='url'?'链接已编辑，请确认正文与新链接对应。':'正文已编辑，请重新确认范围。']};delete m.importError;const card=target.closest?.('[data-material]');const readStatus=card?.querySelector?.('.zg-material-status');if(readStatus){readStatus.classList.remove('warning');const label=readStatus.querySelector('span');if(label)label.textContent=m.text.trim()?'已提供正文或摘录，请核对范围':'等待正文';}const readNotice=card?.querySelector?.('.zg-reading-notice');if(readNotice)readNotice.textContent=m.reading.notices.join(' ');const confirm=card?.querySelector?.('[data-reading-confirm]');if(confirm)confirm.checked=false;",
        "if(['text','url'].includes(target.dataset.materialField)){const typed=target.dataset.materialField==='text'||m.reading?.source==='user'||!m.text.trim();m.readingConfirmed=typed;m.reading=typed?{status:'provided',complete:false,source:'user',notices:[]}:{status:'provided',complete:false,notices:['链接已编辑，请确认正文与新链接对应。']};delete m.importError;const card=target.closest?.('[data-material]');const readStatus=card?.querySelector?.('.zg-material-status');if(readStatus){readStatus.classList.remove('warning');const label=readStatus.querySelector('span');if(label)label.textContent=m.text.trim()?(typed?'已粘贴正文':'请核对正文与新链接是否对应'):'等待正文';}const readNotice=card?.querySelector?.('.zg-reading-notice');if(readNotice){readNotice.textContent=m.reading.notices.join(' ');readNotice.hidden=!m.reading.notices.length;}const confirm=card?.querySelector?.('[data-reading-confirm]');if(confirm){confirm.checked=false;const box=confirm.closest('label');if(box)box.hidden=typed;}")
    s = rep(s, "reading:{status:'provided',complete:false,notices:['已确认按现有正文范围处理。']},", "reading:{status:'provided',complete:false,source:'user',notices:[]},")

    s = rep(s, "${button('添加收藏','new','','primary')}</nav>", "${button('整理收藏','new','','primary')}</nav>")

    # 勾选确认时只改勾选框本身，不再往状态行和说明行里重复写「已确认按现有正文范围处理」
    s = rep(s, "const card=target.closest?.('[data-material]');const notice=card?.querySelector?.('.zg-reading-notice');if(notice)notice.textContent=m.reading.notices.join(' ');const label=card?.querySelector?.('.zg-material-status>span');if(label)label.textContent=target.checked?'已确认按现有正文范围处理':m.text?'已提供正文或摘录，请核对范围':'等待正文';persistDraft();",
        "persistDraft();")

    # 「演示工作台」统一叫「示例模式」
    s = rep(s, "或点下方开启演示工作台直接体验。", "或点下方用示例直接体验。")
    s = rep(s, "button('开启演示工作台体验','modal-go-demo','','primary')", "button('用示例体验','modal-go-demo','','primary')")
    s = rep(s, "'已进入演示工作台，可自由点击核对双源或记录模型实测（不影响你的个人笔记）。':'已切回你的真实个人笔记视图。'", "'已进入示例模式，可以随便点按钮体验（不影响你的笔记）。':'已回到你的笔记。'")
    s = rep(s, "notify('已重置演示工作台初始数据。')", "notify('示例已重置。')")
    s = rep(s, "notify('已开启演示工作台。')", "notify('已进入示例模式。')")

    # 步骤全部有资料支持时，不再提示「标暂无资料支持的步骤先确认」
    s = rep(s, "${complete?'依次操作，再核对完成结果。':", "${complete||steps.every(step=>step.status==='supported')?(steps.length>1?'依次操作，再核对完成结果。':'照这一步操作，再核对完成结果。'):")

    # 导出 Markdown 用同一套状态词
    s = rep(s, "      if(check.status==='supported')return '资料支持';\n      if(check.status==='adjust')return check.type==='knowledge'?'存在反证':'当前条件需调整';\n      if(check.status==='unchecked')return '本轮未核查';\n      return '证据不足／待核';",
        "      if(check.status==='supported')return '有资料支持';\n      if(check.status==='adjust')return '与资料不符';\n      if(check.status==='unchecked')return '本轮未核查';\n      return '暂无资料支持';")

    # 使用教程跟上新的主线和用词
    s = rep(s, '首页点“选择收藏夹开始学习”，选择已有收藏夹或新建一个。夹内已保存的文章和单条回答会一起列出；也可粘贴正文或链接后点击“读取正文”。支持批量链接。读不到的网页可手动补正文；核对正文范围后勾选确认。',
        '首页点“整理一篇收藏”，粘贴正文；也可以填原文链接后点“读取正文”，或批量添加链接。已经有收藏夹的，在“我的整理”里点“按收藏夹整理”。自己粘贴的正文可以直接整理；自动读取只拿到部分内容时，核对范围后勾选确认。')
    s = rep(s, '结果按具体问题分卡。点开卡片先读答案或已核对的操作，在卡内可追问这个问题。',
        '结果按具体问题分卡。卡片顶部先用一句话说明核查结果，接着是答案和步骤，在卡内可追问这个问题。每个说法标为「有资料支持」「与资料不符」「暂无资料支持」或「本轮未核查」。')
    s = rep(s, '资料支持不代表实际运行通过，旧文章也不会仅因年份被判错。', '「有资料支持」不代表实际运行通过，旧文章也不会仅因年份被判错。')
    s = rep(s, '引文必须逐字对应检索到的资料才会标为「资料支持」', '引文必须逐字对应检索到的资料才会标为「有资料支持」')
    s = rep(s, '<strong>证据不足：</strong>补充条件或查找来源', '<strong>暂无资料支持：</strong>补充条件或查找来源')
    s = replace_between(s, '所有笔记里的问题卡会自动汇总为三层：', '记录实战检验从假设（L4-H）推进到已验证模型（L4-V）。',
        '所有笔记里的问题卡会自动汇总为三层：<strong>单篇线索</strong>默认收起；<strong>草稿</strong>标出还缺哪一项（如适用条件、反例或经核查的要点）；内容齐了就进入<strong>“只差一步”</strong>，花 20 秒并排确认两处来源不是互相转载，即可升为<strong>可靠结论（最多精选 30 张）</strong>。纯软件盘点或学科目录自动收进抽屉，不充数。攒够 3 张不同问题的可靠结论后，可以按“如果 A，那么 B，因为 C”总结<strong>经验规律</strong>，并记录实战检验。专业编码（L1–L4、E0–E4）和实验台账在结论库右上角的「评测工具」里。')

    # 结果页更好读：答案标题用方案自己的标题，核查卡片不重复原句，结论库条变轻，页头不再有抢眼的主按钮
    s = replace_fn(s, 'checkView', CHECK_VIEW)
    s = replace_fn(s, 'lessonParagraph', LESSON_PARAGRAPH)
    s = rep(s, '<aside class="zg-lesson-answer" id="solution-${safe(s.id)}"><h3>按原文回答</h3>', '<aside class="zg-lesson-answer" id="solution-${safe(s.id)}"><h3>${safe(adviceTitle(note,s,\'答案\'))}</h3>')
    s = rep(s, '<aside class="zg-topic-advice" id="solution-${safe(s.id)}"><h3>核查支持的部分</h3>', '<aside class="zg-topic-advice" id="solution-${safe(s.id)}"><h3>${safe(adviceTitle(note,s,\'有资料支持的部分\'))}</h3>')
    s = rep(s, "<h3>${steps.length||practice?'操作路径与适用条件':'核查后的答案'}</h3>", "<h3>${safe(adviceTitle(note,s,steps.length||practice?'操作步骤':'答案'))}</h3>")
    s = rep(s, '<h3>收藏原文摘录</h3>', '<h3>收藏里的原句</h3>')
    s = rep(s, '<div class="zg-card-maturity"><div class="zg-card-maturity-info"><div class="zg-node-pills"><span class="zg-pill ${pillClass(meta)}">',
        '<div class="zg-card-maturity"><div class="zg-card-maturity-info"><div class="zg-node-pills"><span class="zg-strip-label">结论库</span><span class="zg-pill ${pillClass(meta)}">')
    s = rep(s, "?button('20秒确认来源没互抄','node-check-open',`data-node-key=\"${safe(key)}\" data-demo=\"${isDemoRoute?'1':''}\"`,'primary')",
        "?button('确认来源没互抄（20 秒）','node-check-open',`data-node-key=\"${safe(key)}\" data-demo=\"${isDemoRoute?'1':''}\"`,'secondary')")
    s = rep(s, "button('添加材料／重新整理','edit',dataId(note.id),'primary')", "button('补充材料／重新整理','edit',dataId(note.id),'secondary')")
    s = rep(s, "button('继续核查 '+waiting.length+' 项','continue-checks','','secondary')", "button('继续核查 '+waiting.length+' 项','continue-checks','','primary')")
    s = rep(s, '<header class="zg-reader-heading"><p class="zg-kicker">${safe(note.folder)}</p>', '<header class="zg-reader-heading">${note.folder&&note.folder!==note.title?`<p class="zg-kicker">${safe(note.folder)}</p>`:\'\'}')

    # 讲解类问题的答案块：标题叫「要点」，不提「操作 / 实测」
    s = rep(s, "<h3>${safe(adviceTitle(note,s,steps.length||practice?'操作步骤':'答案'))}</h3>", "<h3>${safe(adviceTitle(note,s,steps.length||practice?(topic?.expectedFormat==='explanation'?'要点':'操作步骤'):'答案'))}</h3>")
    s = rep(s, "${complete||steps.every(step=>step.status==='supported')?", "${topic?.expectedFormat==='explanation'?(steps.every(step=>step.status==='supported')?'按顺序读下面几点。':'按原文顺序列出要点。标「暂无资料支持」的要点先当作参考。'):complete||steps.every(step=>step.status==='supported')?")
    s = rep(s, "steps.map(step=>currentStep(note,step,registry,conditions))", "steps.map(step=>currentStep(note,step,registry,conditions,topic?.expectedFormat==='explanation'))")
    s = rep(s, "${steps.some(step=>solutionHasExecution(note,step))?'实测记录只对应标明的代码和输入。':'本流程尚未实测。'}", "${steps.some(step=>solutionHasExecution(note,step))?'实测记录只对应标明的代码和输入。':topic?.expectedFormat==='explanation'?'':'本流程尚未实测。'}")

    # 问题名去掉「 - 知乎」这类网页标题后缀
    s = rep(s, "  function questionLabel(topic){\n    return text(topic?.question).trim() || text(topic?.title).trim() || '待整理的问题';\n  }",
        "  function questionLabel(topic){\n    const label = text(topic?.question).trim() || text(topic?.title).trim();\n    return label ? (label.replace(/\\s*[-–—_|｜]\\s*(?:知乎专栏|知乎日报|知乎)\\s*(?=[？?]?$)/u, '').trim() || label) : '待整理的问题';\n  }")

    # 浏览器标签页标题不再带内部版本号
    s = rep(s, '<title>知更 · 刘看山收藏助手（v46 · 知乎开放平台接入版）</title>', '<title>知更 · 刘看山收藏助手</title>')

    # 连接服务器更耐心：免费云主机休眠后要十几秒才醒、手机网络也可能慢，原来 4 秒没回应就整页改成离线演示模式。
    # 现在先显示「正在连接服务器…」，分几次、逐次放宽等待；只有确认没有知更服务器才改用离线模式；之后回到页面或网络恢复会再连一次。
    s = replace_between(s, "  let mode = 'offline', serverStatus = null, probePromise = null;\n", "      return mode;\n    })();\n    return probePromise;\n  }\n", PROBE)
    s = rep(s, "      mode, online, status: s,", "      mode, online, connecting: !online && connecting, status: s,")
    s = rep(s, "      label: !online ? '离线演示模式' :", "      label: !online ? (connecting ? '正在连接服务器…' : '离线演示模式') :")
    s = rep(s, "  root.ZhigengTransport = { call, probe, status, refreshStatus, info, followupNotice, OFFLINE_REVISION };",
        "  if (canReachServer()) probe();\n  root.ZhigengTransport = { call, probe, reconnect, status, refreshStatus, info, followupNotice, OFFLINE_REVISION };")
    s = rep(s, "class=\"zg-status-chip ${i.online&&i.modelReady?'online':''}\"", "class=\"zg-status-chip ${i.online&&i.modelReady?'online':i.connecting?'pending':''}\"")
    s = rep(s, "api('/api/status').then(status=>{statusInfo=status;", "api('/api/status').then(status=>{transportBooted=true;statusInfo=status;")
    s = rep(s, "  window.addEventListener('beforeunload',e=>{persistDraft();if(job){e.preventDefault();e.returnValue='';}});\n  render();\n",
        "  window.addEventListener('beforeunload',e=>{persistDraft();if(job){e.preventDefault();e.returnValue='';}});\n"
        "  let transportBooted=false;\n"
        "  window.addEventListener('zhigeng:transport',()=>{if(!transportBooted)return;const chips=()=>document.querySelectorAll('.zg-status-chip').forEach(el=>{el.outerHTML=statusChip();});chips();api('/api/status').then(status=>{statusInfo=status;const typing=document.activeElement?.matches?.('input,textarea,select');if(!job&&!modal.open&&!typing)render();else chips();}).catch(()=>{});});\n"
        "  render();\n")

    # 样式
    s = rep(s, '</head>', CSS + '</head>')
    return s


if __name__ == '__main__':
    import sys
    src = sys.argv[1]
    out = apply(open(src, encoding='utf-8').read())
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w', encoding='utf-8').write(out)
    print('ok', len(out))
