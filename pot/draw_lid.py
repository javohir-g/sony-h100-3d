"""Лист 2 — донная крышка с электроникой: уровень 1, уровень 2, боковой разрез, спецификация.
Запуск: python3 pot/draw_lid.py  ->  pot/lid-2d.svg
"""
import math, os
from params import *
from svgkit import *

errs = check_layout()
assert not errs, "\n".join(errs)

K = 1.6                                   # масштаб видов в плане (1.6:1)
SHORT = {"esp":"ESP32-C3","drv":"L298N mini","boost":"XL6009","chg":"TP4056","soil":"HW-080",
         "dht":"DHT11","pump":"помпа","bat":"18650*","jlcd":"экран 8P","jsoil":"зонд 2P","jchg":"зарядка 4P"}

def plan(CX, CY, level, ttl):
    X = lambda x: CX + K*x
    Yp = lambda y: CY - K*y                # назад (+y) — вверх листа, фронт — вниз
    circle(CX, CY, K*Rb, sw=0.35, dash="3 1.5")                       # низ корпуса Ø120
    if level == 1:
        circle(CX, CY, K*r_lid, fill="#eef0f3", sw=0.7)               # крышка
        circle(CX, CY, K*r_ledge, sw=0.3, dash="1.5 1")              # буртик
        for a in BOSS_ANG:
            bx, by = BOSS_PCD/2*math.cos(math.radians(a)), BOSS_PCD/2*math.sin(math.radians(a))
            circle(X(bx), Yp(by), K*BOSS_D/2, fill="#d5d9df", sw=0.4)
            circle(X(bx), Yp(by), K*1.7, fill="#fff", sw=0.4)        # Ø3.4 под М3, потай снизу
            circle(X(bx), Yp(by), K*3.2, sw=0.25, dash="0.8 0.6")
        for a in FOOT_ANG:
            fx, fy = FOOT_PCD/2*math.cos(math.radians(a)), FOOT_PCD/2*math.sin(math.radians(a))
            circle(X(fx), Yp(fy), K*FOOT_D/2, sw=0.3, dash="0.6 0.8")
    else:
        circle(CX, CY, K*PLATE_R, fill="#f3efe6", sw=0.7)
        for (hx, hy), hd in PLATE_HOLES:
            circle(X(hx), Yp(hy), K*hd/2, fill="#fff", sw=0.4)
        text(X(PUMP_OUTLET[0]), Yp(PUMP_OUTLET[1])+K*PLATE_HOLES[0][1]/2+3.5, "выход помпы", 2.8)
        text(X(-12), Yp(-30)+K*5+3.5, "жгут", 2.8)
    for sx_, sy_ in STANDOFFS:
        circle(X(sx_), Yp(sy_), K*STANDOFF_D/2, fill="#e7e2d6", sw=0.4)
        circle(X(sx_), Yp(sy_), K*1.25, fill="#fff", sw=0.3)
    for k, lvl, cx_, cy_, rot in LAYOUT:
        if lvl != level: continue
        x0,y0,x1,y1 = footprint(k, cx_, cy_, rot)
        rrect(X((x0+x1)/2), Yp((y0+y1)/2), K*(x1-x0), K*(y1-y0), 1.2, fill=COLORS[k], sw=0.4, op=0.28)
        _, w, d, h, _ = PARTS[k]
        fs = 3.0 if (x1-x0) > 20 else 2.4
        text(X((x0+x1)/2), Yp((y0+y1)/2)-0.4, SHORT[k], fs, weight=700)
        text(X((x0+x1)/2), Yp((y0+y1)/2)+3.2, f"{w:g}×{d:g}", fs-0.4)
    if level == 1:   # выход помпы на виде сверху
        circle(X(PUMP_OUTLET[0]), Yp(PUMP_OUTLET[1]), K*3.9, fill="#7a7f88", sw=0.4)
    line(CX-K*Rb-4, CY, CX+K*Rb+4, CY, THIN, "6 1.5 1 1.5"); line(CX, CY-K*Rb-4, CX, CY+K*Rb+4, THIN, "6 1.5 1 1.5")
    # направление на фронт (экран)
    line(CX, CY+K*Rb+6, CX, CY+K*Rb+14, 0.6); arrow(CX, CY+K*Rb+14, math.pi/2)
    text(CX+2, CY+K*Rb+12, "фронт (экран)", 3.2, anchor="start")
    text(CX, CY-K*Rb-6, "тыл (кабель-канал)", 3.2)
    title(CX, 9, ttl, 5.5)

