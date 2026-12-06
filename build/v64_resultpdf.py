"""v64：结果页按「样板 J · 风险提示与更正分栏」（PDF 版）重排。

顺序：标题区 → 一行状态提示（✕/✓/! 圆标，写明更正几处、风险几条，可点跳转）
→ 答案步骤（编号、粗体步骤名、衬线正文、「条件 / 完成时自查看到」、✓ 本步有资料支持 / ? 本步暂无资料支持 + 依据编号）
→ 风险提示（黄色卡片：标签 + 说法 + 为什么有风险；「查看思考过程」展开：收藏里的说法 / 我们的归纳 / 查到的资料怎么说 / 为什么不下结论；
   「继续核查这一条」）
→ 核对后需要更正（收藏里的写法划掉、核对后应该是；依据编号 · 原文出处；「写评论提醒作者」；「查看核查细节」里保留原来的采纳、重新核查、实测等操作）
→ 已核实的原文要点、引用的收藏、知识节点（收起或放低）
→ 还有疑问？追问这份整理（灰底面板、推荐问题、发送追问）。
去掉 build_html.py 里 import v64_resultpdf 那两行即可撤回（回到 v60 的结果页）。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v64 anchor {n} != {count}: {old[:90]!r}")
    return s.replace(old, new)


def swap_block(s, start_marker, end_marker, new):
    i = s.find(start_marker)
    j = s.find(end_marker, i)
    if i < 0 or j < 0 or s.count(start_marker) != 1:
        sys.exit(f"v64 block anchor: {start_marker[:60]!r}")
    return s[:i] + new + s[j:]


JFUNCS = r'''  // v64：样板 J（PDF 版）——风险提示卡、核对后需要更正卡、思考过程开合
  function jClip(v,n){const t=C.text(v).replace(/\s+/g,' ').trim();return t.length>n?t.slice(0,n)+'…':t;}
  function jRiskTag(c){
    if(c.reviewable===false)return {label:statusLabel(c),cls:'subj'};
    if(c.status==='unchecked')return {label:'还没核查',cls:'skip'};
    if(C.arr(c.missingConditions).length||c.applicability==='needs_context')return {label:'因人而异',cls:''};
    if(C.arr(c.evidence).length)return {label:'资料不足',cls:''};
    return {label:'查不到资料',cls:''};
  }
  function jRiskWhy(c){
    if(c.reviewable===false)return '这是作者的观点或个人经验，不做真假判断；参考时留意它适用的场景。';
    if(c.status==='unchecked')return '这一轮还没轮到它，点「继续核查这一条」可以接着查。';
    return c.reason?jClip(c.reason,96):'查到的资料没有讲到这一点，用之前自己确认一下。';
  }
  function jWhyFull(c){
    if(c.reviewable===false)return '作者的观点和个人经验只标明归属，不判断对错；不同的人、不同的场景，结论可能不一样。';
    if(c.status==='unchecked')return '这一轮核查的数量有限，这条还没有查。查之前先把它当成线索。';
    return C.text(c.reason).trim()||'查到的资料没有直接讲到这一点，所以不替你下结论。';
  }
  function jToggle(closed,opened,id){return `<button type="button" class="zg-j-link zg-j-toggle" data-zg="j-think" aria-expanded="false" aria-controls="${safe(id)}" data-open="${safe(opened)}" data-closed="${safe(closed)}"><span>${safe(closed)}</span><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 5.5l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>`;}
  function jRefBtn(r){return r?button('['+r.number+']','source',`data-number="${r.number}"`,'citation'):'';}
  function jOriginRef(c,registry){
    const q=C.text(c.quote).trim();if(!q)return '';
    const exact=registry.find(e=>e.kind==='original'&&e.materialId===c.materialId&&e.quote===q);
    return jRefBtn(exact||registry.find(e=>e.kind==='original'&&e.materialId===c.materialId&&e.quote&&(e.quote.includes(q)||q.includes(e.quote))));
  }
  function jEvidenceRefs(list,registry){
    return C.arr(list).map(r=>registry.find(e=>e.kind==='evidence'&&e.url===r.url&&e.quote===r.quote)).filter(Boolean).filter((r,i,a)=>a.findIndex(x=>x.number===r.number)===i).sort((x,y)=>x.number-y.number).map(jRefBtn).join('');
  }
  function jEvidenceList(list,registry){
    return C.arr(list).filter(e=>e&&e.url).filter((e,i,a)=>a.findIndex(x=>x.url===e.url&&x.quote===e.quote)===i).map(e=>{const r=registry.find(x=>x.kind==='evidence'&&x.url===e.url&&x.quote===e.quote);return `<li>${jRefBtn(r)}<span>${link(e.title||e.url,e.url)||safe(e.title)}${e.quote?`：「${safe(e.quote)}」`:''}</span></li>`;}).join('');
  }
  function jCheckActs(note,c,preview){
    if(preview||note.demo)return '';
    return `<p class="zg-j-think-acts">${button('查找补充依据','search-evidence',dataId(c.id),'text')}${c.type==='tutorial'&&c.reviewable!==false?button('测试这段代码','execute',dataId(c.id),'text')+button('记录我的实测','manual-test',dataId(c.id),'text'):''}${button('反馈问题','feedback',dataId(c.id),'text')}</p>`;
  }
  function jRecheck(note,c,preview){return !preview&&!note.demo&&c&&c.reviewable!==false?`<button type="button" class="zg-j-link" data-zg="recheck" ${dataId(c.id)}>继续核查这一条</button>`:'';}
  function jRiskCard(note,c,registry,preview,para=null){
    const tag=jRiskTag(c),id='jt-'+c.id,quote=C.text(c.quote).trim();
    const own=C.text(c.claim).trim(),claim=para&&(!own||own===quote)?para.text:own;
    const origin=jOriginRef(c,registry),ev=jEvidenceList(c.evidence,registry);
    return `<div class="zg-j-risk" id="check-${safe(c.id)}"><div class="zg-j-risk-top"><span class="zg-j-tag ${tag.cls}">${safe(tag.label)}</span><div class="zg-j-risk-text"><h4 class="zg-j-claim">${safe(jClip(own||claim||quote,64))}</h4><p class="zg-j-why">${safe(jRiskWhy(c))}</p><div class="zg-j-acts">${jToggle('查看思考过程','收起思考过程',id)}${jRecheck(note,c,preview)}</div></div></div><div class="zg-j-think" id="${safe(id)}" hidden>${quote?`<div><h5>收藏里的说法</h5><p class="zg-j-quote">${safe(quote)}</p>${origin?`<p class="zg-j-src">原文出处 ${origin}</p>`:''}</div>`:''}${claim&&claim!==quote?`<div><h5>我们的归纳</h5><p>${safe(claim)}</p></div>`:''}<div><h5>查到的资料怎么说</h5>${ev?`<ul>${ev}</ul>`:`<p>${c.reviewable===false?'作者观点不做资料核查。':c.status==='unchecked'?'这一条还没有开始查。':'这一轮没有找到能引用的资料原文。'}</p>`}</div><div><h5>为什么不下结论</h5><p>${safe(jWhyFull(c))}</p>${para?.reason&&para.reason!==C.text(c.reason).trim()?`<p>${safe(para.reason)}</p>`:''}</div>${jCheckActs(note,c,preview)}</div></div>`;
  }
  function jParaRisk(note,r,registry,preview){
    const id='jt-p-'+r.p.id,reason=C.text(r.p.grounding?.reason).trim();
    const quotes=originalLines(r.p.citations,note,r.issues);
    const okRows=r.okChecks.map(c=>`<details class="zg-inline-review"><summary><span class="zg-badge ${statusTone(c)}">${safe(statusLabel(c))}</span>${safe(c.claim||c.quote)}</summary>${checkView(note,c,preview,true)}</details>`).join('');
    const target=r.related.find(c=>c.status!=='supported'&&c.reviewable!==false);
    return `<div class="zg-j-risk" id="paragraph-${safe(r.p.id)}"><div class="zg-j-risk-top"><span class="zg-j-tag">暂无依据</span><div class="zg-j-risk-text"><h4 class="zg-j-claim">${safe(jClip(r.text,64))}</h4><p class="zg-j-why">${safe(reason?jClip(reason,96):'本轮查到的资料不足以确认这段归纳，先当线索看。')}</p><div class="zg-j-acts">${jToggle('查看思考过程','收起思考过程',id)}${jRecheck(note,target,preview)}</div></div></div><div class="zg-j-think" id="${safe(id)}" hidden><div><h5>收藏里的说法</h5>${quotes||'<p>这段归纳没有可以逐字定位的原句。</p>'}${r.citations?`<p class="zg-j-src">原文出处 ${r.citations}</p>`:''}</div><div><h5>我们的归纳</h5><p>${safe(r.text)}</p></div><div><h5>为什么不下结论</h5><p>${safe(reason||'资料只覆盖了这段话的一部分，或者没有讲到，所以不替你下结论。')}</p></div>${okRows?`<div><h5>这段里有资料支持的说法</h5>${okRows}</div>`:''}</div></div>`;
  }
  function jFixCard(note,c,registry,preview,label){
    const id='jd-'+c.id,alt=C.text(c.alternative).trim(),reason=C.text(c.reason).trim();
    const refs=jEvidenceRefs([...C.arr(c.evidence),...C.arr(c.alternativeEvidence)],registry),origin=jOriginRef(c,registry);
    const remind=!preview&&checkedOriginal(c,false)&&backflowChecks(note,c.materialId).some(x=>x.id===c.id);
    return `<div class="zg-j-fix" id="check-${safe(c.id)}"><p class="zg-j-fix-t">${safe(label||'需要更正的说法')}</p><div><span class="zg-j-lab">收藏里的写法</span><p class="zg-j-old">${safe(c.quote||c.claim)}</p></div><div><span class="zg-j-lab">${alt?'核对后应该是':'资料怎么说'}</span><p class="zg-j-new">${safe(alt||reason||'资料和这句对不上，具体见核查细节。')}</p>${alt&&reason?`<p class="zg-j-fix-why">${safe(reason)}</p>`:''}${c.condition?`<p class="zg-j-fix-why"><strong>适用条件</strong>　${safe(c.condition)}</p>`:''}</div><div class="zg-j-fix-foot"><span class="zg-j-refs">${refs?`依据 ${refs}`:''}${refs&&origin?'<span class="zg-j-dot">·</span>':''}${origin?`原文出处 ${origin}`:''}</span><span class="zg-j-fix-acts">${jToggle('查看核查细节','收起核查细节',id)}${remind?`<button type="button" class="zg-j-btn" data-zg="author-note" ${dataId(c.id)}>写评论提醒作者</button>`:''}</span></div><div class="zg-j-detail" id="${safe(id)}" hidden>${checkView(note,c,preview,true)}</div></div>`;
  }
  function jParts(t,note,registry,checks,rendered,preview,historical,index=0){
    const fixes=[],risks=[],secs=[];let paraCount=0,proseCount=0;
    C.arr(t.sections).forEach(section=>{
      const items=[];
      C.arr(section.paragraphs).forEach(p=>{
        paraCount++;
        const related=C.relatedChecks(p,checks),unseen=related.filter(c=>!rendered.has(c.id));unseen.forEach(c=>rendered.add(c.id));
        const supported=p.grounding?.status==='supported';
        const text=displayParagraph(p.text,note.materials);
        const citations=originalRefs(p.citations,registry);
        const issues=related.filter(c=>checkedOriginal(c,historical));
        const okChecks=[];
        const mineRisks=[];
        unseen.forEach(c=>{
          if(!historical&&c.status==='adjust'&&c.reviewable!==false)fixes.push({c,label:section.heading});
          else if(c.status==='supported'&&c.reviewable!==false)okChecks.push(c);
          else{const r={kind:'check',c};risks.push(r);mineRisks.push(r);}
        });
        if(supported){
          proseCount++;
          const rows=okChecks.map(c=>`<details class="zg-inline-review"><summary><span class="zg-badge ${statusTone(c)}">${safe(statusLabel(c))}</span>${safe(c.claim||c.quote)}</summary>${checkView(note,c,preview,true)}</details>`).join('');
          items.push(`<div class="zg-lesson-paragraph">${issues.length?'<p class="zg-issue-caption">这段收藏有一处需要更正，见「核对后需要更正」</p>':''}<p class="zg-lesson-prose" id="paragraph-${safe(p.id)}">${markOriginal(text,issues)}</p>${citations?`<div class="zg-citations">原文出处 ${citations}</div>`:''}${okChecks.length>1?`<details class="zg-review-group"><summary>本段核查了 ${okChecks.length} 处说法，都有资料支持</summary>${rows}</details>`:rows}</div>`);
        }else if(mineRisks.length){
          mineRisks[0].para={text,reason:C.text(p.grounding?.reason).trim()};
        }else{
          risks.push({kind:'para',p,text,citations,issues,okChecks,related});
        }
      });
      if(items.length)secs.push(`<section class="zg-section"><h3>${safe(section.heading)}</h3>${items.join('')}</section>`);
    });
    const rank=r=>r.kind==='para'?1:r.c.reviewable===false?2:r.c.status==='unchecked'?3:0;
    const sorted=risks.map((r,i)=>({r,i})).sort((a,b)=>rank(a.r)-rank(b.r)||a.i-b.i).map(x=>x.r);
    const card=r=>r.kind==='para'?jParaRisk(note,r,registry,preview):jRiskCard(note,r.c,registry,preview,r.para);
    const shown=sorted.slice(0,4).map(card).join(''),rest=sorted.slice(4).map(card).join('');
    const warn='<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M11 3.5l8.5 15h-17z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M11 9v4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="11" cy="16" r="1.1" fill="currentColor"/></svg>';
    const tick='<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><circle cx="11" cy="11" r="8.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M7.5 11.2l2.4 2.4 4.6-4.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const riskHtml=risks.length?`<section class="zg-j-sec zg-j-risks" id="risk-${index}" aria-labelledby="risk-h-${index}"><h3 class="zg-j-h" id="risk-h-${index}">${warn}风险提示：有争议或主观性的内容<span class="zg-j-count">${risks.length} 条</span></h3><p class="zg-j-lead">这些说法查不到一致的资料，或者本身因人、因场景而异。我们不替你下结论，只把风险说清楚；用之前请结合自己的情况判断。</p>${shown}${rest?`<details class="zg-j-more"><summary>再看 ${sorted.length-4} 条</summary>${rest}</details>`:''}</section>`:'';
    const fixHtml=fixes.length?`<section class="zg-j-sec zg-j-fixes" id="fix-${index}" aria-labelledby="fix-h-${index}"><h3 class="zg-j-h" id="fix-h-${index}">${tick}核对后需要更正<span class="zg-j-count bad">${fixes.length} 处</span></h3><p class="zg-j-lead">收藏里的这些说法和资料对不上，下面是按资料校准后的写法。可以写条评论提醒作者更新。</p>${fixes.map(f=>jFixCard(note,f.c,registry,preview,f.label)).join('')}</section>`:'';
    return {paraCount,proseCount,prose:secs.join(''),fixes:fixHtml,risks:riskHtml,fixCount:fixes.length,riskCount:risks.length};
  }
  function jBanner(v,J,index){
    const icon={bad:'✕',ok:'✓',warn:'!',skip:'·'}[v.tone]||'·';
    let body;
    if(v.tone==='bad'&&J.fixCount)body=`${J.fixCount} 处说法和资料对不上，<a href="#fix-${index}" data-zg-scroll="fix-${index}">看下方「核对后需要更正」</a>。`;
    else body=safe(J.riskCount?C.text(v.body).replace(/；另有 \d+ 处说法还没有核实/,''):v.body);
    const extra=J.riskCount?`另有 ${J.riskCount} 条说法有争议、因人而异或暂无资料支持，放在<a href="#risk-${index}" data-zg-scroll="risk-${index}">「风险提示」</a>里。`:'';
    return `<p class="zg-card-verdict zg-j-banner ${v.tone}"><span class="zg-j-ico" aria-hidden="true">${icon}</span><span><strong>${safe(v.head)}</strong>：${body}${extra}</span></p>`;
  }
'''

STEP = r'''  function currentStep(note,step,registry,conditions,explain=false){
    const supported=step.status==='supported';
    const references=solutionReferences(step,registry);
    const clean=value=>String(value||'').replace(/[\s；;，,。]/g,'');
    const cond=step.condition&&!conditions.some(c=>clean(c).includes(clean(step.condition)))?step.condition:'';
    const meta=[cond?`<strong>条件</strong>　${safe(cond)}`:'',step.expectedResult?`<strong>${explain?'读完应明白':'完成时自查看到'}</strong>　${safe(step.expectedResult)}`:''].filter(Boolean).join('<br>');
    const excerpts=supported?[]:C.auditedStepExcerpts(step),reason=supported?'':C.text(step.bindingCoverage?.reason);
    const label=supported?(explain?'有资料支持':'本步有资料支持'):excerpts.length?'? 部分有资料支持':(explain?'? 暂无资料支持':'? 本步暂无资料支持');
    const whyId='jw-'+step.id;
    const why=excerpts.length||reason?`${jToggle(excerpts.length?'查看资料里能确认的部分':'为什么暂无资料支持','收起',whyId)}<div class="zg-j-think" id="${safe(whyId)}" hidden>${excerpts.map(e=>`<figure class="zg-original-line"><blockquote>${safe(e.quote)}</blockquote><figcaption>${link(e.title,e.url)}</figcaption></figure>`).join('')}${reason?`<p>${safe(reason)}</p>`:''}</div>`:'';
    return `<li id="solution-step-${safe(step.id)}" class="zg-j-step${supported?'':' zg-step-unsupported'}"><h4>${safe(step.title||'操作步骤')}</h4><p class="zg-step-instruction">${safe(displayParagraph(step.instruction,note.materials))}</p>${meta?`<p class="zg-j-meta">${meta}</p>`:''}<p class="zg-j-meta zg-solution-meta"><span class="${supported?'zg-solution-supported':'zg-j-none'}">${label}</span>${references}</p>${supported&&solutionHasExecution(note,step)?`<p class="zg-step-execution">${safe(solutionExecution(note,step,false))}</p>`:''}${why}</li>`;
  }
'''

FOLLOW_OLD = """box.innerHTML=`<div class="zg-follow-heading"><h2>追问收藏</h2>${options.length>1?`<label>选择问题 <select data-follow-topics>${options.map(o=>`<option value="${o.i}">${esc(C.questionLabel(o.topic))}</option>`).join('')}</select></label>`:`<span>${esc(C.questionLabel(options[0].topic))}</span>`}</div><div data-follow-thread></div><form><label for="zg-follow-question">你还想弄懂什么？</label><textarea id="zg-follow-question" rows="2" maxlength="800" required placeholder="例如：为什么要这样做？第一步具体怎么操作？"></textarea><div class="zg-follow-compose"><small>${esc(root.ZhigengTransport?.followupNotice?.()||'对话仅保存在此浏览器。')}</small><button class="zg-btn primary" type="submit">发送追问</button></div><p data-follow-status role="status" aria-live="polite"></p></form>`;"""

FOLLOW_NEW = """box.innerHTML=`<div class="zg-follow-heading"><h2>还有疑问？追问这份整理</h2>${options.length>1?`<label>选择问题 <select data-follow-topics>${options.map(o=>`<option value="${o.i}">${esc(C.questionLabel(o.topic))}</option>`).join('')}</select></label>`:''}</div><div class="zg-follow-panel"><div data-follow-thread></div><form><label for="zg-follow-question">回答只根据这 ${C.arr(note.materials).length} 篇收藏和已查到的资料。</label><textarea id="zg-follow-question" rows="3" maxlength="800" required placeholder="比如：为什么要这样做？第一步具体怎么操作？"></textarea><div class="zg-follow-compose"><span class="zg-follow-chips" data-follow-chips></span><button class="zg-btn primary" type="submit">发送追问</button></div><small>${esc(root.ZhigengTransport?.followupNotice?.()||'对话仅保存在此浏览器。')}</small><p data-follow-status role="status" aria-live="polite"></p></form></div>`;"""

CHIPS = r"""      const chipsBox=box.querySelector('[data-follow-chips]');
      function followChips(topic){
        const clip=(v,n)=>{const t=String(v||'').replace(/[\s，。；、！？,.;!?]+$/,'').replace(/\s+/g,' ').trim();return t.length>n?t.slice(0,n)+'…':t;};
        const mats=new Set(C.arr(topic.items).map(r=>r.materialId));
        const mine=C.arr(note.live?.checks).filter(c=>mats.has(c.materialId)&&c.reviewable!==false);
        const out=[];
        const bad=mine.find(c=>c.status==='adjust');if(bad)out.push('为什么「'+clip(bad.claim||bad.quote,12)+'」不对？');
        const open=mine.find(c=>c.status==='unverified');if(open)out.push('「'+clip(open.claim||open.quote,12)+'」什么时候成立？');
        const sol=C.arr(note.live?.solutions).find(s=>s.topicId===topic.id&&C.arr(s.steps).length);
        out.push(sol?'第 1 步没看到预期结果怎么办？':'这份整理最需要注意哪一点？');
        return [...new Set(out)].slice(0,3);
      }
      function paintChips(){
        if(!chipsBox)return;
        const list=followChips(row.topic);
        chipsBox.innerHTML=list.map(t=>`<button type="button" class="zg-follow-chip" data-follow-chip="${esc(t)}">${esc(t)}</button>`).join('');
        if(list[0])field.placeholder='比如：'+list[0];
      }
      chipsBox?.addEventListener('click',e=>{const b=e.target.closest('[data-follow-chip]');if(!b)return;field.value=b.dataset.followChip;drafts.set(token(),field.value);field.focus();});
