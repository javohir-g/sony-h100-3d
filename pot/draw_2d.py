"""2D-чертёж умного горшка (SVG). Все размеры в мм.
Запуск: python3 pot/draw_2d.py  ->  pot/pot-2d.svg
"""
import math, os

# ---------- параметры ----------
H      = 150.0   # высота
D_TOP  = 120.0   # диаметр верх
D_MID  = 150.0   # диаметр середина (на высоте H/2)
D_BOT  = 120.0   # диаметр низ
T      = 2.5     # толщина стенки
# ---- дисплей 1.9" TFT 170x320 (даташит) ----
LCD_W, LCD_H   = 29.0, 62.0     # плата модуля
PCB_T          = 1.20           # толщина платы
GLASS_W, GLASS_H, GLASS_T = 25.80, 49.72, 1.43   # стекло ЖК
LCD_TOTAL      = 5.1            # полная толщина модуля (со SMD 2.0)
VA_W, VA_H     = 23.70, 43.72   # видимая область
AA_W, AA_H     = 22.70, 42.72   # активная область
VA_TOP         = 6.14           # от верхнего края платы до видимой области
VA_OFF    = LCD_H/2 - (VA_TOP + VA_H/2)          # центр V.A выше центра платы (+3.0)
GLASS_OFF = LCD_H/2 - (VA_TOP - 1.0 + GLASS_H/2) # центр стекла выше центра платы
# ---- блок экрана ----
TILT        = 5.0    # наклон экрана вверх, град
CLR         = 0.3    # зазор модуль–гнездо
FACE_T      = 1.5    # толщина лицевой рамки перед стеклом
POD_W = LCD_W + 2*(CLR+T)      # 34.6
POD_H = LCD_H + 2*(CLR+T)      # 67.6 (по грани)
POD_SQ      = 11.0   # размер "сквиркл"-угла в плане (видимый радиус ≈ 7)
POD_OUT_TOP = 3.5    # вылет верхнего края блока над корпусом
# плавный переход блок → корпус (в разрезе: пологий скат + большие радиусы)
RAMP_TOP, R_BLEND_TOP, R_EDGE_TOP = 8.0, 14.0, 4.0    # сверху: скат на 8 мм по высоте
RAMP_BOT, R_BLEND_BOT, R_EDGE_BOT = 18.0, 24.0, 6.0   # снизу: скат на 18 мм по высоте
R_BLEND_SIDE, R_EDGE_SIDE = 6.0, 3.0                  # слева/справа (в плане)
SCR_W, SCR_H = VA_W+0.6, VA_H+0.6   # проём = V.A + 0.3 на сторону
SCR_SQ      = 4.5    # "сквиркл"-угол проёма
# допущения по узлам (на эскизе без размеров)
LEDGE  = 3.0     # полка-упор внутри (выступ)
LEDGE_H = 3.0    # высота полки
LEDGE_Z_TOP = 6.0  # расстояние от верха до полки под вкладыш
BASE_T = 3.0     # толщина донной крышки
BASE_Z = 6.0     # донная крышка утоплена на 6 мм от низа
FOOT_D, FOOT_H, FOOT_PCD = 8.0, 2.0, 86.0

# ---------- профиль: дуга окружности через (R_top,H), (R_mid,H/2), (R_bot,0) ----------
Rt, Rm = D_TOP/2, D_MID/2
zc = H/2
ARC_R = ((Rm-Rt)**2 + zc**2) / (2*(Rm-Rt))   # радиус дуги образующей
xc = Rm - ARC_R                               # центр дуги (по радиусу)
def r_out(z): return xc + math.sqrt(ARC_R**2 - (z-zc)**2)
def r_in(z):  return xc + math.sqrt((ARC_R-T)**2 - (z-zc)**2)

# ---------- блок экрана: плоская лицевая грань, наклонённая вверх ----------
ta = math.radians(TILT)
NX_, NZ_ = math.cos(ta), math.sin(ta)            # внешняя нормаль грани (смотрит вверх)
HW = POD_H/2
z_top = zc + HW*math.cos(ta)
XM = r_out(z_top) + POD_OUT_TOP + HW*math.sin(ta)   # грань в точке центра блока (z = zc)
def face_pt(sv, depth=0.0):   # sv — вдоль грани от центра блока (вверх +), depth — внутрь по нормали
    return (XM - sv*math.sin(ta) - depth*NX_, zc + sv*math.cos(ta) - depth*NZ_)
