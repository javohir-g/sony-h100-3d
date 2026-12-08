"""Общие параметры умного горшка. Все размеры в мм.

Система координат:
  z — высота от низа корпуса;
  r — радиус от оси;
  в плане: x — вправо, y — назад (+) / вперёд к экрану (−).
"""
import math
from svgkit import rounded, rounded_closed

# ================= КОРПУС =================
H      = 150.0   # высота корпуса
D_TOP  = 120.0   # диаметр верх
D_MID  = 150.0   # диаметр середина (на высоте H/2)
D_BOT  = 120.0   # диаметр низ
T      = 2.5     # толщина стенки

Rt, Rm, Rb = D_TOP/2, D_MID/2, D_BOT/2
zc = H/2
ARC_R = ((Rm-Rt)**2 + zc**2) / (2*(Rm-Rt))   # радиус дуги образующей
xc = Rm - ARC_R
def r_out(z): return xc + math.sqrt(ARC_R**2 - (z-zc)**2)
def r_in(z):  return xc + math.sqrt((ARC_R-T)**2 - (z-zc)**2)

# ---- верхний обод: скруглённая кромка + сквозная посадка вкладыша ----
RIM_R   = 5.0    # скругление наружной верхней кромки
RIM_W   = 10.0   # ширина обода сверху (от наружного Ø внутрь)
SEAT_W  = 4.0    # ширина посадочной ступени под фланец вкладыша
SEAT_D  = 2.5    # глубина посадки (фланец заподлицо с ободом)
RIM_ZH  = 10.0   # высота утолщения обода (ниже — фаска 45° к стенке)
r_open  = Rt - RIM_W            # сквозное отверстие обода
r_seat  = r_open + SEAT_W       # посадочная ступень

# ---- низ: скруглённая кромка + донная крышка на 4 винтах ----
BOT_R    = 5.0   # скругление наружной нижней кромки
BOT_W    = 6.0   # толщина стенки в зоне крышки
LID_T    = 3.0   # толщина крышки
LID_REC  = 1.0   # крышка утоплена от низа
LID_CLR  = 0.4   # зазор крышка–корпус на сторону (FDM)
LEDGE_W  = 3.0   # упорный буртик над крышкой
LEDGE_H  = 2.0
rb_in    = Rb - BOT_W                    # внутренний радиус зоны крышки
r_lid    = rb_in - LID_CLR               # радиус крышки
r_ledge  = rb_in - LEDGE_W
Z_LID_TOP = LID_REC + LID_T              # верх крышки (= уровень 1 электроники)
BOSS_D, BOSS_H, BOSS_PCD = 9.0, 12.0, 100.0   # бобышки под саморез М3 (Ø2.5) или вставку М3
BOSS_ANG = (45, 135, 225, 315)
SCREW    = "M3×10 потай"
FOOT_D, FOOT_H, FOOT_PCD = 10.0, 3.0, 80.0    # резиновые ножки на крышке
FOOT_ANG = (0, 90, 180, 270)

# ---- вкладыш (горшок с грунтом), вставляется сверху ----
LINER_CLR   = 0.5
LINER_FL_R  = r_seat - 0.3      # фланец лежит в посадке обода
LINER_FL_T  = SEAT_D
LINER_TOP_R = r_open - LINER_CLR
LINER_BOT_R = 42.0
LINER_DEPTH = 80.0              # от верха обода до низа вкладыша
LINER_T     = 2.0
LINER_BOT_T = 2.5
LINER_NOTCH = (12.0, 4.0)       # паз во фланце сзади: провод датчика + трубка полива