"""

CSS = r'''
<style id="zg-v64">
/* === v64：结果页照样板 J（PDF 版），数值取自样板，颜色沿用现有变量 === */
.zg-reader{box-shadow:0 1px 2px rgba(16,24,40,.06),0 8px 24px rgba(16,24,40,.06)}
.zg-reader .zg-reader-top{font-size:14px}
.zg-reader .zg-reader-top .zg-btn.text,.zg-reader .zg-back{min-height:32px;padding:0;font-size:14px;color:var(--zg-blue);background:none;border:0}
.zg-reader .zg-reader-top .zg-actions{gap:16px}
.zg-reader .zg-reader-heading{padding:14px 0 18px;margin-bottom:0;border-bottom:0}
.zg-reader .zg-reader-heading .zg-kicker{margin:0;font-size:13px;color:var(--zg-muted);letter-spacing:0;text-transform:none}
.zg-reader .zg-reader-heading h1{font-family:var(--zg-serif);font-size:28px;line-height:1.4;margin:10px 0 10px;color:var(--zg-ink)}
.zg-reader .zg-reader-heading>p:not(.zg-kicker){margin:0;font-size:13px;color:var(--zg-muted)}
.zg-reader .zg-reader-heading .zg-actions{margin-top:14px;gap:10px;align-items:center}
.zg-reader .zg-reader-heading .zg-btn{min-height:40px;padding:0 14px;border-radius:8px;font-size:14px}
.zg-reader .zg-reader-heading .zg-btn.secondary{background:#fff;border:1px solid #DCE2EA;color:var(--zg-ink)}
.zg-reader .zg-reader-heading .zg-btn.secondary:hover{background:#F6F8FA}
.zg-reader .zg-reader-heading .zg-btn.text{padding:0 4px;background:none;border:0;color:var(--zg-blue)}
.zg-reader .zg-reader-heading .zg-btn.text:hover{text-decoration:underline;text-underline-offset:3px}
.zg-reader .zg-reader-heading .zg-btn.primary{background:var(--zg-blue);border-color:var(--zg-blue);color:#fff}
/* 一行状态提示 */
.zg-reader .zg-card-body .zg-topic-heading{display:block;margin:0 0 22px;padding:0;border:0}
.zg-reader .zg-topic-heading .zg-follow-jump{display:none}
.zg-j-banner{display:flex!important;align-items:baseline;gap:10px;margin:0!important;padding:12px 0!important;border:0!important;border-top:1px solid var(--zg-line)!important;border-bottom:1px solid var(--zg-line)!important;background:none!important;font-size:15px;line-height:1.7;color:var(--zg-text)}
.zg-j-banner{flex-wrap:nowrap!important}
.zg-j-banner>span:last-child{display:block!important;flex:1;min-width:0}
.zg-reader .zg-solution-condition strong{margin:0!important}
.zg-j-banner strong{display:inline!important;margin:0!important;font-size:15px}
.zg-j-banner strong::before{content:none!important;display:none!important}
.zg-reader .zg-reader-heading h1{text-wrap:pretty}
.zg-reader .zg-topic-advice>.zg-solution-condition,.zg-reader .zg-topic-advice>.zg-solution-condition+.zg-muted{display:inline}
.zg-reader .zg-topic-advice>.zg-solution-condition+.zg-muted::before{content:""}
.zg-reader .zg-topic-advice>.zg-solution-condition+.zg-muted+.zg-solution-steps{margin-top:14px}
.zg-j-ico{flex:none;width:20px;height:20px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;transform:translateY(3px);background:#EEF1F5;color:var(--zg-muted)}
.zg-j-banner.bad .zg-j-ico{background:var(--zg-danger-bg);color:var(--zg-danger)}.zg-j-banner.bad strong{color:var(--zg-danger)}
.zg-j-banner.ok .zg-j-ico{background:var(--zg-green-bg);color:var(--zg-green)}.zg-j-banner.ok strong{color:var(--zg-green)}
.zg-j-banner.warn .zg-j-ico{background:var(--zg-warning-bg);color:var(--zg-warning)}.zg-j-banner.warn strong{color:var(--zg-warning)}
.zg-j-banner a{color:var(--zg-blue)}
.zg-question-card:not(.solo)>.zg-card-body .zg-j-banner{border-top:0!important;padding-top:4px!important}
/* 答案与步骤 */
.zg-reader .zg-topic-advice,.zg-reader .zg-lesson-answer{margin:0 0 6px;padding:0;background:none;border:0;border-radius:0}
.zg-reader .zg-card-body>.zg-topic-advice:first-of-type,.zg-reader .zg-card-body>.zg-lesson-answer:first-of-type{padding-top:0;border-top:0}
.zg-reader .zg-topic-advice+.zg-topic-advice{margin-top:22px;padding-top:22px;border-top:1px solid var(--zg-line)}
.zg-reader .zg-topic-advice>h3,.zg-reader .zg-lesson-answer>h3{font-family:var(--zg-serif);font-size:21px;line-height:1.5;margin:0 0 6px;color:var(--zg-ink)}
.zg-reader .zg-topic-advice>.zg-muted,.zg-reader .zg-solution-condition{margin:0 0 2px;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-reader .zg-solution-condition strong{color:var(--zg-text);font-weight:600}
.zg-reader .zg-solution-answer{margin:8px 0 0;font-family:var(--zg-serif);font-size:16px;line-height:1.8;color:var(--zg-ink)}
.zg-reader .zg-solution-steps{list-style:none;margin:8px 0 0;padding:0;counter-reset:zgj}
.zg-reader .zg-solution-steps>li{position:relative;padding:18px 0 18px 38px;border-top:1px solid #E4E8EE;counter-increment:zgj;background:none;border-radius:0;box-shadow:none}
.zg-reader .zg-solution-steps>li:last-child{padding-bottom:18px}
.zg-reader .zg-solution-steps>li:before{content:counter(zgj);position:absolute;left:0;top:18px;width:22px;height:auto;background:none;border:0;border-radius:0;font:700 22px/1.3 var(--zg-serif);color:var(--zg-blue);text-align:left}
.zg-reader .zg-solution-steps h4{margin:0;font-size:16px;font-weight:600;line-height:1.6;color:var(--zg-ink)}
.zg-reader .zg-step-instruction{margin:6px 0 0;font-family:var(--zg-serif);font-size:16px;line-height:1.8;color:var(--zg-ink)}
.zg-j-meta{margin:8px 0 0;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-j-meta strong{color:var(--zg-text);font-weight:600}
.zg-reader .zg-solution-meta{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;margin:8px 0 0;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-reader .zg-solution-supported{color:var(--zg-green);font-weight:400;background:none;padding:0}
.zg-reader .zg-j-none,.zg-reader .zg-solution-meta .zg-warning-text{color:var(--zg-warning)}
.zg-reader .zg-solution-refs{font-size:13px;color:var(--zg-muted)}
.zg-reader .zg-btn.citation{min-height:24px;padding:0 2px;font-size:13px;color:var(--zg-blue);background:none;border:0}
.zg-reader .zg-step-unsupported{background:none}
/* 分区 */
.zg-j-sec{display:flex;flex-direction:column;gap:14px;margin:30px 0 0;padding-top:28px;border-top:2px solid var(--zg-ink)}
.zg-j-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0;font-family:var(--zg-serif);font-size:21px;line-height:1.5;color:var(--zg-ink)}
.zg-j-risks .zg-j-h svg{color:#B26A00}.zg-j-fixes .zg-j-h svg{color:var(--zg-danger)}
.zg-j-count{font-family:var(--zg-sans);font-size:13px;font-weight:600;padding:2px 10px;border-radius:999px;background:#FDF1CF;color:#7A4F00;border:0}
.zg-j-count.bad{background:var(--zg-danger-bg);color:var(--zg-danger)}
.zg-j-lead{margin:0;font-size:14px;line-height:1.75;color:var(--zg-muted)}
.zg-j-link{display:inline-flex;align-items:center;gap:4px;min-height:32px;padding:0;border:0;background:none;font:inherit;font-size:14px;color:var(--zg-blue);cursor:pointer}
.zg-j-link:hover{text-decoration:underline;text-underline-offset:3px}
.zg-j-link svg{transition:transform .2s}
.zg-j-link[aria-expanded="true"] svg{transform:rotate(180deg)}
.zg-j-link:focus-visible,.zg-j-btn:focus-visible,.zg-follow-chip:focus-visible{outline:2px solid var(--zg-blue);outline-offset:2px;border-radius:4px}
/* 风险提示卡 */
.zg-j-risk{margin:0;padding:16px 18px;border-radius:10px;background:#FFFBF0;border:1px solid #F1DFAE}
.zg-j-risk-top{display:flex;align-items:flex-start;gap:12px}
.zg-j-risk-text{flex:1;min-width:0}
.zg-j-tag{flex:none;margin-top:3px;font-size:12px;font-weight:600;padding:2px 8px;border-radius:6px;background:#FDF1CF;color:#7A4F00;white-space:nowrap}
.zg-j-tag.subj{background:#fff;color:#7A4F00;box-shadow:inset 0 0 0 1px #E8CF8F}
.zg-j-tag.skip{background:#EEF1F5;color:var(--zg-muted)}
.zg-j-claim{margin:0;font-size:16px;font-weight:600;line-height:1.6;color:var(--zg-ink)}
.zg-j-why{margin:6px 0 0;font-size:15px;line-height:1.75;color:var(--zg-text)}
.zg-j-acts{display:flex;flex-wrap:wrap;gap:16px;margin-top:8px}
.zg-j-think{margin-top:12px;padding:16px 18px;border-radius:8px;background:#fff;border:1px solid #E4E8EE;display:flex;flex-direction:column;gap:12px;animation:zgJRise .2s ease-out}
.zg-j-think[hidden]{display:none}
.zg-j-think h5{margin:0;font-size:13px;font-weight:600;color:var(--zg-muted)}
.zg-j-think p,.zg-j-think ul{margin:4px 0 0;font-size:14px;line-height:1.75;color:var(--zg-text)}
.zg-j-think ul{padding-left:18px}
.zg-j-think li{margin:2px 0}
.zg-j-think li .zg-btn.citation{margin-right:6px}
.zg-j-think .zg-original-line{margin:4px 0 0}
.zg-j-quote,.zg-j-think blockquote{margin:4px 0 0;padding:10px 12px;border:0;border-radius:6px;background:#F6F8FA;font-family:var(--zg-serif);font-size:15px;line-height:1.75;color:var(--zg-muted)}
.zg-j-src{font-size:13px!important;color:var(--zg-muted)!important}
.zg-j-think-acts{display:flex;flex-wrap:wrap;gap:4px 16px;padding-top:10px;border-top:1px solid #EEF1F5}
.zg-j-think-acts .zg-btn.text{min-height:32px;padding:0;font-size:13px;color:var(--zg-blue);background:none;border:0}
.zg-j-more>summary{display:inline-flex;align-items:center;min-height:36px;cursor:pointer;font-size:14px;color:var(--zg-blue)}
.zg-j-more>.zg-j-risk{margin-top:12px}
/* 核对后需要更正卡 */
.zg-j-fix{padding:18px;border-radius:10px;border:1px solid #F0CFCA;background:#fff;display:flex;flex-direction:column;gap:10px}
.zg-j-fix-t{margin:0;font-size:16px;font-weight:600;color:var(--zg-ink)}
.zg-j-lab{font-size:12px;font-weight:600;color:var(--zg-muted)}
.zg-j-old{margin:4px 0 0;padding:10px 12px;border-radius:6px;background:#FBF3F2;font-family:var(--zg-serif);font-size:15px;line-height:1.75;color:#7A8698;text-decoration:line-through;text-decoration-color:var(--zg-danger)}
.zg-j-new{margin:4px 0 0;font-family:var(--zg-serif);font-size:16px;line-height:1.8;color:var(--zg-ink)}
.zg-j-fix-why{margin:6px 0 0;font-size:13px;line-height:1.7;color:var(--zg-muted)}
.zg-j-fix-why strong{color:var(--zg-text);font-weight:600}
.zg-j-fix-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.zg-j-refs{font-size:13px;color:var(--zg-muted)}
.zg-j-dot{margin:0 8px}
.zg-j-fix-acts{display:flex;flex-wrap:wrap;align-items:center;gap:14px}
.zg-j-btn{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 14px;border-radius:8px;border:1px solid #DCE2EA;background:#fff;font:inherit;font-size:14px;color:var(--zg-ink);cursor:pointer}
.zg-j-btn:hover{background:#F6F8FA}
.zg-j-detail[hidden]{display:none}
.zg-j-detail{animation:zgJRise .2s ease-out}
.zg-j-detail .zg-annotation{margin:0}
/* 原文要点、引用的收藏、知识节点：放低 */
.zg-reader .zg-card-extra,.zg-reader .zg-card-sources{margin:26px 0 0;padding:0;border-top:1px solid var(--zg-line)}
.zg-reader .zg-card-extra>summary,.zg-reader .zg-card-sources>summary{min-height:44px;display:flex;align-items:center;font-size:14px;color:var(--zg-text);cursor:pointer}
.zg-reader .zg-card-extra+.zg-card-sources{margin-top:0}
.zg-reader .zg-card-maturity{margin-top:10px}
.zg-reader .zg-j-cardfoot{display:flex;justify-content:flex-end;margin-top:6px}
.zg-reader .zg-j-cardfoot .zg-btn.text{min-height:32px;padding:0;font-size:13px;color:var(--zg-muted);background:none;border:0}
/* 追问 */
.zg-reader .zg-follow{margin:32px 0 0;padding:28px 0 0;background:none;border:0;border-top:2px solid var(--zg-ink);border-radius:0;box-shadow:none}
.zg-reader .zg-follow-heading{margin:0 0 14px}
.zg-reader .zg-follow-heading h2{margin:0;font-family:var(--zg-serif);font-size:21px;line-height:1.5;color:var(--zg-ink)}
.zg-follow-panel{padding:20px;border-radius:10px;background:#F6F8FA;display:flex;flex-direction:column;gap:12px}
.zg-follow-panel form{margin:0;display:flex;flex-direction:column;gap:12px}
.zg-follow-panel form>label{margin:0!important;font-size:14px!important;font-weight:400!important;color:var(--zg-text)}
.zg-follow-panel textarea{box-sizing:border-box;width:100%;min-height:84px;padding:12px 14px;border:1px solid #CBD3DD;border-radius:8px;font:inherit;font-size:15px;line-height:1.6;color:var(--zg-ink);background:#fff}
.zg-follow-panel textarea:focus{outline:2px solid var(--zg-blue);outline-offset:1px;border-color:var(--zg-blue)}
.zg-follow-panel .zg-follow-compose{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0}
.zg-follow-chips{display:flex;flex-wrap:wrap;gap:8px;flex:1;min-width:0}
.zg-follow-chip{border:1px solid #DCE2EA;background:#fff;border-radius:999px;font:inherit;font-size:13px;color:var(--zg-text);padding:0 14px;min-height:36px;cursor:pointer;text-align:left}
.zg-follow-chip:hover{border-color:var(--zg-blue);color:var(--zg-blue)}
.zg-follow-panel .zg-follow-compose .zg-btn.primary{min-height:40px;padding:0 16px;border-radius:8px;margin-left:auto}
.zg-follow-panel small{font-size:12.5px;line-height:1.6;color:var(--zg-muted)}
.zg-follow-panel [data-follow-thread]:empty{display:none}
@keyframes zgJRise{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.zg-j-think,.zg-j-detail{animation:none}.zg-j-link svg{transition:none}}
@media (max-width:720px){
  .zg-j-risk-top{flex-direction:column;gap:6px}
  .zg-j-h,.zg-reader .zg-topic-advice>h3,.zg-reader .zg-follow-heading h2{font-size:19px}
  .zg-reader .zg-solution-steps>li{padding:14px 0 14px 32px}
  .zg-reader .zg-solution-steps>li:before{top:14px;font-size:19px}
  .zg-j-fix,.zg-j-risk{padding:14px}
  .zg-follow-panel{padding:14px}
  .zg-follow-panel .zg-follow-compose .zg-btn.primary{width:100%;margin-left:0}
}
</style>
'''


def apply(s):
    # 1) v60 的分栏代码整段换成 v64
    s = swap_block(s, "  // v60：样板 J——把一张问题卡里的段落和核查项分进", "  function readingBody(note,preview=false){", JFUNCS)
    # 2) 步骤：编号 + 粗体步骤名 + 条件／完成时自查看到 + ✓／? 状态
    s = swap_block(s, "  function currentStep(note,step,registry,conditions,explain=false){", "  function practiceView(practice){", STEP)
    s = rep(s, '<div class="zg-solution-meta">回答有资料支持 ${solutionReferences(s,registry)}</div>',
            '<div class="zg-solution-meta"><span class="zg-solution-supported">回答有资料支持</span>${solutionReferences(s,registry)}</div>')
    # 3) 问题卡：状态提示 → 答案 → 风险提示 → 需要更正 → 原文要点（收起）→ 引用的收藏、知识节点、调整主题
    s = rep(s, "${conditions.length&&supported?`<p class=\"zg-solution-condition\"><strong>适用条件</strong> ${safe(conditions.join('；'))}</p>`:''}",
            "${conditions.length&&supported?`<p class=\"zg-solution-condition\"><strong>适用条件：</strong>${safe(conditions.join('；'))}。</p>`:''}")
    s = rep(s, "const J=jParts(t,note,registry,checks,rendered,preview,historical);const sections=J.prose;",
            "const J=jParts(t,note,registry,checks,rendered,preview,historical,index);const sections=J.prose;")
    s = rep(s, "const main=J.fixes+J.risks+((sourceFirst||hasExcerpt||answered)&&more?`<details class=\"zg-card-extra\"><summary>已核实的原文要点${J.proseCount?`（${J.proseCount} 段）`:''}</summary>${more}</details>`:more);",
            "const folded=(sourceFirst||hasExcerpt||answered)&&more;const main=(folded?'':more)+J.risks+J.fixes+(folded?`<details class=\"zg-card-extra\"><summary>已核实的原文要点${J.proseCount?`（${J.proseCount} 段）`:''}</summary>${more}</details>`:'');")
    s = rep(s, '<div class="zg-card-body"><div class="zg-topic-heading">${verdictView(verdict)}${cardBackflow(note,t,checks,mine,historical)}${!preview&&!note.demo?button(\'调整主题\',\'topic-edit\',`data-index="${index}"`,\'text\'):\'\'}</div>',
            '<div class="zg-card-body"><div class="zg-topic-heading">${jBanner(verdict,J,index)}</div>')
    s = rep(s, "${cardSources(groups,t,registry)}${!preview?topicNodeStrip(note,t,index):''}<div data-card-chat></div></div></details>`;",
            "${cardSources(groups,t,registry)}${!preview?topicNodeStrip(note,t,index):''}${!preview&&!note.demo?`<div class=\"zg-j-cardfoot\">${button('调整主题','topic-edit',`data-index=\"${index}\"`,'text')}</div>`:''}<div data-card-chat></div></div></details>`;")
    # 4) 思考过程／核查细节开合
    s = rep(s, "      if(action==='mode-switch'){zgSwitchMode(el.dataset.mode);return;}",
            "      if(action==='j-think'){const box=document.getElementById(el.getAttribute('aria-controls'));if(!box)return;const open=el.getAttribute('aria-expanded')!=='true';el.setAttribute('aria-expanded',String(open));box.hidden=!open;const t=el.querySelector('span');if(t)t.textContent=open?el.dataset.open:el.dataset.closed;return;}\n"
            "      if(action==='mode-switch'){zgSwitchMode(el.dataset.mode);return;}")
    # 5) 追问：样板 J 的灰底面板和推荐问题
    s = rep(s, FOLLOW_OLD, FOLLOW_NEW)
    s = rep(s, "      field.addEventListener('input',()=>{drafts.set(token(),field.value);});",
            CHIPS + "      field.addEventListener('input',()=>{drafts.set(token(),field.value);});")
    s = rep(s, "        thread.innerHTML=transcript(load(owner,row.context));",
            "        thread.innerHTML=transcript(load(owner,row.context));if(typeof paintChips==='function')paintChips();")
    # 6) 样式：v60 的旧样式不再需要
    i = s.find('<style id="zg-v60">')
    j = s.find('</style>', i)
    if i < 0 or j < 0 or s.count('<style id="zg-v60">') != 1:
        sys.exit('v64 anchor: zg-v60 style')
    s = s[:i] + s[j + len('</style>'):]
    return rep(s, '</head>', CSS + '</head>')
