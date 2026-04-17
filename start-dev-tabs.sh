#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

if [[ ! -d "$BACKEND_DIR" || ! -d "$FRONTEND_DIR" ]]; then
  echo "错误：未找到 backend 或 frontend 目录。请将脚本放在项目根目录执行。"
  exit 1
fi

BACKEND_CMD="cd \"$BACKEND_DIR\" && if [[ -f .venv/bin/activate ]]; then source .venv/bin/activate; fi && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
FRONTEND_CMD="cd \"$FRONTEND_DIR\" && if [[ ! -d node_modules ]]; then npm install; fi && npm run dev"
BACKEND_RUN="bash -lc '$BACKEND_CMD; EXIT_CODE=\$?; echo; echo \"[Backend exited with code \$EXIT_CODE] 按回车关闭...\"; read -r _'"
FRONTEND_RUN="bash -lc '$FRONTEND_CMD; EXIT_CODE=\$?; echo; echo \"[Frontend exited with code \$EXIT_CODE] 按回车关闭...\"; read -r _'"
SESSION_NAME="academic-figure-dev"

if command -v tmux >/dev/null 2>&1; then
  if tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
    tmux attach-session -t "$SESSION_NAME"
    exit 0
  fi

  tmux new-session -d -s "$SESSION_NAME" -n Backend "$BACKEND_RUN"
  tmux set-option -t "$SESSION_NAME" remain-on-exit on
  tmux new-window -t "$SESSION_NAME" -n Frontend "$FRONTEND_RUN"
  tmux select-window -t "$SESSION_NAME:Backend"
  tmux attach-session -t "$SESSION_NAME"
  exit 0
fi

if command -v gnome-terminal >/dev/null 2>&1; then
  gnome-terminal --window --title="Backend" -- bash -lc "$BACKEND_CMD; exec bash"
  gnome-terminal --window --title="Frontend" -- bash -lc "$FRONTEND_CMD; exec bash"
  exit 0
fi

if command -v xfce4-terminal >/dev/null 2>&1; then
  xfce4-terminal --title="Backend" --command="bash -lc '$BACKEND_CMD; exec bash'"
  xfce4-terminal --title="Frontend" --command="bash -lc '$FRONTEND_CMD; exec bash'"
  exit 0
fi

echo "未检测到 tmux / gnome-terminal / xfce4-terminal。"
echo "推荐先安装 tmux：sudo apt install tmux"
exit 1
