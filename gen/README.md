# 新增練習題：出題規格

每章放在 `gen/<章>/`，每個課題一個 `.py`，檔內定義：

```python
TOPICS = {'ds': {'zh': '楊氏雙縫實驗', 'en': "Young's double-slit experiment"}}
Q = [ {...}, {...} ]
```

數字請在檔內用 Python 計出（例如 `dy = lam*D/a`），再用 `%` 或 f-string 放入文字。不要心算。

## 共用欄位
| 欄位 | 說明 |
|---|---|
| `kind` | `'MC'` 多項選擇、`'SQ'` 結構題、`'S'` 短計算 |
| `diff` | 1 易、2 中、3 難 |
| `topic` | TOPICS 的 key |
| `zh`, `en` | 題幹，LaTeX 文字（數學用 `$...$`，可用 `\dfrac`、`\times`、`\theta`、`\lambda`、`\SI` 以外的普通 LaTeX） |
| `fig` | 題圖，完整 `\begin{tikzpicture}...\end{tikzpicture}`；中英圖字不同時用 `fig_zh`、`fig_en` |
| `cap_zh`, `cap_en` | 圖號（可省略） |
| `zh_after`, `en_after` | 圖下面的文字（可省略） |

## MC
`opts`（四個選項，中英相同時）或 `opts_zh`、`opts_en`；`answer`：'A'–'D'；`why_zh`、`why_en`：解說，寫出計算並指出錯誤選項的成因。

## SQ
`parts`：每分題 `{zh, en, marks, lines, ms_zh, ms_en, mark}`，`mark` 寫評分（例如 `'1M+1A'`）；分題也可以有 `fig`。
題幹寫共同資料，分題問要求。

## S（短計算）
`marks`（2–3）、`lines`（答題行數）、`ans_zh`、`ans_en`（步驟及答案）。

## 轉換及檢查
```
python3 tools/conv_gen.py <章> <figdir> <out.json> --gendir gen/<章> --srcdir "<該章任一 PP 資料夾>"
```
