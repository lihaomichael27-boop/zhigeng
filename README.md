# 知更 · 刘看山收藏助手（v46 · 知乎开放平台接入版）

把「存了不看」的知乎收藏，整理成**带原句出处的问题卡**，核查旧教程在你的环境里是否还适用，再跨收藏夹沉淀为**可靠结论（L3）**和**个人决策模型（L4）**。

- 参赛方向：知乎黑客松 S3 · 湾区共创季 —— **AI × 知识与探索｜知识发现与形态获取**
- 形态：单文件前端 `index.html` + 零依赖 Node 服务 `server.js`（不写数据库，符合 AI Works「前端 + Node 后端、不含数据库写入」的部署条件）

---

## 一、v45 → v46 改了什么

| 问题（v45） | v46 的处理 |
| --- | --- |
| `api()` 全部是页面内的假数据：分析只是按句号切句，「pandas 2.0」会被切成「2. 0」 | 新增运行时：有服务器时调用 `server.js`；没有时进入**离线演示模式**（中文分句、按问题分组、同源转载检测、标出待核原句），且明确标注「未调用模型、未联网核查」 |
| 没有任何核查：核查项永远为空，用户自己的笔记到不了 L3 | 在线模式：模型整理 → 知乎开放平台全网搜索 / 知乎搜索取证 → 模型对照资料判定；**引文必须逐字出现在检索到的资料里**，对不上的结论自动降为「待核」 |
| 「查找补充依据」对任何问题都返回固定的 Apple / Excel 文档 | 只返回知乎开放平台的真实检索结果；不能检索时如实说明，并提供「手动粘贴依据原文」 |
| 「读取正文」永远报错 | 服务器读取公开网页（含 SSRF 防护）；**默认不抓取知乎网页**，知乎内容走开放平台接口或手动粘贴 |
| 云空间恢复码是写死的常量，分享链接只在本机有效 | 服务器端随机恢复码与分享令牌（内存存储，可选写入单个 JSON 文件）；离线时标明「本机模拟」 |
| 「隔离环境执行代码」其实在页面里直接 `new Function` | 改为 Web Worker 沙箱：屏蔽网络、存储与页面访问，3 秒超时；服务器不执行用户代码 |
| 节点库默认停在演示模式：自己笔记里点「补一句适用条件」会提示「未找到对应知识节点」 | 有个人笔记时默认显示个人笔记；从笔记页打开的操作写回个人数据 |
| 找回进度调用的 `/api/analysis-state` 不存在 | 服务器保存 24 小时；离线时保存在本机 |
| 追问说明写死「交给 DeepSeek」 | 按实际模式显示 |

新增功能（都围绕知乎开放平台）：

