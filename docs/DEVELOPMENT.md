# 開發環境

Windows 11、PowerShell 7、Python 3.10 以上。動到視差腳本才需要 Node.js 22 以上。

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
pwsh -NoProfile -File tools\dev_check.ps1
```

`dev_check.ps1` 依序檢查 Python 語法、ruff（E9、F）、維護測試與文件連結。測試包含技能說明檔的格式與大小，以及 `nb3.py` 的存檔行為（用假的回應，不連網）。

視差腳本：

```powershell
cd skills\nano-banana-parallax\scripts
npm ci
npm test
```

## GitHub 上的檢查

| 工作流程 | 時機 | 內容 |
| --- | --- | --- |
| CI | 每次推送與 PR | 上面兩組檢查，都在 Windows |
| CodeQL | 每次推送、每週 | 安全掃描 |
| Upstream check | 每週 | 上游有沒有未審查的項目 |
| Dependency freshness | 每月 | 依賴有沒有落後、有沒有未處理的更新 PR |