# ================= ЭЛЕКТРОНИКА =================
# (ключ, название, Ш×Г×В по данным продавцов/даташитов, источник)
PARTS = {
 "esp":   ("ESP32-C3 SuperMini Plus", 22.5, 18.0, 4.5,  "espboards.dev, mischianti.org"),
 "drv":   ("L298N Mini (MX1508)",     24.7, 21.0, 5.0,  "листинг MELIFE: 0.97×0.83×0.2 in"),
 "boost": ("DC-DC XL6009E1",          43.0, 21.0, 14.0, "Soldered 101600, большинство продавцов"),
 "chg":   ("TP4056A Type-C (защита)", 28.0, 17.3, 4.9,  "open-electronics: 28×17.3×4.9"),
 "soil":  ("HW-080, плата компаратора", 30.0, 16.0, 6.0, "допущение: плата ~30×16 (зонд 60×20 — в грунте)"),
 "dht":   ("DHT11, модуль",           31.0, 14.0, 10.0, "ProtoSupplies: плата 31×14"),
 "pump":  ("Мини-помпа 3–5 В (JT80SL)", 56.0, 24.0, 33.0, "Ø24, длина 56 с входом, высота 33 с выходом"),
 "bat":   ("18650 в держателе*",      77.0, 21.0, 19.0, "*в списке нет — допущение под TP4056"),
 "jlcd":  ("Разъём экрана JST-XH 8P", 22.4, 5.8, 7.0,  "GND VCC SCL SDA RES DC CS BLK"),
 "jsoil": ("Разъём зонда JST-XH 2P",  7.4, 5.8, 7.0,   "зонд HW-080 в грунте"),
 "jchg":  ("Разъём зарядки JST-XH 4P", 12.4, 5.8, 7.0, "шаг 2.5: B+ B− OUT+ OUT−"),
}
SOIL_PROBE = (20.0, 60.0, 1.6)   # зонд HW-080: ширина × длина × толщина

# ---- двухъярусная раскладка на крышке ----
STANDOFF_D, STANDOFF_H = 6.0, 27.0
PLATE_T = 2.0
Z_L1 = Z_LID_TOP                      # уровень 1 — на крышке
Z_L2 = Z_L1 + STANDOFF_H + PLATE_T    # уровень 2 — на полке
PLATE_R = 48.0
STANDOFFS = [(8.0, -10.0), (-40.0, -22.0), (40.0, -22.0), (0.0, 40.0)]
PUMP_OUTLET = (20.0, -28.0)
PUMP_SADDLES = (-9.0, 13.0)          # седла под помпу (смещение по x от центра помпы)           # выход помпы проходит через полку
PLATE_HOLES = [(PUMP_OUTLET, 12.0), ((-12.0, -30.0), 10.0)]   # трубка + жгут проводов

# (ключ, уровень, cx, cy, повернуть на 90°)
LAYOUT = [
 ("bat",   1,   0.0,  19.5, False),
 ("pump",  1,   0.0, -28.0, False),
 ("boost", 1, -24.5,  -3.5, False),
 ("esp",   2,   0.0,   4.0, False),
 ("drv",   2, -27.0,   4.0, False),
 ("soil",  2,  29.0,   5.0, False),
 ("dht",   2,   0.0,  28.0, False),
 ("jlcd",  2,  -8.0, -16.0, False),
 ("jsoil", 2, -30.0,  24.0, False),
 ("jchg",  2,  24.0,  30.0, False),   # провод от платы зарядки на задней стенке
]
COLORS = {"esp":"#2f6fde","drv":"#d84a3a","boost":"#3a7d44","chg":"#2b5aa8","soil":"#8a5a2b",
          "dht":"#2aa1b3","pump":"#7a7f88","bat":"#c9a227","jlcd":"#555","jsoil":"#555","jchg":"#555"}

def footprint(key, cx, cy, rot):
    _, w, h, *_ = PARTS[key]
    if rot: w, h = h, w
    return (cx-w/2, cy-h/2, cx+w/2, cy+h/2)

