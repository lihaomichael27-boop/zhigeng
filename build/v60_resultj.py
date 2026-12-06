"""v60：结果页改成样板 J 的结构（配色沿用现有 --zg-* 变量）。

每张问题卡里，从上到下：
1. 照着做的步骤、顶部核查总结（原样不动）；
2. 「需要更正」：与资料不符的说法单独一栏，每条用原有的核查卡展示（原句、正确写法、依据、写评论提醒作者）；
3. 「风险提示：有争议或主观性的内容」：资料查不到的归纳、作者观点 / 个人经验、本轮未核查的说法，
   每条只露一句说法和一句风险，原句、我们的归纳、为什么不下结论都收进「查看思考过程」；
4. 已核实的原文要点（有步骤时默认收起）、引用的收藏、知识节点条；
5. 追问留在卡片最下面（原有位置）。
不改数据、不改核查逻辑；data-zg、zg- 类名、元素 id 都保留。去掉 build_html.py 里 import v60_resultj 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v60 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


FUNCS = r'''
  // v60：样板 J——把一张问题卡里的段落和核查项分进「已核实要点 / 需要更正 / 风险提示」
  function jClip(v,n){const t=C.text(v).replace(/\s+/g,' ').trim();return t.length>n?t.slice(0,n)+'…':t;}
  function jRiskTag(c){
    if(c.reviewable===false)return {label:statusLabel(c),cls:'subj'};
    if(c.status==='unchecked')return {label:'本轮未核查',cls:'skip'};
    return {label:'暂无资料支持',cls:''};
  }
  function jRiskWhy(c){
    if(c.reviewable===false)return '这是作者的观点或个人经验，不做真假判断；参考时留意它适用的场景。';
    if(c.status==='unchecked')return '这一轮还没轮到它，可以点「继续核查」再查。';
    return c.reason?jClip(c.reason,96):'查到的资料没有讲到这一点，用之前自己确认一下。';
  }
  function jThink(inner){return `<details class="zg-j-think"><summary><span class="zg-j-open">查看思考过程</span><span class="zg-j-close">收起思考过程</span></summary><div class="zg-j-think-body">${inner}</div></details>`;}
  function jParts(t,note,registry,checks,rendered,preview,historical){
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
        unseen.forEach(c=>{
          if(!historical&&c.status==='adjust'&&c.reviewable!==false)fixes.push(c);
          else if(c.status==='supported'&&c.reviewable!==false)okChecks.push(c);
          else risks.push({kind:'check',c});
        });
        if(supported){
          proseCount++;
          const rows=okChecks.map(c=>`<details class="zg-inline-review"><summary><span class="zg-badge ${statusTone(c)}">${safe(statusLabel(c))}</span>${safe(c.claim||c.quote)}</summary>${checkView(note,c,preview,true)}</details>`).join('');
          items.push(`<div class="zg-lesson-paragraph">${issues.length?'<p class="zg-issue-caption">这段收藏有一处需要更正，见上面的「需要更正」</p>':''}<p class="zg-lesson-prose" id="paragraph-${safe(p.id)}">${markOriginal(text,issues)}</p>${citations?`<div class="zg-citations">原文出处 ${citations}</div>`:''}${okChecks.length>1?`<details class="zg-review-group"><summary>本段核查了 ${okChecks.length} 处说法，都有资料支持</summary>${rows}</details>`:rows}</div>`);
        }else{
          risks.push({kind:'para',p,text,citations,issues,okChecks});
        }
      });
      if(items.length)secs.push(`<section class="zg-section"><h3>${safe(section.heading)}</h3>${items.join('')}</section>`);
    });
    const fixHtml=fixes.length?`<section class="zg-j-sec zg-j-fixes" aria-label="需要更正"><h3 class="zg-j-h">需要更正<span class="zg-j-count bad">${fixes.length} 处</span></h3><p class="zg-j-lead">收藏里的这些说法和资料对不上，下面是按资料校准后的写法；可以写条评论提醒作者更新。</p>${fixes.map(c=>checkView(note,c,preview)).join('')}</section>`:'';
    const riskItems=risks.map(r=>{
      if(r.kind==='para'){
        const reason=C.text(r.p.grounding?.reason);
        const quotes=originalLines(r.p.citations,note,r.issues);
        const okRows=r.okChecks.map(c=>`<details class="zg-inline-review"><summary><span class="zg-badge ${statusTone(c)}">${safe(statusLabel(c))}</span>${safe(c.claim||c.quote)}</summary>${checkView(note,c,preview,true)}</details>`).join('');
        return `<div class="zg-j-risk" id="paragraph-${safe(r.p.id)}"><div class="zg-j-risk-top"><span class="zg-j-tag">暂无依据</span><div class="zg-j-risk-text"><p class="zg-j-claim">${safe(jClip(r.text,64))}</p><p class="zg-j-why">${safe(reason?jClip(reason,96):'本轮查到的资料不足以确认这段归纳，先当线索看。')}</p></div></div>${jThink(`<h4>收藏里的原句</h4>${quotes||'<p class="zg-muted">这段归纳没有可以逐字定位的原句。</p>'}<h4>我们的归纳</h4><p>${safe(r.text)}</p>${reason?`<h4>为什么不下结论</h4><p>${safe(reason)}</p>`:''}${r.citations?`<p class="zg-citations">原文出处 ${r.citations}</p>`:''}${okRows?`<h4>本段里有资料支持的说法</h4>${okRows}`:''}`)}</div>`;
      }
      const tag=jRiskTag(r.c);
      return `<div class="zg-j-risk"><div class="zg-j-risk-top"><span class="zg-j-tag ${tag.cls}">${safe(tag.label)}</span><div class="zg-j-risk-text"><p class="zg-j-claim">${safe(jClip(r.c.claim||r.c.quote,64))}</p><p class="zg-j-why">${safe(jRiskWhy(r.c))}</p></div></div>${jThink(checkView(note,r.c,preview,true))}</div>`;
    }).join('');
    const riskHtml=risks.length?`<section class="zg-j-sec zg-j-risks" aria-label="风险提示"><h3 class="zg-j-h"><svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3l7.6 13.5H2.4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M10 8.2v3.6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="10" cy="14.2" r="1" fill="currentColor"/></svg>风险提示：有争议或主观性的内容<span class="zg-j-count">${risks.length} 条</span></h3><p class="zg-j-lead">这些说法查不到一致的资料，或者本身因人、因场景而异。我们不替你下结论，只把风险说清楚；具体怎么判断的，点「查看思考过程」。</p>${riskItems}</section>`:'';
    return {paraCount,proseCount,prose:secs.join(''),fixes:fixHtml,risks:riskHtml};
  }
'''

CSS = r'''
<style id="zg-v60">
/* === v60：结果页样板 J（需要更正 / 风险提示 / 查看思考过程），配色沿用现有变量 === */
.zg-j-sec{margin:28px 0 10px;padding-top:22px;border-top:2px solid var(--zg-ink)}
.zg-j-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 6px;font-family:var(--zg-serif);font-size:20px;line-height:1.5;color:var(--zg-ink)}
.zg-j-risks .zg-j-h svg{color:var(--zg-warning)}
.zg-j-count{font-family:var(--zg-sans);font-size:13px;font-weight:600;padding:2px 10px;border-radius:999px;background:var(--zg-warning-bg);color:var(--zg-warning);border:1px solid #f1dfae}
.zg-j-count.bad{background:var(--zg-danger-bg);color:var(--zg-danger);border-color:#f3cdc7}
.zg-j-lead{margin:0 0 14px;font-size:14px;line-height:1.75;color:var(--zg-muted)}
.zg-j-risk{margin:0 0 10px;padding:14px 16px;border-radius:10px;background:var(--zg-warning-bg);border:1px solid #f1dfae}
.zg-j-risk-top{display:flex;gap:12px;align-items:flex-start}
.zg-j-risk-text{flex:1;min-width:0}
.zg-j-tag{flex:none;margin-top:3px;font-size:12px;font-weight:600;padding:2px 8px;border-radius:6px;background:#fdf0cc;color:var(--zg-warning);white-space:nowrap}
.zg-j-tag.subj{background:#fff;color:var(--zg-warning);box-shadow:inset 0 0 0 1px #e8cf8f}
.zg-j-tag.skip{background:#eef1f5;color:var(--zg-muted)}
.zg-j-claim{margin:0;font-size:15.5px;line-height:1.6;font-weight:600;color:var(--zg-ink)}
.zg-j-why{margin:4px 0 0;font-size:14.5px;line-height:1.75;color:var(--zg-text)}
.zg-j-think{margin-top:6px}
.zg-j-think>summary{display:inline-flex;align-items:center;gap:4px;min-height:36px;list-style:none;cursor:pointer;font-size:14px;color:var(--zg-blue)}
.zg-j-think>summary::-webkit-details-marker{display:none}
.zg-j-think>summary:after{content:"";width:7px;height:7px;margin-left:4px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .2s}
.zg-j-think[open]>summary:after{transform:translateY(2px) rotate(-135deg)}
.zg-j-think>summary:hover{text-decoration:underline;text-underline-offset:3px}
.zg-j-think .zg-j-close,.zg-j-think[open] .zg-j-open{display:none}
.zg-j-think[open] .zg-j-close{display:inline}
.zg-j-think-body{margin-top:6px;padding:14px 16px;border-radius:8px;background:#fff;border:1px solid var(--zg-line)}
.zg-j-think-body h4{margin:12px 0 4px;font-size:13px;font-weight:600;color:var(--zg-muted)}
.zg-j-think-body h4:first-child{margin-top:0}
.zg-j-think-body p{margin:0;font-size:14px;line-height:1.75;color:var(--zg-text)}
@media (max-width:720px){.zg-j-risk-top{flex-direction:column;gap:6px}.zg-j-h{font-size:18px}}
@media (prefers-reduced-motion:reduce){.zg-j-think>summary:after{transition:none}}
</style>
'''


def apply(s):
    s = rep(s, '  function readingBody(note,preview=false){', FUNCS + '  function readingBody(note,preview=false){')
    s = rep(s, "const sections=C.arr(t.sections).map(section=>`<section class=\"zg-section\"><h3>${safe(section.heading)}</h3>${C.arr(section.paragraphs).map(p=>lessonParagraph(p,note,registry,checks,rendered,preview,historical,hasGrounded)).join('')}</section>`).join('');",
            "const J=jParts(t,note,registry,checks,rendered,preview,historical);const sections=J.prose;")
    s = rep(s, "const more=sections||originalLines(t.items,note,[]);",
            "const more=sections||(J.paraCount?'':originalLines(t.items,note,[]));")
    s = rep(s, "const main=(sourceFirst||hasExcerpt||answered)&&!relatedIssues&&more?`<details class=\"zg-card-extra\"><summary>原文要点${paraCount?`（${paraCount} 段）`:''}和逐句核查</summary>${more}</details>`:more;",
            "const main=J.fixes+J.risks+((sourceFirst||hasExcerpt||answered)&&more?`<details class=\"zg-card-extra\"><summary>已核实的原文要点${J.proseCount?`（${J.proseCount} 段）`:''}</summary>${more}</details>`:more);")
    return rep(s, '</head>', CSS + '</head>')
