# 題目改寫：把只列符號的數據改成完整題目（學生由文字知道每個數代表甚麼）。
# key = 題目編號；值 = {'zh': LaTeX, 'en': LaTeX 或 None}。不寫 \answerlines。
R = {}
def z(i, zh, en=None):
    R[i] = {'zh': zh, 'en': en}

# ---------- 運算練習：雙縫干涉（只有中文版）----------
DS = '在雙縫干涉實驗中，'
z('CA-雙縫干涉-Q01', DS + r'所用光的波長 $\lambda=500\unit{nm}$，雙縫與屏幕的距離 $D=1.0\unit{m}$，雙縫間距 $a=0.25\unit{mm}$。求屏幕上的條紋間距 $\Delta y$，答案以 mm 表示。')
z('CA-雙縫干涉-Q02', DS + r'所用光的波長 $\lambda=650\unit{nm}$，雙縫與屏幕的距離 $D=2.0\unit{m}$，雙縫間距 $a=0.50\unit{mm}$。求屏幕上的條紋間距 $\Delta y$，答案以 mm 表示。')
z('CA-雙縫干涉-Q03', DS + r'所用光的波長 $\lambda=450\unit{nm}$，雙縫與屏幕的距離 $D=1.6\unit{m}$，雙縫間距 $a=0.30\unit{mm}$。求屏幕上的條紋間距 $\Delta y$，答案以 mm 表示。')
z('CA-雙縫干涉-Q04', DS + r'所用鈉光的波長 $\lambda=589\unit{nm}$，雙縫與屏幕的距離 $D=80\unit{cm}$，雙縫間距 $a=0.20\unit{mm}$。求屏幕上的條紋間距 $\Delta y$，答案以 mm 表示。')
z('CA-雙縫干涉-Q05', DS + r'所用光的波長 $\lambda=4.8\times10^{-7}\unit{m}$，雙縫與屏幕的距離 $D=3.0\unit{m}$，雙縫間距 $a=1.2\unit{mm}$。求屏幕上的條紋間距 $\Delta y$，答案以 mm 表示。')
z('CA-雙縫干涉-Q06', r'用微波做雙縫干涉實驗。微波的波長 $\lambda=3.0\unit{cm}$，雙縫與接收器移動路線的距離 $D=1.2\unit{m}$，雙縫間距 $a=12\unit{cm}$。求相鄰兩個最強訊號位置的距離 $\Delta y$，答案以 cm 表示。')
z('CA-雙縫干涉-Q07', DS + r'屏幕上的條紋間距 $\Delta y=3.0\unit{mm}$，雙縫與屏幕的距離 $D=2.0\unit{m}$，雙縫間距 $a=0.40\unit{mm}$。求光的波長 $\lambda$，答案以 nm 表示。')
z('CA-雙縫干涉-Q08', DS + r'屏幕上的條紋間距 $\Delta y=1.8\unit{mm}$，雙縫與屏幕的距離 $D=1.5\unit{m}$，雙縫間距 $a=0.40\unit{mm}$。求光的波長 $\lambda$，答案以 nm 表示。')
z('CA-雙縫干涉-Q09', DS + r'屏幕上的條紋間距 $\Delta y=0.99\unit{mm}$，雙縫與屏幕的距離 $D=90\unit{cm}$，雙縫間距 $a=0.50\unit{mm}$。求光的波長 $\lambda$，答案以 nm 表示。')
z('CA-雙縫干涉-Q10', DS + r'所用光的波長 $\lambda=600\unit{nm}$，屏幕上的條紋間距 $\Delta y=2.4\unit{mm}$，雙縫間距 $a=0.30\unit{mm}$。求雙縫與屏幕的距離 $D$。')
z('CA-雙縫干涉-Q11', DS + r'所用光的波長 $\lambda=700\unit{nm}$，屏幕上的條紋間距 $\Delta y=5.6\unit{mm}$，雙縫間距 $a=0.25\unit{mm}$。求雙縫與屏幕的距離 $D$。')
z('CA-雙縫干涉-Q12', DS + r'所用光的波長 $\lambda=550\unit{nm}$，雙縫與屏幕的距離 $D=2.0\unit{m}$，屏幕上的條紋間距 $\Delta y=2.2\unit{mm}$。求雙縫間距 $a$，答案以 mm 表示。')
z('CA-雙縫干涉-Q13', r'把波長 $\lambda=633\unit{nm}$ 的激光射向雙縫，雙縫與屏幕的距離 $D=3.0\unit{m}$，屏幕上的條紋間距 $\Delta y=6.3\unit{mm}$。求雙縫間距 $a$，答案以 mm 表示。')
z('CA-雙縫干涉-Q14', r'用微波做雙縫干涉實驗。微波的波長 $\lambda=2.8\unit{cm}$，雙縫與接收器移動路線的距離 $D=0.80\unit{m}$，相鄰兩個最強訊號位置相距 $\Delta y=16\unit{cm}$。求雙縫間距 $a$，答案以 cm 表示。')