def check_layout():
    """Проверка: модули не пересекаются, помещаются в крышку/полку и не задевают бобышки и стойки."""
    errs = []
    boxes = [(k, lvl, footprint(k, cx, cy, rot)) for k, lvl, cx, cy, rot in LAYOUT]
    R_ok = {1: r_ledge - 1.0, 2: PLATE_R - 1.0}
    for k, lvl, (x0, y0, x1, y1) in boxes:
        for px, py in ((x0,y0),(x0,y1),(x1,y0),(x1,y1)):
            if math.hypot(px, py) > R_ok[lvl]: errs.append(f"{k}: угол ({px:.1f},{py:.1f}) вне круга R{R_ok[lvl]}")
        for sx, sy in STANDOFFS:
            if x0-STANDOFF_D/2 < sx < x1+STANDOFF_D/2 and y0-STANDOFF_D/2 < sy < y1+STANDOFF_D/2:
                errs.append(f"{k}: задевает стойку ({sx},{sy})")
        if lvl == 1:
            for a in BOSS_ANG:
                bx, by = BOSS_PCD/2*math.cos(math.radians(a)), BOSS_PCD/2*math.sin(math.radians(a))
                dx = max(x0-bx, 0, bx-x1); dy = max(y0-by, 0, by-y1)
                if math.hypot(dx, dy) < BOSS_D/2 + 0.5: errs.append(f"{k}: задевает бобышку {a}°")
        else:
            for (hx, hy), hd in PLATE_HOLES:
                dx = max(x0-hx, 0, hx-x1); dy = max(y0-hy, 0, hy-y1)
                if math.hypot(dx, dy) < hd/2 + 0.5: errs.append(f"{k}: задевает отверстие ({hx},{hy})")
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[1] != b[1]: continue
            (ax0,ay0,ax1,ay1), (bx0,by0,bx1,by1) = a[2], b[2]
            if ax0 < bx1-0.01 and bx0 < ax1-0.01 and ay0 < by1-0.01 and by0 < ay1-0.01:
                errs.append(f"{a[0]} пересекается с {b[0]}")
    # высоты: уровень 1 не упирается в полку (кроме выхода помпы — он проходит в отверстие)
    for k, lvl, *_ in LAYOUT:
        if lvl == 1 and k != "pump" and Z_L1 + PARTS[k][3] > Z_L2 - PLATE_T - 0.5:
            errs.append(f"{k}: выше полки")
    if Z_L1 + 24.0 > Z_L2 - PLATE_T - 0.5: errs.append("корпус помпы упирается в полку")
    return errs

# ================= БЛОК ЭКРАНА (дисплей 1.9" TFT 170x320, даташит) =================
LCD_W, LCD_H   = 29.0, 62.0     # плата модуля
PCB_T          = 1.20
GLASS_W, GLASS_H, GLASS_T = 25.80, 49.72, 1.43
LCD_TOTAL      = 5.1            # полная толщина модуля (со SMD 2.0)
VA_W, VA_H     = 23.70, 43.72   # видимая область
VA_TOP         = 6.14           # от верхнего края платы до видимой области
VA_OFF    = LCD_H/2 - (VA_TOP + VA_H/2)          # центр V.A выше центра платы (+3.0)
GLASS_OFF = LCD_H/2 - (VA_TOP - 1.0 + GLASS_H/2)
TILT        = 5.0    # наклон экрана вверх, град
CLR         = 0.3
FACE_T      = 1.5    # лицевая рамка перед стеклом
POD_W = LCD_W + 2*(CLR+T)
POD_H = LCD_H + 2*(CLR+T)
POD_SQ      = 11.0
POD_OUT_TOP = 3.5
RAMP_TOP, R_BLEND_TOP, R_EDGE_TOP = 8.0, 14.0, 4.0
RAMP_BOT, R_BLEND_BOT, R_EDGE_BOT = 18.0, 24.0, 6.0
R_BLEND_SIDE, R_EDGE_SIDE = 6.0, 3.0
SCR_W, SCR_H = VA_W+0.6, VA_H+0.6
SCR_SQ      = 4.5

