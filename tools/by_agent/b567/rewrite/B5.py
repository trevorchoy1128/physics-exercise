# B5 力矩：技巧操練 B09 力矩平衡第 1–4 題只寫「求 F 對 O 的力臂」等，補上情境（桿、支點、力的位置及方向），
# 數據與圖不變；原本的短句刪去，改為完整題目放在圖前。
R = {}
def pre(i, strip, zh, en):
    R[i] = {'keepbody': True, 'strip': strip, 'zh_pre': zh, 'en_pre': en}

pre('DR-B09-Q01',
    r'求 \$F\$ 對 O 的力臂（垂直距離）。|Find the moment arm \(perpendicular distance\) of \$F\$ about O\.',
    r'一支水平的桿，左端以鉸鏈連接在牆上的 O 點，桿可繞 O 點轉動。一個豎直向下的力 $F$ 作用在桿上，作用點離 O 點 0.40\,m（如圖）。求 $F$ 對 O 點的力臂（即 O 點至 $F$ 的作用線的垂直距離），答案以 m 表示。',
    r'A horizontal rod is hinged to a wall at its left end O and can turn about O. A vertical downward force $F$ acts on the rod at 0.40\,m from O (see the figure). Find the moment arm of $F$ about O (i.e.\ the perpendicular distance from O to the line of action of $F$), in m.')
pre('DR-B09-Q02',
    r'\$F\$ 與桿成 30\$\^\\circ\$。求 \$F\$ 對 O 的力臂。|\$F\$ makes 30\$\^\\circ\$ with the rod\. Find the moment arm of \$F\$ about O\.',
    r'一支水平的桿，左端以鉸鏈連接在牆上的 O 點，桿可繞 O 點轉動。一個力 $F$ 作用在桿上離 O 點 0.60\,m 的位置，$F$ 與桿成 $30^\circ$（如圖）。求 $F$ 對 O 點的力臂，答案以 m 表示。',
    r'A horizontal rod is hinged to a wall at its left end O and can turn about O. A force $F$ acts on the rod at 0.60\,m from O, making $30^\circ$ with the rod (see the figure). Find the moment arm of $F$ about O, in m.')
pre('DR-B09-Q03',
    r'桿與地面成 40\$\^\\circ\$，\$F\$ 豎直向下，作用點離 O 1\.2 m（沿桿量度）。求 \$F\$ 對 O 的力臂。|The rod makes 40\$\^\\circ\$ with the ground\. \$F\$ acts vertically downwards at 1\.2 m from O \(measured along the rod\)\. Find the moment arm of \$F\$ about O\.',
    r'一支桿的下端以鉸鏈連接在地面的 O 點，桿可繞 O 點轉動，桿與地面成 $40^\circ$。一個豎直向下的力 $F$ 作用在桿上，作用點離 O 點 1.2\,m（沿桿量度，如圖）。求 $F$ 對 O 點的力臂，答案以 m 表示。',
    r'A rod is hinged to the ground at its lower end O and can turn about O. The rod makes $40^\circ$ with the ground. A vertical downward force $F$ acts on the rod at 1.2\,m from O (measured along the rod; see the figure). Find the moment arm of $F$ about O, in m.')
pre('DR-B09-Q04',
    r'\$F\$ 沿着桿的方向。求 \$F\$ 對 O 的力臂。|\$F\$ acts along the rod\. Find the moment arm of \$F\$ about O\.',
    r'一支水平的桿，左端以鉸鏈連接在牆上的 O 點，桿可繞 O 點轉動。一個力 $F$ 作用在桿上離 O 點 0.80\,m 的位置，方向沿着桿向外（如圖）。求 $F$ 對 O 點的力臂。',
    r'A horizontal rod is hinged to a wall at its left end O and can turn about O. A force $F$ acts on the rod at 0.80\,m from O, directed along the rod away from O (see the figure). Find the moment arm of $F$ about O.')