plan(120, 124, 1, f"Уровень 1 — на крышке (z = {Z_L1:.0f})")
plan(345, 124, 2, f"Уровень 2 — полка на стойках {STANDOFF_H:.0f} мм (z = {Z_L2:.0f})")
# размеры на виде 1
CX, CY = 120, 124
hdim(CX-K*r_lid, CX+K*r_lid, CY+K*Rb+22, CY, CY, f"крышка Ø{2*r_lid:.1f}", 3.6)
text(CX+K*BOSS_PCD/2*0.707+6, CY-K*BOSS_PCD/2*0.707-6, f"4×М3 на Ø{BOSS_PCD:.0f}", 3.2, anchor="start")

# ================= БОКОВОЙ РАЗРЕЗ КРЫШКИ (фронт справа) =================
BX, BZ = 235, 360; KB = 1.6
Xs = lambda x: BX + KB*x
Zs = lambda z: BZ - KB*z
# крышка, стойки, полка
path([(Xs(-r_lid),Zs(LID_REC)),(Xs(r_lid),Zs(LID_REC)),(Xs(r_lid),Zs(Z_LID_TOP)),(Xs(-r_lid),Zs(Z_LID_TOP))], fill="#c9ced6", sw=0.5)
for s in (-1,1):
    path([(Xs(s*FOOT_PCD/2-FOOT_D/2),Zs(LID_REC)),(Xs(s*FOOT_PCD/2+FOOT_D/2),Zs(LID_REC)),
          (Xs(s*FOOT_PCD/2+FOOT_D/2-1),Zs(LID_REC-FOOT_H)),(Xs(s*FOOT_PCD/2-FOOT_D/2+1),Zs(LID_REC-FOOT_H))], fill="#9aa0a8", sw=0.4)
for sx_, sy_ in STANDOFFS:
    rrect(Xs(-sy_), Zs(Z_L1+STANDOFF_H/2), KB*STANDOFF_D, KB*STANDOFF_H, 0.5, fill="#e7e2d6", sw=0.35)
path([(Xs(-PLATE_R),Zs(Z_L2-PLATE_T)),(Xs(PLATE_R),Zs(Z_L2-PLATE_T)),(Xs(PLATE_R),Zs(Z_L2)),(Xs(-PLATE_R),Zs(Z_L2))], fill="#e7e2d6", sw=0.5)
for k, lvl, cx_, cy_, rot in LAYOUT:
    x0,y0,x1,y1 = footprint(k, cx_, cy_, rot)
    h = PARTS[k][3]; z0 = Z_L1 if lvl == 1 else Z_L2
    if k == "pump":
        rrect(Xs(-cy_), Zs(z0+12), KB*56, KB*24, KB*8, fill=COLORS[k], sw=0.35, op=0.4)
        rrect(Xs(-PUMP_OUTLET[1]), Zs(z0+28.5), KB*7.8, KB*9, 0.5, fill=COLORS[k], sw=0.35, op=0.6)
        text(Xs(-cy_), Zs(z0+12)+1, SHORT[k], 3.0, weight=700)
    else:
        rrect(Xs(-(y0+y1)/2), Zs(z0+h/2), KB*(y1-y0), KB*h, 0.8, fill=COLORS[k], sw=0.35, op=0.4)
# TP4056 на задней стенке корпуса (не на крышке)
rrect(Xs(-CHG_CY), Zs(CHG_ZB+0.8), KB*PARTS["chg"][1], KB*1.6, 0.4, fill=COLORS["chg"], sw=0.35, op=0.5)
text(Xs(-CHG_CY), Zs(CHG_ZB+0.8)-3, "TP4056 (на стенке корпуса)", 2.8)
# контур корпуса снизу (для ориентира)
for s in (-1,1):
    zz = [z*0.5 for z in range(0, 101)]
    path([(Xs(s*r_out(z)), Zs(z)) for z in zz], closed=False, sw=0.35, dash="3 1.5")
