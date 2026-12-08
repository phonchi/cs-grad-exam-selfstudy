#!/usr/bin/env bash
# 用 mineru CLI（本機受管 parse-server，basic 層級）把試卷轉成 Markdown＋LaTeX。
# 用法：tools/tag/run_mineru.sh [<pdf> ...]   不帶參數 = raw/ 下全部 PDF
# 輸出：work/mineru/<raw/ 之後的相對路徑>.md（gitignore）；已存在的檔案略過。log：work/mineru/run.log
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
mkdir -p work/mineru
LOG=work/mineru/run.log
if [ $# -eq 0 ]; then mapfile -t FILES < <(find raw -name '*.pdf' | sort -t/ -k3,3r); else FILES=("$@"); fi
ok=0; fail=0; skip=0
for f in "${FILES[@]}"; do
  rel="${f#raw/}"; out="work/mineru/${rel%.pdf}.md"
  if [ -s "$out" ]; then skip=$((skip+1)); continue; fi
  t0=$(date +%s)
  if mineru parse "$f" --pages all --wait 600 -o "$out" >/dev/null 2>>"$LOG.err" && [ -s "$out" ]; then
    ok=$((ok+1)); echo -e "OK\t$rel\t$(( $(date +%s)-t0 ))s" | tee -a "$LOG"
  else
    fail=$((fail+1)); rm -f "$out"; echo -e "FAIL\t$rel" | tee -a "$LOG"
  fi
done
echo "done ok=$ok fail=$fail skip=$skip" | tee -a "$LOG"