- **去知乎找同题回答**：问题卡缺「第 2 份独立来源」时，一键用知乎搜索（或同一问题下的回答）找其他作者的回答，勾选后作为新材料重新整理。
- **知乎热榜发现**：首页加载热榜，点一个问题 → 检索同题回答 → 新建整理。
- **模型返回格式有误时更稳**：本地修补能处理更多常见错误（字符串里的英文引号、非法反斜杠、控制字符、多余逗号）；本地修不好时，第二次请求只让模型修格式、不改内容，修好的结果同样要过逐字引文校验；服务器日志会记下解析失败的位置，方便排查。
- **收藏夹封面流**：首页的收藏夹排成一排立着的渐变封面，中间一张显示这个收藏夹的几篇收藏和核查状态。点封面、箭头、圆点，按住拖动、触控板横向滑动或键盘 ← → 都能切换；拖动时封面跟着手指转，松手吸附到最近的一张，下面的列表随之更新。最后一张是「新建收藏夹」。
- **以收藏夹为中心的首页**：左栏收藏夹，中间是添加收藏和收藏列表，右栏是「继续上次的整理」和知乎热榜。只粘一篇时直接「收藏并整理核查」，一次粘一批就先收藏、再勾选几篇一起整理。列表按状态筛选（有说法不符 / 还没核完 / 有暂无依据 / 都有依据），有说法不符的文章直接露出最重要的一条更正和「提醒作者」。新用户默认看到「示例收藏夹」：2026-11-29 真实核查的 16 篇，点开就是逐条核查结果，可以隐藏。还没整理的收藏保存在浏览器的 `zhigeng-library-v1` 里（暂不包含在「备份」文件中）。
- **知乎链接也能整理**：服务器不抓取知乎网页。粘贴知乎回答链接点「读取正文」时，改用开放平台取同一问题下的回答摘要，并勾好这一条；问题链接列出回答摘要供勾选；专栏文章提示用标题检索或直接粘贴正文。
- **回到知乎**：核查出「与资料不符」的说法时，一键生成带原句、现在的说法和依据链接的评论草稿，复制后打开原回答发表，提醒作者更新。知更不代发，也不调用任何写接口。
- **知乎收藏夹导入**：配置接口路径后，可按收藏夹勾选导入（支持 OAuth 授权，或开发者本人的 Access Secret）。
- **服务状态与额度**：页面底部状态标签显示当前能力；可查询开放平台剩余额度（不消耗额度）。

---

## 二、快速开始

### 离线演示（零配置）

直接双击打开 `index.html`。整条流程都能走通：添加收藏（可点「一键填入示例材料」）→ 分析 → 确认保存 → 问题卡与追问 → 知识节点 → 20 秒双源确认升为可靠结论 → 演示工作台里的经验规律（L4）。离线结论会标为「仅原帖整理 · 未外部核实」。

### 在线模式（完整能力）

macOS 最省事：在终端运行 `bash start-online.command`（或在访达里双击它），按提示粘贴 DeepSeek API Key（输入时不显示），脚本会验证密钥、自动选可用模型、保存到本目录的 `.env`，然后启动服务并打开浏览器。以后再运行就不用输入了。

手动方式：

```bash
# Node.js 18 或更高版本，无需 npm install
cp .env.example .env      # 填入密钥
PORT=8787 HOST=127.0.0.1 node server.js   # 只允许本机访问；不设 PORT 时为 9000，不设 HOST 时监听所有网卡（云函数需要）
```

浏览器打开 `http://127.0.0.1:8787`，页面底部状态应显示「已连接 · 模型与知乎开放平台」。

---

