# 物理出練習 Physics exercise builder

揀題、排次序，然後輸出練習卷及答案（Word .docx／PDF，中文或英文）。純靜態網頁，可直接用 Vercel 部署（不用 build）。

## 題源
| 代號 | 題源 | 原檔位置（OneDrive\Physics Note） |
|---|---|---|
| qb | 題庫 | `題庫`（由 physics_questionbank 網站的 `public/data/ch/<章>.json` 轉換） |
| pp | 歷屆試題針對性練習 | `@@Useful\歷屆試題針對性練習\<冊>\<章碼>-<n>_<技巧>\PP_*_zh/en.tex` |
| drill | 考試技巧專項操練 | `@@Useful\考試技巧專項操練\<冊>\<Cnn>_<技巧>\*_zh/en.tex` |
| calc | 運算練習 | `@@Useful\LaTeX練習\運算練習\<名稱>\*_運算練習_zh/en.tex` |

現時收錄：Book 1–5 全部 33 章（必修），共 9,177 題；其中 C6 有 200 條新增練習題（標示易／中／難）。

## 檔案
- `index.html`、`app.js`：網頁（篩選、我的練習、預覽、下載）
- `word.js`：產生 Word（方程式用 Word 原生方程式；圖嵌入 SVG＋PNG）
- `vendor/`：fflate、html-to-image、jsPDF（本地檔，不靠 CDN）
- `data/index.json`：章節清單及題數
- `data/<章>.gz.txt`：每章的題目＋圖（JSON → gzip → base64）
- `tools/`：由 LaTeX／題庫 JSON 轉換成網站資料的程式

## 重新產生資料（需要 xelatex、pdftocairo、pandoc）
```bash
cd tools
python3 conv_qb.py <physics_questionbank 路徑> ../build/fig ../build/qb_C6.json C6
python3 conv_pp.py "<…>/歷屆試題針對性練習/Book 3" ../build/fig ../build/pp_C6.json C6
python3 conv_steps.py drill "<…>/考試技巧專項操練/Book 3/C23_由條紋圖讀Δy" "<…>/C24_光柵亮點數目" --fig ../build/fig --out ../build/dr_C6.json --ch C6
python3 conv_steps.py calc "<…>/運算練習/雙縫干涉" "<…>/衍射光柵" "<…>/光柵屏幕距離與最高級別" --fig ../build/fig --out ../build/ca_C6.json --ch C6
python3 bundle.py ../build ..
```
圖用原檔導言（dsenotes 等樣式）＋ preview 套件編譯，`\input@path` 要指向 `@@Useful\LaTeX筆記\共用樣式`。

## 下載
- 在 claude.ai artifact 內：用 downloads 功能（每個檔要確認）。
- 在 Vercel 或其他網址：瀏覽器一般下載。
