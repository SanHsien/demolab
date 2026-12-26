# Fork 維護說明

fork 自 [`google-gemini/demolab`](https://github.com/google-gemini/demolab)，沿用 Apache-2.0 與完整 Git 歷史。起點是 2026-12-26 的 `19edd06`。

## 為什麼維護

- 跟著上游更新，並先收進影響 Windows 或實際使用的修正。
- 提供繁體中文說明，以及在 Windows 上會真的執行的檢查。

## 與上游的差異

| 位置 | 差異 |
| --- | --- |
| `skills/nano-banana-parallax` | 上游 PR #6（說明檔縮到截斷上限以下）、#7（Windows 路徑大小寫、顏色格式、單張截圖失敗不中斷，附測試） |
| `skills/gemini-frontend-design` | 上游 PR #3（中日韓、阿拉伯等文字的行高與字距） |
| `skills/research-visuals` | 上游 PR #16（多個 SVG 不再互相覆蓋、思考強度預設值對齊說明） |
| `skills/deep-research` | 上游 PR #13 的一部分（引文要附實際讀過的網址）、PR #18（非英文主題也用使用者的語言搜尋） |
| `README.md`、`README.en.md` | 中文主檔；上游英文原文移到 `README.en.md`，含 PR #15 的執行需求 |
| `AGENTS.md`、`NOTICE.md`、`docs/`、`tools/`、`.github/workflows/` 等 | 本 fork 的維護設定 |

採用與略過的理由在 [`docs/DECISIONS.md`](docs/DECISIONS.md)。`CONTRIBUTING.md`、`.github/CODEOWNERS` 是上游檔案，內容適用於上游。

## 遠端

- `origin/main`：本 fork 唯一長期分支。
- `upstream/main`：只讀。同步方式見 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)。
