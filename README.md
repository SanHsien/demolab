# Gemini DemoLab（SanHsien 維護版）

> 繁體中文 | [English](README.en.md)

Google Gemini 團隊寫的 4 個 AI 助理技能（skill）。本 repo 是 [`google-gemini/demolab`](https://github.com/google-gemini/demolab) 的 Windows 維護 fork，跟著上游更新，並先收進幾個上游還沒合併的修正。差異列在 [`FORK.md`](FORK.md)。

## 技能

| 技能 | 做什麼 | 需要什麼 |
| --- | --- | --- |
| [`deep-research`](skills/deep-research) | 派多個子代理分頭查資料、核對原始來源，寫成附引用的報告 | 只有提示詞 |
| [`gemini-frontend-design`](skills/gemini-frontend-design) | 設計與製作網頁介面：版面、配色、字體、動態 | 只有提示詞 |
| [`nano-banana-parallax`](skills/nano-banana-parallax) | 做隨捲動產生景深的故事網站，附圖層處理與截圖檢查腳本 | Node.js 22 以上、`GEMINI_API_KEY`（產圖會計費） |
| [`research-visuals`](skills/research-visuals) | 把研究結果做成圖表、圖解與插圖 | 用內附腳本產圖時要 Python 3.10 以上與 `GEMINI_API_KEY`（會計費） |

前兩個只有文字指示。後兩個的腳本會把提示詞和你指定的圖片送到 Google 的 Gemini API，不要用在機密圖片上。

使用本 fork 的 `nb3.py` 時，請為每次執行指定新的 `--out` 檔名。明確指定的檔案若已存在，程式會在送出請求前停止。多張圖片的衍生檔名要等 API 回應後才能確認。若發生命名衝突，程式會保留既有檔案，但這次請求仍可能計費。

## 安裝

要用本 fork 的版本，先 clone，再把需要的技能資料夾複製到 AI 助理的技能目錄：

```powershell
git clone https://github.com/SanHsien/demolab.git
Copy-Item -Recurse demolab\skills\deep-research "$HOME\.claude\skills\deep-research"
```

各家助理的外掛安裝指令見 [`README.en.md`](README.en.md)，那些指令裝到的是上游版本。

## 維護

```powershell
python -m pip install -r requirements-dev.txt
pwsh -NoProfile -File tools\dev_check.ps1
```

開發方式見 [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)，同步上游見 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)，後續工作見 [`ROADMAP.md`](ROADMAP.md)。

## 授權

Apache-2.0，著作權屬於 Google LLC 與各貢獻者。見 [`LICENSE`](LICENSE) 與 [`NOTICE.md`](NOTICE.md)。本 fork 與 Google 沒有隸屬關係。
