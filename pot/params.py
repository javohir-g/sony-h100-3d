"""Общие параметры умного горшка. Все размеры в мм.

Система координат:
  z — высота от низа корпуса;
  r — радиус от оси;
  в плане: x — вправо, y — назад (+) / вперёд к экрану (−).
"""
import math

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
LID_CLR  = 0.2   # зазор крышка–корпус на сторону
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

# ---- паз под USB-C зарядки (TP4056), открыт снизу ----
USB_W, USB_Z = 13.0, 10.5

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
}
SOIL_PROBE = (20.0, 60.0, 1.6)   # зонд HW-080: ширина × длина × толщина

# ---- двухъярусная раскладка на крышке ----
STANDOFF_D, STANDOFF_H = 6.0, 27.0
PLATE_T = 2.0
Z_L1 = Z_LID_TOP                      # уровень 1 — на крышке
Z_L2 = Z_L1 + STANDOFF_H + PLATE_T    # уровень 2 — на полке
PLATE_R = 48.0
STANDOFFS = [(8.0, -10.0), (-40.0, -22.0), (40.0, -22.0), (0.0, 40.0)]
PUMP_OUTLET = (20.0, -28.0)           # выход помпы проходит через полку
PLATE_HOLES = [(PUMP_OUTLET, 12.0), ((-12.0, -30.0), 10.0)]   # трубка + жгут проводов

# (ключ, уровень, cx, cy, повернуть на 90°)
LAYOUT = [
 ("bat",   1,   0.0,  19.5, False),
 ("pump",  1,   0.0, -28.0, False),
 ("boost", 1, -24.5,  -3.5, False),
 ("chg",   1,  33.0,  -3.5, False),   # USB-C смотрит вправо (+x) в паз корпуса
 ("esp",   2,   0.0,   4.0, False),
 ("drv",   2, -27.0,   4.0, False),
 ("soil",  2,  29.0,   5.0, False),
 ("dht",   2,   0.0,  28.0, False),
 ("jlcd",  2,  -8.0, -16.0, False),
 ("jsoil", 2, -30.0,  24.0, False),
]
COLORS = {"esp":"#2f6fde","drv":"#d84a3a","boost":"#3a7d44","chg":"#2b5aa8","soil":"#8a5a2b",
          "dht":"#2aa1b3","pump":"#7a7f88","bat":"#c9a227","jlcd":"#555","jsoil":"#555"}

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