def hit(sv, fn):              # глубина, на которой боковина блока встречает поверхность fn
    lo, hi = 0.0, 40.0
    for _ in range(60):
        m = (lo+hi)/2; x,z = face_pt(sv,m)
        lo, hi = (m, hi) if x > fn(z) else (lo, m)
    return lo
F1, F2 = face_pt(HW), face_pt(-HW)
J1 = (r_out(F1[1]+RAMP_TOP), F1[1]+RAMP_TOP)
J2 = (r_out(F2[1]-RAMP_BOT), F2[1]-RAMP_BOT)
OUT_TOP = F1[0] - r_out(F1[1])
OUT_MID = face_pt(0)[0] - r_out(zc)
OUT_BOT = F2[0] - r_out(F2[1])

def fillet(P0, P1, P2, r, n=10):
    ux, uz = P0[0]-P1[0], P0[1]-P1[1]; L = math.hypot(ux,uz); ux, uz = ux/L, uz/L
    vx, vz = P2[0]-P1[0], P2[1]-P1[1]; L = math.hypot(vx,vz); vx, vz = vx/L, vz/L
    th = math.acos(max(-1,min(1,ux*vx+uz*vz)))
    t = r/math.tan(th/2); bx, bz = ux+vx, uz+vz; L = math.hypot(bx,bz); bx, bz = bx/L, bz/L
    cx, cz = P1[0]+bx*r/math.sin(th/2), P1[1]+bz*r/math.sin(th/2)
    T1 = (P1[0]+ux*t, P1[1]+uz*t); T2 = (P1[0]+vx*t, P1[1]+vz*t)
    a1 = math.atan2(T1[1]-cz, T1[0]-cx); a2 = math.atan2(T2[1]-cz, T2[0]-cx)
    d = (a2-a1+math.pi) % (2*math.pi) - math.pi
    return [(cx+r*math.cos(a1+d*k/n), cz+r*math.sin(a1+d*k/n)) for k in range(n+1)]
