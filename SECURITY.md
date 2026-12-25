# 安全政策

只支援本 fork 最新的 `main`。

發現漏洞請用 [Report a vulnerability](https://github.com/SanHsien/demolab/security/advisories/new) 私下回報，不要開公開 Issue，也不要附上真實金鑰。技能內容本身的問題也可以向上游回報。

## 使用前要知道

- `nano-banana-parallax` 與 `research-visuals` 的腳本從環境變數讀 `GEMINI_API_KEY`，並把提示詞與指定的圖片送到 Google 的 Gemini API。不要用在機密內容上。
- 視差網站的檢查腳本會用 Chromium 開啟你給的網址，只用在自己的頁面。
- 技能是給 AI 助理照著做的指示。安裝前先讀過 `SKILL.md`。
