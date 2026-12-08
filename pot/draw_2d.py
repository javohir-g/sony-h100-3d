"""2D-чертёж умного горшка (SVG). Все размеры в мм.
Запуск: python3 pot/draw_2d.py  ->  pot/pot-2d.svg
"""
import math, os

# ---------- параметры ----------
H      = 150.0   # высота
D_TOP  = 100.0   # диаметр верх
D_MID  = 130.0   # диаметр середина (на высоте H/2)
D_BOT  = 100.0   # диаметр низ
T      = 2.5     # толщина стенки
WIN_W, WIN_H, WIN_R = 45.0, 90.0, 12.0   # окно дисплея
# дисплей 1.9" TFT 170x320 (из даташита)
LCD_W, LCD_H, LCD_T = 29.0, 62.0, 2.63   # модуль: плата 1.2 + стекло 1.43
VA_W, VA_H = 23.70, 43.72                # видимая область
# допущения по узлам (на эскизе без размеров)
LEDGE  = 3.0     # полка-упор внутри (выступ)
LEDGE_H = 3.0    # высота полки
LEDGE_Z_TOP = 6.0  # расстояние от верха до полки под вкладыш
BASE_T = 3.0     # толщина донной крышки
BASE_Z = 6.0     # донная крышка утоплена на 6 мм от низа
FOOT_D, FOOT_H, FOOT_PCD = 8.0, 2.0, 70.0

# ---------- профиль: дуга окружности через (R_top,H), (R_mid,H/2), (R_bot,0) ----------
Rt, Rm = D_TOP/2, D_MID/2
zc = H/2
ARC_R = ((Rm-Rt)**2 + zc**2) / (2*(Rm-Rt))   # радиус дуги образующей
xc = Rm - ARC_R                               # центр дуги (по радиусу)
def r_out(z): return xc + math.sqrt(ARC_R**2 - (z-zc)**2)
def r_in(z):  return xc + math.sqrt((ARC_R-T)**2 - (z-zc)**2)

# ---------- svg-помощники ----------
S = []
def add(s): S.append(s)
INK, THIN = "#1b1c1f", 0.25
def line(x1,y1,x2,y2,w=0.5,dash=None,col=INK):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{w}"{d}/>')
def text(x,y,s,size=4.2,anchor="middle",rot=0,weight=500,col=INK):
    tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
    add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{col}"{tr}>{s}</text>')
def arrow(x,y,ang):  # острие в точке (x,y), направление ang (рад) — куда смотрит
    L,W = 2.6,0.9
    bx,by = x-L*math.cos(ang), y-L*math.sin(ang)
    px,py = -math.sin(ang)*W, math.cos(ang)*W
    add(f'<path d="M{x:.2f},{y:.2f} L{bx+px:.2f},{by+py:.2f} L{bx-px:.2f},{by-py:.2f}Z" fill="{INK}"/>')
def hdim(x1,x2,y,yref1,yref2,label):
    line(x1,yref1,x1,y+(1.5 if y>yref1 else -1.5),THIN); line(x2,yref2,x2,y+(1.5 if y>yref2 else -1.5),THIN)
    line(x1,y,x2,y,THIN); arrow(x1,y,math.pi); arrow(x2,y,0)
    text((x1+x2)/2,y-1.4,label)
def vdim(y1,y2,x,xref1,xref2,label):
    line(xref1,y1,x+(1.5 if x>xref1 else -1.5),y1,THIN); line(xref2,y2,x+(1.5 if x>xref2 else -1.5),y2,THIN)
    line(x,y1,x,y2,THIN); arrow(x,y1,-math.pi/2); arrow(x,y2,math.pi/2)
    text(x-1.4,(y1+y2)/2,label,rot=-90)
