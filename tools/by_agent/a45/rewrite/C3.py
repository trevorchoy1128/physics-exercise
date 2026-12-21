# 題目改寫（C3 透鏡）：把只列符號的數據改成完整題目（學生由文字知道每個數代表甚麼）。
# key = 題目編號；keepbody：保留原有的填充格及圖，只把開頭只列數據的句子換成完整題目。
R = {}

# ---------- 技巧操練 C09 比例尺作圖：細項 2 按比例定位（中英）----------
# 數據：(焦距 f, 物距 u, 物高, 每格代表的長度)，全部 cm
C09 = {6: (10, 30, 10, 5), 7: (6, 16, 8, 2), 8: (25, 60, 20, 10), 9: (4, 9, 3, 1), 10: (15, 40, 10, 5)}
for k, (f, u, h, s) in C09.items():
    R['DR-C09-Q%02d' % k] = {'keepbody': True,
        'strip': r'(?s)^\s*焦距 \d+ cm，物距 \d+ cm，物高 \d+ cm，比例 1 格 ＝ \d+ cm。填表，並在網格上畫出物體及兩個 F。'
                 r'|^\s*\$f=\$?\d+.*?Fill in the blanks, then draw the object and both F\.',
        'zh_pre': r'一塊凸透鏡的焦距為 %d cm。一個高 %d cm 的物體放在透鏡前 %d cm（即物距為 %d cm）。在網格上作圖，比例為 1 格 ＝ %d cm。'
                  r'把物距 $u$、焦距 $f$ 及物高換成格數，填在下面，並在網格上畫出物體及透鏡兩邊的焦點 F。' % (f, h, u, u, s),
        'en_pre': r'A convex lens has a focal length of %d cm. An object %d cm tall is placed %d cm in front of the lens (i.e. the object distance is %d cm). '
                  r'The ray diagram is drawn on the grid with a scale of 1 square = %d cm. Convert the object distance $u$, the focal length $f$ and the object height '
                  r'into numbers of squares and fill in the blanks below. Then draw the object and the focal points F on both sides of the lens on the grid.' % (f, h, u, u, s)}
