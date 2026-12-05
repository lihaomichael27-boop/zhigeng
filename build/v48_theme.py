"""v48「批注本」主题：在 v47 的页面结构上换视觉。

- 配色：冷白纸面、墨蓝文字、蓝色按钮；核查状态用荧光笔绿、订正红、铅笔黄。
- 字体：界面用黑体；答案、原文、标题这类“读物”用宋体。设备上没有好看的宋体时回落到黑体（不用 Windows 的旧宋体）。
- 首页主视觉：一段被核查批注过的旧教程（划掉错句、荧光笔标出有依据的句子），小狐狸趴在样张一角。
- 少用框：版块之间用细线和留白分隔，结果页像一份排好版的笔记。

由 build_html.py 在 v47_ui 之后调用 apply(s)。整个主题是单独一层样式加少量首页标记，撤回时去掉这个模块即可。
"""
import re


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise AssertionError(f'v48 锚点出现 {n} 次（应为 {count} 次）：{old[:80]!r}')
    return s.replace(old, new)


HERO = r'''    const hero=`<section class="zg-intro zg-intro-v48"><div class="zg-intro-copy"><h1>收藏的长文，<br>逐句核对后再用。</h1><p>粘贴一篇知乎收藏，知更按问题整理出答案和步骤，再把每个说法和资料对一遍，标出哪句能照做。</p><div class="zg-actions">${button('整理一篇收藏','new','','primary')}${button('先看示例','example','data-key="iphone"','text')}${nativeFolderEntry()}</div><div class="zg-hero-status">${statusChip()}</div></div><figure class="zg-slip" aria-label="核查批注示例"><img src="__ART__" alt="" class="zg-slip-fox"><figcaption>示例：一段旧教程的核查批注</figcaption><p class="zg-slip-text">用<del class="zg-mk bad">Lightning 至 USB 线</del><ins class="zg-mk-fix">USB-C 线</ins>把 iPhone 接到 Mac，<mark class="zg-mk ok">在访达边栏选中你的 iPhone</mark>，再点「立即备份」。<span class="zg-mk none">整个过程大约十分钟</span>。</p><dl class="zg-slip-notes"><div><dt class="bad">与资料不符</dt><dd>iPhone 15 起改用 USB-C 接口，旧线插不上。</dd></div><div><dt class="ok">有资料支持</dt><dd>Apple 支持文档写明了这一步。</dd></div><div><dt class="none">暂无资料支持</dt><dd>没找到能核对的资料，先当参考。</dd></div></dl></figure></section>`;
'''

