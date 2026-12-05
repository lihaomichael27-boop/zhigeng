#!/bin/bash
# 知更 · 在线模式一键启动（macOS）
# 第一次运行：粘贴 DeepSeek API Key（输入时屏幕不显示）→ 自动验证并保存到本目录的 .env → 启动服务并打开浏览器。
# 以后再运行：直接启动。要更换密钥，删除本目录的 .env 后重新运行即可。

cd "$(dirname "$0")" || exit 1
PORT="${PORT:-8787}"
URL="http://127.0.0.1:${PORT}"

pause_exit() { echo ""; read -r -p "按回车键关闭" _; exit "${1:-1}"; }
open_url() { (command -v open >/dev/null 2>&1 && open "$1" >/dev/null 2>&1) || (command -v xdg-open >/dev/null 2>&1 && xdg-open "$1" >/dev/null 2>&1) || true; }
set_env() { # set_env KEY VALUE：替换或追加 .env 中的一行
  local k="$1" v="$2"
  grep -v -E "^${k}=" .env > .env.tmp 2>/dev/null
  mv .env.tmp .env
  printf '%s=%s\n' "$k" "$v" >> .env
  chmod 600 .env
}

echo "========================================"
echo "  知更 · 刘看山收藏助手 —— 在线模式"
echo "========================================"

# 1) Node.js
if ! command -v node >/dev/null 2>&1; then
  for p in /opt/homebrew/bin /usr/local/bin "$HOME/.volta/bin" "$HOME/.local/bin"; do
    [ -x "$p/node" ] && export PATH="$p:$PATH"
  done
fi
if ! command -v node >/dev/null 2>&1; then
  echo "没有找到 Node.js。请到 https://nodejs.org 下载并安装 LTS 版本（18 或更高），装好后重新运行本脚本。"
  pause_exit 1
fi
NODE_MAJOR=$(node -p "process.versions.node.split('.')[0]" 2>/dev/null || echo 0)
if [ "$NODE_MAJOR" -lt 18 ] 2>/dev/null; then
  echo "当前 Node.js 版本是 $(node -v)，需要 18 或更高版本。"
  pause_exit 1
fi
if [ ! -f server.js ] || [ ! -f index.html ]; then
  echo "没有在 $(pwd) 找到 server.js 和 index.html，请确认本脚本和它们在同一个文件夹里。"
  pause_exit 1
fi

# 2) DeepSeek 密钥（只保存在本机 .env）
touch .env && chmod 600 .env
if ! grep -q -E '^LLM_API_KEY=.+' .env; then
  while :; do
    echo ""
    echo "请粘贴你的 DeepSeek API Key，然后按回车。"
    echo "（为了安全，粘贴后屏幕上不会显示任何字符，这是正常的）"
    read -r -s KEY; echo ""
    KEY=$(printf '%s' "$KEY" | tr -d '[:space:]')
    if [ -z "$KEY" ]; then echo "没有读到内容，请重新粘贴。"; continue; fi

    echo "正在向 DeepSeek 验证密钥……"
    RESP=$(curl -s --max-time 15 -w '\n%{http_code}' -H "Authorization: Bearer ${KEY}" https://api.deepseek.com/models 2>/dev/null)
    CODE=$(printf '%s' "$RESP" | tail -n1)
    BODY=$(printf '%s' "$RESP" | sed '$d')
    MODEL=""
    if [ "$CODE" = "200" ]; then
      for m in deepseek-flash deepseek-v4-flash deepseek-v4-pro deepseek-chat; do
        if printf '%s' "$BODY" | grep -q "\"${m}\""; then MODEL="$m"; break; fi
      done
      [ -z "$MODEL" ] && MODEL=$(printf '%s' "$BODY" | grep -o '"id" *: *"[^"]*"' | head -n1 | sed 's/.*"\([^"]*\)"$/\1/')
      echo "✓ 密钥有效，将使用模型：${MODEL:-deepseek-flash}"
      break
    elif [ "$CODE" = "401" ] || [ "$CODE" = "403" ]; then
      echo "✗ DeepSeek 拒绝了这个密钥（HTTP ${CODE}）。请检查是否复制完整，再粘贴一次；按 Ctrl+C 可退出。"
      continue
    else
      echo "⚠ 暂时连不上 DeepSeek（HTTP ${CODE:-000}），先保存密钥继续启动；如果之后分析报错，请检查网络或密钥。"
      break
    fi
  done
  set_env LLM_API_KEY "$KEY"
  set_env LLM_BASE_URL "https://api.deepseek.com"
  set_env LLM_MODEL "${MODEL:-deepseek-flash}"
  set_env LLM_PROVIDER_NAME "DeepSeek"
  unset KEY RESP BODY
  echo "✓ 已保存到本机：$(pwd)/.env（只在这台电脑上，不会上传）"
fi

# 3) 知乎开放平台（可选）
if ! grep -q -E '^ZHIHU_ACCESS_SECRET=' .env; then
  echo ""
  echo "（可选）如果已经有知乎开放平台 Access Secret，现在粘贴后按回车；没有就直接按回车跳过："
  read -r -s ZS; echo ""
  ZS=$(printf '%s' "$ZS" | tr -d '[:space:]')
  set_env ZHIHU_ACCESS_SECRET "$ZS"
  if [ -n "$ZS" ]; then echo "✓ 知乎 Access Secret 已保存"; else echo "已跳过：搜索核查、热榜、去知乎找同题回答需要它，之后可在 .env 里补上 ZHIHU_ACCESS_SECRET="; fi
  unset ZS
fi

# 4) 端口检查
if command -v lsof >/dev/null 2>&1 && lsof -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo ""
  echo "端口 ${PORT} 已被占用，知更可能已经在运行。正在打开 ${URL} ……"
  echo "如果打不开，请关掉之前运行知更的终端窗口后重试。"
  open_url "$URL"
  pause_exit 0
fi

# 5) 启动
echo ""
echo "正在启动知更，浏览器会自动打开 ${URL}"
echo "要停止服务：在这个窗口按 Ctrl + C，或直接关掉窗口（关掉后服务也会停止）。"
echo ""
( sleep 2; open_url "$URL" ) &
# 本机运行只监听 127.0.0.1：同一 Wi-Fi 下的其他设备访问不到，密钥额度不会被别人用掉。
# Node 20+ 用 --watch：server.js 更新后自动重启，不用重新双击。
WATCH=""
[ "$NODE_MAJOR" -ge 20 ] 2>/dev/null && WATCH="--watch"
HOST=127.0.0.1 PORT="$PORT" exec node $WATCH server.js
