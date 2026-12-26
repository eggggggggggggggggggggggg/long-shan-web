#!/bin/sh
# HyperFrames 碰到中文路徑會直接當掉（0xC0000409），所以先複製到全英文的暫存資料夾再跑。
# 用法: sh build.sh check | sh build.sh snapshot --at 0,3 | sh build.sh render -q draft --start 0 --end 4 -o renders/x.mp4
D="$(cd "$(dirname "$0")" && pwd)"; T="$LOCALAPPDATA/Temp/plum-A"; T="$(cygpath -u "$T")"; mkdir -p "$T/p/assets" "$T/out"
cp "$D/index.html" "$T/p/"; cp -r "$D/assets/." "$T/p/assets/"; W="$(cygpath -m "$T")"
c=$1; shift
case $c in
 render) o=; n=$#; while [ $n -gt 0 ]; do a=$1; shift; n=$((n-1)); if [ "$a" = "-o" ]; then o=$1; shift; n=$((n-1)); else set -- "$@" "$a"; fi; done
   sh "$D/../hf.sh" render "$W/p" -w 2 -o "$W/out/o.mp4" "$@" && cp "$T/out/o.mp4" "$D/$o" && echo "→ $o";;
 snapshot) rm -rf "$T/snap"; sh "$D/../hf.sh" snapshot "$W/p" --no-end -o "$W/snap" "$@";;
 *) sh "$D/../hf.sh" $c "$W/p" "$@";;
esac
