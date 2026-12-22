# 出新題（一批 100 題）

1. 先讀 `/home/claude/exsite/gen/AGENT_BRIEF_GEN.md`（全部要求）及 `/home/claude/exsite/gen/README.md`（格式），範例看 `/home/claude/exsite/gen/C6/04_ds.py`。
2. 你的批次資料在 `/home/claude/exsite/gen/plan.json`：`plan[<章>]['topics']`（課題名稱及範圍）及 `plan[<章>]['batches']` 中你的批次（各課題 MC／SQ／S 題數、focus）。題數必須完全相符：MC 50、SQ 30、S 20。
3. 只寫一個檔：`/home/claude/exsite/gen/<章>/<批次id>.py`（例如 `gen/A1/A1-b1.py`）。檔內 `TOPICS` 只放你用到的課題（key、zh、en 照 plan.json）。
4. 避免重複：讀 `/home/claude/exsite/build/` 內該章現有題目（pp_、dr_、ca_、qb_、gen_<章>.json）及 `gen/<章>/` 已有的其他 .py（其他批次可能同時在寫，看到多少算多少）。新題的情境、數據、問法都要不同。按 focus 出題。
5. 數字全部用 Python 計；檔尾寫 `_selfcheck()` 並在檔內執行：每題 MC 有 4 個不同選項、答案字母指向正確值、diff 分佈約 易 30%／中 50%／難 20%。
6. 溫度計、燈泡用 `gen/figlib.py`；電路圖用標準電路符號（電池、電阻、燈、開關、電錶畫法跟 HKDSE）；方格要正方形；光線箭咀在線中間；凹凸透鏡用雙箭咀符號。
7. 轉換測試（在自己的資料夾）：
   ```
   mkdir -p /tmp/<批次id>/g && cp /home/claude/exsite/gen/figlib.py /tmp/<批次id>/ && cp <你的檔> /tmp/<批次id>/g/
   cd /home/claude/exsite && python3 tools/conv_gen.py <章> /tmp/<批次id>/fig /tmp/<批次id>/out.json --gendir /tmp/<批次id>/g --srcdir "<srcdir>"
   ```
   srcdir：`ls -d "/home/claude/work/src/歷屆試題針對性練習/Book "*/<章>-1_*` 的結果。
   要「題數 100、失敗圖 0」，HTML 內沒有殘留 `\` 指令或 `$`（MathML annotation 除外），不可有 `<br>`（換行用 `\\` 或 `\par`）。
8. 每幅圖轉 PNG（`rsvg-convert -z 2.5 -b white`）逐幅用 Read 看，確認無重疊、無切邊、數據清楚。
9. 題目不可用真實人名（用「一名學生」「小明」等）。
10. 回報（簡短）：題數、難度分佈、MC 答案分佈、有圖題數、有疑問的題目（每題一句）。
11. **不要用後面章節才教的內容**（章節次序：A1→A5、B1→B10、C1→C7、D1→D8、E1→E3；章名見 /home/claude/exsite/tools/chapters.json）。例如 A2 不可用 E = mcΔT（A3 才教），要用就在題目直接給「每 1 °C 需 X J」；A 冊不可用 kWh 電費（D4）。前面章節的內容可以用。
12. MC 選項不要用「以上皆是／以上皆非」；改用判斷題 (1)(2)(3)。
13. 每題都要獨立完整：網站會逐題抽題，不可寫「上題」「參考上題」「在上題的實驗中」，要把所需資料寫回題目內。
14. 有效數字捨入用四捨五入（decimal ROUND_HALF_UP），不要用 Python round()／'%.2g'（半數會捨錯）。選項及答案不可顯示 270.833333 這類未捨入的數。
15. 英文所有格撇號用 ’（例如 Boyle’s），不要在 raw string 寫 \'s。
