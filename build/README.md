# build：生成 index.html 的构建脚本

网站跑起来**不需要**这个文件夹：仓库根目录的 `index.html` 已经是生成好的完整页面。
这个文件夹是给**以后接着改页面**的人用的。根目录的 `index.html` 有上万行，直接手改很容易改坏；以后改页面请改这里的脚本，再重新生成。

`server.js` 不是生成的，要改后端直接改 `server.js`。

## 文件

| 文件 | 作用 |
|---|---|
| `src/original.html` | v45 原版页面，所有改动的底稿。不要直接改它 |
| `src/zg-runtime.js` | v46 加入的运行时脚本（连服务器、知乎检索、热榜、收藏夹导入），生成时嵌进页面 |
| `build_html.py` | 主脚本：读底稿，套上 v46 改动，再依次套各层脚本，写出 index.html |
| `v47_ui.py` | v47 界面改版：一条主线、统一核查状态、先给答案 |
| `v48_theme.py` | v48 批注本主题 |
| `v49_backflow.py` | v49 回到知乎：评论草稿 |
| `v50_home.py` | v50 首页草案，**没上线**，在 `build_html.py` 里是注释掉的 |
| `v51_zhihulink.py` | v51 知乎链接改走开放平台摘要 |
| `v52_library.py` | v52 以收藏夹为中心的首页 |
| `v53_coverflow.py` | v53 收藏夹封面流 |
| `v54_oauth.py` | v54 知乎 OAuth 2.0 登录状态栏、近期收藏与收藏夹导入升级 |
| `v55_logo.py` | v55 将浏览器标签页图标与顶部导航栏品牌 Logo 换为浅蓝白小眼睛知更鸟矢量图标 |
| `v56_ui.py` | v56 结果页视觉层，照「样板 J · 结果页」的排版与节奏（只改尺寸与边线，配色沿用现有变量） |
| `v57_ui.py` | v57 收藏列表精简成「状态色条＋标题＋状态标签」、知识节点页收成状态方块与三个标签、导航改名 |
| `v58_naming.py` | v58 全项目命名统一：我的整理→收藏，结论库→知识节点 |
| `v59_fix.py` | v59 补回精简时藏掉的功能：待整理的收藏能「移除」，知识节点卡露出一行结论和「查看原笔记」「更多调整」 |
| `v60_resultj.py` | v60 结果页照样板 J：「需要更正」「风险提示（思考过程收起）」分栏 |
| `v61_nodesn.py` | v61 知识节点页照样板 N：一行计数、两列卡片、进阶内容收起 |
| `v62_cfcard.py` | v62 首页封面卡片：自定义颜色、文章列表、对应的知识节点状态 |
| `v63_mode.py` | v63 开场选择页、示例模式（预置收藏夹与知识节点）、顶部模式切换 |
| `v64_resultpdf.py` | v64 结果页照样板 J（PDF 版）：步骤 → 风险提示卡 → 核对后需要更正卡 → 追问 |
| `v65_hotanswers.py` | v65 知乎高赞回答：同一问题下的回答（或按标题搜索）按赞同数排序，可收藏或补进知识节点 |
| `v66_guide.py` | v66 使用教程页重写 + 按任务走的新手指引（我的知乎、示例模式各一套） |
| `data/study-2026-11-29.json` | 示例收藏夹的数据，`v52_library.py` 生成时读取 |

## 怎么生成

只需要 Python 3，不用装别的包。在仓库根目录运行：

```
python3 build/build_html.py              # 生成到 build/dist/index.html，先看看再说
python3 build/build_html.py index.html   # 直接覆盖根目录的 index.html
```

**核对**：不做任何改动直接生成，结果应该和现在仓库根目录的 `index.html` 一字不差（v66 时 SHA-256 开头 `157e7124`；合并了新层之后以最新一次生成为准）。
Mac 上可以用 `shasum -a 256 build/dist/index.html` 查看。

## 怎么改

- 每一版改动是单独一层脚本，里面有一个 `apply(s)`：传入上一层的页面文本，返回改好的文本。
- 替换都用 `rep(旧文本, 新文本)` 这种写法，会检查旧文本出现的次数，对不上就停下报错，不会悄悄生成坏页面。
- **加新功能**：新建 `v56_xxx.py`，写好 `apply(s)`，然后在 `build_html.py` 末尾 v55 那两行后面加两行：`import v56_xxx` 和 `s = v56_xxx.apply(s)`。
- **撤回某一版**：在 `build_html.py` 里把那一层的两行注释掉，重新生成。
- 别手改根目录的 `index.html`：下次一生成就会被覆盖掉。

## 改完怎么测

测试在仓库的 `tests` 文件夹，需要 Node.js 18+、`pip install playwright`，以及 Chrome 或 Chromium：

```
python3 tests/e2e_offline.py "$(pwd)/index.html"   # 页面离线测试（v54 时 70 项）
python3 tests/e2e_server.py                       # 连上 server.js 和假上游的测试（96 项）
node tests/json-repair.test.js                    # 模型 JSON 修补（9 项）
```

## 迁移清单

1. **代码**：整个仓库就是全部代码。新的 Render 账号里选 New → Blueprint，连上这个仓库，它会按 `render.yaml` 自动建服务、填好大部分配置。
2. **密钥**：`render.yaml` 里只有两项要手动粘贴，`LLM_API_KEY` 和 `ZHIHU_ACCESS_SECRET`。另外，旧 Render 的环境变量页上如果还有 `render.yaml` 里没写的项，也要照抄过去。
3. **换了网址的话**：
   - 如果旧环境里设过 `PUBLIC_ORIGIN`、`ALLOWED_ORIGINS`，要改成新网址。
   - 接知乎登录时，`ZHIHU_OAUTH_REDIRECT_URI` 和知乎那边登记的回调地址都要用新网址：`https://新网址/auth/zhihu/callback`。
4. **用户的收藏**：收藏存在每个人自己的浏览器里，而且绑定网址。换网址前，在旧网址点「备份」，到新网址点「恢复备份」。注意「待整理」里的条目不进备份，迁移前先整理完。
