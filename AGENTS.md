# AGENTS.md

給 AI 代理的工作指引。先讀 [`README.md`](README.md)，再讀 [`FORK.md`](FORK.md)。

## 定位

[`google-gemini/demolab`](https://github.com/google-gemini/demolab)（Apache-2.0）的 Windows 維護 fork。產品是 `skills/` 下的 4 個技能，內容以上游為準；`tools/`、`docs/`、`.github/workflows/` 是本 fork 加的維護設定。

## 硬性邊界

- PR、push、release 只指向 `SanHsien/demolab`。`upstream` 只讀。回貢上游要維護者在當次對話明確同意。
- 不提交 API key、token、`.env` 或產生的圖片。腳本會用 `GEMINI_API_KEY` 呼叫計費的 API，測試不得真的連線。
- 保留上游檔案的著作權標頭與 `LICENSE`。
- 只維護 Windows。
- 不 force-push `main`。

## 做事方式

- 小步修改、測試綠了才提交，直接推 `main`；Dependabot 與外部變更走 PR。
- `SKILL.md` 本文（不含開頭的 frontmatter）要小於 24,000 位元組，超過的部分會被 Antigravity 直接截掉。`tools/tests/test_skills.py` 會檢查。
- 改動或採用上游內容時，同一個提交更新 `docs/DECISIONS.md`。
- `ROADMAP.md` 是後續工作的單一真相源，做完的列刪掉。
- 使用者文件以繁體中文為主，入口同步維護 `README.en.md`。

## 驗證

```powershell
pwsh -NoProfile -File tools\dev_check.ps1
```

動到 `skills/nano-banana-parallax/scripts` 時，另外在該資料夾跑 `npm ci` 與 `npm test`（Node.js 22 以上）。

## 依賴新鮮度

`Dependency freshness` 變紅時只有兩種處理：在宣告那一行加 `# freshness-hold: <理由>`，或在 `.github/dependency-deferrals.json` 寫 `deferredLatest` 與 `reason`。不要為了讓它變綠而調高下限。
