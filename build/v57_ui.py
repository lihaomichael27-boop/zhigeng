"""v57：按标注改界面（导航改名并统一页面标题、收藏列表精简、知识节点页收成状态方块）。

对应标注：
1. 顶栏「我的整理」→「我的收藏夹」，「结论库」→「我的知识节点」；
   为保持界面一致，页面级文案一并同步：知识节点页大标题、各页「返回我的整理／返回结论库」、
   结果页的结论库进度条标题，以及使用教程里的对应说法。
2. 首页收藏列表：字号缩小，每行只留「左侧绿红状态条 + 问题标题 + 右侧状态标签」，
   行内的更正原句、材料/核查元信息、查看结果/打开原文都不再显示。
3. 知识节点页：三个步骤框只保留数量与状态（去掉说明段），标签栏先只留
   「全部总览 / 可靠结论 / 待补全草稿」，节点方块只露名称与状态标签，
   原文出处、摘要、下一步提示收起；节点卡底部保留一个主操作按钮，否则无法升 L3。

「添加收藏」整块按你的决定先保留，等接上知乎接口自动导入后再删。
做法：两处导航文案 + 六处页面级文案替换，加一段以 .zg-reader/.zg-lib/.zg-node 为作用域的 CSS；
不动 data-zg、zg- 类名、元素 id，不动逻辑。去掉 build_html.py 里 import v57_ui 那两行即可整层撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v57 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


CSS = r'''
<style id="zg-v57">
/* === v57-1：收藏列表只留 状态条 + 标题 + 状态标签 === */
.zg-lib-row{padding:10px 8px;gap:12px}
.zg-lib-title{font-size:15px;line-height:1.45}
.zg-lib-fix,.zg-lib-meta,.zg-lib-acts,.zg-lib-metarow{display:none}

/* === v57-2：知识节点页 === */
/* 三个步骤框只表示整体状态：去掉说明段 */
.zg-step-card{padding:14px 18px;gap:2px}
.zg-step-card>span:not(.zg-step-num){display:none}
/* 标签栏先只留 全部总览 / 可靠结论 / 待补全草稿 */
.zg-node-tabs [data-tab="l4"],.zg-node-tabs [data-tab="l1"],.zg-node-tabs [data-tab="index"]{display:none}
/* 节点方块只露名称与状态：收起摘要、下一步提示、目录名、原文出处 */
.zg-node-card{padding:18px 20px;gap:10px}
.zg-node-card .zg-node-card-top small,.zg-node-card .zg-node-summary-list,.zg-node-card .zg-node-next,.zg-node-card>details{display:none}
/* 底部只留主操作，文字按钮收起 */
.zg-node-card .zg-actions .zg-btn.text{display:none}
@media (max-width:720px){
  .zg-lib-row{padding:10px 4px;gap:10px}
  .zg-lib-title{font-size:14.5px}
}
</style>
'''


def apply(s):
    # 导航
    s = rep(s, "button('我的整理','home','','text')", "button('我的收藏夹','home','','text')")
    s = rep(s, "const nodeBtnLabel='结论库'", "const nodeBtnLabel='我的知识节点'")
    # 页面级文案对齐
    s = rep(s, '<h1>我的结论库</h1>', '<h1>我的知识节点</h1>')
    s = rep(s, '<strong>我的结论库</strong>', '<strong>我的知识节点</strong>')
    s = rep(s, '返回我的整理', '返回我的收藏夹', count=3)
    s = rep(s, '返回结论库', '返回我的知识节点', count=2)
    s = rep(s, '结论库还是空的', '我的知识节点还是空的')
    s = rep(s, '在「结论库」沉淀可靠结论与经验规律', '在「我的知识节点」沉淀可靠结论与经验规律')
    s = rep(s, '点击顶栏“结论库”', '点击顶栏“我的知识节点”')
    s = rep(s, '在“我的整理”里点“按收藏夹整理”', '在“我的收藏夹”里点“按收藏夹整理”')
    # 其余可见的「结论库」字样一并改成「我的知识节点」（“可靠结论库”指的是 L3 结论本身，保留）
    s = rep(s, "'结论库（保存在本机）'", "'我的知识节点（保存在本机）'")
    s = rep(s, '实验台账在结论库右上角的「评测工具」里', '实验台账在「我的知识节点」右上角的「评测工具」里')
    s = rep(s, '结论库、20 秒双源确认、经验规律等流程', '我的知识节点、20 秒双源确认、经验规律等流程')
    s = rep(s, 'aria-label="结论库进度"', 'aria-label="知识节点进度"')
    s = rep(s, "'打开结论库'", "'打开我的知识节点'")
    s = rep(s, '<span class="zg-strip-label">结论库</span>', '<span class="zg-strip-label">知识节点</span>')
    s = rep(s, "button('在结论库查看'", "button('在我的知识节点查看'")
    s = rep(s, '点顶栏<strong>「结论库」</strong>', '点顶栏<strong>「我的知识节点」</strong>')
    s = rep(s, '在结论库右上角打开', '在我的知识节点右上角打开')
    s = rep(s, '知更示例结论库', '知更示例知识节点')
    s = rep(s, "'知更结论库'", "'知更知识节点'")
    s = rep(s, "notify('结论库 Markdown 已导出。')", "notify('知识节点 Markdown 已导出。')")
    # 结果页左上角的返回入口、搜索框无障碍名、旧首页标题里的「我的整理」
    s = rep(s, '>我的整理</button>', '>我的收藏夹</button>')
    s = rep(s, 'aria-label="搜索我的整理"', 'aria-label="搜索我的收藏夹"')
    s = rep(s, "'最近删除':'我的整理'", "'最近删除':'我的收藏夹'")
    return rep(s, "</head>", CSS + "</head>")
