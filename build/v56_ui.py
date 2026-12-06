"""v56：结果页视觉层（照「样板 J · 结果页：风险提示与更正分栏」的排版与节奏）。

这一层只做视觉，不改页面结构、不换配色、不碰逻辑：
- 版心：结果页卡片 880 宽、32/48 内边距、6 圆角（样板 .card）。
- 页头：标题回到 28px（样板 h1），说明与操作按钮间距收紧。
- 分区：主区块 .zg-topic-advice 与 .zg-section 加 2px 顶线 + 24px 上间距（样板 .sec），
  卡片里第一个区块不加线，避免和上面的结论条重复。
- 步骤：每步一条 1px 分隔线、18px 上下节奏，编号用衬线数字（样板 .step/.num）。
- 元信息 13/1.7（样板 .meta），引用块 10/12 内边距、6 圆角（样板 .quote）。
- 结果页按钮 40 高、14 字（样板 .btn）；窄屏恢复 44 高保证触控。
颜色一律沿用现有 --zg-* 变量，不新增色值；配色统一留到后面单独做。
去掉 build_html.py 里 import v56_ui 那两行即可撤回。
"""
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v56 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


CSS = r'''
<style id="zg-v56">
/* === v56：结果页视觉层（样板 J 的排版与节奏；配色沿用现有变量） === */

/* 版心：880 宽、32/48 内边距、6 圆角 */
.zg-reader{max-width:880px;margin:0 auto;border-radius:6px;padding:32px 48px 44px}
.zg-reader .zg-reader-top{padding-bottom:0}

/* 页头：28px 衬线标题、更紧的操作行 */
.zg-reader .zg-reader-heading{padding:26px 0 22px;margin-bottom:22px}
.zg-reader .zg-reader-heading h1{font-size:28px;line-height:1.4;margin:8px 0 10px}
.zg-reader .zg-reader-heading>p:not(.zg-kicker){font-size:13px;line-height:1.7}
.zg-reader .zg-reader-heading .zg-actions{margin-top:18px;gap:10px}

/* 分区：2px 顶线 + 24px 上间距（样板 .sec）。结果页的主区块是 .zg-topic-advice */
.zg-reader .zg-topic-advice,.zg-reader .zg-section{padding-top:24px;border-top:2px solid var(--zg-ink);margin-bottom:32px}
.zg-reader .zg-card-body>.zg-topic-advice:first-of-type{padding-top:0;border-top:0}
.zg-reader .zg-topic-advice>h3,.zg-reader .zg-section h3{font-family:var(--zg-serif);font-size:20px;line-height:1.5;margin:0 0 12px}

/* 步骤：每步一条 1px 线，18px 上下节奏；编号改成衬线数字（样板 .step / .num） */
.zg-reader .zg-solution-steps>li{padding:18px 0 18px 40px;border-top:1px solid var(--zg-line)}
.zg-reader .zg-solution-steps>li:last-child{padding-bottom:0}
.zg-reader .zg-solution-steps>li:before{top:18px;font:700 20px/1.2 var(--zg-serif)}
.zg-reader .zg-solution-steps h4{font-size:16px;line-height:1.6;margin:0 0 6px}
.zg-reader .zg-step-instruction{font-size:16px;line-height:1.85}

/* 元信息：13/1.7（样板 .meta） */
.zg-reader .zg-solution-meta{font-size:12.5px;line-height:1.7;gap:10px}
.zg-reader .zg-step-expected,.zg-reader .zg-solution-condition{font-size:13px;line-height:1.75}

/* 引文：圆角与内边距对齐样板 .quote */
.zg-reader blockquote{border-radius:6px;padding:10px 12px}

/* 结果页按钮：40 高、14 字（样板 .btn） */
.zg-reader .zg-btn{min-height:40px;padding:8px 14px;font-size:14px;border-radius:8px}

@media (max-width:1100px){
  .zg-reader{max-width:none;padding:20px 22px 28px;border-radius:8px}
}
@media (max-width:720px){
  .zg-reader{padding:16px 14px 22px}
  .zg-reader .zg-reader-heading{padding:18px 0 16px;margin-bottom:18px}
  .zg-reader .zg-reader-heading h1{font-size:24px}
  .zg-reader .zg-reader-heading .zg-btn{font-size:13px;padding:8px 12px}
  .zg-reader .zg-section{padding-top:18px;margin-bottom:24px}
  .zg-reader .zg-section h3{font-size:17px}
  .zg-reader .zg-solution-steps>li{padding:14px 0 14px 34px}
  .zg-reader .zg-solution-steps>li:before{top:14px;font-size:18px}
  .zg-reader .zg-step-instruction{font-size:15px}
  .zg-reader .zg-btn{min-height:44px}
}
</style>
'''


def apply(s):
    return rep(s, '</head>', CSS + '</head>')