# ---------- 運算練習：衍射光柵（只有中文版）----------
G = '單色光垂直射向衍射光柵。'
z('CA-衍射光柵-Q01', G + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=500\unit{nm}$。求第 1 級亮點與中央亮點所成的角 $\theta_1$。')
z('CA-衍射光柵-Q02', G + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=500\unit{nm}$。求第 2 級亮點與中央亮點所成的角 $\theta_2$。')
z('CA-衍射光柵-Q03', G + r'光柵每 mm 有 400 條線，光的波長 $\lambda=600\unit{nm}$。求第 1 級亮點與中央亮點所成的角 $\theta_1$。')
z('CA-衍射光柵-Q04', G + r'光柵每 mm 有 300 條線，光的波長 $\lambda=450\unit{nm}$。求第 3 級亮點與中央亮點所成的角 $\theta_3$。')
z('CA-衍射光柵-Q05', G + r'光柵的縫距 $d=1.6\unit{\upmu m}$，光的波長 $\lambda=640\unit{nm}$。求第 2 級亮點與中央亮點所成的角 $\theta_2$。')
z('CA-衍射光柵-Q06', r'鈉光（波長 $\lambda=589\unit{nm}$）垂直射向每 cm 有 5000 條線的衍射光柵。求第 1 級亮點與中央亮點所成的角 $\theta_1$。')
z('CA-衍射光柵-Q07', G + r'光柵的縫距 $d=2.0\unit{\upmu m}$，第 1 級亮點與中央亮點所成的角為 17.5°。求光的波長 $\lambda$，答案以 nm 表示。')
z('CA-衍射光柵-Q10', r'波長 $\lambda=550\unit{nm}$ 的單色光垂直射向衍射光柵，第 1 級亮點與中央亮點所成的角為 16.0°。求光柵的縫距 $d$。')
z('CA-衍射光柵-Q11', r'波長 $\lambda=480\unit{nm}$ 的單色光垂直射向衍射光柵，第 2 級亮點與中央亮點所成的角為 35.0°。求光柵的縫距 $d$，再求光柵每 mm 大約有多少條線。')
z('CA-衍射光柵-Q12', G + r'光柵的縫距 $d=3.0\unit{\upmu m}$，光的波長 $\lambda=600\unit{nm}$。某亮點與中央亮點所成的角為 36.9°。它是第幾級亮點？')
z('CA-衍射光柵-Q13', G + r'光柵每 mm 有 500 條線，光的波長 $\lambda=650\unit{nm}$。求可以觀察到的最高級數。')
z('CA-衍射光柵-Q14', G + r'光柵每 mm 有 600 條線，光的波長 $\lambda=450\unit{nm}$。求可以觀察到的最高級數，以及屏幕上最多有多少個亮點。')
z('CA-衍射光柵-Q26', G + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=600\unit{nm}$。屏幕上最多有多少個亮點（包括中央亮點）？')

# ---------- 運算練習：光柵屏幕距離與最高級別（中英）----------
GS = '單色光垂直射向衍射光柵，光柵後方放了一塊與光柵平行的屏幕。'
GSE = 'Monochromatic light is directed normally at a diffraction grating. A screen is placed behind the grating, parallel to it. '
z('CA-光柵屏幕距離與最高級別-Q01', GS + r'光柵與屏幕的距離 $D=1.50\unit{m}$，第 1 級亮紋與中央亮紋所成的角 $\theta_1=15.0^\circ$。求第 1 級亮紋與中央亮紋在屏幕上的距離 $y_1$。',
  GSE + r'The grating–screen distance is $D=1.50\unit{m}$ and the first-order fringe makes an angle $\theta_1=15.0^\circ$ with the central fringe. Find the distance $y_1$ on the screen between the first-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q02', GS + r'光柵與屏幕的距離 $D=2.00\unit{m}$，第 2 級亮紋與中央亮紋所成的角 $\theta_2=32.0^\circ$。求第 2 級亮紋與中央亮紋在屏幕上的距離 $y_2$。',
  GSE + r'The grating–screen distance is $D=2.00\unit{m}$ and the second-order fringe makes an angle $\theta_2=32.0^\circ$ with the central fringe. Find the distance $y_2$ on the screen between the second-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q03', GS + r'光柵與屏幕的距離 $D=1.20\unit{m}$，第 1 級亮紋與中央亮紋在屏幕上相距 $y_1=0.30\unit{m}$。求第 1 級亮紋與中央亮紋所成的角 $\theta_1$。',
  GSE + r'The grating–screen distance is $D=1.20\unit{m}$ and the first-order fringe is $y_1=0.30\unit{m}$ from the central fringe on the screen. Find the angle $\theta_1$ between the first-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q04', GS + r'光柵與屏幕的距離 $D=1.00\unit{m}$，第 2 級亮紋與中央亮紋在屏幕上相距 $y_2=85\unit{cm}$。求第 2 級亮紋與中央亮紋所成的角 $\theta_2$。',
  GSE + r'The grating–screen distance is $D=1.00\unit{m}$ and the second-order fringe is $y_2=85\unit{cm}$ from the central fringe on the screen. Find the angle $\theta_2$ between the second-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q05', GS + r'第 1 級亮紋與中央亮紋所成的角 $\theta_1=25.0^\circ$，兩者在屏幕上相距 $y_1=0.70\unit{m}$。求光柵與屏幕的距離 $D$。',
  GSE + r'The first-order fringe makes an angle $\theta_1=25.0^\circ$ with the central fringe and is $y_1=0.70\unit{m}$ from it on the screen. Find the grating–screen distance $D$.')
z('CA-光柵屏幕距離與最高級別-Q06', GS + r'光柵與屏幕的距離 $D=1.50\unit{m}$，屏幕上\textbf{兩邊}的第 1 級亮紋相距 0.80\,m。求第 1 級亮紋與中央亮紋所成的角 $\theta_1$。',
  GSE + r'The grating–screen distance is $D=1.50\unit{m}$ and the two first-order fringes on \textbf{either side} are 0.80\,m apart. Find the angle $\theta_1$ between a first-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q07', GS + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=550\unit{nm}$，光柵與屏幕的距離 $D=1.00\unit{m}$。求第 1 級亮紋與中央亮紋在屏幕上的距離 $y_1$。',
  GSE + r'The grating spacing is $d=2.0\unit{\upmu m}$, the wavelength is $\lambda=550\unit{nm}$ and the grating–screen distance is $D=1.00\unit{m}$. Find the distance $y_1$ on the screen between the first-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q08', GS + r'光柵每 mm 有 400 條線，光的波長 $\lambda=500\unit{nm}$，光柵與屏幕的距離 $D=1.50\unit{m}$。求第 2 級亮紋與中央亮紋在屏幕上的距離 $y_2$。',
  GSE + r'The grating has 400 lines per mm, the wavelength is $\lambda=500\unit{nm}$ and the grating–screen distance is $D=1.50\unit{m}$. Find the distance $y_2$ on the screen between the second-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q09', GS + r'光柵每 mm 有 300 條線，光的波長 $\lambda=650\unit{nm}$，光柵與屏幕的距離 $D=2.00\unit{m}$。求第 3 級亮紋與中央亮紋在屏幕上的距離 $y_3$。',
  GSE + r'The grating has 300 lines per mm, the wavelength is $\lambda=650\unit{nm}$ and the grating–screen distance is $D=2.00\unit{m}$. Find the distance $y_3$ on the screen between the third-order fringe and the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q10', GS + r'光柵每 mm 有 500 條線，光的波長 $\lambda=450\unit{nm}$，光柵與屏幕的距離 $D=1.20\unit{m}$。求同一邊的第 1 級與第 2 級亮紋在屏幕上的距離。',
  GSE + r'The grating has 500 lines per mm, the wavelength is $\lambda=450\unit{nm}$ and the grating–screen distance is $D=1.20\unit{m}$. Find the distance on the screen between the first-order and second-order fringes on the same side.')
z('CA-光柵屏幕距離與最高級別-Q11', GS + r'光柵每 mm 有 600 條線，光的波長 $\lambda=550\unit{nm}$，光柵與屏幕的距離 $D=0.80\unit{m}$。求屏幕上\textbf{兩邊}的第 1 級亮紋之間的距離。',
  GSE + r'The grating has 600 lines per mm, the wavelength is $\lambda=550\unit{nm}$ and the grating–screen distance is $D=0.80\unit{m}$. Find the distance between the two first-order fringes on \textbf{either side} of the screen.')
z('CA-光柵屏幕距離與最高級別-Q13', GS + r'光柵每 mm 有 500 條線，光柵與屏幕的距離 $D=1.00\unit{m}$，第 1 級亮紋與中央亮紋在屏幕上相距 0.32\,m。求光的波長，答案以 nm 表示。',
  GSE + r'The grating has 500 lines per mm, the grating–screen distance is $D=1.00\unit{m}$ and the first-order fringe is 0.32\,m from the central fringe on the screen. Find the wavelength of the light in nm.')
z('CA-光柵屏幕距離與最高級別-Q14', r'鈉光（波長 $\lambda=589\unit{nm}$）垂直射向衍射光柵，光柵與屏幕的距離 $D=1.50\unit{m}$，第 1 級亮紋與中央亮紋在屏幕上相距 0.50\,m。求光柵的縫距 $d$，以及光柵每 mm 大約有多少條線。',
  r'Sodium light (wavelength $\lambda=589\unit{nm}$) is directed normally at a diffraction grating. The grating–screen distance is $D=1.50\unit{m}$ and the first-order fringe is 0.50\,m from the central fringe on the screen. Find the grating spacing $d$ and the approximate number of lines per mm of the grating.')
z('CA-光柵屏幕距離與最高級別-Q15', GS + r'光柵每 mm 有 300 條線，光柵與屏幕的距離 $D=2.00\unit{m}$，屏幕上兩邊的第 2 級亮紋相距 1.60\,m。求光的波長，答案以 nm 表示。',
  GSE + r'The grating has 300 lines per mm, the grating–screen distance is $D=2.00\unit{m}$ and the two second-order fringes on either side are 1.60\,m apart. Find the wavelength of the light in nm.')
z('CA-光柵屏幕距離與最高級別-Q16', GS + r'光柵的縫距 $d=2.5\unit{\upmu m}$，光的波長 $\lambda=600\unit{nm}$，第 1 級亮紋與中央亮紋在屏幕上相距 0.30\,m。求光柵與屏幕的距離 $D$。',
  GSE + r'The grating spacing is $d=2.5\unit{\upmu m}$, the wavelength is $\lambda=600\unit{nm}$ and the first-order fringe is 0.30\,m from the central fringe on the screen. Find the grating–screen distance $D$.')
z('CA-光柵屏幕距離與最高級別-Q17', G + r'光柵每 mm 有 400 條線，光的波長 $\lambda=600\unit{nm}$。求可以觀察到的最高級別。',
  r'Monochromatic light of wavelength $\lambda=600\unit{nm}$ is directed normally at a diffraction grating with 400 lines per mm. Find the highest order that can be observed.')
z('CA-光柵屏幕距離與最高級別-Q18', G + r'光柵的縫距 $d=3.0\unit{\upmu m}$，光的波長 $\lambda=480\unit{nm}$。求可以觀察到的最高級別，以及亮紋的總數。',
  r'Monochromatic light of wavelength $\lambda=480\unit{nm}$ is directed normally at a diffraction grating of spacing $d=3.0\unit{\upmu m}$. Find the highest order that can be observed and the total number of bright fringes.')
z('CA-光柵屏幕距離與最高級別-Q19', G + r'光柵每 mm 有 800 條線，光的波長 $\lambda=550\unit{nm}$。求可以觀察到的最高級別，以及亮紋的總數。',
  r'Monochromatic light of wavelength $\lambda=550\unit{nm}$ is directed normally at a diffraction grating with 800 lines per mm. Find the highest order that can be observed and the total number of bright fringes.')
z('CA-光柵屏幕距離與最高級別-Q20', G + r'光柵每 mm 有 500 條線，光的波長 $\lambda=650\unit{nm}$。屏幕上會否出現第 3 級亮紋？如會，求它與中央亮紋所成的角 $\theta_3$。',
  r'Monochromatic light of wavelength $\lambda=650\unit{nm}$ is directed normally at a diffraction grating with 500 lines per mm. Will a third-order fringe appear on the screen? If so, find the angle $\theta_3$ it makes with the central fringe.')
z('CA-光柵屏幕距離與最高級別-Q21', G + r'光柵每 mm 有 600 條線，光的波長 $\lambda=450\unit{nm}$。屏幕上會否出現第 4 級亮紋？解釋你的答案。',
  r'Monochromatic light of wavelength $\lambda=450\unit{nm}$ is directed normally at a diffraction grating with 600 lines per mm. Will a fourth-order fringe appear on the screen? Explain your answer.')
z('CA-光柵屏幕距離與最高級別-Q22', G + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=500\unit{nm}$。屏幕上最多看到多少道亮紋？（小心！）',
  r'Monochromatic light of wavelength $\lambda=500\unit{nm}$ is directed normally at a diffraction grating of spacing $d=2.0\unit{\upmu m}$. What is the maximum number of bright fringes seen on the screen? (Be careful!)')
z('CA-光柵屏幕距離與最高級別-Q25', GS + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光的波長 $\lambda=600\unit{nm}$，光柵與屏幕的距離 $D=1.00\unit{m}$。德泓算出第 1 級亮紋與中央亮紋的距離 $y_1=0.314\unit{m}$（正確），然後寫：「$y_2=2\times0.314=0.629\unit{m}$。」德泓的 $y_2$ 是否正確？若不正確，求正確的 $y_2$。',
  GSE + r'The grating spacing is $d=2.0\unit{\upmu m}$, the wavelength is $\lambda=600\unit{nm}$ and the grating–screen distance is $D=1.00\unit{m}$. Tak Wang finds the distance between the first-order and central fringes, $y_1=0.314\unit{m}$ (correct), then writes: ``$y_2=2\times0.314=0.629\unit{m}$.'' Is his $y_2$ correct? If not, find the correct $y_2$.')
z('CA-光柵屏幕距離與最高級別-Q27', r'光柵每 mm 有 600 條線，用波長 $\lambda=450\unit{nm}$ 的單色光垂直照射。德泓寫：「$n=\dfrac{d}{\lambda}=3.70$，所以最高級別是 4。」你是否同意？求正確的最高級別。',
  r'Monochromatic light of wavelength $\lambda=450\unit{nm}$ is directed normally at a grating with 600 lines per mm. Tak Wang writes: ``$n=\dfrac{d}{\lambda}=3.70$, so the highest order is 4.'' Do you agree? Find the correct highest order.')
z('CA-光柵屏幕距離與最高級別-Q28', r'用波長 $\lambda=500\unit{nm}$ 的單色光垂直照射縫距 $d=1.5\unit{\upmu m}$ 的衍射光柵。德泓寫：「$n=\dfrac{d}{\lambda}=3$，所以屏幕上有 $2\times3+1=7$ 道亮紋。」你是否同意？求屏幕上亮紋的正確數目。',
  r'Monochromatic light of wavelength $\lambda=500\unit{nm}$ is directed normally at a diffraction grating of spacing $d=1.5\unit{\upmu m}$. Tak Wang writes: ``$n=\dfrac{d}{\lambda}=3$, so there are $2\times3+1=7$ bright fringes on the screen.'' Do you agree? Find the correct number of bright fringes on the screen.')
z('CA-光柵屏幕距離與最高級別-Q32', GS + r'光柵的縫距 $d=2.0\unit{\upmu m}$，光柵與屏幕的距離 $D=1.00\unit{m}$，第 1 級亮紋與中央亮紋在屏幕上相距 0.40\,m。光的波長是',
  GSE + r'The grating spacing is $d=2.0\unit{\upmu m}$, the grating–screen distance is $D=1.00\unit{m}$ and the first-order fringe is 0.40\,m from the central fringe on the screen. The wavelength of the light is')

# ---------- 技巧操練 C23 由條紋圖讀 Δy（中英）----------
for k in (7, 8, 9, 10):
    R['DR-C23-Q%02d' % k] = {'keepbody': True,
        'zh_pre': r'下圖顯示雙縫干涉實驗在屏幕上形成的亮紋，圖下有一把刻度尺（單位 mm）。讀出第 1 條及最後一條亮紋\textbf{中心}在尺上的位置，並求條紋間距 $\Delta y$。',
        'en_pre': r'The figure shows the bright fringes formed on the screen in a double-slit experiment, with a ruler (in mm) below. Read the positions of the \textbf{centres} of the first and the last bright fringes on the ruler, and find the fringe separation $\Delta y$.'}

# ---------- 技巧操練 C24 光柵亮點數目（中英）----------
for k, (n, per, unit_en) in {1: ('300', 'mm', 'mm'), 2: ('500', 'mm', 'mm'), 3: ('600', 'mm', 'mm'), 4: ('4000', 'cm', 'cm')}.items():
    R['DR-C24-Q%02d' % k] = {'keepbody': True, 'strip': r'^\s*每 (mm|cm) \d+ 條線。|^\s*\d+ lines per (mm|cm)\.',
        'zh_pre': r'一塊衍射光柵每 %s 有 %s 條線。求光柵的縫距 $d$，答案以 m 表示。' % (per, n),
        'en_pre': r'A diffraction grating has %s lines per %s. Find the grating spacing $d$ in m.' % (n, unit_en)}
for k, (n, per, lam) in {6: ('300', 'mm', '600'), 7: ('500', 'mm', '550'), 8: ('600', 'mm', '450'), 9: ('3000', 'cm', '650')}.items():
    z('DR-C24-Q%02d' % k, r'波長 $\lambda=%s\unit{nm}$ 的單色光垂直射向每 %s 有 %s 條線的衍射光柵。代入 $\theta=90^\circ$ 求 $n$，並寫出可以觀察到的最高級數 $n_{\max}$。' % (lam, per, n),
      r'Monochromatic light of wavelength $\lambda=%s\unit{nm}$ is directed normally at a diffraction grating with %s lines per %s. Put $\theta=90^\circ$ to find $n$, and state the highest order $n_{\max}$ that can be observed.' % (lam, n, per))
z('DR-C24-Q10', r'波長 $\lambda=700\unit{nm}$ 的單色光垂直射向每 mm 有 400 條線的衍射光柵。德泓算得 $n=3.57$，他說可以觀察到的最高級數是 4。他對不對？解釋。',
  r'Monochromatic light of wavelength $\lambda=700\unit{nm}$ is directed normally at a diffraction grating with 400 lines per mm. Tak Wang finds $n=3.57$ and says the highest observable order is 4. Is he correct? Explain.')
for k, (n, per, lam) in {11: ('500', 'mm', '500'), 12: ('400', 'mm', '625'), 13: ('250', 'mm', '500'), 14: ('5000', 'cm', '400')}.items():
    z('DR-C24-Q%02d' % k, r'波長 $\lambda=%s\unit{nm}$ 的單色光垂直射向每 %s 有 %s 條線的衍射光柵。求屏幕上可以觀察到的最高級數。' % (lam, per, n),
      r'Monochromatic light of wavelength $\lambda=%s\unit{nm}$ is directed normally at a diffraction grating with %s lines per %s. Find the highest order that can be observed on the screen.' % (lam, n, per))
z('DR-C24-Q15', r'波長 $\lambda=625\unit{nm}$ 的單色光垂直射向每 mm 有 800 條線的衍射光柵。德泓說屏幕上可以看到第 2 級亮點。他對不對？解釋。',
  r'Monochromatic light of wavelength $\lambda=625\unit{nm}$ is directed normally at a diffraction grating with 800 lines per mm. Tak Wang says the second-order spot can be seen on the screen. Is he correct? Explain.')
for k, (n, lam) in {17: ('300', '600'), 18: ('500', '500')}.items():
    z('DR-C24-Q%02d' % k, r'波長 $\lambda=%s\unit{nm}$ 的單色光垂直射向每 mm 有 %s 條線的衍射光柵。求屏幕上亮點的總數（包括中央亮點）。' % (lam, n),
      r'Monochromatic light of wavelength $\lambda=%s\unit{nm}$ is directed normally at a diffraction grating with %s lines per mm. Find the total number of bright spots on the screen (including the central spot).' % (lam, n))
z('DR-C24-Q22', r'波長 $\lambda=600\unit{nm}$ 的單色光垂直射向衍射光柵。把光柵由每 mm 300 條線換成每 mm 600 條線。求改變前及改變後屏幕上亮點的總數。',
  r'Monochromatic light of wavelength $\lambda=600\unit{nm}$ is directed normally at a diffraction grating. The grating with 300 lines per mm is replaced by one with 600 lines per mm. Find the total number of bright spots on the screen before and after the change.')
z('DR-C24-Q25', r'波長 $\lambda=500\unit{nm}$ 的單色光垂直射向每 mm 有 200 條線的衍射光柵。把光柵換成每 mm 有 300 條線，其他不變。屏幕上亮點的總數變成多少？',
  r'Monochromatic light of wavelength $\lambda=500\unit{nm}$ is directed normally at a diffraction grating with 200 lines per mm. The grating is replaced by one with 300 lines per mm, other things unchanged. What is the total number of bright spots on the screen now?')
z('CA-光柵屏幕距離與最高級別-Q12', GS + r'光柵每 mm 有 250 條線，光的波長 $\lambda=600\unit{nm}$，光柵與屏幕的距離 $D=1.00\unit{m}$。\par (a)~求第 1、2、3 級亮紋與中央亮紋在屏幕上的距離 $y_1$、$y_2$ 和 $y_3$。\par (b)~屏幕上第 0→1、1→2、2→3 級亮紋之間的距離是否相同？用 (a) 的答案說明。',
  GSE + r'The grating has 250 lines per mm, the wavelength is $\lambda=600\unit{nm}$ and the grating–screen distance is $D=1.00\unit{m}$. \par (a)~Find the distances $y_1$, $y_2$ and $y_3$ on the screen of the first-, second- and third-order fringes from the central fringe. \par (b)~Are the gaps between orders 0→1, 1→2 and 2→3 on the screen the same? Explain using your answers to (a).')
