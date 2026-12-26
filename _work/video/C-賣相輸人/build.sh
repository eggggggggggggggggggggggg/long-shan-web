#!/bin/sh
# 算圖。snapshot、render 遇到中文資料夾名會當掉，所以先複製到純英文的暫存資料夾。
# 用法: sh build.sh draft [起秒 迄秒]   → renders/draft.mp4
#       sh build.sh final              → renders/v2.mp4，再輸出 _work/video/完稿/ 的三個檔
set -e
P="$(cd "$(dirname "$0")" && pwd)"; V="$P/.."; T="${TMP_BUILD:-${TEMP:-/tmp}/c-maixiang}"; mkdir -p "$T/c" "$P/renders"
cp "$P/index.html" "$T/c/"; rm -rf "$T/c/assets"; cp -r "$P/assets" "$T/c/"
if [ "$1" = final ]; then
  sh "$V/hf.sh" render "$T/c" -o "$T/full.mp4" -q delivery --crf 10 -w 2 --quiet
  # 重新壓一次：只在換鏡的地方放關鍵格，片尾靜止時不插，紙紋才不會閃
  K=0,2.2,3.7,5.3,7.9,9.3,12.6,15.2,15.5333
  ffmpeg -y -v error -i "$T/full.mp4" -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -force_key_frames "$K" -x264-params keyint=600:min-keyint=1:scenecut=0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$P/renders/v2.mp4"
  O="$V/完稿"; mkdir -p "$O"; cp "$P/renders/v2.mp4" "$O/C-賣相輸人.mp4"
  ffmpeg -y -v error -i "$P/renders/v2.mp4" -an -c:v copy -movflags +faststart "$O/C-賣相輸人-無聲.mp4"
  ffmpeg -y -v error -i "$T/full.mp4" -frames:v 1 -q:v 2 "$O/C-賣相輸人-封面.jpg"
else
  sh "$V/hf.sh" render "$T/c" -o "$T/draft.mp4" -q draft -w 2 --quiet ${2:+--start $2} ${3:+--end $3}; cp "$T/draft.mp4" "$P/renders/draft.mp4"
fi
