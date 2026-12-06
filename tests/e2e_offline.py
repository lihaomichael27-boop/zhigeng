"""离线演示模式端到端测试：不连后端打开 index.html，走完整条主流程。

页面用测试自带的本机静态服务器打开（只发文件，没有 /api，页面和双击打开一样进入离线演示模式）。
直接用 file:// 打开时，这个测试环境里的 Chrome 刷新后偶尔会丢掉刚写进本地存储的数据，会让「刷新后还在」这类检查时好时坏。

用法：python3 tests/e2e_offline.py /绝对路径/index.html
需要：pip install playwright，并有 Chrome/Chromium（默认 /usr/bin/google-chrome）。
"""
import asyncio, functools, http.server, os, re, socketserver, sys, threading
from playwright.async_api import async_playwright

FILE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'index.html'))


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


_srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(_Quiet, directory=os.path.dirname(FILE)))
threading.Thread(target=_srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/%s' % (_srv.server_address[1], os.path.basename(FILE))
CHROME = os.environ.get('CHROME_PATH', '/usr/bin/google-chrome')
results = []
OWN_MODE = "try{localStorage.getItem('zhigeng-mode-v1')||localStorage.setItem('zhigeng-mode-v1','own')}catch(e){}"


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (('  — ' + detail) if detail and not ok else ''))


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, headless=True, args=['--no-sandbox'])
        main_ctx = await browser.new_context(viewport={'width': 1280, 'height': 900})
        await main_ctx.add_init_script(OWN_MODE)  # 主流程按「已选过我的知乎」走；开场选择页在最后单独测
        page = await main_ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        await page.goto(URL)
        await page.wait_for_timeout(600)

        chip = await page.locator('.zg-lib-status .zg-status-chip').inner_text()
        check('首页显示离线演示模式状态', '离线演示模式' in chip, chip)
        check('离线模式下不显示在线知乎账号授权入口', await page.locator('[data-zg="zf-connect"], .zg-zf-pill').count() == 0)
        check('新用户首页不再出现知识节点升级引导', await page.locator('.zg-node-banner').count() == 0)

        # 0) 收藏夹首页（v52）
        ftitle = await page.locator('.zg-lib-ftitle h2').inner_text()
        check('新用户默认看到「示例收藏夹」', ftitle == '示例收藏夹', ftitle)
        check('首页主按钮是「收藏并整理核查」', (await page.locator('#zg-lib-run').inner_text()) == '收藏并整理核查')
        tabs = await page.locator('.zg-lib-tab').all_inner_texts()
        check('示例的状态和计划书一致：6 篇有说法不符、4 篇都有依据', '有说法不符 6' in tabs and '都有依据 4' in tabs and not any('可以照做' in t for t in tabs), str(tabs))
        check('示例先显示 8 篇，可以展开', await page.locator('.zg-lib-row').count() == 8)
        first_fix = await page.locator('.zg-lib-row >> nth=0').locator('.zg-lib-fix').inner_text()
        check('有说法不符的文章直接露出更正和「提醒作者」', 'XLOOKUP 有 5 个参数' in first_fix and '官方共 6 个' in first_fix and '提醒作者' in first_fix, first_fix)
        await page.click('[data-zg="lib-expand"]')
        check('展开后显示全部 16 篇', await page.locator('.zg-lib-row').count() == 16)
        await page.click('.zg-lib-row >> nth=0 >> .zg-lib-title')
        await page.wait_for_selector('dialog[open] .zg-lib-exg')
        ex_modal = await page.locator('dialog[open]').inner_text()
        check('点示例文章打开真实核查结果', '与资料不符 · 2' in ex_modal and '资料怎么说' in ex_modal and '8 处关键说法' in ex_modal, ex_modal[:120])
        await page.click('dialog[open] [data-zg="lib-ex-remind"]')
        ex_draft = await page.locator('#zg-lib-draft').input_value()
        check('示例文章能生成提醒作者的评论草稿', '原文说' in ex_draft and 'support.microsoft.com' in ex_draft, ex_draft[:80])
        await page.click('dialog[open] [data-zg="modal-close"]')
        # 收藏夹封面流（v53）
        covers = await page.locator('.zg-cf-slab').count()
        center = await page.locator('.zg-cf-slab[aria-current="true"]').get_attribute('aria-label')
        check('收藏夹排成封面流：全部收藏、我的收藏、示例收藏夹、新建收藏夹', covers == 4 and '示例收藏夹' in center, f'{covers} {center}')
        await page.focus('.zg-cf-stage')
        await page.keyboard.press('ArrowLeft')
        await page.wait_for_timeout(500)
        check('键盘 ← 切到上一个收藏夹，下面的列表跟着换', (await page.locator('.zg-lib-ftitle h2').inner_text()) == '我的收藏')
        box = await page.locator('.zg-cf-stage').bounding_box()
        await page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        await page.mouse.down()
        for k in range(1, 9):
            await page.mouse.move(box['x'] + box['width'] / 2 - k * 22, box['y'] + box['height'] / 2)
            await page.wait_for_timeout(40)
        await page.mouse.up()
        await page.wait_for_timeout(600)
        check('按住拖动可以切换收藏夹', (await page.locator('.zg-lib-ftitle h2').inner_text()) == '示例收藏夹')
        card = await page.locator('.zg-cf-card').inner_text()
        check('封面中间的卡片显示当前收藏夹的几篇收藏和状态', '示例收藏夹' in card and '处与资料不符' in card, card[:80])
        # 封面卡片（v62）：文章列表、自定义颜色
        rows_n = await page.locator('.zg-cf-card .zg-cf-plist .zg-cf-prow').count()
        more = await page.locator('.zg-cf-card .zg-cf-more').inner_text()
        sc = await page.evaluate("(()=>{const l=document.querySelector('.zg-cf-card .zg-cf-plist');return [l.scrollHeight>l.clientHeight+20, getComputedStyle(l).overflowY, l.clientHeight]})()")
        check('封面卡片按收藏顺序列出全部 16 篇，露出前 3 篇，其余在卡片里往下滚', rows_n == 16 and '还有 13 篇' in more and sc[0] and sc[1] == 'auto', f'{rows_n} {more} {sc}')
        await page.click('.zg-cf-card .zg-cf-colorbtn')
        check('点「颜色」打开取色面板', await page.locator('.zg-cf-card .zg-cf-pop').is_visible())
        await page.evaluate("(()=>{const i=document.querySelector('.zg-cf-card [data-cf-color]');i.value='#f5e6a3';i.dispatchEvent(new Event('input',{bubbles:true}));})()")
        saved = await page.evaluate("JSON.parse(localStorage.getItem('zhigeng-cf-colors-v1')||'{}').ex")
        light = await page.evaluate("document.querySelector('.zg-cf-card').classList.contains('is-light')")
        front = await page.evaluate("getComputedStyle(document.querySelector('.zg-cf-slab[aria-current=\"true\"] .front')).backgroundImage")
        check('任意取色后封面马上变色并记在浏览器里；颜色浅时卡片文字换成深色', saved == '#f5e6a3' and light and '245, 230, 163' in front, f'{saved} {light} {front[:70]}')
        await page.click('.zg-cf-card [data-cf="color-reset"]')
        reset_ok = await page.evaluate("!('ex' in JSON.parse(localStorage.getItem('zhigeng-cf-colors-v1')||'{}')) && !document.querySelector('.zg-cf-card').classList.contains('is-light')")
        check('「恢复默认」改回原来的配色', reset_ok)
        await page.keyboard.press('Escape')
        check('Esc 收起取色面板', await page.locator('.zg-cf-card .zg-cf-pop').is_hidden())
        await page.click('.zg-cf-card .zg-cf-prow >> nth=0')
        await page.wait_for_selector('dialog[open] .zg-lib-exg')
        check('点封面卡片里的文章，打开它的核查结果', 'MacBook' in await page.locator('dialog[open]').inner_text())
        await page.click('dialog[open] [data-zg="modal-close"]')
        await page.fill('#zg-lib-input', 'https://example.com/a\nhttps://zhuanlan.zhihu.com/p/26862747219')
        hint = await page.locator('#zg-lib-hint').inner_text()
        run_label = await page.locator('#zg-lib-run').inner_text()
        check('一次粘两个链接：分别说明，按钮变成「收藏 2 篇」', '识别到 2 个链接' in hint and '专栏' in hint and run_label == '收藏 2 篇' and await page.locator('#zg-lib-only').is_hidden(), f'{hint} / {run_label}')
        await page.click('#zg-lib-run')
        await page.wait_for_timeout(200)
        pills = await page.locator('.zg-lib-pill').all_inner_texts()
        check('收藏后出现在「我的收藏」，专栏标「需补正文」', (await page.locator('.zg-lib-ftitle h2').inner_text()) == '我的收藏' and sorted(pills) == sorted(['需补正文', '未整理']), str(pills))
        await page.wait_for_timeout(400)  # 给浏览器一点时间把刚写入的收藏落盘，再刷新
        await page.reload()
        await page.wait_for_timeout(500)
        _rc = await page.locator('.zg-lib-row').count(); _ft = await page.locator('.zg-lib-ftitle h2').inner_text()
        check('收藏保存在浏览器里，刷新后还在', _rc == 2 and _ft == '全部收藏', f'{_rc} {_ft}')
        await page.evaluate("document.querySelector('[data-zg=\"lib-cf-new\"]').click()")
        await page.wait_for_timeout(500)
        await page.click('.zg-cf-card [data-zg="new-folder"]')
        await page.fill('#zg-new-folder', '测试夹')
        await page.click('dialog[open] [data-zg="folder-save"]')
        await page.wait_for_timeout(200)
        check('新建收藏夹后直接切到这个收藏夹', (await page.locator('.zg-lib-ftitle h2').inner_text()) == '测试夹')
        await page.evaluate("document.querySelector('[data-zg=\"lib-folder\"][data-folder=\"\"]').click()")
        await page.wait_for_timeout(500)
        await page.click('.zg-lib-row >> nth=0 >> [data-zg="lib-pick"]')
        check('勾选后出现批量操作条', '整理核查所选 1 篇' in await page.locator('.zg-lib-selbar').inner_text())
        await page.click('[data-zg="lib-move-toggle"]')
        await page.click('[data-zg="lib-move"][data-folder="测试夹"]')
        await page.wait_for_timeout(200)
        moved = await page.locator('[data-zg="lib-folder"][data-folder="测试夹"] .n').inner_text()
        check('勾选的收藏可以移到别的收藏夹', moved == '1', moved)
        await page.fill('#zg-lib-input', '升级到 pandas 2.0 后 df.append 会报错，改成 pd.concat 就行。')
        check('只粘一篇时显示「只收藏」和「收藏并整理核查」', await page.locator('#zg-lib-only').is_visible() and (await page.locator('#zg-lib-run').inner_text()) == '收藏并整理核查')
        await page.click('#zg-lib-run')
        await page.wait_for_function("location.hash.startsWith('#draft=')")
        lib_text = await page.evaluate("[...document.querySelectorAll('textarea')].map(t => t.value).join('|')")
        check('「收藏并整理核查」直接带着正文进入整理页', 'pd.concat' in lib_text)
        await page.evaluate("location.hash = ''")
        await page.wait_for_timeout(300)
        cont = await page.locator('.zg-lib-cont').inner_text()
        check('首页右栏出现「继续上次的整理」', '继续上次的整理' in cont, cont[:60])
        await page.click('.zg-lib-cont [data-zg="delete-draft"]')
        await page.click('dialog[open] [data-zg="delete-draft-confirm"]')
        await page.wait_for_timeout(200)
        shown = await page.evaluate('''()=>{const b=document.querySelector('[data-zg="lib-del-pending"]');if(!b)return false;for(let e=b;e&&e!==document.body;e=e.parentElement){const c=getComputedStyle(e);if(c.display==='none'||c.visibility==='hidden'||c.opacity==='0')return false;}return true;}''')
        check('待整理的收藏在列表里能看到「移除」（不是透明的）', shown)
        for _ in range(3):
            if await page.locator('[data-zg="lib-del-pending"]').count() == 0:
                break
            await page.locator('[data-zg="lib-del-pending"]:visible').first.click()
            await page.wait_for_timeout(150)
        check('移除收藏后回到空的收藏夹', await page.locator('[data-zg="lib-del-pending"]').count() == 0)
        await page.click('[data-zg="lib-ex-show"]')
        await page.click('[data-zg="lib-ex-hide"]')
        check('可以隐藏示例收藏夹，左栏下方能重新显示', await page.locator('[data-zg="lib-folder"][data-folder="__example__"]').count() == 0 and await page.locator('.zg-lib-tools [data-zg="lib-ex-show"]').count() == 1)
        await page.click('.zg-lib-tools [data-zg="lib-ex-show"]')

        # 1) 示例材料 → 分析 → 预览
        await page.click('header [data-zg="new"]')
        await page.click('[data-zg="fill-demo-article"]')
        note = await page.locator('.zg-service-note').inner_text()
        check('编辑页说明如实写明不调用模型', '不调用模型' in note, note[:80])
        await page.click('[data-zg="analyze"]')
        await page.wait_for_selector('[data-zg="confirm-analysis"]', timeout=10000)
        preview = await page.locator('main').inner_text()
        check('分析结果没有把 2.0 切碎', '2. 0' not in preview and 'pandas 2.0 及更高版本' in preview)
        check('问题卡沿用用户的问题', 'pandas 升级后 append 报错怎么改写？' in preview)
        check('整理说明标明离线演示模式', '离线演示模式' in preview)
        check('预览里每张问题卡顶部有核查总结', await page.locator('.zg-card-verdict').count() >= 1)
        await page.click('[data-zg="confirm-analysis"]')
        await page.wait_for_function("location.hash.startsWith('#note=')")
        await page.wait_for_timeout(300)
        verdict = await page.locator('.zg-card-verdict').first.inner_text()
        check('离线时卡片总结如实写明本轮未核查', '本轮未核查' in verdict, verdict)
        check('只有一个问题时不再重复显示卡片标题', await page.locator('.zg-question-card.solo').count() == 1)
        check('有答案时原文要点默认收起', await page.locator('details.zg-card-extra:not([open])').count() >= 1)
        check('离线时未核查的说法收进「风险提示」，思考过程默认收起', await page.locator('.zg-j-risks .zg-j-risk').count() >= 1 and await page.locator('.zg-j-risks .zg-j-think:not([hidden])').count() == 0)
        tog = page.locator('.zg-j-risks [data-zg="j-think"]').first
        await tog.click()
        await page.wait_for_timeout(150)
        think_txt = await page.locator('.zg-j-risks .zg-j-think:not([hidden])').first.inner_text()
        check('点「查看思考过程」展开：收藏里的说法、查到的资料怎么说、为什么不下结论', '收起思考过程' in await tog.inner_text() and '收藏里的说法' in think_txt and '为什么不下结论' in think_txt, think_txt[:80])
        await tog.click()
        check('结果页不再有左侧目录栏', await page.locator('.zg-toc').count() == 0)
        check('未读范围提示收成一行小字（不再是大块警告）', await page.locator('.zg-reading-layout ~ .zg-alert, main > .zg-alert').count() == 0 and await page.locator('details.zg-scope-note').count() <= 1)

        # 2) 笔记页：只差一步 → 20 秒确认 → 可靠结论
        strip = await page.locator('.zg-card-maturity').first.inner_text()
        check('两份独立材料直接进入「只差一步」', '只差一步' in strip, strip)
        await page.click('.zg-card-maturity [data-zg="node-check-open"]')
        await page.wait_for_selector('dialog[open] [data-zg="node-confirm-independent"]')
        await page.click('dialog[open] [data-zg="node-confirm-independent"]')
        await page.wait_for_timeout(300)
        strip = await page.locator('.zg-card-maturity').first.inner_text()
        check('确认后在笔记页升为可靠结论（如实标注未外部核实）', '可靠结论' in strip and '未外部核实' in strip, strip)
        waiting = page.locator('.zg-reader-heading [data-zg="service-info"]')
        check('离线时不显示无法完成的「继续核查」，改为「待联网核查」', await waiting.count() == 1 and await page.locator('[data-zg="continue-checks"]').count() == 0)

        # 3) 追问：只引原句
        await page.fill('#zg-follow-question', '循环里要怎么合并才不慢？')
        await page.click('#zg-follow button[type="submit"]')
        await page.wait_for_selector('.zg-follow-turn', timeout=5000)
        turn = await page.locator('.zg-follow-turn').last.inner_text()
        check('离线追问返回原文相关句', '一次性合并' in turn, turn[:120])
        small = await page.locator('#zg-follow small').inner_text()
        check('追问说明不再写死 DeepSeek', 'DeepSeek' not in small and '离线' in small, small)
        check('追问区标题照样板：「还有疑问？追问这份整理」', '还有疑问？追问这份整理' in await page.locator('#zg-follow h2').inner_text())
        chip = page.locator('#zg-follow .zg-follow-chip').first
        chip_text = await chip.inner_text()
        await chip.click()
        check('点推荐问题，填进追问框（不直接发送）', (await page.locator('#zg-follow-question').input_value()) == chip_text and len(chip_text) > 4, chip_text)
        await page.fill('#zg-follow-question', '')

        # 4) 代码沙箱
        async def reveal_exec():
            # 「测试这段代码」在收起的「思考过程／核查细节」里：像用户一样先点开
            await page.evaluate('''()=>{let el=document.querySelector('[data-zg="execute"]');while(el){if(el.tagName==='DETAILS')el.open=true;if(el.hidden){const t=document.querySelector('[aria-controls="'+el.id+'"]');if(t)t.click();else el.hidden=false;}el=el.parentElement;}}''')
        await reveal_exec()
        exec_btn = page.locator('[data-zg="execute"]').first
        check('教程类原句提供「测试这段代码」', await exec_btn.count() > 0)
        async def run(code, expected=''):
            await reveal_exec()
            await exec_btn.click()
            await page.wait_for_selector('dialog[open] #zg-run-code')
            await page.fill('#zg-run-code', code)
            await page.fill('#zg-run-expected', expected)
            await page.check('#zg-run-confirm')
            await page.click('dialog[open] [data-zg="execute-run"]')
            await page.wait_for_selector('dialog[open] .zg-run-result', timeout=8000)
            out = await page.locator('dialog[open] .zg-run-result').inner_text()
            await page.click('dialog[open] [data-zg="modal-close"] >> nth=0')
            return out
        out = await run('var s=0;for(var i=1;i<=4;i++){s+=i;}console.log(s);', '10')
        check('沙箱运行并判定通过', '符合预期' in out and '10' in out, out[:120])
        out = await run('fetch("https://example.com");')
        check('沙箱里没有网络能力', '异常' in out or 'not a function' in out or 'undefined' in out, out[:160])
        out = await run('localStorage.setItem("x","1")')
        check('沙箱里不能访问页面存储', '异常' in out, out[:160])
        out = await run('while(true){}')
        check('死循环 3 秒后被强制停止', '3 秒' in out or '超时' in out, out[:160])

        # 5) 查找补充依据：离线如实说明 + 手动粘贴
        await page.evaluate('''()=>{let el=document.querySelector('[data-zg="search-evidence"]');while(el){if(el.tagName==='DETAILS')el.open=true;el=el.parentElement;}}''')
        await page.locator('[data-zg="search-evidence"]').first.click()
        await page.wait_for_selector('dialog[open] #zg-manual-src-text')
        body = await page.locator('dialog[open]').inner_text()
        check('离线时不显示伪造的检索结果', '不会显示任何模拟结果' in body and 'support.apple.com' not in body)
        await page.fill('#zg-manual-src-title', 'pandas.concat 官方文档')
        await page.fill('#zg-manual-src-url', 'https://pandas.pydata.org/docs/reference/api/pandas.concat.html')
        await page.fill('#zg-manual-src-text', 'Concatenate pandas objects along a particular axis.')
        await page.click('dialog[open] [data-zg="source-manual-admit"]')
        await page.wait_for_function("location.hash.startsWith('#draft=')")
        mats = await page.locator('.zg-material').count()
        check('手动依据作为第 3 份材料加入并勾选', mats == 3 and await page.locator('.zg-material input[data-select]:checked').count() == 3, str(mats))
        await page.click('[data-zg="home"] >> nth=0')

        # 6) 单篇材料 → L1 → 去知乎找同题回答（离线提示 + 手动补一篇）
        await page.click('header [data-zg="new"]')
        await page.fill('[data-material-field="title"]', '如何制作一张地铁线路图？')
        await page.fill('[data-material-field="text"]', '改编线路和站点的相对位置，使乘客更容易顺着线条看清各站如何相连与换乘。示意图上相邻的两个站，地面距离未必近。')
        check('自己粘贴的正文不用再勾选范围确认', await page.locator('[data-reading-confirm]:visible').count() == 0)
        await page.click('[data-zg="analyze"]')
        await page.wait_for_selector('[data-zg="confirm-analysis"]', timeout=10000)
        await page.click('[data-zg="confirm-analysis"]')
        await page.wait_for_function("location.hash.startsWith('#note=')")
        second = page.locator('.zg-card-maturity [data-zg="zhihu-second"]')
        check('单源卡片提供「去知乎找同题回答」', await second.count() == 1)
        await second.click()
        body = await page.locator('dialog[open]').inner_text()
        check('离线时检索弹窗如实说明且无模拟结果', '离线演示模式' in body and '不会' in body)
        await page.click('dialog[open] [data-zg="zhihu-manual-add"]')
        await page.wait_for_function("location.hash.startsWith('#draft=')")
        check('手动补第 2 篇：材料清单多一篇空白材料', await page.locator('.zg-material').count() == 2)
        await page.click('[data-zg="home"] >> nth=0')

        # 7) 知识节点：默认显示自己的笔记
        await page.click('header [data-zg="nodes"]')
        await page.wait_for_timeout(300)
        nodes = await page.locator('main').inner_text()
        check('知识节点默认展示个人笔记（不是演示数据）', '用示例体验升级流程' in nodes and 'pandas 升级后 append 报错怎么改写？' in nodes)
        check('评测功能收进「评测工具」，默认不露出', await page.locator('.zg-eval-tools:not([open])').count() == 1 and await page.locator('[data-tab="v05"]').count() == 0)
        dup = await page.evaluate('''()=>[...document.querySelectorAll('.zg-node-summary-list')].filter(box=>{const ps=[...box.querySelectorAll('p')].map(p=>p.innerText);const claim=(ps.find(t=>t.startsWith('怎么办'))||'').replace(/^[^：]*：/,'');const ce=(ps.find(t=>t.startsWith('注意避坑'))||'').replace(/^[^：]*：/,'');return ce&&claim&&(claim.includes(ce)||ce.includes(claim));}).length''')
        check('知识节点卡片的「注意避坑」不再重复「怎么办」', dup == 0, str(dup))
        check('个人可靠结论出现在 L3 区', await page.locator('.zg-node-card.l3').count() >= 1)
        l3 = page.locator('.zg-node-card.l3').first
        check('可靠结论卡能看到结论和「查看原笔记」', await l3.locator('.zg-node-summary-list:visible').count() == 1 and await l3.locator('[data-zg="node-open-note"]:visible').count() == 1)
        await page.click('[data-zg="toggle-node-demo"] >> nth=0')
        await page.wait_for_timeout(200)
        check('可切换到示例模式', '示例模式' in await page.locator('main').inner_text())
        await page.click('[data-zg="toggle-node-demo"] >> nth=0')
        await page.wait_for_timeout(400)
        await page.reload()
        await page.wait_for_timeout(500)
        check('在知识节点页面刷新后仍显示个人笔记', '用示例体验升级流程' in await page.locator('main').inner_text())

        # 7b) 示例：先给答案和步骤，状态一致
        await page.goto(URL + '#example/iphone')
        await page.wait_for_timeout(500)
        card = page.locator('.zg-card-body').first
        verdict = await card.locator('.zg-card-verdict').inner_text()
        check('示例卡片顶部总结：4 个步骤都有资料支持', '4 个步骤都有资料支持' in verdict, verdict)
        order = await page.evaluate('''()=>{const body=document.querySelector('.zg-card-body');const steps=body.querySelector('.zg-solution-steps');const section=body.querySelector('.zg-section, .zg-j-sec');return steps&&section?(steps.compareDocumentPosition(section)&Node.DOCUMENT_POSITION_FOLLOWING?'steps-first':'section-first'):'missing';}''')
        check('示例卡片先给步骤，再附原文整理', order == 'steps-first', order)
        strip = await card.locator('.zg-card-maturity').inner_text()
        check('步骤都有资料支持时不再显示自相矛盾的「待补全」', '待补全' not in strip and '继续补充一条' not in strip, strip)

        # 8) 云空间：随机恢复码，本机模拟如实说明
        await page.click('[data-zg="cloud"]')
        cloud_text = await page.locator('main').inner_text()
        check('云空间页说明只是本机模拟', '本机模拟' in cloud_text)
        await page.click('[data-zg="cloud-create"]')
        await page.wait_for_timeout(400)
        code = await page.locator('#zg-cloud-code').input_value()
        check('恢复码为随机 64 位十六进制', re.fullmatch(r'[0-9a-f]{64}', code) is not None and code != '3a18f6d4b29e07c5' * 4, code)

        # 9) 服务状态弹窗
        await page.click('footer [data-zg="service-info"]')
        modal_text = await page.locator('dialog[open]').inner_text()
        check('服务状态弹窗说明如何开启完整能力', 'ZHIHU_ACCESS_SECRET' in modal_text and 'LLM_API_KEY' in modal_text)
        await page.click('dialog[open] [data-zg="modal-close"] >> nth=0')

        # 10) 使用教程包含两种模式说明
        await page.click('header [data-zg="guide"]')
        check('教程包含两种运行模式', '两种运行模式' in await page.locator('main').inner_text())

        # 11) 回到知乎：与资料不符的说法生成评论草稿（注入一篇已核查的笔记）
        import json as _json
        ev = {'id': 's1', 'title': 'Apple 支持：iPhone 的 USB-C 连接', 'url': 'https://support.apple.com/zh-cn/105099', 'quote': '使用符合 USB-C 标准的 USB-C 连接线', 'sourceType': 'official', 'retrievedAt': '2026-11-29T02:00:00Z'}
        q = '使用Lightning至USB电缆将设备插入计算机。'
        bf_note = {'id': 'n-backflow', 'title': 'iPhone 备份教程核对', 'folder': '测试', 'version': 1, 'createdAt': '2026-11-29T02:00:00Z', 'updatedAt': '2026-11-29T02:00:00Z',
                   'materials': [{'id': 'm1', 'title': '如何正确备份iPhone、iPad和Mac', 'url': 'https://zhuanlan.zhihu.com/p/362245759', 'author': '知乎专栏教程', 'text': q + '连接设备后，在访达侧栏选中 iPhone，再点击立即备份。', 'reading': {'status': 'read', 'complete': True, 'notices': []}}],
                   'live': {'topics': [{'id': 't1', 'title': '用 Mac 备份 iPhone', 'items': [{'materialId': 'm1', 'quote': q, 'summary': '连接线'}], 'checkIds': ['c1'],
                                        'sections': [{'heading': '连接设备', 'paragraphs': [{'id': 'p1', 'text': '原教程用 Lightning 线连接电脑。', 'citations': [{'materialId': 'm1', 'quote': q}], 'grounding': {'status': 'supported'}}]}]}],
                            'checks': [{'id': 'c1', 'type': 'tutorial', 'materialId': 'm1', 'quote': q, 'claim': q, 'status': 'adjust', 'applicability': 'not_applicable', 'condition': 'iPhone 15 及以后', 'reason': 'iPhone 15 起改用 USB-C 接口，Lightning 线插不上。', 'evidence': [ev], 'alternative': 'iPhone 15 及以后改用支持数据传输的 USB-C 连接线。', 'alternativeEvidence': [ev], 'execution': {'status': 'not_run'}}],
                            'notices': [], 'candidates': []}}
        bf_ctx = await browser.new_context(viewport={'width': 1280, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
        await bf_ctx.add_init_script("localStorage.setItem('zhigeng-liukanshan-notes-v1', %s)" % _json.dumps(_json.dumps({'notes': [bf_note], 'revision': 1, 'schemaVersion': 1})))
        await bf_ctx.add_init_script(OWN_MODE)
        bf = await bf_ctx.new_page()
        bf.on('pageerror', lambda e: errors.append(str(e)))
        await bf.goto(URL + '#note=n-backflow')
        await bf.wait_for_timeout(600)
        banner = await bf.locator('.zg-j-banner').inner_text()
        check('顶部一行状态提示写明几处需要更正，并能跳到那一栏', '1 处说法和资料对不上' in banner and await bf.locator('.zg-j-banner a[data-zg-scroll="fix-0"]').count() == 1, banner)
        old_txt = await bf.locator('.zg-j-fix .zg-j-old').inner_text()
        new_txt = await bf.locator('.zg-j-fix .zg-j-new').inner_text()
        check('「核对后需要更正」：划掉收藏里的写法，给出核对后应该是', bf_note['live']['checks'][0]['quote'] in old_txt and 'USB-C' in new_txt and await bf.locator('.zg-j-fixes').count() == 1, old_txt + ' / ' + new_txt)
        check('更正卡带「写评论提醒作者」和依据编号，核查细节默认收起', await bf.locator('.zg-j-fix-foot [data-zg="author-note"]').count() == 1 and await bf.locator('.zg-j-fix-foot .zg-btn.citation').count() >= 1 and await bf.locator('.zg-j-detail[hidden]').count() == 1)
        await bf.click('.zg-j-fix-foot [data-zg="author-note"]')
        draft = await bf.locator('#zg-backflow-text').input_value()
        href = await bf.locator('[data-zg="backflow-copy-open"]').get_attribute('href')
        check('评论草稿写明原句、现在的说法和依据链接', '原文：「使用Lightning至USB电缆' in draft and '现在：iPhone 15' in draft and 'https://support.apple.com/zh-cn/105099' in draft, draft)
        check('「复制并打开原文」指向原知乎文章', href == 'https://zhuanlan.zhihu.com/p/362245759', str(href))
        await bf.click('[data-zg="backflow-copy"]')
        await bf.wait_for_timeout(200)
        check('「只复制」把草稿复制到剪贴板', (await bf.evaluate('navigator.clipboard.readText()')) == draft)
        await bf_ctx.close()

        # 开场选择页、示例模式、模式切换（v63）
        ob_ctx = await browser.new_context(viewport={'width': 1280, 'height': 900})
        ob = await ob_ctx.new_page()
        ob.on('pageerror', lambda e: errors.append(str(e)))
        await ob.goto(URL)
        await ob.wait_for_timeout(900)
        check('第一次打开先出现开场选择页：两个选项，没选之前不能继续', await ob.locator('#zg-onboard .zg-ob-opt[role="radio"]').count() == 2 and await ob.locator('#zg-onboard .zg-ob-go').is_disabled())
        check('开场选择页打开时，后面的页面不能点也不能用 Tab 走到', await ob.evaluate("document.querySelector('#app').inert===true"))
        await ob.keyboard.press('ArrowRight')
        await ob.wait_for_timeout(100)
        own_on = await ob.locator('.zg-ob-opt[data-ob="own"]').get_attribute('aria-checked')
        go_label = await ob.locator('.zg-ob-go').inner_text()
        check('键盘 → 选中「连接自己的知乎」；离线时按钮写「进入我的知乎」', own_on == 'true' and go_label == '进入我的知乎', f'{own_on} {go_label}')
        await ob.click('.zg-ob-opt[data-ob="demo"]')
        go_label = await ob.locator('.zg-ob-go').inner_text()
        check('点「以示例模式开始」后按钮变成「进入示例模式」', go_label == '进入示例模式' and (await ob.locator('.zg-ob-opt[data-ob="demo"]').get_attribute('aria-checked')) == 'true', go_label)
        await ob.click('.zg-ob-go')
        await ob.wait_for_timeout(1800)
        mode = await ob.evaluate("localStorage.getItem('zhigeng-mode-v1')")
        check('进入示例模式：刷新后不再弹选择页，顶部切换停在「示例模式」', mode == 'demo' and await ob.locator('#zg-onboard').count() == 0 and (await ob.locator('.zg-mode-opt[data-mode="demo"]').get_attribute('aria-pressed')) == 'true', str(mode))
        check('进入示例模式后有提示，说明怎么切回', '示例模式' in await ob.locator('#toast').inner_text())
        names = await ob.locator('.zg-cf-slab .zg-cf-name').all_inner_texts()
        joined = ' '.join(names)
        check('示例模式预先放好 7 个主题收藏夹', all(f in joined for f in ['数码设备排障', 'Python 编程', '办公与效率', '电脑系统与软件', '图像设计', '地图与信息设计', '日常好奇与工具箱']) and '示例收藏夹' not in joined, joined)
        center = await ob.locator('.zg-cf-slab[aria-current="true"]').get_attribute('aria-label')
        drows = await ob.locator('.zg-cf-card .zg-cf-prow').all_inner_texts()
        check('示例模式默认停在「数码设备排障」，卡片里 5 篇、带知识节点和核查状态', '数码设备排障' in center and len(drows) == 5 and any('差一步' in t for t in drows) and any('处与资料不符' in t for t in drows), f'{center} {drows}')
        check('自己的数据没被动过（示例用另一套存储）', await ob.evaluate("localStorage.getItem('zhigeng-liukanshan-notes-v1')===null && localStorage.getItem('zhigeng-library-v1')===null"))
        await ob.click('.zg-cf-card .zg-cf-prow:has-text("差一步")')
        await ob.wait_for_timeout(500)
        check('点卡片里的「差一步」直接跳到知识节点页对应的卡片', ob.url.endswith('#nodes') and await ob.locator('.zg-node-card[id^="node-"]').count() >= 1)
        nsum = await ob.locator('.zg-n-sum').inner_text()
        check('示例模式的知识节点页有 3 条可靠结论、1 条差一步', re.search(r'3\s*可靠结论|可靠结论\s*3', nsum) is not None and re.search(r'1\s*差一步|差一步\s*1', nsum) is not None, nsum)
        await ob.goto(URL + '#note=demo-note-hanzi-tools')
        await ob.wait_for_timeout(700)
        check('示例笔记的知识节点条上有「知乎高赞回答」', await ob.locator('.zg-card-maturity [data-zg="hot-answers"]').count() >= 1)
        await ob.click('.zg-card-maturity [data-zg="hot-answers"] >> nth=0')
        await ob.wait_for_selector('dialog[open]')
        hot_off = await ob.locator('dialog[open]').inner_text()
        check('离线时「知乎高赞回答」如实说明查不了，不显示模拟结果', '离线演示模式' in hot_off and await ob.locator('dialog[open] .zg-hot-ans').count() == 0, hot_off[:80])
        await ob.click('dialog[open] [data-zg="modal-close"]')
        await ob.goto(URL + '#nodes')
        await ob.wait_for_timeout(600)
        check('知识节点页的可靠结论卡上也有「知乎高赞回答」', await ob.locator('.zg-node-card.l3 [data-zg="hot-answers"]').count() >= 1)
        await ob.goto(URL)
        await ob.wait_for_timeout(600)
        await ob.click('.zg-mode-opt[data-mode="own"]')
        await ob.wait_for_timeout(1800)
        own_title = await ob.locator('.zg-lib-ftitle h2').inner_text()
        check('点「我的知乎」切回自己的数据：新用户看到示例收藏夹，选择页不再出现', (await ob.evaluate("localStorage.getItem('zhigeng-mode-v1')")) == 'own' and await ob.locator('#zg-onboard').count() == 0 and own_title == '示例收藏夹', own_title)
        await ob.click('.zg-mode-opt[data-mode="demo"]')
        await ob.wait_for_timeout(1800)
        await ob.evaluate("localStorage.setItem('zhigeng-demo-cf-colors-v1', JSON.stringify({'f:图像设计':'#ff0000'}))")
        await ob.click('[data-zg="demo-reset"]')
        await ob.click('dialog[open] [data-zg="demo-reset-confirm"]')
        await ob.wait_for_timeout(1800)
        colors = await ob.evaluate("localStorage.getItem('zhigeng-demo-cf-colors-v1')")
        check('「恢复初始示例」把示例数据还原（自定义颜色回到预设）', '图像设计' not in (colors or '') and '数码设备排障' in (colors or '') and '恢复' in await ob.locator('#toast').inner_text(), str(colors))
        await ob.goto(URL + '#welcome')
        await ob.wait_for_timeout(900)
        check('地址后加 #welcome 可以再打开开场选择页（路演用）', await ob.locator('#zg-onboard').count() == 1)
        await ob.click('.zg-ob-opt[data-ob="demo"]')
        await ob.click('.zg-ob-go')
        await ob.wait_for_timeout(700)
        check('已在示例模式时再选示例，直接关掉选择页，不刷新', await ob.locator('#zg-onboard').count() == 0 and await ob.evaluate("document.querySelector('#app').inert===false"))
        await ob_ctx.close()

        # 本机静态服务器没有 /api，页面探测后台时的 404 不是脚本错误
        real_errors = [e for e in errors if 'favicon' not in e and 'Failed to load resource' not in e]
        check('页面没有脚本错误', not real_errors, ' | '.join(real_errors[:5]))
        await browser.close()

    failed = [r for r in results if not r[1]]
    print(f'\n{len(results) - len(failed)}/{len(results)} 项通过')
    sys.exit(1 if failed else 0)

asyncio.run(main())
