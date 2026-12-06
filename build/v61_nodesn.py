"""v61：知识节点页改成样板 N 的布局（配色沿用现有 --zg-* 变量）。

- 页头：一句白话说明这页是什么；去掉「跨收藏夹汇总」小标题。
- 三个步骤框换成一行计数：可靠结论 / 差一步 / 草稿 / 单篇线索，点数字切到对应标签。
- 标签：全部 / 可靠结论 / 草稿与差一步，加搜索（原有）。
- 卡片：顶上一个状态标签和收藏夹名，问题，最多三行结论，一行「几处资料 · 已实测」，
  底部是主操作、「查看原笔记」和一个「⋯」（更多调整）。
- 经验规律、单篇线索、工具清单收进最下面的「进阶」，默认收起。
不改数据和逻辑，data-zg、zg- 类名、元素 id 保留。去掉 build_html.py 里 import v61_nodesn 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v61 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


SUMMARY = r'''<p class="zg-n-sum" aria-label="知识节点计数">
        <button type="button" data-zg="node-tab" data-tab="l3"><strong>${s.l3Count}</strong> 可靠结论</button>
        <button type="button" data-zg="node-tab" data-tab="l2"><strong>${s.quasiL3Count}</strong> 差一步</button>
        <button type="button" data-zg="node-tab" data-tab="l2"><strong>${Math.max(0,s.l2Count-s.quasiL3Count)}</strong> 草稿</button>
        <span><strong>${s.l1Count}</strong> 单篇线索</span>
      </p>'''

ADVANCED = r'''
        ${nodeTab==='overview'&&(modelList.length||l1List.length||indexList.length||s.l3Count>=3)?`<details class="zg-node-drawer zg-n-adv"><summary>进阶：经验规律、单篇线索、工具清单<span class="zg-muted">（${modelList.length+l1List.length+indexList.length}）</span></summary><div class="zg-n-adv-body">
          <section class="zg-node-section">
            <div class="zg-node-section-head"><div><h2>经验规律（${modelList.length} 条）</h2><p class="zg-muted">把至少 3 张不同问题的可靠结论串成「遇到什么情况 → 我就怎么做 → 因为什么」，在日常使用中检验它。</p></div>${button('＋ 总结经验规律','model-create-open','',s.l3Count>=3?'secondary':'text')}</div>
            ${modelList.length?modelList.map(renderModelCard).join(''):`<p class="zg-muted">还没有提炼经验规律。攒够 3 张可靠结论后就能写。</p>`}
          </section>
          ${l1List.length?`<section class="zg-node-section"><div class="zg-node-section-head"><div><h2>单篇线索（${l1List.length} 张）</h2><p class="zg-muted">只有一处来源，先当线索收着，不算结论；读到第二篇独立文章时可以合并。</p></div></div><div class="zg-node-grid">${l1List.map(renderNodeCard).join('')}</div></section>`:''}
          ${indexList.length?`<section class="zg-node-section"><div class="zg-node-section-head"><div><h2>工具清单与目录（${indexList.length} 项）</h2><p class="zg-muted">网址、软件盘点和学习目录单独收纳，不占结论名额。</p></div></div><div class="zg-node-grid">${indexList.map(renderNodeCard).join('')}</div></section>`:''}
        </div></details>`:''}'''

CSS = r'''
<style id="zg-v61">
/* === v61：知识节点页样板 N === */
.zg-nodes-page .zg-page-heading h1{margin-bottom:8px}
.zg-nodes-page .zg-page-heading>div:first-child>p:not(.zg-kicker){max-width:640px;font-size:15px;line-height:1.75;color:var(--zg-muted)}
.zg-n-sum{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:baseline;margin:6px 0 18px;padding:0;font-size:14px;color:var(--zg-muted)}
.zg-n-sum button,.zg-n-sum span{border:0;background:transparent;padding:0;font:inherit;color:inherit;min-height:32px;display:inline-flex;align-items:baseline;gap:5px}
.zg-n-sum button{cursor:pointer}
.zg-n-sum button:hover{color:var(--zg-blue)}
.zg-n-sum strong{font-family:var(--zg-serif);font-size:20px;color:var(--zg-ink)}
.zg-nodes-page .zg-node-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
article.zg-node-card{border-radius:12px;padding:18px 20px 14px;gap:8px}
article.zg-node-card .zg-node-card-top{display:flex;justify-content:space-between;align-items:center;gap:10px}
article.zg-node-card .zg-node-card-top small{display:inline!important;font-size:13px;color:var(--zg-muted)}
article.zg-node-card .zg-node-pills .zg-pill:not(:first-child){display:none}
article.zg-node-card h3{font-family:var(--zg-serif);font-size:17px;line-height:1.55;margin:2px 0 0}
article.zg-node-card .zg-node-summary-list p:first-child{-webkit-line-clamp:3}
article.zg-node-card .zg-node-summary-list p:first-child strong{display:none}
.zg-n-meta{margin:0;font-size:13px;color:var(--zg-muted)}
article.zg-node-card .zg-actions{border-top:1px solid var(--zg-line);padding-top:10px;margin-top:2px}
.zg-n-more{margin-left:auto;width:40px;height:40px;min-height:40px;padding:0;border-radius:8px;border:1px solid var(--zg-line);background:#fff;color:var(--zg-text);display:inline-flex;align-items:center;justify-content:center;cursor:pointer}
.zg-n-more:hover{border-color:var(--zg-blue);color:var(--zg-blue)}
.zg-n-adv{margin-top:18px;background:#fff;border:1px solid var(--zg-line);border-radius:12px;padding:0 20px}
.zg-n-adv>summary{min-height:52px;display:flex;align-items:center;gap:6px;font-weight:600;color:var(--zg-ink);cursor:pointer}
.zg-n-adv-body{padding:4px 0 18px}
@media (max-width:860px){.zg-nodes-page .zg-node-grid{grid-template-columns:1fr}}
</style>
'''


def apply(s):
    s = rep(s, '<p class="zg-kicker">跨收藏夹汇总</p>', '')
    s = rep(s, '<p>所有笔记里的问题卡自动汇总到这里，按可信程度分成：单篇线索 → 草稿 → 可靠结论。攒够 3 条可靠结论，可以总结成自己的经验规律。</p>',
            '<p>你核对过的结论都汇总在这里。两处独立资料都对得上的，会变成「可靠结论」，以后遇到同样的问题直接拿来用。</p>')
    # 三个步骤框 → 一行计数
    start = s.find('<div class="zg-step-flow" aria-label="三步操作流程">')
    if start < 0 or s.count('<div class="zg-step-flow" aria-label="三步操作流程">') != 1:
        sys.exit('v61 anchor: step-flow')
    k = s.find('第三步', start)
    end = s.find('</div>', s.find('</button>', k)) + len('</div>')
    if k < 0 or end - start > 3000:
        sys.exit('v61 anchor: step-flow end')
    s = s[:start] + SUMMARY + s[end:]
    # 标签：全部 / 可靠结论 / 草稿与差一步
    s = rep(s, "${tabBtn('overview','全部总览')}", "${tabBtn('overview','全部')}")
    s = rep(s, "${tabBtn('l2',`草稿 (${s.l2Count}${s.quasiL3Count?' · 差一步 '+s.quasiL3Count:''})`)}",
            "${tabBtn('l2',`草稿与差一步 (${s.l2Count})`)}")
    # 经验规律只在单独的标签里出现；总览里收进「进阶」
    s = rep(s, "${(nodeTab==='overview'||nodeTab==='l4')?`<section class=\"zg-node-section\">",
            "${nodeTab==='l4'?`<section class=\"zg-node-section\">")
    s = rep(s, "nodeTab==='overview'&&l1List.length?`<details class=\"zg-node-drawer\">", "false?`<details class=\"zg-node-drawer\">")
    s = rep(s, "nodeTab==='overview'&&indexList.length?`<details class=\"zg-node-drawer\">", "false?`<details class=\"zg-node-drawer\">")
    s = rep(s, "        ${nodeTab==='v05'&&typeof ZhigengExperimentV05!=='undefined'?renderV05Ledger():''}\n      `}",
            ADVANCED + "\n        ${nodeTab==='v05'&&typeof ZhigengExperimentV05!=='undefined'?renderV05Ledger():''}\n      `}")
    # 卡片：加一行「几处资料 · 已实测」，「更多调整」换成「⋯」
    s = rep(s, '<div class="zg-node-next">${n.downgradeReason',
            '<p class="zg-n-meta">${n.potentialSourceCount} 处资料${n.hasExecution?\' · 已实测\':\'\'}${n.mergedCount>1?\' · 已合并 \'+n.mergedCount+\' 篇笔记\':\'\'}</p>\n      <div class="zg-node-next">${n.downgradeReason')
    s = rep(s, "${button('更多调整','node-more-open',`data-node-key=\"${safe(n.key)}\"`,'text')}",
            "<button type=\"button\" class=\"zg-n-more\" data-zg=\"node-more-open\" data-node-key=\"${safe(n.key)}\" aria-label=\"${safe('更多调整：'+n.question)}\" title=\"更多调整\"><svg width=\"16\" height=\"16\" viewBox=\"0 0 18 18\" aria-hidden=\"true\"><circle cx=\"4\" cy=\"9\" r=\"1.5\" fill=\"currentColor\"/><circle cx=\"9\" cy=\"9\" r=\"1.5\" fill=\"currentColor\"/><circle cx=\"14\" cy=\"9\" r=\"1.5\" fill=\"currentColor\"/></svg></button>")
    return rep(s, '</head>', CSS + '</head>')
