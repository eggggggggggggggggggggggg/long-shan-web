#!/bin/sh
# HyperFrames 包裝：關掉使用回報、用已裝好的 Chromium、限制 2 個算圖程序。用法: sh _work/video/hf.sh render _work/video/<案子> -o out.mp4
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
V="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
B=$(ls -d "$LOCALAPPDATA"/ms-playwright/chromium_headless_shell-1260/*/*.exe 2>/dev/null | head -1)
[ -n "$B" ] && export HYPERFRAMES_BROWSER_PATH="$(cygpath -w "$B")"
case "$1" in render|check|snapshot|lint|docs|doctor|keyframes|audio|measure|timeline|compositions) ;; *) echo "這個指令不開放：$1（會連外、登入或分享）"; exit 2;; esac
exec node "$V/node_modules/hyperframes/bin/hyperframes.mjs" "$@"
