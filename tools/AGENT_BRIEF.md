# 任務簡介：把一批章節的練習題轉換成「物理出練習」網站資料

老師（蔡德泓，香港中學物理科）要一個出練習網站：揀題 → 輸出 Word／PDF。C6 已做好作試點，你負責以下指定章節。所有給學生看的文字用繁體中文（香港用字）；英文版用英式英文。

## 你可用的東西
- 轉換程式：`/home/claude/exsite/tools/`（**不要改這裏**）。開工先 `cp -r /home/claude/exsite/tools /home/claude/exsite/agents/<你的名字>/tools`，之後只用和改你自己那份。
  - `conv_pp.py <冊資料夾> <figdir> <out.json> <章>`：歷屆試題針對性練習（每份 20 題：甲部 12 MC＋乙部 8 結構題）。會處理 `<章>-*` 的所有資料夾。
  - `conv_steps.py drill|calc <資料夾…> --fig <figdir> --out <out.json> --ch <章>`：考試技巧專項操練／運算練習。
  - `check.py <json…>`：檢查結果。**目標：問題 0。**
  - `rewrite/C6.py`：改寫範例（見下面「題目要完整」）。
- 原檔在老師電腦 `C:\Users\trevor\OneDrive\Physics Note\@@Useful\...`。用 `mcp__remote-devices__device_list_dir` 看清單，`mcp__remote-devices__device_stage_files` 複製到工作區（每次最多 50 個檔；只複製 .tex／.py／.sty 等文字檔，**不要複製 .pdf、.mp4**）。複製後檔案在 `/mnt/user-data/uploads/Physics Note/@@Useful/...`，再 `cp` 到 `/home/claude/work/src/` 的**相同相對路徑**（例如 `/home/claude/work/src/歷屆試題針對性練習/Book 4/D1-1_xxx/`）。共用樣式 `/home/claude/work/src/LaTeX筆記/共用樣式/` 已經有。每冊的 `共用/ppdefs.tex`、`共用/skilldefs.tex` 要一併複製。
  - 有些 .tex 會 `\input` 同資料夾的 figs.tex、localdefs.tex、gen_*.tex、或由 .py 產生的檔：這些都要複製。
  - 先試編譯一份（`xelatex` 在原資料夾執行），確定導言、樣式路徑正確，才大量轉換。
- 本機只有 2 個 CPU，其他 agent 同時在跑：**一次只跑一個轉換**，不要同時開多個 xelatex。

## 轉換前必做：統一圖形（老師要求）
複製原檔到 /home/claude/work/src 後、轉換前，對你那批資料夾執行 `python3 <你的 tools>/normalize.py <資料夾…>`：
- 透鏡一律改為標準符號（直線兩端箭咀：凸透鏡向外、凹透鏡向內），不可畫成實體透鏡形狀。
- 所有坐標紙方格改為正方形格、DSE 式淺灰格線、黑色坐標軸及襯線字。
normalize.py 未能處理的透鏡或方格（例如其他寫法），要擴充 normalize.py 處理，並在報告列出。轉換後抽樣看圖確認。

## 輸出（只寫這些位置）
- JSON：`/home/claude/exsite/build/pp_<章>.json`、`dr_<章>.json`（技巧操練，該章有才做）、`ca_<章>.json`（運算練習，該章有才做）。
- 圖：一律 `--fig /home/claude/exsite/build/fig`（檔名有份號前綴，不會撞）。
- 改寫：你那份 tools 內的 `rewrite/<章>.py`。
- 不要寫 qb_*.json（題庫已轉好），不要改 site/、不要 push GitHub、不要寫老師電腦。

## 題目要完整（老師明確要求）
技巧操練、運算練習有些題只列符號，例如「$\lambda=500\unit{nm}$，$D=1.0\unit{m}$，$a=0.25\unit{mm}$。」。老師要「真係有條題目」：學生要由文字知道每個數代表甚麼、要求甚麼。做法見 `rewrite/C6.py`：
- 說出情境（例如「在雙縫干涉實驗中，」），每個量先寫名稱再寫符號（「雙縫與屏幕的距離 $D=1.0\unit{m}$」），句尾寫清楚求甚麼、用甚麼單位。
- 數據、答案不可改；物理要準確，不可有誤導。人名一律用「德泓」（英文 Tak Wang）。
- 有英文版的檔，中英都改寫；只有中文的檔只改中文。
- 原本已寫清楚的題目不用改。`check.py` 會列出「沒有問句」的題目，但你也要自己看一遍只列符號、有問句的題（如「$d=2.0\,\mu m$，$\lambda=500$ nm，求第 1 級亮點的角度」），一樣要改寫。
- 歷屆試題針對性練習本身是仿 DSE 題，不用改寫。

## 轉換程式可能要擴充
各章的 LaTeX 寫法不完全一樣（不同的 MC 巨集、figs.tex 的圖巨集、`\input{gen_...}`、自訂環境等）。遇到轉換錯誤或 check.py 報錯：在你那份 tools 內修改程式（例如在 `conv_pp.py` 的 `MC_MACROS` 加巨集、在 `conv_common.py` 的 `PANDOC_DEFS` 加數學巨集定義、處理新的圖巨集），直至問題 0。不要用手改 JSON。若某題真的無法轉，寫入報告。
- 常見：pandoc 不識的數學巨集（例如 `\dg`）會令數學式變原始碼 → 在 `PANDOC_DEFS` 加 `\newcommand`。
- 圖：用原檔導言編譯；如某個巨集會畫圖但沒被當作圖，看 `fig_macros_of()`。
- 抽樣看幾幅圖：`rsvg-convert -z 1.5 x.svg -o x.png` 再用 Read 看，確定沒有缺字、沒有空白圖。

## 完成後回報（要簡短）
1. 每章每個題源的份數及題數、check.py 結果。
2. 你改了轉換程式哪些地方（檔名＋一句說明），方便合併。
3. 改寫了多少題（列題號範圍即可）。
4. 未能處理或要老師確認的題目。

## 補充（第二批，2026-12-22）
- tools 已合併第一批各章的改動（\mcz 表列選項、\mcfigr、clean_mark、qcell/acell 格子式題目、extra/、normalize.py 等），開工時照樣複製最新的 /home/claude/exsite/tools。
- 技巧操練的題號前綴：Book 2 是 DR-B01…B14，Book 3 是 DR-C01…C27；用 conv_steps.py drill 時 --ch 填它所屬的課（例如 B09_力矩平衡 → --ch B5）。
- 圖中若有眼睛而不是 HKEAA 風格，或有物理上會令學生誤解的圖，不要自己重畫，列入報告。
- 方格及透鏡：normalize.py 處理不到的寫法（例如用 \foreach、grid 指令、不同變數名畫的方格；不同巨集畫的透鏡），要擴充 normalize.py；轉換後抽樣看圖確認格子是正方形、透鏡是箭咀符號。