line(Xs(-Rb-8), Zs(0), Xs(Rb+8), Zs(0), THIN)
vdim(Zs(Z_L1), Zs(LID_REC), Xs(-Rb)-6, Xs(-r_lid), Xs(-r_lid), f"{LID_T:.0f}", 3.2)
vdim(Zs(Z_L2), Zs(Z_L1), Xs(-Rb)-14, Xs(-PLATE_R), Xs(-r_lid), f"{Z_L2-Z_L1:.0f}", 3.2)
vdim(Zs(Z_L2+10), Zs(Z_L2), Xs(-Rb)-6, Xs(-30), Xs(-PLATE_R), "≤10", 3.2)
text(Xs(Rb)+4, Zs(Z_L2)+1, f"полка {PLATE_T:.0f} мм, Ø{2*PLATE_R:.0f}", 3.2, anchor="start")
text(Xs(Rb)+4, Zs(Z_L1+12)+1, "уровень 1", 3.2, anchor="start")
text(Xs(Rb)+4, Zs(Z_L2+6)+1, "уровень 2", 3.2, anchor="start")
text(Xs(Rb)+4, Zs(-1)+1, f"ножки {FOOT_H:.0f} мм", 3.2, anchor="start")
title(BX, 262, "Боковой разрез крышки (фронт справа)", 5.5)

# ================= СПЕЦИФИКАЦИЯ =================
TX0, TY0 = 455, 245
title(TX0+88, TY0-8, "Электроника — размеры", 5.5)
cols = [(TX0, "Модуль"), (TX0+62, "Ш×Г×В, мм"), (TX0+90, "ур."), (TX0+100, "источник / примечание")]
for x, h in cols: text(x, TY0, h, 3.2, anchor="start", weight=700)
line(TX0, TY0+1.8, TX0+190, TY0+1.8, 0.3)
rows = [("disp", ("TFT ST7789 1.9\" 170×320", 29.0, 62.0, 5.1, "даташит: в блоке экрана, на разъёме"), "—")]
lvl_of = {k: lvl for k, lvl, *_ in LAYOUT}
lvl_of["chg"] = "ст."
for k in ["esp","drv","boost","chg","soil","dht","pump","bat","jlcd","jsoil","jchg"]:
    rows.append((k, PARTS[k], lvl_of.get(k, "—")))
rows.insert(6, ("probe", ("Зонд HW-080 (в грунте)", 20.0, 60.0, 1.6, "в грунте, на разъёме 2P"), "—"))
for i, (k, (name, w, d, h, src), lvl) in enumerate(rows):
    y = TY0 + 7 + i*6
    if k in COLORS: rrect(TX0-3, y-1.1, 2.6, 2.6, 0.4, fill=COLORS[k], sw=0.2, op=0.6)
    text(TX0, y, name, 3.0, anchor="start")
    text(TX0+62, y, f"{w:g}×{d:g}×{h:g}", 3.0, anchor="start")
    text(TX0+90, y, str(lvl), 3.0, anchor="start")
    text(TX0+100, y, src, 2.6, anchor="start", col="#555")
ny = TY0 + 7 + len(rows)*6 + 4
for s in [
    "Размеры — по листингам продавцов; у «мини»-модулей разных партий ±1–2 мм,",
    "перед печатью сверить с купленными платами (стойки/пазы подогнать).",
    "* Аккумулятор в списке не указан — заложен 1×18650 под TP4056.",
    "ст. — TP4056 на ложементе задней стенки корпуса, гнездо в окне Type-C;",
    "к полке — разъёмом 4P (B+ B− OUT+ OUT−), крышка снимается свободно.",
    "Модули крепятся саморезами М2 / на двусторонний скотч к крышке и полке.",
]:
    text(TX0, ny, s, 2.8, anchor="start", col="#333"); ny += 4.6

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lid-2d.svg")
save(out, 650, 400)
print("written", out)
