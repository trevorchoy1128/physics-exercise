# 題目改寫（Book 3 C1 光的反射，技巧操練 C02）：只有「塗上陰影」的指示 → 寫清楚要畫甚麼。
# keepbody：保留原有的圖，只換開頭的指示句。數據、答案不變。
R = {}
for k in range(1, 6):
    R['DR-C02-Q%02d' % k] = {'keepbody': True,
        'strip': r'^\s*把眼睛在鏡中可以看到的範圍塗上陰影。|^\s*Shade the region that the eye can see in the mirror\.',
        'zh_pre': r'眼睛望向平面鏡。先找出眼睛的像，再在圖上畫出眼睛經鏡子可以看到的範圍，並把這範圍塗上陰影。',
        'en_pre': r'An eye looks into a plane mirror. Locate the image of the eye, then draw the region that the eye can see in the mirror and shade it.'}
