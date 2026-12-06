"""在线模式端到端测试：启动上游替身与 server.js，用浏览器走完整条在线流程，并直接校验接口行为。

用法：python3 tests/e2e_server.py
需要：Node.js 18+、pip install playwright，以及 Chrome/Chromium（默认 /usr/bin/google-chrome）。
"""
import asyncio, json, os, subprocess, sys, time, urllib.request, urllib.error, zipfile
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CHROME = os.environ.get('CHROME_PATH', '/usr/bin/google-chrome')
MOCK_PORT, APP_PORT = 9911, 8799
BASE = f'http://127.0.0.1:{APP_PORT}'
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  — ' + str(detail)[:300]) if detail and not ok else ''))


def http(method, path, body=None, headers=None, base=BASE):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method, headers={'Content-Type': 'application/json', **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'null')


def wait_port(port):
    for _ in range(100):
        try:
            urllib.request.urlopen(f'http://127.0.0.1:{port}/healthz' if port == APP_PORT else f'http://127.0.0.1:{port}/__log', timeout=1)
            return
        except Exception:
            time.sleep(0.1)
    raise SystemExit(f'port {port} not ready')


async def main():
    env = {**os.environ, 'PORT': str(APP_PORT), 'HOST': '127.0.0.1', 'ZHIHU_API_BASE': f'http://127.0.0.1:{MOCK_PORT}', 'ZHIHU_ACCESS_SECRET': 'test-secret',
           'LLM_BASE_URL': f'http://127.0.0.1:{MOCK_PORT}', 'LLM_API_KEY': 'test-key', 'LLM_MODEL': 'deepseek-flash', 'LLM_PROVIDER_NAME': '测试模型',
           'ZHIHU_MIN_INTERVAL_MS': '40'}
    mock = subprocess.Popen(['node', os.path.join(ROOT, 'tests', 'mock-upstream.js'), str(MOCK_PORT)], stdout=subprocess.DEVNULL)
    app = subprocess.Popen(['node', os.path.join(ROOT, 'server.js')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        wait_port(MOCK_PORT); wait_port(APP_PORT)

        # ---------------- 接口层
        st, status = http('GET', '/api/status')
        check('status 报告模型与知乎开放平台已配置', st == 200 and status['modelConfigured'] and status['zhihuConfigured'] and status['server'] == 'zhigeng', status)
        st, r = http('GET', '/api/zhihu/search?scope=zhihu&q=' + urllib.parse.quote('pandas append'))
        check('知乎搜索：结果去掉高亮标签并保留原文链接', st == 200 and r['items'] and all('<em>' not in it['summary'] for it in r['items']) and r['items'][0]['url'].startswith('https://www.zhihu.com/'), r)
        st, r2 = http('GET', '/api/zhihu/search?scope=zhihu&q=' + urllib.parse.quote('pandas append'))
        check('相同检索 5 分钟内命中缓存', r2.get('cached') is True, r2)
        logs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{MOCK_PORT}/__log').read())
        search_calls = [l for l in logs if l['path'] == '/api/v1/content/zhihu_search']
        check('上游请求带 Bearer 与秒级时间戳、参数为 Query/Count', search_calls and search_calls[0]['auth'] == 'Bearer test-secret' and len(search_calls[0]['ts']) == 10 and 'Query' in search_calls[0]['query'] and 'Count' in search_calls[0]['query'], search_calls[:1])
        check('缓存命中时没有重复调用上游', len(search_calls) == 1, len(search_calls))
        st, r = http('GET', '/api/zhihu/search?q=' + urllib.parse.quote('quota-test'))
        check('额度用尽时如实返回错误码，不返回假数据', st == 429 and r['error']['code'] == 'ZHIHU_QUOTA_EXHAUSTED' and 'items' not in r, r)
        st, r = http('GET', '/api/zhihu/search?q=ratelimit-test')
        check('遇到开放平台频率限制时退避重试，而不是直接判为额度用尽', st == 200 and r.get('items') is not None, r)
        st, r = http('POST', '/api/import', {'url': 'http://127.0.0.1:8799/'})
        check('读取正文拒绝内网地址（SSRF 防护）', st == 400 and r['error']['code'] == 'BAD_URL', r)
        st, r = http('POST', '/api/import', {'url': 'https://www.zhihu.com/question/1/answer/2'})
        check('默认不抓取知乎网页（遵守平台规则）', st == 422 and r['error']['code'] == 'ZHIHU_PAGE_FETCH_DISABLED', r)
        st, r = http('POST', '/api/execute', {'code': '1'})
        check('服务器不执行用户代码', st == 410, r)
        st, r = http('GET', '/api/analysis-state?requestId=nope')
        check('找回不存在的分析返回 ANALYSIS_STATE_NOT_FOUND', st == 404 and r['error']['code'] == 'ANALYSIS_STATE_NOT_FOUND', r)

        # 分析流水线（直接调用）
        mats = [
            {'id': 'mat-note-uuid-0001', 'title': 'pandas 2.0+ 升级后 DataFrame.append 报错迁移记录', 'text': '在 pandas 2.0 及更高版本中，DataFrame.append 已被正式移除，直接运行旧教程里的 df.append(row) 会抛出 AttributeError。应当改用 pd.concat([df, new_df], ignore_index=True) 来合并数据行。'},
            {'id': 'mat-official-uuid-0002', 'title': 'pandas 2.0.0 发行说明节选', 'url': 'https://pandas.pydata.org/docs/whatsnew/v2.0.0.html', 'text': 'Removed deprecated Series.append(), DataFrame.append(), use concat() instead (GH 35407)'}
        ]
        st, res = http('POST', '/api/analyze', {'materials': mats, 'goal': 'pandas 升级后 append 报错怎么改写？', 'environment': 'pandas 2.2', 'scope': '全部分主题整理', 'requestId': 'req-1'})
        check('分析成功并返回 server 流水线版本', st == 200 and res['pipelineRevision'].startswith('v46-server'), res if st != 200 else '')
        topic = res['topics'][0] if st == 200 else {}
        quotes = [c['quote'] for s in topic.get('sections', []) for p in s['paragraphs'] for c in p['citations']]
        check('模型用 M1/M2 短编号也能映射回真实材料 ID', all(c['materialId'] in ('mat-note-uuid-0001', 'mat-official-uuid-0002') for s in topic.get('sections', []) for p in s['paragraphs'] for c in p['citations']))
        check('全角/半角标点不一致的引文被校正为原文片段', quotes and all(any(q in m['text'] for m in mats) for q in quotes), quotes)
        checks = {c['id']: c for c in res.get('checks', [])}
        check('编造的原句被丢弃，不会成为核查项', 'c9' not in checks, list(checks))
        check('有逐字依据的论断标为资料支持', checks.get('c1', {}).get('status') == 'supported' and checks['c1']['evidence'] and checks['c1']['evidence'][0]['url'].startswith('https://pandas.pydata.org'), checks.get('c1'))
        downgraded = [c for c in res.get('checks', []) if '降为待核' in c.get('reason', '')]
        check('依据对不上资料的结论被自动降为待核', downgraded and downgraded[0]['status'] == 'unverified', [c.get('reason') for c in res.get('checks', [])])
        sol = (res.get('solutions') or [{}])[0]
        check('答案带外部依据并保留步骤', sol.get('evidence') and sol.get('steps'), sol)
        check('来源池只包含被引用的资料', res.get('sourceDocuments') and all(d['url'] for d in res['sourceDocuments']), res.get('sourceDocuments'))
        st, again = http('POST', '/api/analyze', {'materials': mats, 'requestId': 'req-1'})
        check('同一 requestId 重复提交直接返回已完成结果', st == 200 and again['generatedAt'] == res['generatedAt'])
        st, state = http('GET', '/api/analysis-state?requestId=req-1')
        check('analysis-state 可以找回已完成结果', st == 200 and state['status'] == 'completed' and state['result']['topics'], state)

        # 异步分析：202 + 轮询（云端网关对单个请求有超时，也不会打断长分析）
        st, acc = http('POST', '/api/analyze', {'materials': mats, 'goal': '异步分析测试', 'requestId': 'req-async-1'}, {'Prefer': 'respond-async'})
        check('带 Prefer: respond-async 的分析立即返回 202 和 requestId', st == 202 and acc.get('accepted') is True and acc.get('requestId') == 'req-async-1', acc)
        done = None
        for _ in range(150):
            st, state = http('GET', '/api/analysis-state?requestId=req-async-1')
            if state and state.get('status') in ('completed', 'failed'):
                done = state; break
            time.sleep(0.1)
        check('轮询 analysis-state 拿到异步分析的完整结果', done and done['status'] == 'completed' and done['result']['topics'], done)
        chat_log = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{MOCK_PORT}/__chatlog').read())
        check('DeepSeek 请求默认关闭思考模式（避免整理一次要几分钟）', chat_log and all((c.get('thinking') or {}).get('type') == 'disabled' and not c.get('reasoning_effort') for c in chat_log), chat_log[:2])
        st, r = http('POST', '/api/analysis-cancel', {'requestId': 'req-async-1'})
        check('已完成的分析不会被取消', st == 200 and r.get('cancelled') is False, r)
        slow_mats = [{'id': 'mat-slow-1', 'title': '慢速测试材料', 'text': '慢速测试：这是一段用于测试取消功能的材料正文，内容足够长，可以被整理成问题卡。第二句话补充说明测试目的。'}]
        st, acc = http('POST', '/api/analyze', {'materials': slow_mats, 'goal': '慢速测试', 'requestId': 'req-slow-1'}, {'Prefer': 'respond-async'})
        st2, again = http('POST', '/api/analyze', {'materials': slow_mats, 'goal': '慢速测试', 'requestId': 'req-slow-1'}, {'Prefer': 'respond-async'})
        check('重复提交运行中的异步分析返回同一个 requestId，不重复计费', st == 202 and st2 == 202 and again.get('requestId') == 'req-slow-1', (acc, again))
        st, r = http('POST', '/api/analysis-cancel', {'requestId': 'req-slow-1'})
        cancelled = None
        for _ in range(100):
            _, state = http('GET', '/api/analysis-state?requestId=req-slow-1')
            if state and state.get('status') != 'running':
                cancelled = state; break
            time.sleep(0.1)
        check('运行中的分析可以取消，状态如实标为已取消', r.get('cancelled') is True and cancelled and cancelled['status'] == 'failed' and cancelled['error']['code'] == 'CANCELLED', (r, cancelled))
        st, status2 = http('GET', '/api/status')
        daily = status2.get('budget', {}).get('daily', {})
        check('状态接口报告异步分析能力、今日调用计数与每日上限', status2.get('asyncAnalysis') is True and daily.get('model', {}).get('used', 0) >= 2 and daily.get('model', {}).get('limit') == 300 and daily.get('timeZone') == 'Asia/Shanghai' and daily.get('resetsAt'), daily)

        # 逐步分析（无状态）：整理 → 检索 → 核查，每一步都可以落到不同的云函数实例
        st, org = http('POST', '/api/analyze/organize', {'materials': mats, 'goal': '逐步分析：pandas 升级后 append 报错怎么改写？', 'environment': 'pandas 2.2'})
        sel = [c for c in org.get('allClaims', []) if c['id'] in org.get('selectedIds', [])]
        check('逐步分析第 1 步：返回问题卡与本轮要核查的论断', st == 200 and org['stage1']['topics'] and sel, org if st != 200 else '')
        nc_mats = [{'id': 'mat-nc-1', 'title': '无论断测试材料', 'text': '无论断测试：开塞露的主要成分是甘油，浓度大约在百分之五十以上。护肤品里的甘油浓度通常低得多，并且会和其他保湿成分一起配方。'}]
        st, nco = http('POST', '/api/analyze/organize', {'materials': nc_mats, 'goal': '无论断测试'})
        check('整理结果漏掉论断时，服务端会单独再提取一次', st == 200 and nco['stats']['claimsRetried'] is True and len(nco['allClaims']) >= 1 and nco['selectedIds'], nco.get('stats') if st == 200 else nco)
        st, dbl = http('POST', '/api/analyze/organize', {'materials': mats, 'goal': '双重编码测试'})
        check('模型把 JSON 再包成字符串返回时也能正确解析', st == 200 and dbl['stage1']['topics'] and dbl['allClaims'], dbl if st != 200 else '')
        before_fix = len(json.loads(urllib.request.urlopen(f'http://127.0.0.1:{MOCK_PORT}/__chatlog').read()))
        st, bad = http('POST', '/api/analyze/organize', {'materials': mats, 'goal': '坏格式测试'}, headers={'X-Forwarded-For': '10.9.9.9'})  # 单独计入频率限制，不挤占后面浏览器里的分析
        fix_calls = [c for c in json.loads(urllib.request.urlopen(f'http://127.0.0.1:{MOCK_PORT}/__chatlog').read())[before_fix:] if c.get('fixing')]
        check('模型返回本地修不好的 JSON 时，第二次只请模型修格式，结果可用', st == 200 and bad['stage1']['topics'] and len(fix_calls) == 1, (st, fix_calls) if st != 200 or len(fix_calls) != 1 else '')
        st, ret = http('POST', '/api/analyze/retrieve', {'claims': sel, 'environment': 'pandas 2.2'})
        check('逐步分析第 2 步：返回知乎开放平台检索到的资料', st == 200 and ret['sources'] and ret['perClaim'], ret if st != 200 else '')
        review_body = {'materials': mats, 'goal': '逐步分析：pandas 升级后 append 报错怎么改写？', 'environment': 'pandas 2.2', 'stage1': org['stage1'], 'allClaims': org['allClaims'], 'selectedIds': org['selectedIds'], 'retrieval': ret, 'notices': org['notices'] + ret['notices'], 'truncatedIds': org['truncatedIds']}
        st, fin = http('POST', '/api/analyze/review', review_body)
        fchecks = {c['id']: c for c in fin.get('checks', [])}
        check('逐步分析第 3 步：结果与一次跑完一致（有依据的论断标为资料支持）', st == 200 and fchecks.get('c1', {}).get('status') == 'supported' and not fin.get('partial'), fin if st != 200 else fchecks.get('c1'))
        st, deg = http('POST', '/api/analyze/review', {**review_body, 'skipModel': True, 'skipReason': '核查步骤超时'})
        check('核查步骤失败时降级：保留问题卡，如实标出核查未完成', st == 200 and deg['partial'] and deg['topics'] and any('核查步骤超时' in n for n in deg['notices']) and all(c['status'] in ('unchecked', 'unverified') for c in deg['checks']), deg if st != 200 else deg['notices'])
        fake_stage = {'topics': [{'id': 't1', 'question': '编造的问题？', 'items': [{'materialId': 'mat-note-uuid-0001', 'quote': '原文里根本没有这句话'}], 'sections': []}], 'claims': []}
        st, bad = http('POST', '/api/analyze/review', {**review_body, 'stage1': fake_stage})
        check('带回的整理结果对不上原文时拒绝（BAD_STAGE），不会凭空生成结论', st == 400 and bad['error']['code'] == 'BAD_STAGE', bad)
        fake_ret = {'sources': [{'id': 's1', 'title': 'x', 'url': 'javascript:alert(1)', 'quote': 'DataFrame.append 在 2.0 被移除'}], 'perClaim': {'c1': ['s1', 's999']}}
        st, rv = http('POST', '/api/analyze/review', {**review_body, 'retrieval': fake_ret, 'skipModel': True})
        check('带回的检索资料会被清洗：危险链接被去掉', st == 200 and all(not (d.get('url') or '').startswith('javascript:') for d in rv.get('sourceDocuments', [])), rv.get('sourceDocuments'))

        # 首页：HEAD、gzip、ETag（节省移动网络流量）
        import gzip as _gzip
        with urllib.request.urlopen(urllib.request.Request(BASE + '/', method='HEAD'), timeout=10) as r:
            head_ok = r.status == 200 and bool(r.headers.get('ETag')) and r.read() == b''
        with urllib.request.urlopen(urllib.request.Request(BASE + '/', headers={'Accept-Encoding': 'gzip'}), timeout=10) as r:
            is_gz = r.headers.get('Content-Encoding') == 'gzip'
            page_html = _gzip.decompress(r.read()) if is_gz else b''
            etag = r.headers.get('ETag')
            csp = r.headers.get('Content-Security-Policy') or ''
        check('首页支持 HEAD、gzip 压缩，并带安全响应头', head_ok and is_gz and b'</html>' in page_html[-4000:].lower() and "default-src 'self'" in csp, (head_ok, is_gz, len(page_html)))
        try:
            urllib.request.urlopen(urllib.request.Request(BASE + '/', headers={'If-None-Match': etag}), timeout=10)
            not_modified = False
        except urllib.error.HTTPError as e:
            not_modified = e.code == 304
        check('页面未变化时返回 304，浏览器直接用缓存', not_modified)

        # 公共部署保护：另起一个每日上限为 1 次、未设置 HOST 的实例
        budget_env = {k: v for k, v in env.items() if k != 'HOST'}
        budget_env.update({'PORT': str(APP_PORT + 2), 'DAILY_MODEL_LIMIT': '1', 'DAILY_ZHIHU_LIMIT': '1', 'DEPLOY_TARGET': 'aiworks'})
        budget_app = subprocess.Popen(['node', os.path.join(ROOT, 'server.js')], env=budget_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            first_line = budget_app.stdout.readline()
            check('未设置 HOST 时监听 0.0.0.0（适配云端容器）', '监听 0.0.0.0' in first_line, first_line)
            B2 = f'http://127.0.0.1:{APP_PORT + 2}'
            st, sv = http('GET', '/api/status', base=B2)
            check('云函数模式：不用后台任务，改为逐步分析；云空间与分享只存在浏览器', st == 200 and sv['asyncAnalysis'] is False and sv['analysisSteps'] is True and sv['capabilities']['cloudSync'] == 'local-only' and sv['deployTarget'] == 'serverless', sv)
            st1, _ = http('GET', '/api/zhihu/search?q=' + urllib.parse.quote('pandas append'), base=B2)
            st2, r2 = http('GET', '/api/zhihu/search?q=' + urllib.parse.quote('pandas concat'), base=B2)
            check('知乎开放平台超过每日上限后返回 DAILY_BUDGET_EXHAUSTED', st1 == 200 and st2 == 429 and r2['error']['code'] == 'DAILY_BUDGET_EXHAUSTED', (st1, st2, r2))
            fu = {'question': '这条建议适用于 pandas 2.2 吗？', 'materials': mats}
            st1, r1 = http('POST', '/api/followup', fu, base=B2)
            st2, r2 = http('POST', '/api/followup', fu, base=B2)
            check('模型超过每日上限后如实拒绝，不返回假回答', st1 == 200 and st2 == 429 and r2['error']['code'] == 'DAILY_BUDGET_EXHAUSTED' and 'paragraphs' not in r2, (st1, r1 if st1 != 200 else '', st2, r2))
        finally:
            budget_app.terminate()

        # AI Works 部署包：去掉环境变量读取，配置来自 zhigeng.config.json
        # scripts/ 是 AI Works 打包工具，只在部分本机文件夹里有，不在 GitHub 仓库里；没有时跳过这一组检查
        if not os.path.exists(os.path.join(ROOT, 'scripts', 'build_aiworks.py')):
            print('SKIP AI Works 部署包检查（没有 scripts/build_aiworks.py）')
        else:
            import tempfile, re as _re
            with tempfile.TemporaryDirectory() as tmpd:
                dep = os.path.join(tmpd, 'aiworks')
                dep_zip = os.path.join(tmpd, 'aiworks.zip')
                subprocess.run(['python3', os.path.join(ROOT, 'scripts', 'build_aiworks.py'), ROOT, dep, '--zip', dep_zip], check=True, stdout=subprocess.DEVNULL)
                chk = subprocess.run(['python3', os.path.join(ROOT, 'scripts', 'check_aiworks.py'), dep_zip], capture_output=True, text=True)
                check('AI Works 上传包通过仿平台检查（官方 Schema、确定性描述、源码规则、单一根目录）', chk.returncode == 0, chk.stdout + chk.stderr)
                plan = json.load(open(os.path.join(dep, '_tmp', 'deploy-plan.json'), encoding='utf-8'))
                backend_desc = json.load(open(os.path.join(dep, '_tmp', 'backend.deploy.json'), encoding='utf-8'))
                check('部署计划为根目录 Node HTTP 服务、无 error 级发现', plan['ProjectType'] == 'backend-http' and plan['Status'] == 'review-required' and not [f for f in plan['Findings'] if f['Severity'] == 'error'], plan['Findings'])
                check('远端构建步骤从 npm ci 开始、以部署 HTTP 云函数结束', [s['Command'] for s in backend_desc['CustomSteps']][0] == 'npm ci' and '--httpFn' in backend_desc['CustomSteps'][-1]['Command'], backend_desc['CustomSteps'])
                boot = os.path.join(dep, 'scf_bootstrap')
                check('scf_bootstrap 为 0755、导出 PORT=9000 后执行 npm run start', (os.stat(boot).st_mode & 0o777) == 0o755 and open(boot, encoding='utf-8').read().endswith('export PORT=9000\nexport HOST=0.0.0.0\nexport HOSTNAME=0.0.0.0\nexport NITRO_HOST=0.0.0.0\nexport NITRO_PORT=9000\nexec npm run start\n'))
                with zipfile.ZipFile(dep_zip) as zf:
                    zip_names = sorted(zf.namelist())
                check('上传包只有一个根目录且带 _tmp/backend.deploy.json', {n.split('/', 1)[0] for n in zip_names} == {'aiworks'} and 'aiworks/_tmp/backend.deploy.json' in zip_names, zip_names)
                dep_src = open(os.path.join(dep, 'server.js'), encoding='utf-8').read()
                env_names = set(_re.findall(r'process\.env\.([A-Za-z_][A-Za-z0-9_]*)', dep_src))
                check('部署版 server.js 只读取 PORT / HOST 两个环境变量', env_names <= {'PORT', 'HOST'} and 'process.env[' not in dep_src and 'Object.assign(readDotEnv' not in dep_src, env_names)
                cfg_path = os.path.join(dep, 'zhigeng.config.json')
                cfg = json.load(open(cfg_path, encoding='utf-8'))
                check('部署包里的配置模板不含任何密钥', cfg['LLM_API_KEY'] == '' and cfg['ZHIHU_ACCESS_SECRET'] == '' and cfg['DEPLOY_TARGET'] == 'aiworks', cfg)
                cfg.update({'LLM_API_KEY': 'test-key', 'LLM_BASE_URL': f'http://127.0.0.1:{MOCK_PORT}', 'LLM_MODEL': 'deepseek-flash', 'ZHIHU_ACCESS_SECRET': 'test-secret', 'ZHIHU_API_BASE': f'http://127.0.0.1:{MOCK_PORT}', 'DAILY_MODEL_LIMIT': 50})
                json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), ensure_ascii=False)
                dep_env = {'PATH': os.environ.get('PATH', ''), 'PORT': str(APP_PORT + 3)}
                dep_app = subprocess.Popen(['node', os.path.join(dep, 'server.js')], env=dep_env, cwd=dep, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                try:
                    dep_app.stdout.readline()
                    B3 = f'http://127.0.0.1:{APP_PORT + 3}'
                    st, dsv = http('GET', '/api/status', base=B3)
                    check('部署版只靠 zhigeng.config.json 就能接上模型与知乎开放平台', st == 200 and dsv['modelConfigured'] and dsv['zhihuConfigured'] and dsv['deployTarget'] == 'serverless' and dsv['budget']['daily']['model']['limit'] == 50, dsv)
                    st, dorg = http('POST', '/api/analyze/organize', {'materials': mats, 'goal': '部署版逐步分析'}, base=B3)
                    check('部署版逐步分析可以跑通', st == 200 and dorg['stage1']['topics'], dorg if st != 200 else '')
                finally:
                    dep_app.terminate()

        # 云空间与分享
        st, space = http('POST', '/api/sync', {})
        code = space.get('accessCode', '')
        check('云空间恢复码为随机 64 位十六进制', st == 200 and len(code) == 64 and all(ch in '0123456789abcdef' for ch in code))
        st, r = http('PUT', '/api/sync', {'expectedRevision': 0, 'snapshot': {'schemaVersion': 2, 'notes': [], 'folders': []}}, {'X-Zhigeng-Token': code})
        st2, r2 = http('PUT', '/api/sync', {'expectedRevision': 0, 'snapshot': {'schemaVersion': 2, 'notes': [], 'folders': []}}, {'X-Zhigeng-Token': code})
        check('云空间版本冲突返回 SYNC_CONFLICT', st == 200 and st2 == 409 and r2['error']['code'] == 'SYNC_CONFLICT', (r, r2))
        st, r = http('GET', '/api/sync', None, {'X-Zhigeng-Token': 'f' * 64})
        check('错误恢复码读不到云空间', st == 404)

        # OAuth：另起一个配置了知乎官方 OAuth 2.0 规范的服务实例
        oauth_env = {**env, 'PORT': str(APP_PORT + 1), 'ZHIHU_OAUTH_APP_ID': 'app-id', 'ZHIHU_OAUTH_APP_KEY': 'app-key',
                     'ZHIHU_OAUTH_REDIRECT_URI': f'http://127.0.0.1:{APP_PORT + 1}/auth/zhihu/callback',
                     'ZHIHU_OAUTH_AUTHORIZE_URL': f'http://127.0.0.1:{MOCK_PORT}/authorize',
                     'ZHIHU_OAUTH_TOKEN_URL': f'http://127.0.0.1:{MOCK_PORT}/access_token'}
        oauth_app = subprocess.Popen(['node', os.path.join(ROOT, 'server.js')], env=oauth_env, stdout=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try: urllib.request.urlopen(f'http://127.0.0.1:{APP_PORT + 1}/healthz', timeout=1); break
                except Exception: time.sleep(0.1)
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *a, **k): return None
            opener = urllib.request.build_opener(NoRedirect)
            def raw(path, cookie='', method='GET'):
                hdrs = {'Cookie': cookie} if cookie else {}
                data = b'{}' if method == 'POST' else None
                if data: hdrs['Content-Type'] = 'application/json'
                req = urllib.request.Request(f'http://127.0.0.1:{APP_PORT + 1}' + path, data=data, method=method, headers=hdrs)
                def hd(m):
                    # 同名响应头（比如两个 Set-Cookie）不能直接 dict()，否则只剩第一个；这里把 zg_sid 排在前面，其余用换行拼接
                    d = dict(m); sc = m.get_all('Set-Cookie') or []
                    if sc: d['Set-Cookie'] = '\n'.join(sorted(sc, key=lambda c: not c.startswith('zg_sid=')))
                    return d
                try: r = opener.open(req, timeout=10); return r.status, hd(r.headers), r.read()
                except urllib.error.HTTPError as e: return e.code, hd(e.headers), e.read()
            st, hdr, _ = raw('/auth/zhihu/start')
            loc = urllib.parse.urlparse(hdr.get('Location', ''))
            qs = urllib.parse.parse_qs(loc.query)
            state_cookie = (hdr.get('Set-Cookie') or '').split(';')[0]
            check('OAuth 起点带 state、app_id 与同源 state Cookie 跳转授权页', st == 302 and qs.get('app_id') == ['app-id'] and qs.get('response_type') == ['code'] and qs.get('state') and state_cookie.startswith('zg_oauth_state='), hdr)
            st, hdr, _ = raw('/auth/zhihu/callback?state=forged&authorization_code=good-code')
            check('伪造 state 的回调被拒绝', st == 302 and hdr.get('Location', '').endswith('#zhihu-folder-auth-failed'), hdr.get('Location'))
            st, hdr, _ = raw('/auth/zhihu/callback?authorization_code=good-code', state_cookie)
            cookie = (hdr.get('Set-Cookie') or '').split(';')[0]
            check('官方回调仅带 authorization_code 时凭 state Cookie 换取令牌并写入 HttpOnly 会话', st == 302 and hdr.get('Location', '').endswith('#zhihu-folder') and cookie.startswith('zg_sid=') and 'HttpOnly' in (hdr.get('Set-Cookie') or ''), hdr)
            st, hdr2, _ = raw('/auth/zhihu/start')
            qs2 = urllib.parse.parse_qs(urllib.parse.urlparse(hdr2.get('Location', '')).query)
            st2, hdr3, _ = raw('/auth/zhihu/callback?state=' + qs2['state'][0] + '&code=good-code')
            check('回调同时带 state 与 code 时也能正常完成授权', st2 == 302 and hdr3.get('Location', '').endswith('#zhihu-folder'), hdr3)
            _, _, st_anon = raw('/api/status')
            _, _, st_auth = raw('/api/status', cookie)
            check('status 接口如实报告当前会话的知乎授权状态（zhihuAuthorized）', json.loads(st_anon).get('zhihuAuthorized') is False and json.loads(st_auth).get('zhihuAuthorized') is True)
            st, _, body = raw('/api/zhihu/favorites/lists')
            check('未授权时读取收藏夹要求先连接知乎账号', st == 401 and b'ZHIHU_OAUTH_REQUIRED' in body, body[:200])
            st, _, body = raw('/api/zhihu/favorites/lists', cookie)
            check('授权后读取知乎收藏夹列表（/api/v1/user/favlists）', st == 200 and 'Python' in body.decode(), body[:200])
            st, _, body_items = raw('/api/zhihu/favorites/items?token=fav-python', cookie)
            st_rec, _, body_rec = raw('/api/zhihu/favorites/recent', cookie)
            check('授权后读取收藏夹条目与近期收藏（FavlistUrlToken + collections）', st == 200 and 'pandas 2.0' in body_items.decode() and st_rec == 200 and 'pandas 2.0' in body_rec.decode())
            fav_calls = [l for l in json.loads(urllib.request.urlopen(f'http://127.0.0.1:{MOCK_PORT}/__log').read()) if l['path'] == '/api/v1/user/favlists']
            check('收藏夹请求同时携带 Bearer Access Secret 与 X-OAuth-Token', fav_calls and fav_calls[-1]['auth'] == 'Bearer test-secret' and fav_calls[-1]['oauthToken'] == 'user-token-1', fav_calls[-1:])
            st_out, _, body_out = raw('/api/zhihu/logout', cookie, method='POST')
            st_after, _, _ = raw('/api/zhihu/favorites/lists', cookie)
            check('退出知乎授权后会话立即失效', st_out == 200 and json.loads(body_out).get('zhihuAuthorized') is False and st_after == 401)
        finally:
            oauth_app.terminate()

        # ---------------- 浏览器
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=CHROME, headless=True, args=['--no-sandbox'])
            page = await browser.new_page(viewport={'width': 1280, 'height': 900})
            await page.add_init_script("try{localStorage.getItem('zhigeng-mode-v1')||localStorage.setItem('zhigeng-mode-v1','own');localStorage.setItem('zhigeng-tour-own-v1','done')}catch(e){}")  # 已选过「我的知乎」，不弹开场选择页
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            await page.goto(BASE + '/')
            await page.wait_for_selector('.zg-status-chip.online', timeout=5000)
            chip = await page.locator('.zg-lib-status .zg-status-chip').inner_text()
            check('页面识别到在线模式', '已连接' in chip, chip)

            # 知乎收藏夹导入（Access Secret 模式）
            fav = page.locator('[data-zg="native-folder"]')
            check('配置收藏夹接口后首页出现「从知乎收藏夹导入」', await fav.count() == 1 and await page.locator('[data-zg="zf-open"]').count() == 1)
            await fav.click()
            await page.wait_for_selector('dialog[open] [data-zg="zf-folder"]', timeout=5000)
            check('收藏夹弹窗同时提供「近期收藏」与各收藏夹入口', await page.locator('dialog[open] [data-zg="zf-recent"]').count() == 1)
            await page.click('dialog[open] [data-zg="zf-folder"] >> nth=0')
            await page.wait_for_selector('dialog[open] [data-zf-pick]', timeout=5000)
            await page.click('dialog[open] [data-zg="zf-import"]')
            await page.wait_for_function("location.hash.startsWith('#draft=')")
            folder_val = await page.locator('[data-editor="folder"]').input_value()
            fav_mats = await page.locator('.zg-material').count()
            check('收藏夹内容导入为材料，收藏夹名沿用知乎收藏夹', fav_mats == 2 and folder_val == 'Python 学习', (fav_mats, folder_val))
            check('导入的摘要需要用户确认范围后才能分析', await page.locator('[data-reading-confirm]:checked').count() == 0 and await page.locator('[data-reading-confirm]:visible').count() == 2)
            await page.click('[data-zg="home"] >> nth=0')

            # 热榜 → 知乎检索 → 新建整理
            await page.click('[data-zg="zhihu-hot-load"]')
            await page.wait_for_selector('[data-zg="zhihu-hot-pick"]', timeout=5000)
            check('首页加载知乎热榜', await page.locator('[data-zg="zhihu-hot-pick"]').count() == 3)
            hot_geo_js = """() => [...document.querySelectorAll('.zg-hot-list li')].map(li => {
                const rank = li.querySelector('.zg-hot-rank').getBoundingClientRect();
                const t = li.querySelector('.zg-hot-title'), tn = [...t.childNodes].find(n => n.nodeType === 3);
                const rg = document.createRange(); rg.setStart(tn, 0); rg.setEnd(tn, 1);
                const fl = rg.getBoundingClientRect(), box = li.getBoundingClientRect(), mid = (rank.top + rank.bottom) / 2;
                return {top: Math.round(box.top), left: Math.round(box.left), lines: Math.round(t.getBoundingClientRect().height / fl.height), firstLine: fl.top <= mid && mid <= fl.bottom};
            })"""
            geo = await page.evaluate(hot_geo_js)
            check('首页右栏的热榜排成一列，编号对齐标题第一行', len(geo) == 3 and len({g['left'] for g in geo}) == 1 and geo[0]['top'] < geo[1]['top'] < geo[2]['top'] and all(g['firstLine'] for g in geo), geo)
            await page.set_viewport_size({'width': 375, 'height': 812})
            geo = await page.evaluate(hot_geo_js)
            check('手机上标题换行时，热榜编号仍对齐标题第一行', geo and geo[0]['lines'] >= 2 and all(g['firstLine'] for g in geo), geo)
            await page.set_viewport_size({'width': 1280, 'height': 900})
            await page.click('[data-zg="zhihu-hot-pick"] >> nth=0')
            await page.wait_for_selector('dialog[open] [data-zs-pick]', timeout=8000)
            await page.click('dialog[open] [data-zg="zhihu-search-add"]')
            await page.wait_for_function("location.hash.startsWith('#draft=')")
            mats_count = await page.locator('.zg-material').count()
            notice = await page.locator('.zg-material').first.inner_text()
            check('勾选的检索结果成为材料并标明是摘要', mats_count >= 1 and '摘要片段' in notice, notice[:200])
            await page.click('[data-zg="analyze"]')
            await page.wait_for_selector('[data-zg="confirm-analysis"]', timeout=30000)
            await page.click('[data-zg="confirm-analysis"]')
            await page.wait_for_function("location.hash.startsWith('#note=')")
            await page.wait_for_timeout(300)
            strip = await page.locator('.zg-card-maturity').first.inner_text()
            check('知乎回答 + 官方文档核查：节点证据等级为已对照官方文档（E3）', '已对照官方文档' in strip, strip)

            # 同题高赞回答（v65）：按赞同数排序，可以收藏或补进这个知识节点
            check('知识节点条上有「知乎高赞回答」', await page.locator('.zg-card-maturity [data-zg="hot-answers"]').count() == 1)
            await page.click('.zg-card-maturity [data-zg="hot-answers"]')
            await page.wait_for_selector('dialog[open] .zg-hot-ans', timeout=15000)
            hot_rows = await page.locator('dialog[open] .zg-hot-ans').all_inner_texts()
            hot_title = await page.locator('dialog[open] h2').first.inner_text()
            check('笔记里有知乎问题下的回答时，列出同一问题下的回答，按赞同数从高到低排', '同一问题下' in hot_title and len(hot_rows) == 2 and '赞同 10' in hot_rows[0] and '赞同 5' in hot_rows[1], hot_title + str(hot_rows)[:200])
            await page.click('dialog[open] .zg-hot-ans >> nth=0 >> [data-zg="hot-answer-save"]')
            await page.wait_for_timeout(200)
            saved_lib = await page.evaluate("JSON.parse(localStorage.getItem('zhigeng-library-v1') || '{}').items || []")
            check('点「收藏」放进收藏夹，按钮变成「已在收藏里」', any('600000011' in (it.get('url') or '') for it in saved_lib) and '已在收藏里' in await page.locator('dialog[open] .zg-hot-ans >> nth=0').inner_text(), str(saved_lib)[:200])
            await page.click('dialog[open] .zg-hot-ans >> nth=1 >> [data-zg="hot-answer-add"]')
            await page.wait_for_function("location.hash.startsWith('#draft=')")
            await page.wait_for_timeout(300)
            hot_mats = await page.evaluate("[...document.querySelectorAll('[data-material-field=\"url\"]')].map(el => el.value)")
            check('点「补进这个知识节点」：这条回答作为新来源加进这篇笔记', any('600000012' in u for u in hot_mats) and len(hot_mats) >= 2, str(hot_mats))
            await page.evaluate("document.querySelectorAll('[data-zg=\"delete-draft\"]').forEach(b => b.click())")
            await page.wait_for_timeout(200)

            # 知乎回答链接：服务器不抓取知乎网页，「读取正文」改走开放平台的同题回答摘要，并勾好这一条
            await page.click('[data-zg="home"] >> nth=0')
            await page.click('header [data-zg="new"]')
            await page.fill('[data-material-field="url"] >> nth=0', 'https://www.zhihu.com/question/600000010/answer/600000012')
            await page.click('[data-zg="read-material"] >> nth=0')
            await page.wait_for_selector('dialog[open] [data-zs-pick]', timeout=15000)
            zl_note = await page.locator('dialog[open] .zg-alert').inner_text()
            zl_scope = await page.locator('#zg-zs-scope').input_value()
            zl_checked = await page.evaluate("[...document.querySelectorAll('dialog[open] [data-zs-pick]')].map(el => el.checked)")
            check('知乎回答链接读取时改用开放平台：自动列出同一问题下的回答', zl_scope == 'question' and '不能直接抓取' in zl_note and len(zl_checked) == 2, f'{zl_scope} {zl_checked} {zl_note}')
            check('只勾选链接里的那一条回答', zl_checked == [False, True], str(zl_checked))
            zl_box = await page.locator('dialog[open] .zg-zhihu-result >> nth=1').inner_text()
            check('回答没有标题时用摘要开头代替，不显示成网址', zl_box.startswith('回答：不同版本的做法不一样') and 'www.zhihu.com' not in zl_box.split('\n')[0], zl_box[:60])
            await page.click('dialog[open] [data-zg="zhihu-search-add"]')
            await page.wait_for_timeout(300)
            zl_mats = await page.evaluate("[...document.querySelectorAll('[data-material-field=\"url\"]')].map(el => el.value)")
            zl_text = await page.evaluate("[...document.querySelectorAll('textarea')].map(t => t.value).join('|')")
            check('勾选的回答摘要替换了编辑页里的知乎链接', zl_mats == ['https://www.zhihu.com/question/600000010/answer/600000012'] and '不同版本的做法不一样' in zl_text, f'{zl_mats} {zl_text[:80]}')
            await page.fill('[data-material-field="url"] >> nth=0', 'https://zhuanlan.zhihu.com/p/26862747219')
            await page.click('[data-zg="read-material"] >> nth=0')
            await page.wait_for_selector('dialog[open] .zg-alert', timeout=10000)
            zl_art = await page.locator('dialog[open] .zg-alert').inner_text()
            check('知乎专栏链接提示用标题检索或直接粘贴正文', '专栏文章' in zl_art and '粘贴' in zl_art, zl_art)
            await page.click('dialog[open] [data-zg="modal-close"]')
            # 「读取所选链接」：普通网页照常读取，没有正文的知乎链接随后改走开放平台
            # 真实服务器拒绝内网地址，这里在浏览器里替换「读取正文」的返回，只验证先后顺序
            async def fake_import(route):
                await route.fulfill(status=200, content_type='application/json', body=json.dumps({'article': {'title': '普通网页', 'text': '这是一篇普通网页的正文，' * 8, 'url': 'https://example.com/a', 'complete': True}}, ensure_ascii=False))
            await page.route('**/api/import', fake_import)
            await page.fill('[data-material-field="url"] >> nth=0', 'https://example.com/a')
            await page.evaluate("document.querySelectorAll('textarea[data-material-field=\"text\"]').forEach(t => { t.value = ''; t.dispatchEvent(new Event('input', {bubbles: true})); })")
            await page.click('[data-zg="add-material"]')
            await page.fill('[data-material-field="url"] >> nth=1', 'https://www.zhihu.com/question/600000010')
            await page.evaluate("document.querySelector('[data-zg=\"read-all\"]').click()")
            await page.wait_for_selector('dialog[open] [data-zs-pick]', timeout=20000)
            mix_text = await page.evaluate("document.querySelector('textarea[data-material-field=\"text\"]')?.value || ''")
            mix_checked = await page.evaluate("[...document.querySelectorAll('dialog[open] [data-zs-pick]')].map(el => el.checked)")
            check('读取所选链接：先读完普通网页，再为知乎问题链接列出回答', len(mix_text) > 50 and mix_checked == [True, True], f'{len(mix_text)} {mix_checked}')
            await page.click('dialog[open] [data-zg="modal-close"]')
            await page.unroute('**/api/import')
            await page.evaluate("document.querySelectorAll('[data-zg=\"delete-draft\"]').forEach(b => b.click())")

            # 收藏夹首页：粘贴知乎回答链接 →「收藏并整理核查」→ 直接进入整理页，用开放平台取这条回答
            await page.click('[data-zg="home"] >> nth=0')
            await page.fill('#zg-lib-input', 'https://www.zhihu.com/question/600000010/answer/600000011')
            lib_hint = await page.locator('#zg-lib-hint').inner_text()
            await page.click('#zg-lib-run')
            await page.wait_for_selector('dialog[open] [data-zs-pick]', timeout=15000)
            lib_checked = await page.evaluate("[...document.querySelectorAll('dialog[open] [data-zs-pick]')].map(el => el.checked)")
            check('首页「收藏并整理核查」知乎回答链接：进入整理页并勾好这条回答', '开放平台' in lib_hint and lib_checked == [True, False], f'{lib_hint} {lib_checked}')
            await page.click('dialog[open] [data-zg="zhihu-search-add"]')
            await page.wait_for_timeout(300)
            lib_text = await page.evaluate("[...document.querySelectorAll('textarea')].map(t => t.value).join('|')")
            check('取到的回答摘要成为整理材料', '先确认版本' in lib_text, lib_text[:80])
            await page.click('[data-zg="home"] >> nth=0')
            await page.wait_for_timeout(300)
            lib_rows = await page.locator('.zg-lib-row').all_inner_texts()
            check('确认整理前，这篇仍在收藏里标「未整理」', any('未整理' in r for r in lib_rows), str(lib_rows)[:160])
            for _ in range(3):
                if await page.locator('[data-zg="lib-del-pending"]').count() == 0:
                    break
                await page.evaluate("document.querySelector('[data-zg=\"lib-del-pending\"]').click()")
                await page.wait_for_timeout(150)

            # 示例材料 → 在线分析
            await page.click('[data-zg="home"] >> nth=0')
            await page.click('header [data-zg="new"]')
            await page.click('[data-zg="fill-demo-article"]')
            svc = await page.locator('.zg-service-note').inner_text()
            check('编辑页说明在线时会用知乎开放平台检索', '知乎开放平台' in svc and '测试模型' in svc, svc)
            await page.click('[data-zg="analyze"]')
            await page.wait_for_selector('[data-zg="confirm-analysis"]', timeout=30000)
            preview = await page.locator('main').inner_text()
            check('预览里出现「资料支持」的核查结论', '资料支持' in preview, preview[:400])
            await page.click('[data-zg="confirm-analysis"]')
            await page.wait_for_function("location.hash.startsWith('#note=')")
            await page.wait_for_timeout(300)
            strip = await page.locator('.zg-card-maturity').first.inner_text()
            check('官方文档已作为材料提交时，同源的核查依据不重复计为外部印证（停在只差一步）', '只差一步' in strip and '未外部核实' in strip, strip)
            await page.click('.zg-card-maturity [data-zg="hot-answers"]')
            await page.wait_for_selector('dialog[open] .zg-hot-ans', timeout=15000)
            hs_title = await page.locator('dialog[open] h2').first.inner_text()
            hs_rows = await page.locator('dialog[open] .zg-hot-ans').all_inner_texts()
            check('没有知乎问题链接时，改用问题标题在知乎搜索，只列知乎上的回答', '相关的高赞回答' in hs_title and len(hs_rows) >= 1 and all('pydata' not in r for r in hs_rows), hs_title + str(hs_rows)[:160])
            await page.click('dialog[open] [data-zg="modal-close"]')
            await page.click('[data-zg="home"] >> nth=0')
            await page.wait_for_timeout(300)
            home_rows = await page.locator('.zg-lib-row').all_inner_texts()
            home_pills = await page.locator('.zg-lib-pill').all_inner_texts()
            check('整理好的结果出现在首页收藏列表里，并标出核查状态', len(home_rows) >= 1 and all(p for p in home_pills) and not any('未整理' == p for p in home_pills), str(home_pills))
            await page.go_back()
            await page.wait_for_function("location.hash.startsWith('#note=')")
            await page.wait_for_timeout(300)

            # 追问（服务器模型）
            await page.fill('#zg-follow-question', '具体怎么改？')
            await page.click('#zg-follow button[type="submit"]')
            await page.wait_for_selector('.zg-follow-turn', timeout=10000)
            turn = await page.locator('.zg-follow-turn').last.inner_text()
            check('在线追问返回带原文依据的回答', '原文建议' in turn, turn)

            # 查找补充依据（服务器检索）
            await page.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            await page.locator('[data-zg="search-evidence"]').first.click()
            await page.click('dialog[open] [data-zg="source-search"]')
            await page.wait_for_selector('dialog[open] #zg-source-results .zg-source-card', timeout=8000)
            src = await page.locator('dialog[open] #zg-source-results').inner_text()
            check('查找补充依据返回知乎开放平台的真实检索结果', 'pandas' in src and '检索摘要' in src, src[:200])
            await page.click('dialog[open] [data-zg="modal-close"] >> nth=0')

            # 分享：创建 → 在新页面打开 → 撤销
            await page.click('[data-zg="note-menu"]')
            await page.click('dialog[open] [data-zg="share-note"]')
            await page.click('dialog[open] [data-zg="share-create"]')
            await page.wait_for_selector('dialog[open] textarea[readonly]')
            share_url = await page.locator('dialog[open] textarea[readonly]').input_value()
            other = await browser.new_page()
            await other.goto(share_url)
            await other.wait_for_selector('.zg-shared-reader', timeout=5000)
            shared_text = await other.locator('.zg-shared-reader').inner_text()
            check('分享链接在另一个浏览器上下文可读', 'pandas' in shared_text, shared_text[:120])
            await other.close()

            # 服务状态与额度
            await page.click('dialog[open] [data-zg="modal-close"] >> nth=0')
            await page.click('footer [data-zg="service-info"]')
            await page.click('dialog[open] [data-zg="quota-load"]')
            await page.wait_for_selector('dialog[open] #zg-quota table', timeout=5000)
            quota = await page.locator('dialog[open] #zg-quota').inner_text()
            check('服务状态弹窗以表格显示开放平台各接口剩余额度', '知乎搜索' in quota and '4990' in quota and '5000' in quota, quota)
            daily_line = await page.locator('dialog[open] #zg-daily').inner_text()
            check('服务状态弹窗显示本站今日调用次数与每日上限', '本站今日已用' in daily_line and '/300' in daily_line, daily_line)

            real = [e for e in errors if 'favicon' not in e]
            check('在线模式页面没有脚本错误', not real, real[:3])

            # 服务器刚醒或网络慢：第一次探测超过 8 秒没回应时先显示「正在连接」，随后自动连上，不再直接降成离线演示模式
            slow = await browser.new_page()
            await slow.add_init_script("try{localStorage.getItem('zhigeng-mode-v1')||localStorage.setItem('zhigeng-mode-v1','own');localStorage.setItem('zhigeng-tour-own-v1','done')}catch(e){}")  # 已选过「我的知乎」，不弹开场选择页
            hits = {'n': 0}
            async def slow_status(route):
                hits['n'] += 1
                if hits['n'] == 1:
                    await asyncio.sleep(9)
                try:
                    await route.continue_()
                except Exception:
                    pass
            await slow.route('**/api/status*', slow_status)
            await slow.goto(BASE + '/')
            await slow.wait_for_timeout(800)
            first_label = await slow.locator('.zg-lib-status .zg-status-chip').inner_text()
            check('服务器响应慢时先显示「正在连接服务器」', '正在连接' in first_label, first_label)
            try:
                await slow.wait_for_selector('.zg-lib-status .zg-status-chip.online', timeout=25000)
                late_label = await slow.locator('.zg-lib-status .zg-status-chip').inner_text()
            except Exception:
                late_label = await slow.locator('.zg-lib-status .zg-status-chip').inner_text()
            check('第一次探测超时后自动重试并连上服务器', '已连接' in late_label and hits['n'] >= 2, f'{late_label} / {hits["n"]} 次')
            await slow.close()

            # 新手指引（v66）：「我的知乎」那套跟着第一次整理核查的真实步骤走，做完一步自动提示下一步
            tctx = await browser.new_context(viewport={'width': 1280, 'height': 900}, extra_http_headers={'X-Forwarded-For': '10.66.0.1'})  # 前面的测试已用掉本机的整理频率额度，这里换一个来源地址
            tour = await tctx.new_page()
            await tour.goto(BASE + '/')
            await tour.wait_for_timeout(1500)
            await tour.click('.zg-ob-opt[data-ob="own"]')
            await tour.click('.zg-ob-go')
            await tour.wait_for_timeout(1200)
            t1 = await tour.locator('.zg-tour').inner_text()
            await tour.fill('#zg-lib-input', 'https://www.zhihu.com/question/600000010/answer/600000011')
            await tour.wait_for_timeout(1900)
            t2 = await tour.locator('.zg-tour').inner_text()
            check('指引第 1 步粘贴链接，做完自动到第 2 步「收藏并整理核查」', '先放进一篇知乎收藏' in t1 and '第 2 步' in t2 and '收藏并整理核查' in t2, t2[:60])
            await tour.click('#zg-lib-run')
            await tour.wait_for_selector('dialog[open] [data-zs-pick]', timeout=15000)
            await tour.click('dialog[open] [data-zg="zhihu-search-add"]')
            await tour.wait_for_timeout(2200)
            t3 = await tour.locator('.zg-tour').inner_text()
            check('进入整理页后指引到第 3 步：点「分析、整理并核查」', '第 3 步' in t3 and '分析、整理并核查' in t3, t3[:60])
            await tour.click('[data-zg="analyze"]')
            await tour.wait_for_selector('[data-zg="confirm-analysis"]', timeout=30000)
            await tour.wait_for_timeout(1700)
            t4 = await tour.locator('.zg-tour').inner_text()
            ring_on_confirm = await tour.evaluate("(()=>{const a=document.querySelector('.zg-tour-ring').getBoundingClientRect(),b=document.querySelector('[data-zg=\"confirm-analysis\"]').getBoundingClientRect();return !document.querySelector('.zg-tour-ring').hidden&&a.left<=b.left&&a.right>=b.right&&a.top<=b.top+1&&a.bottom>=b.bottom-1;})()")
            check('开始整理后到第 4 步，结果草稿出来时描边落在「确认保存笔记」上', '第 4 步' in t4 and '确认保存笔记' in t4 and ring_on_confirm, t4[:60])
            await tour.click('[data-zg="confirm-analysis"]')
            await tour.wait_for_timeout(2200)
            t5 = await tour.locator('.zg-tour').inner_text()
            check('保存后自动到第 5 步「看核查结果」', tour.url.split('#')[1].startswith('note=') and '第 5 步' in t5 and '看核查结果' in t5, t5[:60])
            await tour.click('main [data-zg="j-think"] >> nth=0')
            await tour.wait_for_timeout(500)
            check('点开核查细节后打勾', await tour.locator('.zg-tour-task.is-done').count() == 1)
            await tour.click('.zg-tour [data-tour="next"]')
            await tour.wait_for_timeout(600)
            t6 = await tour.locator('.zg-tour').inner_text()
            check('最后一步列出接下来可以做什么：提醒作者、高赞回答、知识节点', '最后一步' in t6 and '写评论提醒作者' in t6 and '知乎高赞回答' in t6 and '知识节点' in t6, t6[:80])
            await tctx.close()
            await browser.close()
    finally:
        app.terminate(); mock.terminate()
        out = app.stdout.read().decode(errors='ignore') if app.stdout else ''
        if any(not ok for _, ok in results):
            print('--- server log ---\n' + out[-3000:])
    failed = [r for r in results if not r[1]]
    print(f'\n{len(results) - len(failed)}/{len(results)} 项通过')
    sys.exit(1 if failed else 0)

import urllib.parse
asyncio.run(main())