## 三、环境变量

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `LLM_API_KEY` | 推荐 | OpenAI 兼容模型的密钥（默认 DeepSeek）。也可用 `DEEPSEEK_API_KEY` |
| `LLM_BASE_URL` / `LLM_MODEL` | 否 | 默认 `https://api.deepseek.com` / `deepseek-flash`（旧名 `deepseek-chat` 已于 2026-07-24 停用；也可用 `deepseek-v4-pro`） |
| `LLM_PROVIDER_NAME` | 否 | 页面上显示的模型名称，默认 DeepSeek |
| `LLM_THINKING` / `LLM_REASONING_EFFORT` | 否 | DeepSeek V4 默认开启思考模式（强度 high），整理一批材料要几分钟。这里默认 `disabled`；需要更强的推理时设 `LLM_THINKING=enabled`，强度默认 `low`（可选 `low` / `high` / `max`） |
| `ZHIHU_ACCESS_SECRET` | 推荐 | 知乎开放平台 Access Secret（developer.zhihu.com 个人中心生成）。也可用 `ZHIHU_ACCESS_SECRET_FILE` 或 `secrets/access_secret` 文件 |
| `ZHIDA_AS_LLM=1` | 否 | 没有 `LLM_API_KEY` 时，用知乎直答作为模型（`ZHIDA_MODEL` 默认 `zhida-thinking-1p5`） |
| `ZHIHU_PARAM_STYLE` | 否 | 查询参数写法：`pascal`（`Query`/`Count`，默认，2026-11-25 已用真实 Access Secret 验证可用）或 `lower`（`query`/`count`） |
| `ZHIHU_CACHE_MS` / `ZHIHU_HOT_CACHE_MS` | 否 | 开放平台结果缓存时间，默认 5 分钟 / 热榜 30 分钟（热榜接口额度只有 100 次，所有访客共用缓存） |
| `ANALYZE_MAX_CHECKS` | 否 | 每轮最多深入核查的论断数，默认 6（控制额度） |
| `ZHIHU_FAVORITES_LISTS_PATH` / `ZHIHU_FAVORITES_ITEMS_PATH` / `ZHIHU_FAVORITES_RECENT_PATH` | 否 | 默认已内置官方路径 `/api/v1/user/favlists`、`/api/v1/user/favlist_contents`（参数 `FavlistUrlToken`）与 `/api/v1/user/collections` |
| `ZHIHU_OAUTH_APP_ID` / `ZHIHU_OAUTH_APP_KEY` / `ZHIHU_OAUTH_REDIRECT_URI` | 否 | 在黑客松「编辑项目」页填写回调地址并查看分配的 `APP_ID` 和 `KEY` 后填入前两项即可（授权与换取令牌端点已内置 `https://openapi.zhihu.com/authorize` 与 `/access_token`，回调默认 `https://zhigeng.onrender.com/auth/zhihu/callback`） |
| `ZHIGENG_DATA_FILE` | 否 | 云空间与分享写入的 JSON 文件；不填只存内存（重启清空） |
| `PORT` / `HOST` | 否 | 默认 `9000` / `0.0.0.0`（CloudBase 云函数的约定）。本机启动脚本会设 `PORT=8787`、`HOST=127.0.0.1`，同一 Wi-Fi 下的其他设备访问不到 |
| `DEPLOY_TARGET` | 否 | 设为 `aiworks` 表示运行在云函数上：分析改为「整理 → 检索 → 核查」三次独立请求，云空间与分享只保存在访客浏览器 |
| `DAILY_MODEL_LIMIT` / `DAILY_ZHIHU_LIMIT` | 否 | 全站每日上游调用上限，默认 `300` / `600`，北京时间 0 点重置，填 `0` 表示不限。公开部署时防止模型余额和开放平台额度被刷光；超出后返回 `DAILY_BUDGET_EXHAUSTED`，页面如实提示 |
| `PUBLIC_ORIGIN` / `ALLOWED_ORIGINS` | 否 | 前端与服务器分开部署时允许的来源；同时在 `index.html` 的 `<meta name="zhigeng-api-base">` 填服务器地址 |
| `ALLOW_ZHIHU_PAGE_FETCH=1` | 否 | 允许服务器抓取知乎网页正文。**默认关闭**，确认符合平台规则后再开 |

---

## 四、知乎开放平台能力怎么用在产品里

| 开放平台能力 | 接口 | 在知更里的作用 |
| --- | --- | --- |
| 全网搜索 | `GET /api/v1/content/global_search` | 为教程步骤找官方文档依据（优先 `host=="官方域名"` 过滤） |
| 知乎搜索 | `GET /api/v1/content/zhihu_search` | 找同题的其他回答，补「第 2 份独立来源」；为事实性论断补社区视角 |
| 问题下的回答 | `GET /api/v1/content/question_answers` | 材料来自知乎问题时，直接看同一问题下其他作者的回答 |
| 知乎热榜 | `GET /api/v1/content/hot_list` | 首页「知识发现」：从热榜问题开始整理 |
| 额度查询 | `GET /api/v1/quota` | 服务状态弹窗里查看剩余额度（不消耗额度） |
| 知乎直答 | `POST /v1/chat/completions` | 可选：作为模型（`ZHIDA_AS_LLM=1`）。观点比较始终以搜索结果为依据，不用直答代替检索 |
| 我的收藏（OAuth / Access Secret） | 按官方文档配置路径 | 按收藏夹导入材料 |

