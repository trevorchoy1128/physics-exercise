# 出新題：給 subagent 的指示

老師是香港中學物理老師（HKDSE）。你要為「物理出練習」網站的某一章**原創**新練習題，中英對照。規格見 `/home/claude/exsite/gen/README.md`，範例見 `/home/claude/exsite/gen/_test/t.py`。

## 要求
1. **題目要完整**：學生單看文字和圖便知道要做甚麼、用甚麼數據。不要只列符號。
2. **HKDSE 風格及範圍**：只出課程內容（必修）。用香港繁體中文及 DSE 用語（例如：條紋間距、衍射光柵、程差、相干、單色光、電磁波譜）。英文用 DSE 英文卷的寫法。
3. **難度**：易約 30%、中約 50%、難約 20%，每題標 `diff`。難題可以結合兩個概念、要解釋或要逆向推算。
4. **MC**：四個選項，錯誤選項來自常見錯誤（單位換算、間距數目、sin/tan、漏 n 等）；答案分佈 A–D 大致平均；`why` 解說寫計算及錯誤選項成因。也要有概念題、判斷題（(1)(2)(3) 句子式，用 `\stmts` 以外的普通寫法：題幹列出 (1)(2)(3)，選項如「只有 (1) 和 (2)」）。
5. **SQ**：2–8 分，2–4 個分題，最少一半有圖或數據表；有解釋題（「解釋為何……」）、描述實驗步驟、預測改變後的結果。評分寫明 1M、1A、1 等。
6. **S（短計算）**：一步至兩步計算，2–3 分，題目用文字寫明情境及數據。
7. **數字全部用 Python 計**，答案取三位或兩位有效數字，與題目數據一致。寫完後自己跑一個檢查：重算每題答案，確認 MC 答案字母指向正確數值，且無兩個選項相同。
8. **圖**：TikZ，黑色線條、DSE 風格；光線箭咀放在線中間；方格必須是正方形格；凹凸透鏡用雙箭咀符號；字不可重疊。可參考 `/home/claude/exsite/tools/extra/C6.py` 的 helper（ray、dimh、dimv、雙縫、光柵、屏幕圖），可以 import 或複製。圖中的中文標籤放 `fig_zh`，英文放 `fig_en`。
9. **不要抄**：讀 `/home/claude/exsite/build/` 內該章現有題目（`pp_<章>.json`、`dr_<章>.json`、`ca_<章>.json`、`qb_<章>.json`）了解風格，但新題的情境、數據要不同。

## 做法
- 只寫你負責的檔案：`/home/claude/exsite/gen/<章>/<你的檔名>.py`（不要改其他檔、不要改 tools）。
- 轉換測試（輸出放自己的資料夾）：
  `cd /home/claude/exsite && python3 tools/conv_gen.py <章> /tmp/<你的名>/fig /tmp/<你的名>/out.json --gendir /tmp/<你的名>/g --srcdir "<srcdir>"`
  （先把你的 .py 複製到 `/tmp/<你的名>/g/` 再轉，避免同其他 agent 的檔混在一起。）
- 確認「失敗圖 0」，HTML 內沒有殘留 `\` 指令或 `$`。
- **逐幅圖看**：把 SVG 轉 PNG（`rsvg-convert` 或 `python3 -c "import cairosvg"`，沒有就 `pdftocairo`），用 Read 看圖，確認無重疊、無切邊、數據清楚。
- 完成後回報：檔名、各題型題數、難度分佈、有疑問的題目。

## 共用圖件（老師要求）
- 溫度計、燈泡一律用 `/home/claude/exsite/gen/figlib.py` 的 `thermometer()`、`bulb()`（玻璃液體溫度計、鎢絲燈泡圖）。不要用小圓加長方形代替溫度計，也不要在光學裝置圖用電路符號 ⊗ 代表燈。
- 在 .py 檔頭加：`import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))`，再 `from figlib import thermometer, bulb`。測試時把 figlib.py 複製到 gendir 的上一層。
- 電路圖內的燈仍用電路符號。

## 不出的內容（老師要求）
- 電勢（electric potential，V = Q/4πε₀r、電勢差與作功的電勢概念）及霍耳效應（Hall effect）都不出。平行板 E = V/d 可以出，但不要引入「電勢」概念。
