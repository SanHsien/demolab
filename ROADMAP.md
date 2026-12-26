# 路線圖

> 本 repo 後續工作的單一真相源。做完一項，就在同一個 commit 刪掉那一列；新工作只加在這裡。

## 現況

`google-gemini/demolab` 的 Windows 維護 fork，2026-12-26 建立。上游審到 `19edd06`、PR #18、issue #17。沒有發行版，也沒有安裝到任何 AI 助理。

## 近期：可以直接動手

目前沒有。

## 中期：等條件成立再做

| 項目 | 觸發條件 | 驗收方式 | 建議執行者 | 證據 |
| --- | --- | --- | --- | --- |
| 收掉已採用的上游 PR（#3 #6 #7 #13 #15 #16 #18） | 上游合併或改用別的做法 | 同步後以上游為準，`FORK.md` 對應列刪除，檢查全綠 | Claude | [`docs/DECISIONS.md`](docs/DECISIONS.md) |
| 評估新技能 `animated-explainer`（#11）、`reel-maker`（#9） | 上游合併 | 讀完內容並通過安全掃描，再隨同步收進來 | Claude | 同上 |
| 實際呼叫 Gemini 產圖驗證腳本 | 維護者要使用這兩個技能，並同意產生的費用 | `nb3.py` 與 `layer_pipeline.mjs generate` 各成功產出一張圖 | Claude | [`REVIEW.md`](REVIEW.md) |

## 刻意不做

| 不做什麼 | 理由 | 什麼情況下重新考慮 |
| --- | --- | --- |
| 改 `deep-research` 這個名稱（上游 issue #4） | 名稱由上游決定，改了會讓安裝指令和上游不同 | 與已安裝的同名技能衝突 |

## 維護方式

`Upstream check` 每週檢查，紅了就依 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 審查。Dependabot 只開 PR，讀完差異且檢查全綠才合併。
