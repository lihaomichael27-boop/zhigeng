# 知更 · 刘看山收藏助手：交接说明（写给接手的 Claude 和组员）

在新的账号或新的对话里接手这个项目时，先读这一份。

## 项目

- **是什么**：知乎黑客松 S3（AI × 知识与探索）参赛作品。用户把知乎收藏整理成能回查的问题卡和结论；每条说法都要核查过依据。
- **线上**：https://zhigeng.onrender.com（Render 免费版。15 分钟没人访问会休眠，再打开要等约 1 分钟）
- **仓库**：https://github.com/lihaomichael27-boop/zhigeng（公开。推到 main 后 Render 会自动部署）
- **当前版本**：v59，在 v56–v58 的界面改版（结果页排版、收藏列表与知识节点页精简、命名统一为「收藏 / 知识节点」）之上，补回了精简时藏掉的功能：待整理的收藏能移除，知识节点卡能看到结论和「查看原笔记」。`index.html` SHA-256 开头 `38491fd7`。

## 文件

| 路径 | 说明 |
|---|---|
| `index.html` | 整个前端，单文件。**由 `build/` 生成，不要手改** |
| `server.js` | 后端，手写的，直接改。Node 18+，不用装依赖 |
| `build/` | 生成 `index.html` 的脚本，用法见 `build/README.md` |
| `tests/` | 离线页面测试、联调测试、JSON 修补单元测试 |
| `package.json`、`package-lock.json`、`render.yaml` | Render 部署用 |
| `README.md` | 产品说明：功能、环境变量、知乎开放平台用法、演示建议 |
| `.env.example` | 配置模板：复制成 `.env` 再填密钥（模板里密钥是空的） |
| `start-online.command` | macOS 本机一键启动：第一次运行会让你自己粘贴密钥，存进本目录的 `.env` |

本机文件夹里还有几样不进仓库的东西：

- `.env`：本机密钥，**永远不上传，也不要读出或打印里面的值**。
- `zhigeng-render/`：旧的部署副本，已经过时，以根目录为准。
- `scripts/`、`deploy/`：AI Works 打包用的旧工具。
- `备份/`、`资料/`：旧版页面和核查实验数据。
- `zhigeng-完整源码-日期.zip`：仓库加 build 的快照。

## 常用操作

- **改页面**：新建一层 `build/v60_xxx.py`，在 `build/build_html.py` 末尾挂上，然后运行 `python3 build/build_html.py index.html`。
- **核对生成**：不做任何改动直接生成，结果应该和现有的 `index.html` 一字不差（v59 时 SHA-256 开头 `38491fd7`；合并了新层之后以最新一次生成为准）。
- **测试**（需要 Node 18+、`pip install playwright` 和 Chrome）：
  - `python3 tests/e2e_offline.py "$(pwd)/index.html"`：v59 时 72 项
  - `python3 tests/e2e_server.py`：96 项；仓库里没有 `scripts/`（AI Works 打包工具）时自动跳过那一组，是 87 项
  - 在 Mac 上跑测试要先指定 Chrome：`export CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`
  - `node tests/json-repair.test.js`：9 项
- **本机运行**：双击 `start-online.command`，或者运行 `node server.js`，默认端口 9000。

## 发布流程

用户自己在 GitHub 网页上传文件：Add file → Upload files → Commit changes。上传后要核对两处：

- GitHub raw 文件的 SHA-256 和本地一致；
- 线上首页的 SHA-256 和 `index.html` 一致。

## 多人一起改

- 只有仓库管理员能上传到 GitHub。组员改完，把改动的文件发给管理员，并写清每个文件在项目里的位置（根目录、`build/` 还是 `tests/`）。
- 推到 main 就会自动上线，传之前先在本机生成、跑完测试。
- 新的一层先在群里认领编号（v56、v57……），免得两个人都叫 v56；`build/build_html.py` 末尾挂层的那几行，合并时按编号顺序排。
- 两个人不要同时改 `server.js` 的同一段；改之前先说一声。
- 不要上传 `.env`、`build/dist/`、`__pycache__/`。

## 和用户合作的规矩

- 一律用中文回复。
- 请用户上传文件时，说清楚每个文件来自哪个文件夹（例如 `zhigeng-v46-online` 根目录，或它下面的 `tests`、`build`），以及要传到仓库的哪个位置。
- 每次改动都要同步更新到用户桌面的 `zhigeng-v46-online` 文件夹，保持和 GitHub、线上一致。
- 密钥由用户自己粘贴到 `.env` 或 Render 环境变量里。不要在对话里索要密钥，也不要查看或处理密钥的值。
- 不要改动桌面上的 `zhigeng-v46` 文件夹，那是团队的原始版本。
- 删除任何文件，包括 GitHub 上的，都要先得到用户明确同意。
- 不要在用户的终端里替他输入命令。