def rounded(pts, radii):
    out = [pts[0]]
    for i in range(1,len(pts)-1):
        out += fillet(pts[i-1],pts[i],pts[i+1],radii[i]) if radii[i] else [pts[i]]
    return out + [pts[-1]]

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
def squircle(cx,cy,w,h,a,n=4.0,fill="none",stroke=INK,sw=0.5,dash=None,k=12):
    """прямоугольник с углами-суперэллипсами (плавная кривизна, как у iPhone)"""
    a = min(a, w/2, h/2); pts = []
    for qx,qy,a0 in ((1,-1,0),(-1,-1,90),(-1,1,180),(1,1,270)):
        ox, oy = cx+qx*(w/2-a), cy+qy*(h/2-a)
        for i in range(k+1):
            t = math.radians(a0+90*i/k); c, s_ = math.cos(t), math.sin(t)
            px = a*math.copysign(abs(c)**(2/n),c); py = -a*math.copysign(abs(s_)**(2/n),s_)
            pts.append((ox+px, oy+py))
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add('<path d="M'+" L".join(f"{x:.2f},{y:.2f}" for x,y in pts)+f' Z" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def title(x,y,s): text(x,y,s,size=6,weight=700)

def profile_pts(fn, z0, z1, n=60):
    return [(fn(z0+(z1-z0)*i/n), z0+(z1-z0)*i/n) for i in range(n+1)]

# ================= ВИД СПЕРЕДИ =================
FX, GY = 100, 200          # ось вида и уровень "земли" (z=0) на листе
Y = lambda z: GY - z
pts = profile_pts(r_out, 0, H)
right = " L".join(f"{FX+r:.2f},{Y(z):.2f}" for r,z in pts)
left  = " L".join(f"{FX-r:.2f},{Y(z):.2f}" for r,z in reversed(pts))
add(f'<path d="M{right} L{left} Z" fill="#f4f5f7" stroke="{INK}" stroke-width="0.7"/>')
line(FX,Y(-8),FX,Y(H+8),THIN,"6 1.5 1 1.5")              # ось
line(FX-r_out(zc)-6,Y(zc),FX+r_out(zc)+6,Y(zc),THIN,"6 1.5 1 1.5")
# блок экрана (проекция наклонной грани) + проём + дисплей
c = math.cos(ta)
zm = (J1[1]+J2[1])/2
squircle(FX,Y(zm),POD_W+2*R_BLEND_SIDE+4,J1[1]-J2[1],POD_SQ+10,fill="#eceef1",stroke="#9aa0a8",sw=0.3)
squircle(FX,Y(zc),POD_W,POD_H*c,POD_SQ,fill="#e2e5ea",sw=0.7)
rrect(FX,Y(zc),LCD_W,LCD_H*c,0.8,stroke="#3a9fd6",sw=0.35,dash="2 1")
rrect(FX,Y(zc+GLASS_OFF*c),GLASS_W,GLASS_H*c,0.5,stroke="#3a9fd6",sw=0.3,dash="0.8 0.8")
squircle(FX,Y(zc+VA_OFF*c),SCR_W,SCR_H*c,SCR_SQ,fill="#2a2d33",sw=0.5)
rrect(FX,Y(zc+VA_OFF*c),VA_W,VA_H*c,0.3,stroke="#7fd3ff",sw=0.3)
text(FX,Y(zc+VA_OFF*c)+1.5,"1.9&quot; TFT",3.0,col="#7fd3ff")
text(FX,Y(zc+VA_OFF*c)+5.2,"170×320",3.0,col="#7fd3ff")
# размеры
hdim(FX-Rt,FX+Rt,Y(H)-10,Y(H),Y(H),f"Ø{D_TOP:.0f}")
hdim(FX-D_BOT/2,FX+D_BOT/2,Y(0)+11,Y(0),Y(0),f"Ø{D_BOT:.0f}")
vdim(Y(H),Y(0),FX-Rm-12,FX-Rt,FX-D_BOT/2,"150")
vdim(Y(zc),Y(0),FX-Rm-5,FX-Rm,FX-D_BOT/2,"75")
hdim(FX-POD_W/2,FX+POD_W/2,Y(z_top)-4,Y(z_top),Y(z_top),f"{POD_W:.1f}")
vdim(Y(z_top),Y(2*zc-z_top),FX+Rm+8,FX+POD_W/2,FX+POD_W/2,f"{POD_H:.1f}*")
hdim(FX-SCR_W/2,FX+SCR_W/2,Y(zc-POD_H*c/2)+9,Y(zc+VA_OFF*c-SCR_H*c/2),Y(zc+VA_OFF*c-SCR_H*c/2),f"{SCR_W:.1f}")
vdim(Y(zc+VA_OFF*c+SCR_H*c/2),Y(zc+VA_OFF*c-SCR_H*c/2),FX-POD_W/2-4,FX-SCR_W/2,FX-SCR_W/2,f"{SCR_H:.1f}*")
# линия разреза A–A
for yy,lab in ((Y(H)-18,"A"),(Y(0)+18,"A")):
    line(FX,yy-3 if lab else yy,FX,yy+3,1.2)
title(FX,22,"Вид спереди")

# ================= РАЗРЕЗ A–A =================
SX = 290
add('<g id="sec">')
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
# блок экрана в разрезе (передняя стенка = справа)
def P(pts): return "M"+" L".join(f"{SX+x:.2f},{Y(z):.2f}" for x,z in pts)+" Z"
def PL(pts,w=0.6,col=INK): add('<path d="M'+" L".join(f"{SX+x:.2f},{Y(z):.2f}" for x,z in pts)+f'" fill="none" stroke="{col}" stroke-width="{w}"/>')
zb1, zb2 = J1[1]+16, J2[1]-16
B1, B2 = (r_out(zb1),zb1), (r_out(zb2),zb2)
prof = rounded([B1,J1,F1,F2,J2,B2],[0,R_BLEND_TOP,R_EDGE_TOP,R_EDGE_BOT,R_BLEND_BOT,0])
back = [(r_in(zb2+(zb1-zb2)*k/40), zb2+(zb1-zb2)*k/40) for k in range(41)]
add(f'<path d="{P(prof+back)}" fill="#fff" stroke="none"/>')
add(f'<path d="{P(prof+back)}" fill="url(#h)" stroke="none"/>')
PL(prof)
# оболочка блока: внутренняя поверхность = контур, смещённый внутрь на T
def offset(pl, d):
    out=[]
    for k in range(len(pl)):
        a_, b_ = pl[max(k-1,0)], pl[min(k+1,len(pl)-1)]
        dx, dz = b_[0]-a_[0], b_[1]-a_[1]; L=math.hypot(dx,dz)
        out.append((pl[k][0]+d*dz/L, pl[k][1]-d*dx/L))
    return out
inner_prof = offset(prof, T)
z_a, z_b = inner_prof[-1][1], inner_prof[0][1]
back_in = [(r_in(z_a+(z_b-z_a)*k/40)-0.4, z_a+(z_b-z_a)*k/40) for k in range(41)]
add(f'<path d="{P(inner_prof+back_in)}" fill="#fff" stroke="#fff" stroke-width="0.3"/>')
band = prof + inner_prof[::-1]
def inside(pt, poly):
    x,z = pt; c_=False
    for k in range(len(poly)):
        (x1,z1),(x2,z2) = poly[k], poly[k-1]
        if (z1>z) != (z2>z) and x < x1+(z-z1)*(x2-x1)/(z2-z1): c_ = not c_
    return c_
# гнездо под модуль: открыто внутрь корпуса
Li = LCD_H/2 + CLR
pocket = [face_pt(Li,FACE_T+8), face_pt(Li,FACE_T), face_pt(-Li,FACE_T), face_pt(-Li,FACE_T+8)]
add(f'<path d="{P(pocket)}" fill="#fff" stroke="#fff" stroke-width="0.3"/>')
def rib_depth(sv):   # где боковина гнезда выходит из стенки
    d = FACE_T
    while d < 20 and inside(face_pt(sv,d+0.05), band): d += 0.05
    return d
dt, db = rib_depth(Li), rib_depth(-Li)
PL([face_pt(Li,dt), face_pt(Li,FACE_T), face_pt(-Li,FACE_T), face_pt(-Li,db)])
# внутренний контур оболочки (кроме участка гнезда)
seg=[]; segs=[]
for pt in inner_prof:
    # sv — координата вдоль грани; пропускаем участок, вырезанный гнездом
    sv = -(pt[0]-XM)*math.sin(ta) + (pt[1]-zc)*math.cos(ta)
    if abs(sv) < Li - 0.01 and (XM - (pt[0]))*NX_ + (zc-pt[1])*NZ_ < FACE_T+8:
        if seg: segs.append(seg); seg=[]
    else: seg.append(pt)
if seg: segs.append(seg)
for sg in segs:
    if len(sg)>1: PL(sg)
# проём в рамке (кромки скруглены 0.5)
s0, s1 = VA_OFF-SCR_H/2, VA_OFF+SCR_H/2
add(f'<path d="{P([face_pt(s1,-0.3),face_pt(s0,-0.3),face_pt(s0,FACE_T+0.1),face_pt(s1,FACE_T+0.1)])}" fill="#fff" stroke="none"/>')
for sv in (s0,s1):
    PL([face_pt(sv,0),face_pt(sv,FACE_T)])
# модуль: стекло, плата, габарит со SMD
def layer(sa,sb,d0,d1,fill,dash=None):
    dd = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<path d="{P([face_pt(sb,d0),face_pt(sa,d0),face_pt(sa,d1),face_pt(sb,d1)])}" fill="{fill}" stroke="{INK}" stroke-width="0.35"{dd}/>')
layer(GLASS_OFF-GLASS_H/2,GLASS_OFF+GLASS_H/2,FACE_T,FACE_T+GLASS_T,"#7fd3ff")
layer(-LCD_H/2,LCD_H/2,FACE_T+GLASS_T,FACE_T+GLASS_T+PCB_T,"#3f8f5f")
layer(-LCD_H/2+4,LCD_H/2-4,FACE_T+GLASS_T+PCB_T,FACE_T+LCD_TOTAL,"none","1 0.8")
# угол наклона: вертикаль от нижней кромки грани
fx0, fz0 = F2
line(SX+fx0,Y(fz0),SX+fx0,Y(fz0+48),THIN,"2 1")
rr = 44
add(f'<path d="M{SX+fx0:.2f},{Y(fz0+rr):.2f} A{rr},{rr} 0 0 0 {SX+fx0-rr*math.sin(ta):.2f},{Y(fz0+rr*math.cos(ta)):.2f}" fill="none" stroke="{INK}" stroke-width="{THIN}"/>')
text(SX+fx0+1,Y(fz0+rr)-1.5,f"{TILT:.0f}°",3.6,anchor="start")
# вылет блока над корпусом
def out_dim(P_,val,dy):
    x2, z = P_; x1 = r_out(z)
    line(SX+x1,Y(z),SX+x1,Y(z)+dy,THIN); line(SX+x2,Y(z),SX+x2,Y(z)+dy,THIN)
    line(SX+x1-4,Y(z)+dy,SX+x2+4,Y(z)+dy,THIN); arrow(SX+x1,Y(z)+dy,0); arrow(SX+x2,Y(z)+dy,math.pi)
    text(SX+x2+5,Y(z)+dy+1.2,f"{val:.1f}",3.4,anchor="start")
out_dim(F2,OUT_BOT,7)
out_dim(F1,OUT_TOP,-6)
text(SX+face_pt(0)[0]-9,Y(zc)+14,"модуль TFT",3.2,anchor="end")
text(SX+face_pt(0)[0]-9,Y(zc)+18,f"стекло {GLASS_T} + плата {PCB_T}",3.0,anchor="end")
text(SX+face_pt(0)[0]-9,Y(zc)+22,f"габарит {LCD_TOTAL}",3.0,anchor="end")
# оси, дуга образующей
line(SX,Y(-8),SX,Y(H+8),THIN,"6 1.5 1 1.5")
text(SX,Y(H-25),"полость",4,col="#888")
text(SX,Y(H-30),f"Ø{2*r_in(zc):.0f} внутр.",3.4,col="#888")
# выноски
def leader(x1,y1,x2,y2,s,anchor="start"):
    line(x1,y1,x2,y2,THIN); add(f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r="0.6" fill="{INK}"/>')
    text(x2+(1 if anchor=="start" else -1),y2+1.2,s,3.4,anchor=anchor)
leader(SX-r_out(110)+1.2,Y(110),SX-r_out(110)-14,Y(125),"t = 2.5","end")
leader(SX+r_in(H-LEDGE_Z_TOP-1)-2,Y(H-LEDGE_Z_TOP-1.5),SX+Rm+22,Y(H+2),"полка под вкладыш")
leader(SX+rb-6,Y(BASE_Z+1.5),SX+Rm+22,Y(16),"донная крышка 3 мм")
leader(SX+r_in(BASE_Z-1.5)-2,Y(BASE_Z-1.5),SX+Rm+22,Y(8),"полка под крышку")
leader(SX+FOOT_PCD/2,Y(-1),SX+Rm+22,Y(-10),"ножки Ø8, +2 мм")
hdim(SX-Rt,SX+Rt,Y(H)-10,Y(H),Y(H),f"Ø{D_TOP:.0f}")
vdim(Y(H),Y(0),SX-Rm-10,SX-Rt,SX-D_BOT/2,"150")
text(SX-Rm+12,Y(zc)-14,f"R{ARC_R:.0f}",3.6)
hdim(SX-Rm,SX+Rm,Y(zc),Y(zc),Y(zc),f"Ø{D_MID:.0f}")
title(SX,22,"Разрез A–A")
add('</g>')
# ---- узел Б: блок экрана крупно ----
DK = 2.0; DW, DH = 150, 196                         # окно узла на листе
dcx, dcz = SX + face_pt(0)[0] - 14, Y(zc-7)           # центр зоны на разрезе (лист)
DX, DY = 120, 355                                   # центр узла на листе
add(f'<rect x="{dcx-DW/DK/2:.2f}" y="{dcz-DH/DK/2:.2f}" width="{DW/DK}" height="{DH/DK}" rx="3" fill="none" stroke="{INK}" stroke-width="0.3" stroke-dasharray="3 1.5"/>')
text(dcx-DW/DK/2-1.5,dcz-DH/DK/2+5,"Б",4.5,anchor="end",weight=700)
add(f'<clipPath id="cl"><rect x="{DX-DW/2}" y="{DY-DH/2}" width="{DW}" height="{DH}" rx="6"/></clipPath>')
add(f'<g clip-path="url(#cl)"><use href="#sec" transform="translate({DX} {DY}) scale({DK}) translate({-dcx:.2f} {-dcz:.2f})"/></g>')
add(f'<rect x="{DX-DW/2}" y="{DY-DH/2}" width="{DW}" height="{DH}" rx="6" fill="none" stroke="{INK}" stroke-width="0.5"/>')
text(DX,DY-DH/2-5,f"Узел Б ({DK:.0f}:1) — блок экрана в разрезе",5,weight=700)

# ================= ВИД СВЕРХУ =================
TX, TY = 525, 125
for r,w,dash in ((Rm,0.4,"3 1.5"),(Rt,0.7,None),(r_in(H),0.5,None),(r_in(H-LEDGE_Z_TOP)-LEDGE,0.4,"1.5 1")):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<circle cx="{TX}" cy="{TY}" r="{r:.2f}" fill="none" stroke="{INK}" stroke-width="{w}"{d}/>')
line(TX-Rm-6,TY,TX+Rm+6,TY,THIN,"6 1.5 1 1.5"); line(TX,TY-Rm-6,TX,TY+Rm+6,THIN,"6 1.5 1 1.5")
# блок экрана выступает спереди (низ листа = фасад), переходы скруглены
ymax = F2[0]; w2 = POD_W/2
yj = math.sqrt(Rm**2-w2**2)
def cpt(xx): return (xx, math.sqrt(Rm**2-xx**2))
pl = [cpt(w2+16),(w2,yj),(w2,ymax),(-w2,ymax),(-w2,yj),cpt(-w2-16)]
pl = rounded(pl,[0,R_BLEND_SIDE,R_EDGE_SIDE,R_EDGE_SIDE,R_BLEND_SIDE,0])
dd = " L".join(f"{TX+x:.2f},{TY+y:.2f}" for x,y in pl)
add(f'<path d="M{dd} Z" fill="#e2e5ea" stroke="none"/>')
add(f'<path d="M{dd}" fill="none" stroke="{INK}" stroke-width="0.6"/>')
text(TX,TY+ymax+6,"блок экрана",3.4)
hdim(TX-Rt,TX+Rt,TY-Rm-10,TY,TY,f"Ø{D_TOP:.0f}")
text(TX,TY+4,f"внутр. Ø{2*r_in(H):.1f}",3.4,col="#888")
title(TX,22,"Вид сверху")

# ================= ПРИМЕЧАНИЯ =================
NX, NY = 430, 245
notes = [
 "Примечания",
 f"1. Образующая — дуга R{ARC_R:.0f} через Ø{D_TOP:.0f} / Ø{D_MID:.0f} / Ø{D_BOT:.0f}.",
 f"2. Внутр. Ø: верх {2*r_in(H):.1f}, середина {2*r_in(zc):.1f}, низ {2*r_in(0):.1f}.",
 f"3. Блок экрана {POD_W:.1f}×{POD_H:.1f} (*по грани) по модулю {LCD_W:.0f}×{LCD_H:.0f} + зазор {CLR} + стенка {T}.",
 f"   Наклон {TILT:.0f}° вверх. Вылет: верх {OUT_TOP:.1f}, середина {OUT_MID:.1f}, низ {OUT_BOT:.1f} мм.",
 f"   Проём {SCR_W:.1f}×{SCR_H:.1f} = V.A {VA_W}×{VA_H} + 0.3; смещён на {VA_OFF:.1f} вверх.",
 f"   Углы — суперэллипс (как у iPhone). Переход в корпус: сверху R{R_BLEND_TOP:.0f}/R{R_EDGE_TOP:.0f},",
 f"   снизу пологий скат R{R_BLEND_BOT:.0f}/R{R_EDGE_BOT:.0f}, по бокам R{R_BLEND_SIDE:.0f}/R{R_EDGE_SIDE:.0f}.",
 "4. Полки, донная крышка и ножки — допущения (на эскизе",
 "   без размеров), уточнить. С ножками общая высота 152.",
]
for k,s in enumerate(notes):
    text(NX,NY+k*6,s,4.6 if k==0 else 3.7,anchor="start",weight=700 if k==0 else 500)

W_, H_ = 625, 465
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_*3}" height="{H_*3}" '
       f'font-family="Manrope, Arial, sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + "".join(S) + '</svg>')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pot-2d.svg")
open(out,"w").write(svg)
print("written", out, "| arc R =", round(ARC_R,2), "| inner top/mid/bot Ø:", round(2*r_in(H),2), round(2*r_in(zc),2), round(2*r_in(0),2))
