#!/usr/bin/env bash
# Renders TUTORIAL.md into docs/index.html (GitHub Pages: branch main, folder /docs).
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=https://github.com/kashyapjii/genlayer-escrow-tutorial/blob/main
sed -E "s#\]\((contracts|tests|deploy)/#](${REPO}/\1/#g" TUTORIAL.md > /tmp/tutorial.md
pandoc /tmp/tutorial.md -f gfm -t html5 --standalone --toc --toc-depth=2 \
  --metadata title="Build an AI-judged escrow on GenLayer in 30 minutes" \
  --metadata pagetitle="AI-judged escrow on GenLayer — tutorial" \
  --css style.css --highlight-style=breezedark -o docs/index.html
# pandoc repeats the H1 as the title block; keep only one.
python3 - <<'PY'
import re
p = "docs/index.html"; s = open(p).read()
s = re.sub(r'<h1 id="build-an-ai-judged-escrow[^"]*">.*?</h1>\s*', '', s, count=1, flags=re.S)
s = s.replace("<head>", '<head>\n  <meta name="description" content="Step-by-step GenLayer tutorial: write, test (direct mode), and deploy an Intelligent Contract that pays only when validators agree an LLM judged the work as done.">', 1)
open(p, "w").write(s)
PY
echo "built docs/index.html"