## 迁移到新的 GitHub 或 Render 账号

1. 新建 GitHub 仓库，把这个文件夹里属于仓库的文件传上去：上面「文件」表里那些，加上本文件。
2. 在 Render 里选 New → Blueprint，连上新仓库。
3. 手动粘贴 `LLM_API_KEY` 和 `ZHIHU_ACCESS_SECRET`。旧 Render 上如果还有 `render.yaml` 里没写的环境变量，也照抄过去。
4. 网址变了的话，要做三件事：
   - 把 `PUBLIC_ORIGIN`、`ALLOWED_ORIGINS` 改成新网址（如果设过）；
   - 知乎 OAuth 的回调地址改成 `https://新网址/auth/zhihu/callback`；
   - 用户在旧网址点「备份」，再到新网址点「恢复备份」。收藏存在浏览器里、绑定网址；「待整理」里的条目不进备份。

## 版本简史

| 版本 | 内容 |
|---|---|
| v46 | 接入知乎开放平台：搜索、热榜、收藏夹导入、服务状态 |
| v47 | 界面改版：一条主线、统一核查状态、先给答案 |
| v48 | 批注本主题；热榜改成网格 |
| v49 | 回到知乎：生成评论草稿；模型 JSON 修补 |
| v50 | 首页草案，没上线 |
| v51 | 知乎链接改走开放平台摘要；问题链接用 QuestionUrl；回答缺标题时用摘要开头补 |
| v52 | 以收藏夹为中心的首页；模型返回坏格式时请它修一次 |
| v53 | 收藏夹封面流：拖动、滑动、键盘切换，切换时列表跟着换 |
| v54 | 知乎官方 OAuth 2.0 登录（`app_id`/`app_key`、`X-OAuth-Token`、退出授权）与收藏夹／近期收藏导入 |
| v55 | 浏览器标签页图标与顶部导航栏品牌 Logo 更新为浅蓝白小眼睛知更鸟矢量图标（保留「刘看山收藏助手」副标题） |
| v56 | 结果页视觉层（照「样板 J · 结果页」）：版心 880、标题 28px、分区 2px 顶线、步骤分隔线、元信息与按钮字号；只改尺寸与边线，配色沿用现有变量 |
| v57 | 收藏列表缩成「状态色条＋标题＋状态标签」；知识节点页三步框只留数量、标签栏只留三个、节点方块只露名称与状态；导航改为「我的收藏夹／我的知识节点」（v58 再去掉「我的」） |
| v58 | 全项目命名统一：我的整理→收藏，结论库→知识节点（含页面标题、返回链接、按钮、教程、无障碍名、导出文件名）；页面里旧名残留清零 |
| v59 | 补回 v57 精简时藏掉的功能：待整理的收藏露出「移除」；收藏标题悬停提示可点；知识节点卡露出一行结论和「查看原笔记」「更多调整」（原文出处与 8 项清单仍收起） |

## 知乎登录（2026-12-05 已启用）

- Render 环境变量已加 `ZHIHU_OAUTH_APP_ID`（黑客松平台分配的 1220）和 `ZHIHU_OAUTH_APP_KEY`（用户自己粘贴）；`ZHIHU_OAUTH_REDIRECT_URI` 原本就有。黑客松平台「编辑项目」里的回调地址是 `https://zhigeng.onrender.com/auth/zhihu/callback`，两边必须一字不差。
- 实测：`/api/status` 的 `zhihuOAuth` 为 true，授权页显示「知乎 ⇄ 知更」，用户本人点「确认授权」后回到 `/#zhihu-folder`，已授权。收藏夹列表和近期收藏接口都返回 200，但测试账号是空列表（可能账号没有公开收藏夹，待确认）。
- 登录状态存在服务器内存里：Render 休眠或重新部署后，用户要重新点一次知乎登录。
- App Key 曾出现在聊天记录里：比赛测完在平台上换新的，再更新 Render 上的值。
- 知乎官方 zhihu-hackathon Skill 和它生成的示例项目在桌面 `zhihu-hackathon/`（临时内容，清理方法见那里的 `清理说明.md`），和本仓库无关。
