# 上游維護

- `origin`：`https://github.com/SanHsien/demolab.git`
- `upstream`：`https://github.com/google-gemini/demolab.git`（只讀，追蹤 `main`）

```powershell
git remote add upstream https://github.com/google-gemini/demolab.git
git remote set-url --push upstream DISABLED
git fetch upstream main
python tools\check_upstream_updates.py --strict
```

有未審查的提交、PR 或 issue 時指令回傳非零，每週的 `Upstream check` 也會變紅。

## 審查步驟

1. 讀提交與未合併 PR 的差異，不只看標題。
2. 新增或改動的技能與腳本先過安全掃描，再人工讀過。
3. 整批同步用 `git merge upstream/main`；只要一部分時用 `git cherry-pick -x`，保留原作者。
4. 上游已合併本 fork 先採用的 PR 時，以上游版本為準，並更新 [`FORK.md`](../FORK.md)。
5. 跑 `tools\dev_check.ps1`，在 [`DECISIONS.md`](DECISIONS.md) 寫下採用或略過的理由。
6. 最後才更新 `tools/upstream_baseline.json`。它代表「審查過」，不代表「全部合併」。

上游的英文說明在 `README.en.md`。上游改 `README.md` 時，把差異併到那裡，並檢查中文版要不要跟著改。