def rrect(cx,cy,w,h,r,fill="none",stroke=INK,sw=0.5,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<rect x="{cx-w/2:.2f}" y="{cy-h/2:.2f}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def title(x,y,s): text(x,y,s,size=6,weight=700)

def profile_pts(fn, z0, z1, n=60):
    return [(fn(z0+(z1-z0)*i/n), z0+(z1-z0)*i/n) for i in range(n+1)]

# ================= ВИД СПЕРЕДИ =================
FX, GY = 95, 200          # ось вида и уровень "земли" (z=0) на листе
Y = lambda z: GY - z
pts = profile_pts(r_out, 0, H)
right = " L".join(f"{FX+r:.2f},{Y(z):.2f}" for r,z in pts)
left  = " L".join(f"{FX-r:.2f},{Y(z):.2f}" for r,z in reversed(pts))
add(f'<path d="M{right} L{left} Z" fill="#f4f5f7" stroke="{INK}" stroke-width="0.7"/>')
line(FX,Y(-8),FX,Y(H+8),THIN,"6 1.5 1 1.5")              # ось
line(FX-r_out(zc)-6,Y(zc),FX+r_out(zc)+6,Y(zc),THIN,"6 1.5 1 1.5")
# окно (проекция) + дисплей за ним
rrect(FX,Y(zc),WIN_W,WIN_H,WIN_R,fill="#2a2d33",sw=0.7)
rrect(FX,Y(zc),LCD_W,LCD_H,1.5,stroke="#7fd3ff",sw=0.45,dash="2 1")
rrect(FX,Y(zc),VA_W,VA_H,0.5,stroke="#7fd3ff",sw=0.35)
text(FX,Y(zc)+1.5,"1.9&quot; TFT",3.2,col="#7fd3ff")
text(FX,Y(zc)+5.5,"170×320",3.2,col="#7fd3ff")
# размеры
hdim(FX-Rt,FX+Rt,Y(H)-10,Y(H),Y(H),"Ø100")
hdim(FX-D_BOT/2,FX+D_BOT/2,Y(0)+11,Y(0),Y(0),"Ø100")
vdim(Y(H),Y(0),FX-Rm-12,FX-Rt,FX-D_BOT/2,"150")
vdim(Y(zc),Y(0),FX-Rm-5,FX-Rm,FX-D_BOT/2,"75")
hdim(FX-WIN_W/2,FX+WIN_W/2,Y(zc+WIN_H/2)-4,Y(zc+WIN_H/2),Y(zc+WIN_H/2),"45")
vdim(Y(zc+WIN_H/2),Y(zc-WIN_H/2),FX+Rm+8,FX+WIN_W/2,FX+WIN_W/2,"90")
text(FX+WIN_W/2+1,Y(zc+WIN_H/2)+12,"R12",3.6,anchor="start")
# линия разреза A–A
for yy,lab in ((Y(H)-18,"A"),(Y(0)+18,"A")):
    line(FX,yy-3 if lab else yy,FX,yy+3,1.2)
title(FX,22,"Вид спереди")

# ================= РАЗРЕЗ A–A =================
SX = 265
# стенка: заштрихованная полоса между внешней и внутренней дугой, плюс полки
def wall_path(sign):
    o = profile_pts(r_out,0,H)
    i = profile_pts(r_in,0,H)
    zt = H-LEDGE_Z_TOP; zb = BASE_Z
    # внутренний контур с двумя полками (сверху под вкладыш, снизу под донную крышку)
    inner = []
    for r,z in reversed(i):
        if z > zt or z < zb - LEDGE_H - 0.01: inner.append((r,z))
        elif z <= zt and z >= zt-LEDGE_H: inner.append((r_in(z)-LEDGE,z))
        elif z <= zb and z >= zb-LEDGE_H: inner.append((r_in(z)-LEDGE,z))
        else: inner.append((r,z))
    # аккуратные ступеньки
    inner2=[]
    for k,(r,z) in enumerate(inner):
        if k and abs(inner[k-1][0]-r)>1: inner2.append((inner[k-1][0],z))
        inner2.append((r,z))
    p = [(SX+sign*r, Y(z)) for r,z in o] + [(SX+sign*r, Y(z)) for r,z in inner2]
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x,y in p) + " Z"
add('<defs><pattern id="h" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#1b1c1f" stroke-width="0.35"/></pattern></defs>')
for sgn in (1,-1):
    add(f'<path d="{wall_path(sgn)}" fill="url(#h)" stroke="{INK}" stroke-width="0.6"/>')
# донная крышка с ножками
rb = r_in(BASE_Z+BASE_T)-0.3
FZ0 = -FOOT_H   # ножки выступают ниже корпуса
add(f'<rect x="{SX-rb:.2f}" y="{Y(BASE_Z+BASE_T):.2f}" width="{2*rb:.2f}" height="{BASE_T}" fill="#d9dce1" stroke="{INK}" stroke-width="0.5"/>')
for s in (-1,1):
    add(f'<rect x="{SX+s*FOOT_PCD/2-FOOT_D/2:.2f}" y="{Y(BASE_Z):.2f}" width="{FOOT_D}" height="{BASE_Z-FZ0:.2f}" fill="#d9dce1" stroke="{INK}" stroke-width="0.5"/>')