ta = math.radians(TILT)
NX_, NZ_ = math.cos(ta), math.sin(ta)
HW = POD_H/2
z_top = zc + HW*math.cos(ta)
XM = r_out(z_top) + POD_OUT_TOP + HW*math.sin(ta)
def face_pt(sv, depth=0.0):
    return (XM - sv*math.sin(ta) - depth*NX_, zc + sv*math.cos(ta) - depth*NZ_)
F1, F2 = face_pt(HW), face_pt(-HW)
J1 = (r_out(F1[1]+RAMP_TOP), F1[1]+RAMP_TOP)
J2 = (r_out(F2[1]-RAMP_BOT), F2[1]-RAMP_BOT)
OUT_TOP = F1[0] - r_out(F1[1]); OUT_MID = face_pt(0)[0] - r_out(zc); OUT_BOT = F2[0] - r_out(F2[1])

# ================= ПРОФИЛЬ СТЕНКИ С ОБОДОМ И ЗОНОЙ КРЫШКИ =================
def solve(f, a, b):
    for _ in range(60):
        m = (a+b)/2
        a, b = (m, b) if f(a)*f(m) > 0 else (a, m)
    return (a+b)/2
CHAN_R = r_seat + 1.0     # дно кабель-канала в ободе (сзади)
def wall_section(channel=False):
    """замкнутый контур стенки в разрезе (r, z) для одной стороны"""
    ro = CHAN_R if channel else r_open
    z_rim = H - RIM_ZH
    zt = solve(lambda z: (r_in(z) - ro) - (z_rim - z), z_rim-30, z_rim)       # фаска 45° обода
    z_l = Z_LID_TOP + LEDGE_H
    zb = solve(lambda z: (r_in(z) - r_ledge) - (z - z_l), z_l, z_l+30)          # фаска 45° над буртиком
    outer = [(r_out(z), z) for z in [8 + (H-16)*k/80 for k in range(81)]]
    inner = [(r_in(z), z) for z in [zt - (zt-zb)*k/60 for k in range(61)]]
    top = [(CHAN_R, H), (ro, z_rim)] if channel else [(r_seat, H), (r_seat, H-SEAT_D), (r_open, H-SEAT_D), (r_open, z_rim)]
    pts = ([(rb_in, 0), (r_out(0), 0)] + outer + [(r_out(H), H)] + top + inner +
           [(r_ledge, z_l), (r_ledge, Z_LID_TOP), (rb_in, Z_LID_TOP)])
    rad = [0]*len(pts)
    rad[1] = BOT_R; rad[2+len(outer)] = RIM_R
    k = 3+len(outer)
    if not channel: rad[k] = 0.8; rad[k+2] = 1.0; rad[k+3] = 1.5
    else: rad[k+1] = 1.5
    return rounded_closed(pts, rad)


# ================= ЗАРЯДКА TP4056 на задней стенке корпуса =================
# Плата лежит на ложементе внутри корпуса (не на крышке): крышка вставляется снизу,
# а разъём должен упираться в стенку. В стенке — только окно под штекер Type-C.
CHG_ZB    = 46.0                 # низ платы (над полкой и модулями уровня 2)
USB_HOLE  = (9.2, 3.6)           # окно: штекер Type-C 8.25×2.4 + зазор, торцы R1.8
USB_REC   = (11.0, 5.4)          # выборка изнутри под гнездо 8.94×3.26
USB_SKIN  = 1.2                  # стенка перед гнездом (штекер входит на 6.65−1.2 мм)
CHG_ZC    = CHG_ZB + 1.6 + 1.6   # ось гнезда (плата 1.6 + половина гнезда)
CHG_FRONT = r_out(CHG_ZC) - USB_SKIN          # торец гнезда, по оси +y (тыл)
CHG_Y1    = CHG_FRONT - 0.55                  # край платы (гнездо выступает на 0.55)
CHG_CY    = CHG_Y1 - PARTS["chg"][1]/2        # центр платы; длинная сторона вдоль y
CHG_W     = PARTS["chg"][2]                    # 17.3 поперёк
