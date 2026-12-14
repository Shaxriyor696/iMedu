#!/bin/sh
# main ni GitHub'ga, sayt fayllarini gh-pages ga yuklaydi. Avval commit qiling.
set -e
cd "$(git rev-parse --show-toplevel)"; git push origin main
I="$(git rev-parse --absolute-git-dir)/idx-pages"; rm -f "$I"; export GIT_INDEX_FILE="$I"
git read-tree main; git rm -rq --cached _manba README.md .gitignore
git update-index --add --cacheinfo 100644,"$(git hash-object -w --stdin </dev/null)",.nojekyll
T=$(git write-tree); rm -f "$I"; unset GIT_INDEX_FILE
C=$(git commit-tree "$T" -p gh-pages -m "Sayt: $(git log -1 --format=%s main)"); git update-ref refs/heads/gh-pages "$C"; git push origin gh-pages
