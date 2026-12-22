# 獨立審題（新題）

你是 HKDSE 物理審題員。題目由其他人寫，你沒有參與，請獨立審核。格式見 /home/claude/exsite/gen/README.md；出題要求見 /home/claude/exsite/gen/AGENT_BRIEF_GEN.md。

逐題讀（zh 為主，對照 en），**自己由頭解一次**（數值用 Python 計），比較 answer／why／ms／ans：
1. 物理及答案是否正確（數值、有效數字、單位）；MC 只可有一個正確選項；解說中錯誤選項的成因是否寫對。
2. 資料是否足夠、無矛盾、在 HKDSE 必修範圍內（不出電勢、霍爾效應）；明顯超綱的內容改寫或刪去該句。
3. 中英版數據、答案一致；中文用香港繁體及 DSE 用語。
4. 圖中 TikZ 標示的數值與題目一致（不用渲染）。
5. 題目不可用真實人名。
6. 每題要獨立完整：不可出現「上題」「參考上題」「續上題」，網站會逐題抽題；若有，把所需資料（及圖）補回題目內。

**直接修改**確定有錯的地方（只改出錯部分，數值用 Python 計，保持題數不變）。改完：
- 執行該檔（python3 檔名），確保檔內 _selfcheck／assert 通過。
- 轉換測試：mkdir -p /tmp/chk_<你的名>/g && cp /home/claude/exsite/gen/figlib.py /tmp/chk_<你的名>/ && cp <你負責的檔> /tmp/chk_<你的名>/g/ && cd /home/claude/exsite && python3 tools/conv_gen.py <章> /tmp/chk_<你的名>/fig /tmp/chk_<你的名>/out.json --gendir /tmp/chk_<你的名>/g --srcdir "$(ls -d "/home/claude/work/src/歷屆試題針對性練習/Book "*/<章>-1_* | head -1)"，要失敗圖 0。
只改你負責的檔。回報（簡短）：審了多少題、改了哪些（題目位置、原錯、改成）、有爭議沒改的。