# окно в разрезе (передняя стенка = справа), дисплей — плоский модуль за стенкой
wz0, wz1 = zc-WIN_H/2, zc+WIN_H/2
# выреза в стенке: перекрываем белым
o = profile_pts(r_out,wz0,wz1,40); i = profile_pts(r_in,wz0,wz1,40)
pp = [(SX+r,Y(z)) for r,z in o]+[(SX+r,Y(z)) for r,z in reversed(i)]
add('<path d="M'+" L".join(f"{x:.2f},{y:.2f}" for x,y in pp)+' Z" fill="#fff" stroke="#fff" stroke-width="1.2"/>')
line(SX+r_out(wz0),Y(wz0),SX+r_in(wz0),Y(wz0),0.6); line(SX+r_out(wz1),Y(wz1),SX+r_in(wz1),Y(wz1),0.6)
# стекло окна (вклеенная пластина) — пунктир по внутренней поверхности
gx = r_in(zc)
lcd_x = r_in(zc+LCD_H/2)   # модуль касается стенки краями
add(f'<rect x="{SX+lcd_x-LCD_T:.2f}" y="{Y(zc+LCD_H/2):.2f}" width="{LCD_T}" height="{LCD_H}" fill="#7fd3ff" stroke="{INK}" stroke-width="0.4"/>')
gap = gx - lcd_x
text(SX+lcd_x-LCD_T-2,Y(zc)-12,"дисплей",3.2,anchor="end")
text(SX+lcd_x-LCD_T-2,Y(zc)-8,f"зазор до стенки {gap:.1f}",3.0,anchor="end")
# оси, дуга образующей
line(SX,Y(-8),SX,Y(H+8),THIN,"6 1.5 1 1.5")
text(SX,Y(H-25),"полость",4,col="#888")
text(SX,Y(H-30),f"Ø{2*r_in(zc):.0f} внутр.",3.4,col="#888")
# выноски
def leader(x1,y1,x2,y2,s,anchor="start"):
    line(x1,y1,x2,y2,THIN); add(f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r="0.6" fill="{INK}"/>')
    text(x2+(1 if anchor=="start" else -1),y2+1.2,s,3.4,anchor=anchor)
leader(SX-r_out(110)+1.2,Y(110),SX-r_out(110)-14,Y(125),"t = 2.5","end")
leader(SX+r_in(H-LEDGE_Z_TOP-1)-2,Y(H-LEDGE_Z_TOP-1.5),SX+Rm+4,Y(H+2),"полка под вкладыш")
leader(SX+rb-6,Y(BASE_Z+1.5),SX+Rm+4,Y(16),"донная крышка 3 мм")
leader(SX+r_in(BASE_Z-1.5)-2,Y(BASE_Z-1.5),SX+Rm+4,Y(8),"полка под крышку")
leader(SX+FOOT_PCD/2,Y(-1),SX+Rm+4,Y(-10),"ножки Ø8, +2 мм")
hdim(SX-Rt,SX+Rt,Y(H)-10,Y(H),Y(H),"Ø100")
vdim(Y(H),Y(0),SX-Rm-10,SX-Rt,SX-D_BOT/2,"150")
text(SX-Rm+12,Y(zc)-14,f"R{ARC_R:.0f}",3.6)
hdim(SX-Rm,SX+Rm,Y(zc),Y(zc),Y(zc),"Ø130")
title(SX,22,"Разрез A–A")

# ================= ВИД СВЕРХУ =================
TX, TY = 430, 105
for r,w,dash in ((Rm,0.4,"3 1.5"),(Rt,0.7,None),(r_in(H),0.5,None),(r_in(H-LEDGE_Z_TOP)-LEDGE,0.4,"1.5 1")):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<circle cx="{TX}" cy="{TY}" r="{r:.2f}" fill="none" stroke="{INK}" stroke-width="{w}"{d}/>')
line(TX-Rm-6,TY,TX+Rm+6,TY,THIN,"6 1.5 1 1.5"); line(TX,TY-Rm-6,TX,TY+Rm+6,THIN,"6 1.5 1 1.5")
# окно — дуга на "фасаде" (низ на виде сверху = перед)
half = math.degrees(math.asin(WIN_W/2/Rm))
a0, a1 = math.radians(90-half), math.radians(90+half)
add(f'<path d="M{TX+Rm*math.cos(a0):.2f},{TY+Rm*math.sin(a0):.2f} A{Rm},{Rm} 0 0 1 {TX+Rm*math.cos(a1):.2f},{TY+Rm*math.sin(a1):.2f}" fill="none" stroke="#2a2d33" stroke-width="2"/>')
text(TX,TY+Rm+8,f"окно: {2*half:.1f}° по окружности",3.4)
hdim(TX-Rt,TX+Rt,TY-Rm-10,TY,TY,"Ø100")
text(TX,TY+4,f"внутр. Ø{2*r_in(H):.1f}",3.4,col="#888")
title(TX,22,"Вид сверху")

# ================= ПРИМЕЧАНИЯ =================
NX, NY = 375, 215
notes = [
 "Примечания",
 f"1. Образующая — дуга R{ARC_R:.0f} через Ø100 / Ø130 / Ø100.",
 f"2. Внутр. Ø: верх {2*r_in(H):.1f}, середина {2*r_in(zc):.1f}, низ {2*r_in(0):.1f}.",
 f"3. Окно 45×90 больше дисплея: видимая зона TFT {VA_W}×{VA_H},",
 f"   модуль {LCD_W}×{LCD_H}. Окно нужно уменьшить или закрыть",
 "   тёмным стеклом с маской.",
 "4. Полки, донная крышка и ножки — допущения (на эскизе",
 "   без размеров), уточнить. С ножками общая высота 152.",
]
for k,s in enumerate(notes):
    text(NX,NY+k*6,s,4.6 if k==0 else 3.7,anchor="start",weight=700 if k==0 else 500)

W_, H_ = 545, 270
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_*3}" height="{H_*3}" '
       f'font-family="Manrope, Arial, sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + "".join(S) + '</svg>')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pot-2d.svg")
open(out,"w").write(svg)
print("written", out, "| arc R =", round(ARC_R,2), "| inner top/mid/bot Ø:", round(2*r_in(H),2), round(2*r_in(zc),2), round(2*r_in(0),2))
