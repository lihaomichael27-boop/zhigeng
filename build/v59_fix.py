"""v59：补回 v57 精简时一起藏掉的功能，界面保持精简。

1. 首页收藏列表：「还没整理」的那几行露出「移除」。
   这是删掉待整理收藏的唯一入口，v57 把整行按钮藏掉后就删不掉了。
   做法：给待整理的行加一个 is-pending 类，只对这些行露出「移除」，其余行保持「状态条＋标题＋标签」。
2. 首页收藏列表：标题可点（打开结果或开始整理），鼠标移上去时变蓝、加下划线，提示能点。
3. 知识节点页：每张卡露出一行结论（最多两行，多出的省略），以及「查看原笔记」「更多调整」等文字按钮。
   v57 把结论和这些按钮都藏了，结果「可靠结论」卡既看不到内容、也没有任何能点的地方；
   从结果页点「在知识节点查看」跳过来，也回不到原笔记。原文出处与 8 项清单仍然收起，打开原笔记能看到。

不动 data-zg、zg- 类名、元素 id 和逻辑。去掉 build_html.py 里 import v59_fix 那两行即可整层撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v59 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


CSS = r'''
<style id="zg-v59">
/* === v59-1：待整理的行露出「移除」，其余行仍只有 状态条＋标题＋标签 === */
.zg-lib-row.is-pending .zg-lib-metarow{display:flex;align-items:center;margin-top:2px}
.zg-lib-row.is-pending .zg-lib-meta{display:none}
.zg-lib-row.is-pending .zg-lib-acts{display:flex;opacity:1}
.zg-lib-row.is-pending .zg-lib-acts>*:not([data-zg="lib-del-pending"]){display:none}
.zg-lib-row.is-pending [data-zg="lib-del-pending"]{min-height:32px;padding:0 6px;font-size:13px;color:var(--zg-muted)}
.zg-lib-row.is-pending [data-zg="lib-del-pending"]:hover{color:var(--zg-red,#B8322A)}
/* === v59-2：标题能点，给个提示 === */
.zg-lib-title{cursor:pointer}
.zg-lib-title:hover{color:var(--zg-blue);text-decoration:underline;text-underline-offset:3px}
/* === v59-3：知识节点卡露出一行结论和文字按钮 === */
article.zg-node-card .zg-node-summary-list{display:block;margin:0}
article.zg-node-card .zg-node-summary-list p{margin:0;font-size:14px;line-height:1.7;color:var(--zg-text);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
article.zg-node-card .zg-node-summary-list p:not(:first-child){display:none}
article.zg-node-card .zg-actions{flex-wrap:wrap;gap:4px 14px;align-items:center}
article.zg-node-card .zg-actions .zg-btn.text{display:inline-flex;min-height:32px;padding:0;font-size:13px}
@media (max-width:720px){
  article.zg-node-card .zg-actions .zg-btn.text{min-height:40px}
}
</style>
'''


def apply(s):
    s = rep(s, '<div class="zg-lib-row${picked?\' is-picked\':\'\'}" role="listitem">',
            '<div class="zg-lib-row${picked?\' is-picked\':\'\'}${r.pending?\' is-pending\':\'\'}" role="listitem">')
    return rep(s, '</head>', CSS + '</head>')