鉴权按官方方式：`Authorization: Bearer <Access Secret>` + 秒级 `X-Request-Timestamp`，密钥只在服务器。相同检索 5 分钟内走缓存、并发请求去重；额度用尽时返回 `ZHIHU_QUOTA_EXHAUSTED`，页面如实提示，**不返回任何替代数据**。

---

## 五、对照 S3 规则的自查

以下规则来自公开报道与其他参赛团队公开的仓库说明（官方规则页面未能直接读取），提交前请以官方文档为准：

- [x] 赛道：AI × 知识与探索 —— 把收藏变成可理解、可验证、可迁移的知识（问题卡、核查、可靠结论、个人模型）
- [x] 使用知乎开放能力：知乎搜索、全网搜索、热榜、问题回答、额度查询；收藏夹接入与 OAuth 已预留并可配置
- [x] 不返回伪造数据：未配置、额度用尽、上游失败时返回明确错误码与原因；离线模式全程标注
- [x] 缓存 + 去重 + 实时额度查询 + 额度耗尽如实提示
- [x] 密钥只放服务器（环境变量或文件），前端不接触
- [x] 观点比较不用直答替代搜索
- [x] 部署形态：前端 + Node 后端，不写数据库（可选写单个 JSON 文件）
- [x] 公网可访问的体验链接（必交）：https://zhigeng.onrender.com（Render 免费实例，空闲 15 分钟后休眠，首次打开约需十几秒；评审前先打开一次唤醒）
- [ ] 产品说明计划书（必交）
- [ ] 仓库链接、90 秒演示视频（选交、加分）
- [ ] 保留 AI 交互记录、设计底稿与开发日志作为创作佐证

时间线（公开信息）：报名截至 12 月 4 日；作品提交 12 月 5 日 10:00 至 12 月 7 日 10:00；12 月 19 日深圳决赛路演。

---

## 六、部署

- **Render（免费 Node Web 服务，给队友测试用）**：运行 `python3 scripts/build_render.py . zhigeng-render` 生成（放在本文件夹的 zhigeng-render 里）只含 `index.html`、`server.js`、`package.json`、`package-lock.json`、`render.yaml`、`README.md` 的干净目录（不含密钥），上传到 GitHub 私有仓库后在 Render 选 New → Blueprint。`render.yaml` 配置免费实例、新加坡机房、健康检查 `/healthz`；`LLM_API_KEY`、`ZHIHU_ACCESS_SECRET` 标为 `sync: false`，第一次创建时在 Render 页面粘贴。免费实例 15 分钟无访问会休眠，再次打开约需 1 分钟。
- **知乎 AI Works（CloudBase HTTP 云函数）**：平台只允许运行时代码读取 `PORT` / `HOST`，不支持环境变量。运行 `python3 scripts/build_aiworks.py . ../zhigeng-aiworks --zip ../zhigeng-aiworks-base.zip` 生成部署目录和不含密钥的基础包：`server.js` 去掉了 `.env` 与环境变量读取，配置改从 `zhigeng.config.json` 读取（模板不含密钥，`DEPLOY_TARGET=aiworks`）；同时按知乎官方 deploy-helper v1.2.0 协议生成平台必需的 `scf_bootstrap`（0755，导出 `PORT=9000` 后执行 `npm run start`）、`cloudbaserc.json`（Node 20.19 HTTP 云函数）和 `_tmp/deploy-plan.json`、`_tmp/backend.deploy.json`、`_tmp/settle.agent.json`，ZIP 以输出目录名为唯一根目录。生成后会自动运行 `scripts/check_aiworks.py`（用官方 JSON Schema 和公开规则检查描述文件、源码与 ZIP 结构），也可以单独运行。再在自己电脑上运行 `python3 scripts/pack_aiworks_zip.py <基础包.zip> .env <输出.zip>`：脚本只把 `.env` 里的 `LLM_API_KEY`、`ZHIHU_ACCESS_SECRET` 等写进包内的 `zhigeng.config.json`，只打印「已填／未填」。最后在 AI Works「创建项目 → 上传源码」上传这个 ZIP，平台会按 CloudBase 规范构建和部署。**注意：`LLM_API_KEY`、`ZHIHU_ACCESS_SECRET` 会以明文随部署包上传**，建议使用只充少量余额的专用 Key，赛后删除并重置知乎 Access Secret。
- **其他 Node 平台**：上传 `index.html`、`server.js`、`package.json`，启动命令 `node server.js`，平台注入 `PORT`，在平台的密钥管理里配置 `LLM_API_KEY`、`ZHIHU_ACCESS_SECRET`。
- **前后端分开部署**：静态托管 `index.html`，在其中 `<meta name="zhigeng-api-base" content="https://你的服务器">`；服务器设置 `PUBLIC_ORIGIN=https://前端域名`。
- 健康检查：`GET /healthz`。