CSS = r'''
<style id="zg-v48">
/* ===== v48 批注本：配色与字体 ===== */
:root{
  --zg-ink:#1D2939;--zg-text:#344054;--zg-muted:#5D6B7E;--zg-line:#DCE2EA;
  --zg-blue:#1D5BD6;--zg-blue-dark:#1747AE;--zg-blue-bg:#EDF2FD;
  --zg-paper:#FFFFFF;--zg-canvas:#F2F4F7;
  --zg-danger:#B8322A;--zg-danger-bg:#FCE8E5;--zg-warning:#8A5B00;--zg-warning-bg:#FDF3D6;--zg-green:#23744A;--zg-green-bg:#E3F5EA;
  --zg-mark-ok:#CDEFD8;--zg-mark-bad:#F9D9D4;--zg-mark-none:#FBEAB6;--zg-mark-skip:#E6EBF1;
  --zg-sans:"PingFang SC","HarmonyOS Sans SC","MiSans","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif;
  --zg-serif:"Songti SC","Noto Serif SC","Noto Serif CJK SC","Source Han Serif SC","Source Han Serif CN","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  --zg-sheet:0 1px 0 #DCE2EA,0 14px 34px -28px rgba(29,41,57,.4);
  font-family:var(--zg-sans);
}
h1,h2{letter-spacing:0}
::selection{background:#CFE0FB}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,summary:focus-visible{outline:2px solid var(--zg-blue);outline-offset:2px}
blockquote{border-left:2px solid #C8D3E1;background:none;padding:2px 0 2px 16px;font-family:var(--zg-serif);font-size:16px;line-height:1.85;color:var(--zg-text)}

/* ===== 顶栏与按钮 ===== */
.zg-top{background:transparent;border-bottom:0}
.zg-brand strong{letter-spacing:.04em;font-weight:700}
.zg-brand span{border-left-color:var(--zg-line)}
.zg-top nav .zg-btn.text{color:var(--zg-ink);font-weight:500}
.zg-top nav .zg-btn.text:hover{background:none;color:var(--zg-blue)}
.zg-btn.secondary{background:#fff;box-shadow:inset 0 0 0 1px #C9D3DF}
.zg-btn.secondary:hover{background:#F6F8FB}
.zg-btn.text:hover{background:none;text-decoration:underline;text-underline-offset:4px}
.zg-status-chip,.zg-status-chip.online{border:0;background:none;padding:0;color:var(--zg-muted);font-weight:500}
.zg-status-chip .dot{background:#9AA6B6}
.zg-status-chip.online .dot{background:var(--zg-green)}
.zg-status-chip.pending .dot{background:#D9A43A}
.zg-footer{border-top:1px solid var(--zg-line)}

/* ===== 首页：批注样张 ===== */
.zg-intro.zg-intro-v48{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,500px);gap:64px;align-items:center;min-height:0;padding:44px 0 64px}
.zg-intro-v48 h1{font-family:var(--zg-serif);font-size:46px;line-height:1.28;font-weight:700;letter-spacing:.01em;margin:0 0 20px}
.zg-intro-v48 .zg-intro-copy>p{font-size:17px;line-height:1.8;color:var(--zg-muted);max-width:30em;margin:0 0 28px}
.zg-intro-v48 .zg-actions{gap:4px}
.zg-intro-v48 .zg-hero-status{margin-top:24px}
.zg-slip{position:relative;margin:0;background:#fff;border-radius:4px;padding:30px 32px 24px;box-shadow:var(--zg-sheet)}
.zg-slip figcaption{font-size:13px;color:var(--zg-muted);margin:0 0 14px;padding-right:96px}
.zg-intro .zg-slip .zg-slip-text{font-family:var(--zg-serif);font-size:19px;line-height:2.1;color:var(--zg-ink);margin:0;max-width:none}
.zg-mk{padding:0 1px;border-radius:2px;text-decoration:none;background:none;color:inherit}
mark.zg-mk.ok{background:linear-gradient(transparent 55%,var(--zg-mark-ok) 55%)}
del.zg-mk.bad{text-decoration:line-through;text-decoration-color:var(--zg-danger);text-decoration-thickness:2px;color:var(--zg-muted)}
.zg-mk-fix{text-decoration:none;color:var(--zg-danger);margin:0 4px 0 6px;font-size:.85em}
.zg-mk.none{text-decoration:underline dotted var(--zg-warning);text-decoration-thickness:2px;text-underline-offset:6px}
.zg-slip-notes{margin:18px 0 0;padding:16px 0 0;border-top:1px dashed var(--zg-line);display:grid;gap:8px;font-size:13.5px;line-height:1.6}
.zg-slip-notes div{display:grid;grid-template-columns:96px minmax(0,1fr);gap:10px;align-items:baseline}
.zg-slip-notes dt{font-weight:600;font-size:12.5px}
.zg-slip-notes dt.ok{color:var(--zg-green)}
.zg-slip-notes dt.bad{color:var(--zg-danger)}
.zg-slip-notes dt.none{color:var(--zg-warning)}
.zg-slip-notes dd{margin:0;color:var(--zg-muted)}
.zg-slip-fox{position:absolute;right:22px;top:-46px;width:104px;height:auto;max-height:none;pointer-events:none}

/* 三步流程：一条线上的三格 */
.zg-how{margin:0 0 52px}
.zg-steps{gap:0;border-top:1px solid var(--zg-line);border-bottom:1px solid var(--zg-line)}
.zg-steps li{background:none;box-shadow:none;border-radius:0;padding:22px 24px 22px 54px}
.zg-steps li+li{border-left:1px solid var(--zg-line)}
.zg-steps li::before{display:block;background:none;width:auto;height:auto;border-radius:0;left:24px;top:19px;font:700 22px/1.2 var(--zg-serif);color:var(--zg-blue)}
.zg-steps strong{font-size:16px}

/* 示例：分类在左、问题在右的清单 */
.zg-examples{margin-top:8px}
.zg-examples .zg-section-title{margin:0 0 6px}
.zg-example-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:0 44px}
.zg-example{display:grid;grid-template-columns:88px minmax(0,1fr);column-gap:16px;row-gap:2px;align-content:start;background:none;box-shadow:none;border-radius:0;border-top:1px solid var(--zg-line);padding:16px 0 18px}
.zg-example:hover{box-shadow:none}
.zg-example:hover strong{color:var(--zg-blue)}
.zg-example>.zg-kicker{grid-column:1;grid-row:1/span 3;font-weight:500;font-size:13px;padding-top:3px}
.zg-example>strong,.zg-example>span:not(.zg-kicker),.zg-example>small{grid-column:2}
.zg-example strong{font-size:16px;font-weight:600;line-height:1.55}
.zg-example>span:not(.zg-kicker){font-size:14px;color:var(--zg-muted)}
.zg-example small{font-size:13px}

/* 我的整理、草稿、结论库进度、热榜：纸张样式 */
.zg-library{background:#fff;border-radius:6px;box-shadow:var(--zg-sheet);padding:6px 32px 18px}
.zg-note-row h3 button{font-family:var(--zg-serif);font-size:18px}
.zg-drafts{background:#fff;border-radius:6px;box-shadow:var(--zg-sheet);border-left:3px solid var(--zg-blue)}
.zg-node-banner{border:0;border-left:3px solid var(--zg-blue);border-radius:6px;box-shadow:var(--zg-sheet)}
.zg-hot{border:0;border-radius:6px;box-shadow:var(--zg-sheet);padding:24px 32px 18px}
.zg-hot-rank{font-family:var(--zg-serif);font-size:18px}

/* ===== 结果页与预览页 ===== */
.zg-reader{max-width:920px;margin:0 auto;border-radius:6px;box-shadow:var(--zg-sheet);padding:22px 64px 56px}
.zg-reader-top{border-bottom:0;padding-bottom:0}
.zg-reader-heading{max-width:none;padding:28px 0 24px;margin-bottom:24px;border-bottom:1px solid var(--zg-line)}
.zg-reader-heading h1{font-family:var(--zg-serif);font-size:34px;line-height:1.35;font-weight:700;margin:6px 0 10px}
.zg-reader-heading>p:not(.zg-kicker){font-size:13.5px;color:var(--zg-muted)}
.zg-reader .zg-reading-layout{background:none;padding:0;border-radius:0;box-shadow:none}
.zg-preview{max-width:920px}
.zg-preview .zg-reading-layout{background:#fff;border-radius:6px;box-shadow:var(--zg-sheet);padding:30px 64px 40px}
.zg-page-heading h1,.zg-guide h1,.zg-guide h2,.zg-nodes-page h1{font-family:var(--zg-serif);font-weight:700}
.zg-lesson-heading h2{font-family:var(--zg-serif)}
.zg-question-card{border:0;border-top:1px solid var(--zg-line);border-radius:0;margin:0}
.zg-question-card.solo{border-top:0}
.zg-question-card>summary{padding:20px 0}
.zg-question-card>summary h2{font-family:var(--zg-serif);font-size:21px;font-weight:700}
.zg-card-body{padding:0 0 30px}
.zg-question-card.solo>.zg-card-body{padding-top:0}
.zg-card-body .zg-topic-heading{margin:0 0 26px;padding:0 0 18px;border-bottom:1px solid var(--zg-line)}
.zg-card-verdict,.zg-card-verdict.ok,.zg-card-verdict.bad,.zg-card-verdict.warn,.zg-card-verdict.skip{background:none;border-left:0;border-radius:0;padding:0;font-size:15px;gap:4px 12px}
.zg-card-verdict strong{display:inline-flex;align-items:center;gap:8px;font-size:16px}
.zg-card-verdict strong::before{flex:none;width:22px;height:22px;border-radius:50%;display:inline-grid;place-items:center;font-size:12px;font-weight:700;line-height:1}
.zg-card-verdict.ok strong::before{content:"✓";background:var(--zg-mark-ok);color:var(--zg-green)}
.zg-card-verdict.bad strong::before{content:"✕";background:var(--zg-mark-bad);color:var(--zg-danger)}
.zg-card-verdict.warn strong::before{content:"!";background:var(--zg-mark-none);color:var(--zg-warning)}
.zg-card-verdict.skip strong::before{content:"–";background:var(--zg-mark-skip);color:var(--zg-muted)}
.zg-topic-advice,.zg-lesson-answer{background:none;border:0;border-radius:0;padding:0;margin:0 0 30px}
.zg-card-body>.zg-topic-advice,.zg-card-body>.zg-lesson-answer{margin:0 0 30px}
.zg-topic-advice>h3,.zg-lesson-answer>h3{font-size:19px;font-weight:700;margin:0 0 8px}
.zg-lesson-answer>p,.zg-solution-answer{font-family:var(--zg-serif);font-size:17.5px;line-height:1.9;color:var(--zg-ink)}
.zg-solution-steps>li{padding:0 0 24px 46px}
.zg-solution-steps>li:before{display:block;border:0;background:none;width:auto;height:auto;border-radius:0;top:-1px;font:700 24px/1 var(--zg-serif);color:var(--zg-blue)}
.zg-solution-steps h4{font-size:16px;font-weight:700;margin:0 0 4px}
.zg-step-instruction{font-family:var(--zg-serif);font-size:17px;line-height:1.9;color:var(--zg-ink)}
.zg-solution-supported{color:var(--zg-green);font-weight:700}
.zg-solution-supported::before{content:"✓ "}
.zg-badge,.zg-badge.ok,.zg-badge.bad,.zg-badge.none,.zg-badge.skip,.zg-badge.author{background:none;padding:0;border-radius:0;font-size:12.5px;font-weight:700;margin-right:10px}
.zg-badge.ok::before{content:"✓ "}
.zg-badge.bad::before{content:"✕ "}
.zg-badge.none::before{content:"? "}
.zg-badge.skip::before{content:"– "}
.zg-lesson-prose{font-family:var(--zg-serif);font-size:16.5px;line-height:1.9;color:var(--zg-ink)}
.zg-annotation,.zg-annotation.supported,.zg-annotation.danger,.zg-annotation.warning,.zg-annotation.neutral{background:none;border:0;border-left:2px solid #C8D3E1;border-radius:0;box-shadow:none;padding:4px 0 4px 16px}
.zg-annotation.supported{border-left-color:var(--zg-green)}
.zg-annotation.danger{border-left-color:var(--zg-danger)}
.zg-annotation.warning{border-left-color:#D9A43A}
.zg-pill{border-radius:4px}
.zg-card-maturity{border-top-color:var(--zg-line)}

/* ===== 添加材料、结论库、教程、弹窗 ===== */
.zg-material{border-radius:6px;box-shadow:var(--zg-sheet)}
.zg-field input,.zg-field textarea,.zg-field select{background:#fff;border-color:#CBD5E1;border-radius:6px}
.zg-field input:focus,.zg-field textarea:focus{border-color:var(--zg-blue);box-shadow:0 0 0 3px rgba(29,91,214,.14);outline:none}
.zg-node-card{border:0;border-radius:6px;box-shadow:var(--zg-sheet)}
.zg-node-card.l3{box-shadow:inset 3px 0 0 var(--zg-green),var(--zg-sheet)}
.zg-node-card.quasi{box-shadow:inset 3px 0 0 var(--zg-blue),var(--zg-sheet)}
.zg-guide{border-radius:6px;box-shadow:var(--zg-sheet)}
dialog{border-radius:10px}
.zg-node-search>span{white-space:nowrap;flex:none;font-size:13px;color:var(--zg-muted)}
.zg-follow{background:#F6F8FA;border:1px solid var(--zg-line);border-top:1px solid var(--zg-line);border-radius:6px}
.zg-follow-heading h2{font-family:var(--zg-serif)}

@media (max-width:760px){
  .zg-intro.zg-intro-v48{grid-template-columns:1fr;gap:56px;padding:20px 0 40px}
  .zg-intro-v48 h1{font-size:32px}
  .zg-intro-v48 .zg-intro-copy>p{font-size:15.5px;margin-bottom:22px}
  .zg-slip{padding:24px 20px 20px}
  .zg-intro .zg-slip .zg-slip-text{font-size:17px;line-height:2}
  .zg-slip-fox{width:78px;top:-42px;right:14px}
  .zg-slip-notes div{grid-template-columns:86px minmax(0,1fr)}
  .zg-steps li{padding:16px 0 16px 34px}
  .zg-steps li::before{left:2px;top:14px}
  .zg-steps li+li{border-left:0;border-top:1px solid var(--zg-line)}
  .zg-hot{padding:18px 18px 12px}
  .zg-example-grid{grid-template-columns:1fr}
  .zg-example{grid-template-columns:72px minmax(0,1fr)}
  .zg-library{padding:4px 18px 14px}
  .zg-reader{padding:12px 18px 32px;margin:0 -4px}
  .zg-reader-heading{padding:20px 0 18px}
  .zg-reader-heading h1{font-size:26px}
  .zg-preview .zg-reading-layout{padding:18px 16px 26px}
  .zg-card-body{padding:0 0 24px}
  .zg-question-card>summary h2{font-size:18px}
  .zg-topic-advice,.zg-lesson-answer{padding:0}
  .zg-solution-steps>li{padding-left:36px}
  .zg-step-instruction{font-size:16px}
  .zg-lesson-answer>p,.zg-solution-answer{font-size:16.5px}
}
@media (prefers-reduced-motion:reduce){.zg-status-chip.pending .dot{animation:none}}
</style>
'''


def apply(s):
    m = re.search(r'    const hero=`<section class="zg-intro">[\s\S]*?</section>`;\n', s)
    if not m:
        raise AssertionError('v48：找不到首页主视觉')
    art = re.search(r'<img src="(data:image/svg\+xml;base64,[A-Za-z0-9+/=]+)" alt="小狐狸在收藏夹旁阅读" class="zg-hero-art">', m.group(0))
    if not art:
        raise AssertionError('v48：找不到首页插图')
    s = s[:m.start()] + HERO.replace('__ART__', art.group(1)) + s[m.end():]
    # 首页去掉标题上方多余的小标签，示例去掉箭头
    s = rep(s, '<p class="zg-kicker">示例</p>', '')
    s = rep(s, '<p class="zg-kicker">保存在这个浏览器</p>', '')
    s = rep(s, "<small${e.live?.solutionExample?' class=\"zg-example-full\"':''}>${e.live?.solutionExample?'含完整步骤与核查结果 →':'查看原句整理 →'}</small>",
            "${e.live?.solutionExample?'<small class=\"zg-example-full\">含完整步骤与核查结果</small>':''}")
    s = rep(s, '</head>', CSS + '</head>')
    return s
