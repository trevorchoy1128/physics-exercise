# B1 運動：技巧操練 B01 位移與距離、B02 讀數有效數字及誤差。
# 只列「距離：____ 位移：____」而沒有問句的題、引用「第 n 題」的題，改寫成完整、可獨立使用的題目。數據及答案不變。
R = {}
# 去掉題目原有的第一句（情境），保留其後的填充格、圖及表
FIRST = r'^.*?(?:。|\.)(?=\\par|\\answerlines)'


def kb(i, zh, en, strip=FIRST):
    R[i] = {'keepbody': True, 'strip': strip, 'zh_pre': zh, 'en_pre': en}


def z(i, zh, en=None):
    R[i] = {'zh': zh, 'en': en}


# ---------- DR-B01 第 2 細項：位移與距離 ----------
kb('DR-B01-Q06', '德泓沿 400 m 的跑道跑了剛好一圈，回到起點。求他走過的距離和他的位移。',
   'Tak Wang runs exactly one lap of a 400 m track and returns to the starting point. Find the distance he travels and his displacement.')
kb('DR-B01-Q07', '德泓向東走 300 m，再向西走 120 m。求他走過的距離和他的位移（位移要寫方向）。',
   'Tak Wang walks 300 m east and then 120 m west. Find the distance he travels and his displacement (state the direction of the displacement).')
kb('DR-B01-Q08', '德泓由家向東行 1.2 km 到學校，再向西行 2.0 km 到圖書館。求他由家到圖書館走過的距離和他的位移（位移要寫方向）。',
   'Tak Wang walks 1.2 km east from home to school, and then 2.0 km west to the library. Find the distance he travels from home to the library and his displacement (state the direction of the displacement).')
kb('DR-B01-Q09', '德泓沿半徑 50 m 的半圓形路由 A 走到 B，如圖所示。求他走過的距離和他的位移（位移要寫方向）。',
   'Tak Wang walks from A to B along a semicircular path of radius 50 m, as shown. Find the distance he travels and his displacement (state the direction of the displacement).')
kb('DR-B01-Q10', '下表列出七個物理量。判斷每個物理量是向量還是無向量，在表內寫上「向量」或「無向量」。',
   "The table lists seven physical quantities. Decide whether each one is a vector or a scalar, and write ``vector'' or ``scalar'' in the table.")

# ---------- DR-B01 第 3 細項：平均速度與平均速率 ----------
kb('DR-B01-Q11', r'德泓由家向東行 1.2 km 到學校，再向西行 2.0 km 到圖書館，由家到圖書館共用了 30 分鐘。求他的平均速率和平均速度（以 $\unit{km\,h^{-1}}$ 表示，平均速度要寫方向）。',
   r'Tak Wang walks 1.2 km east from home to school, and then 2.0 km west to the library. The whole trip from home to the library takes 30 minutes. Find his average speed and average velocity (in $\unit{km\,h^{-1}}$; state the direction of the average velocity).')
kb('DR-B01-Q12', '德泓用 80 s 跑完 400 m 跑道一圈，回到起點。求他的平均速率和平均速度。',
   'Tak Wang takes 80 s to run one lap of a 400 m track and returns to the starting point. Find his average speed and average velocity.')
kb('DR-B01-Q13', '德泓沿半徑 50 m 的半圓形路由 A 走到 B（A、B 是直徑的兩端），用了 20 s。求他的平均速率和平均速度的大小。',
   'Tak Wang walks from A to B along a semicircular path of radius 50 m (A and B are the two ends of a diameter). The walk takes 20 s. Find his average speed and the magnitude of his average velocity.')
kb('DR-B01-Q15', '德泓用 200 s 向東走 600 m，再用 100 s 向西走 200 m。求他在整段路程的平均速率和平均速度（平均速度要寫方向）。',
   'Tak Wang walks 600 m east in 200 s, and then 200 m west in 100 s. Find his average speed and average velocity for the whole journey (state the direction of the average velocity).')

# ---------- DR-B02：引用其他題的題目 ----------
z('DR-B02-Q15', r'德泓用秒錶量度一個單擺的周期，有兩個方法。方法甲：量 1 次擺動的時間，得 $2.5\unit{s}$；方法乙：量 10 次擺動的時間，得 $25.0\unit{s}$。兩個方法的估計誤差都是 0.2 s。分別求兩個方法的百分誤差，並指出哪一個方法較好。',
  r'Tak Wang uses a stop-watch to measure the period of a simple pendulum by two methods. Method A: time 1 oscillation, giving $2.5\unit{s}$. Method B: time 10 oscillations, giving $25.0\unit{s}$. Both methods have an estimated error of 0.2 s. Find the percentage error of each method and state which method is better.')
z('DR-B02-Q20', '德泓做實驗量度單擺的周期（約 1 s），在實驗報告寫：「要減少誤差，做實驗時要小心一點。」評論這句話，並為這個實驗寫出一個較好的答案。',
  "Tak Wang measures the period of a simple pendulum (about 1 s). In his report he writes: ``To reduce errors, be more careful during the experiment.'' Comment on this statement and write a better answer for this experiment.")
