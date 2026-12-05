"""v49：回到知乎。
核查出「与资料不符」的说法时，把原句、现有资料的说法和依据链接整理成一条礼貌的评论草稿，
用户自己改完、复制，再打开原文发表。知更不代发、不调用任何写接口。
去掉 build_html.py 里 import v49_backflow 那两行即可撤回。
"""


def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:120])
    return s.replace(old, new)


FUNCS = r'''
  // v49：回到知乎——把「与资料不符」整理成一条带依据的评论草稿，由用户自己复制发到原文下面
  function backflowChecks(note,materialId){
    if(note.analysisRuleNotice)return [];
    return C.arr(note.live?.checks).filter(c=>c.status==='adjust'&&c.reviewable!==false&&(!materialId||c.materialId===materialId)&&C.arr(c.evidence).concat(C.arr(c.alternativeEvidence)).some(e=>e&&e.url));
  }
  function backflowTarget(note,materialId){const m=C.arr(note.materials).find(x=>x.id===materialId);return m&&/^https:\/\/([a-z0-9-]+\.)*zhihu\.com\//i.test(m.url||'')?m:null;}
  function backflowDraft(note,materialId){
    const list=backflowChecks(note,materialId).slice(0,3);
    const cut=(v,n)=>{const t=C.text(v).replace(/\s+/g,' ').trim();return t.length>n?t.slice(0,n-1)+'…':t;};
    const items=list.map((c,i)=>{
      const e=C.arr(c.alternativeEvidence).find(x=>x&&x.url)||C.arr(c.evidence).find(x=>x&&x.url);
      const now=c.alternative||c.reason;
      return `${list.length>1?(i+1)+'. ':''}原文：「${cut(c.quote||c.claim,60)}」\n现在：${cut(now,100)}${e?`\n依据：${cut(e.title,40)} ${e.url}`:''}`;
    });
    return `你好，谢谢分享！我按现在的资料核对了一下，有${list.length>1?' '+list.length+' ':'一'}处可能需要更新：\n\n${items.join('\n\n')}\n\n供参考，如果我理解有误，欢迎指正。`;
  }
  function backflowContext(id){
    const cands=[];
    try{const n=current();if(n)cands.push(n);}catch{}
    try{if(typeof pending!=='undefined'&&pending)cands.push(previewNote());}catch{}
    try{const h=location.hash;if(h.startsWith('#example/')){const ex=examples().find(e=>e.key===decode(h.slice(9)));if(ex)cands.push(C.normalizeNote({...ex,id:'example-'+ex.key,kind:'workspace',version:1,demo:true,exampleKey:ex.key}));}}catch{}
    for(const note of cands){const check=C.arr(note.live?.checks).find(c=>c.id===id);if(check)return {note,check};}
    return null;
  }
  function backflowButton(check){return button('写评论提醒原作者','author-note',dataId(check.id),'text');}
  function openBackflow(id){
    const ctx=backflowContext(id);if(!ctx)return notify('没有找到这条核查结果，请刷新页面后再试。');
    const {note,check}=ctx,m=C.arr(note.materials).find(x=>x.id===check.materialId),target=backflowTarget(note,check.materialId),n=backflowChecks(note,check.materialId).length;
    if(!n)return notify('这篇材料目前没有和资料不符、且带依据的说法。');
    modalState={type:'backflow',materialId:check.materialId,url:target?.url||''};
    openModal('写评论提醒原作者',`<p>知更在《${safe(m?.title||'这篇收藏')}》里核查出 ${n} 处和现有资料不符的说法${n>3?'，草稿里先列了前 3 处':''}。下面是一条评论草稿，改好后发到原文下面，提醒作者更新；知更不会替你发布。</p>${target?'':'<p class="zg-muted">这篇材料不是知乎链接，复制后可以发到原文所在的地方。</p>'}<label class="zg-field zg-backflow-field"><span>评论草稿</span><textarea id="zg-backflow-text" rows="11">${safe(backflowDraft(note,check.materialId))}</textarea></label>`,
      button('只复制','backflow-copy','','secondary')+(target?`<a class="zg-btn primary" data-zg="backflow-copy-open" href="${safe(target.url)}" target="_blank" rel="noopener noreferrer">复制并打开原文</a>`:''));
    setTimeout(()=>modal.querySelector('#zg-backflow-text')?.focus(),0);
  }
  function cardBackflow(note,t,checks,mine,historical){
    if(historical)return '';
    const paragraphs=C.arr(t.sections).flatMap(section=>C.arr(section.paragraphs));
    const ids=new Set([...C.arr(t.checkIds),...mine.flatMap(s=>C.arr(s.checkIds))]);
    const related=checks.filter(c=>ids.has(c.id)||paragraphs.some(p=>C.relatedChecks(p,[c]).length));
    const bad=backflowChecks(note).filter(c=>related.some(r=>r.id===c.id));
    if(!bad.length)return '';
    return `<p class="zg-backflow"><span>原文有 ${bad.length} 处说法和资料不符，可以把依据整理成评论告诉作者。</span>${backflowButton(bad[0])}</p>`;
  }
'''

CSS = r'''<style id="zg-v49">
.zg-backflow{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px;margin:8px 0 0;font-size:14px;line-height:1.6;color:var(--zg-muted)}
.zg-backflow .zg-btn,.zg-backflow-line .zg-btn{padding:0;min-height:0;font-size:14px}
.zg-backflow-line{margin:10px 0 0}
.zg-backflow-field textarea{width:100%;min-height:220px;font:inherit;font-size:14px;line-height:1.7;resize:vertical}
a.zg-btn{display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
</style>
'''


def apply(s):
    # 函数放在 checkView 前（同一作用域）
    s = rep(s, '\n  function checkView(note,c,preview,inline=false){', FUNCS + '\n  function checkView(note,c,preview,inline=false){')
    # 每条「与资料不符」的核查下面加入口（预览、示例里也显示，评论草稿只读，不改数据）
    s = rep(s, "${!preview&&!note.demo?`<div class=\"zg-actions\">${button(C.arr(c.missingConditions).length",
            "${invalid&&!historical&&backflowChecks(note,c.materialId).some(x=>x.id===c.id)?`<p class=\"zg-backflow-line\">${backflowButton(c)}</p>`:''}${!preview&&!note.demo?`<div class=\"zg-actions\">${button(C.arr(c.missingConditions).length")
    # 问题卡顶部的核查总结下面也给入口（原文要点默认收起时也能看到）
    s = rep(s, '<div class="zg-topic-heading">${verdictView(verdict)}',
            '<div class="zg-topic-heading">${verdictView(verdict)}${cardBackflow(note,t,checks,mine,historical)}')
    # 动作
    s = rep(s, "if(action==='feedback')return feedback(id);",
            "if(action==='feedback')return feedback(id);\n      if(action==='author-note')return openBackflow(id);\n      if(action==='backflow-copy'||action==='backflow-copy-open'){const v=modal.querySelector('#zg-backflow-text')?.value.trim();if(v)copyText(v);return;}")
    s = rep(s, '</head>', CSS + '</head>')
    return s