---

## 七、90 秒演示建议

只讲一条主线：从知乎来，核查完，再回到知乎。

路演前：第一次打开网站会先出现开场选择页，选「以示例模式开始」就有预先整理好的 7 个收藏夹、核查结果和知识节点，不用登录，也不会动到自己的数据。顶部「我的知乎 / 示例模式」随时切换；示例点乱了，点切换按钮旁边的 ↺ 恢复初始示例。想在台上展示开场选择页本身，在地址后面加 `#welcome`。

1. 首页：「收藏的长文，逐句核对后再用。」示例收藏夹里直接看到被划掉的原话和更正（10 秒）
2. 粘贴一条知乎回答链接 →「收藏并整理核查」→ 开放平台取到这条回答 → 开始整理（15 秒）。也可以从右栏热榜点一个问题
3. 结果页：先给答案和步骤，每条说法标出「有资料支持 / 与资料不符 / 暂无资料支持」，展开看原句和依据（30 秒）
4. 一处「与资料不符」→「写评论提醒原作者」→「复制并打开原文」，在原回答下发评论（20 秒）
5. 收尾：用知更核查热门教程的真实统计，一句话讲清价值（15 秒）

知识节点和评测工具不放进 90 秒演示，留到计划书和路演答疑。

---

## 八、测试

```bash
pip install playwright          # 需要本机 Chrome/Chromium，可用 CHROME_PATH 指定
python3 tests/e2e_offline.py index.html   # 离线演示模式全流程（102 项）
python3 tests/e2e_server.py               # 启动上游替身 + server.js，跑在线全流程与部署包检查（101 项；没有 scripts/ 时 92 项）
node tests/json-repair.test.js             # 模型返回格式有误时的 JSON 修补（9 项）
```

`tests/mock-upstream.js` 是本地联调用的上游替身（模拟开放平台与模型接口），返回固定数据，只用于测试。

---

## 九、需要你们确认的地方

1. **查询参数大小写**：社区资料显示知乎搜索使用 `Query` / `Count`，其他 SDK 写作小写。拿到额度后先用一个真实检索验证，必要时设 `ZHIHU_PARAM_STYLE=lower`。
2. **收藏夹与 OAuth 接口路径**：当前代码按环境变量读取，没有猜测默认值；按官方文档或 12 月 5 日发放的凭证填写。
3. **示例材料**：「一键填入示例材料」里的第一篇是演示用笔记（已标注「非真实知乎回答」），第二篇是 pandas 官方发行说明的原文节选。
4. **实验样本台账**：57 张实验卡的 172 条种子链接全部来自抖音短视频收藏，页面已注明来源，并提供「去知乎找同题回答」把问题带回知乎取证。
5. 本次改造在没有外网的环境里完成：在线流程用上游替身验证了接口契约与校验逻辑，**尚未用真实的 DeepSeek 与知乎开放平台密钥跑过**。
