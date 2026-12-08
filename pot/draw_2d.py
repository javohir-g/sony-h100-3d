"""Лист 1 — корпус умного горшка: вид спереди, разрез A–A, вид сверху, узел Б.
Запуск: python3 pot/draw_2d.py  ->  pot/pot-2d.svg
Параметры корпуса, вкладыша, крышки и электроники — в params.py.
"""
import math, os
from params import *
from svgkit import *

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

# ================= ВИД СПЕРЕДИ =================
FX, GY = 100, 200
Y = lambda z: GY - z
sil = [(0,0),(r_out(0),0)] + [(r_out(z),z) for z in [8+(H-16)*k/80 for k in range(81)]] + [(r_out(H),H),(-r_out(H),H)] \
      + [(-r_out(z),z) for z in [H-8-(H-16)*k/80 for k in range(81)]] + [(-r_out(0),0)]
rad = [0]*len(sil); rad[1] = BOT_R; rad[83] = RIM_R; rad[84] = RIM_R; rad[-1] = BOT_R
sil = rounded_closed(sil, rad)
path([(FX+x, Y(z)) for x,z in sil], fill="#f4f5f7", sw=0.7)
line(FX-r_out(0)+3, Y(LID_REC), FX+r_out(0)-3, Y(LID_REC), THIN, "2 1")           # шов крышки (скрытый)
for s in (-1,1):                                                                    # ножки
    rrect(FX+s*FOOT_PCD/2, Y(LID_REC-FOOT_H/2), FOOT_D, FOOT_H, 1, fill="#cfd3d9", sw=0.4)
line(FX,Y(-8),FX,Y(H+8),THIN,"6 1.5 1 1.5")
line(FX-r_out(zc)-6,Y(zc),FX+r_out(zc)+6,Y(zc),THIN,"6 1.5 1 1.5")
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
hdim(FX-Rt,FX+Rt,Y(H)-10,Y(H),Y(H),f"Ø{D_TOP:.0f}")
hdim(FX-Rb,FX+Rb,Y(0)+13,Y(0),Y(0),f"Ø{D_BOT:.0f}")
vdim(Y(H),Y(0),FX-Rm-12,FX-Rt,FX-Rb,f"{H:.0f}")
vdim(Y(zc),Y(0),FX-Rm-5,FX-Rm,FX-Rb,f"{zc:.0f}")
hdim(FX-POD_W/2,FX+POD_W/2,Y(z_top)-4,Y(z_top),Y(z_top),f"{POD_W:.1f}")
vdim(Y(z_top),Y(2*zc-z_top),FX+Rm+8,FX+POD_W/2,FX+POD_W/2,f"{POD_H:.1f}*")
hdim(FX-SCR_W/2,FX+SCR_W/2,Y(zc-POD_H*c/2)+9,Y(zc+VA_OFF*c-SCR_H*c/2),Y(zc+VA_OFF*c-SCR_H*c/2),f"{SCR_W:.1f}")
vdim(Y(zc+VA_OFF*c+SCR_H*c/2),Y(zc+VA_OFF*c-SCR_H*c/2),FX-POD_W/2-4,FX-SCR_W/2,FX-SCR_W/2,f"{SCR_H:.1f}*")
text(FX+r_out(H)-1,Y(H)+9,f"R{RIM_R:.0f}",3.6,anchor="end")
text(FX+r_out(0)-1,Y(0)-6,f"R{BOT_R:.0f}",3.6,anchor="end")
for yy in (Y(H)-18, Y(0)+20):
    line(FX,yy-3,FX,yy+3,1.2)
title(FX,22,"Вид спереди")

# ================= РАЗРЕЗ A–A (справа — фронт/экран, слева — тыл) =================
SX = 290
add('<g id="sec">')
def P(pts): return [(SX+x, Y(z)) for x,z in pts]
for sgn, chan in ((1, False), (-1, True)):
    path([(SX+sgn*x, Y(z)) for x,z in wall_section(chan)], fill="url(#h)", sw=0.6)

# --- блок экрана ---
zb1, zb2 = J1[1]+12, J2[1]-10
B1, B2 = (r_out(zb1),zb1), (r_out(zb2),zb2)
prof = rounded([B1,J1,F1,F2,J2,B2],[0,R_BLEND_TOP,R_EDGE_TOP,R_EDGE_BOT,R_BLEND_BOT,0])
back = [(r_in(zb2+(zb1-zb2)*k/40), zb2+(zb1-zb2)*k/40) for k in range(41)]
path(P(prof+back), fill="#fff", stroke="none"); path(P(prof+back), fill="url(#h)", stroke="none")
path(P(prof), closed=False, sw=0.6)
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
path(P(inner_prof+back_in), fill="#fff", stroke="#fff", sw=0.3)
band = prof + inner_prof[::-1]
def inside(pt, poly):
    x,z = pt; c_=False
    for k in range(len(poly)):
        (x1,z1),(x2,z2) = poly[k], poly[k-1]
        if (z1>z) != (z2>z) and x < x1+(z-z1)*(x2-x1)/(z2-z1): c_ = not c_
    return c_
Li = LCD_H/2 + CLR
path(P([face_pt(Li,FACE_T+8), face_pt(Li,FACE_T), face_pt(-Li,FACE_T), face_pt(-Li,FACE_T+8)]), fill="#fff", stroke="#fff", sw=0.3)
def rib_depth(sv):
    d = FACE_T
    while d < 20 and inside(face_pt(sv,d+0.05), band): d += 0.05
    return d
path(P([face_pt(Li,rib_depth(Li)), face_pt(Li,FACE_T), face_pt(-Li,FACE_T), face_pt(-Li,rib_depth(-Li))]), closed=False, sw=0.6)
seg=[]; segs=[]
for pt in inner_prof:
    sv = -(pt[0]-XM)*math.sin(ta) + (pt[1]-zc)*math.cos(ta)
    if abs(sv) < Li - 0.01 and (XM - pt[0])*NX_ + (zc-pt[1])*NZ_ < FACE_T+8:
        if seg: segs.append(seg); seg=[]
    else: seg.append(pt)
if seg: segs.append(seg)
for sg in segs:
    if len(sg)>1: path(P(sg), closed=False, sw=0.6)
s0, s1 = VA_OFF-SCR_H/2, VA_OFF+SCR_H/2
path(P([face_pt(s1,-0.3),face_pt(s0,-0.3),face_pt(s0,FACE_T+0.1),face_pt(s1,FACE_T+0.1)]), fill="#fff", stroke="none")
for sv in (s0,s1): path(P([face_pt(sv,0),face_pt(sv,FACE_T)]), closed=False, sw=0.6)
def layer(sa,sb,d0,d1,fill,dash=None):
    path(P([face_pt(sb,d0),face_pt(sa,d0),face_pt(sa,d1),face_pt(sb,d1)]), fill=fill, sw=0.35, dash=dash)
layer(GLASS_OFF-GLASS_H/2,GLASS_OFF+GLASS_H/2,FACE_T,FACE_T+GLASS_T,"#7fd3ff")
layer(-LCD_H/2,LCD_H/2,FACE_T+GLASS_T,FACE_T+GLASS_T+PCB_T,"#3f8f5f")
layer(-LCD_H/2+4,LCD_H/2-4,FACE_T+GLASS_T+PCB_T,FACE_T+LCD_TOTAL,"none","1 0.8")
fx0, fz0 = F2
line(SX+fx0,Y(fz0),SX+fx0,Y(fz0+48),THIN,"2 1")
rr = 44
add(f'<path d="M{SX+fx0:.2f},{Y(fz0+rr):.2f} A{rr},{rr} 0 0 0 {SX+fx0-rr*math.sin(ta):.2f},{Y(fz0+rr*math.cos(ta)):.2f}" fill="none" stroke="{INK}" stroke-width="{THIN}"/>')
text(SX+fx0+1,Y(fz0+rr)-1.5,f"{TILT:.0f}°",3.6,anchor="start")
def out_dim(P_,val,dy):
    x2, z = P_; x1 = r_out(z)
    line(SX+x1,Y(z),SX+x1,Y(z)+dy,THIN); line(SX+x2,Y(z),SX+x2,Y(z)+dy,THIN)
    line(SX+x1-4,Y(z)+dy,SX+x2+4,Y(z)+dy,THIN); arrow(SX+x1,Y(z)+dy,0); arrow(SX+x2,Y(z)+dy,math.pi)
    text(SX+x2+5,Y(z)+dy+1.2,f"{val:.1f}",3.4,anchor="start")
out_dim(F2,OUT_BOT,7); out_dim(F1,OUT_TOP,-6)

# --- донная крышка, бобышки (скрытые, 45°), ножки ---
path(P([(-r_lid,LID_REC),(r_lid,LID_REC),(r_lid,Z_LID_TOP),(-r_lid,Z_LID_TOP)]), fill="#c9ced6", sw=0.5)
bx = BOSS_PCD/2*math.cos(math.radians(45))
for s in (-1,1):
    rrect(SX+s*bx, Y(Z_LID_TOP+BOSS_H/2), BOSS_D, BOSS_H, 0.5, stroke=INK, sw=0.35, dash="1.5 1")
    line(SX+s*bx, Y(LID_REC-0.5), SX+s*bx, Y(Z_LID_TOP+9), 0.35, "1 0.8")
    path(P([(-FOOT_D/2+s*FOOT_PCD/2, LID_REC),(FOOT_D/2+s*FOOT_PCD/2, LID_REC),
            (FOOT_D/2+s*FOOT_PCD/2-1, LID_REC-FOOT_H),(-FOOT_D/2+s*FOOT_PCD/2+1, LID_REC-FOOT_H)]), fill="#9aa0a8", sw=0.4)

# --- электроника (проекция на плоскость разреза: x = −y плана) ---
for sx_, sy_ in STANDOFFS:
    rrect(SX-sy_, Y(Z_L1+STANDOFF_H/2), STANDOFF_D, STANDOFF_H, 0.5, fill="#e7e2d6", sw=0.3)
path(P([(-PLATE_R,Z_L2-PLATE_T),(PLATE_R,Z_L2-PLATE_T),(PLATE_R,Z_L2),(-PLATE_R,Z_L2)]), fill="#e7e2d6", sw=0.4)
for k, lvl, cx_, cy_, rot in LAYOUT:
    x0,y0,x1,y1 = footprint(k, cx_, cy_, rot)
    hgt = PARTS[k][3]; z0 = Z_L1 if lvl == 1 else Z_L2
    if k == "pump":
        rrect(SX-cy_, Y(z0+12), 56, 24, 8, fill=COLORS[k], sw=0.3, op=0.45)
        rrect(SX-PUMP_OUTLET[1], Y(z0+28.5), 7.8, 9, 0.5, fill=COLORS[k], sw=0.3, op=0.6)
    else:
        rrect(SX-(y0+y1)/2, Y(z0+hgt/2), y1-y0, hgt, 0.6, fill=COLORS[k], sw=0.3, op=0.45)

# --- вкладыш с грунтом ---
zl = H - LINER_DEPTH
lo = [(-LINER_FL_R+0.0,H),(LINER_FL_R,H),(LINER_FL_R,H-LINER_FL_T),(LINER_TOP_R,H-LINER_FL_T),(LINER_BOT_R,zl),
      (-LINER_BOT_R,zl),(-LINER_TOP_R,H-LINER_FL_T-3.0),(-LINER_TOP_R,H-LINER_FL_T-3.0)]
# сзади (слева) во фланце и стенке — паз под провод и трубку: фланца нет, стенка ниже на 3 мм
lo = [(-LINER_TOP_R,H-3.0),(-LINER_TOP_R+LINER_T,H-3.0),(LINER_TOP_R-LINER_T,H),(LINER_FL_R,H),(LINER_FL_R,H-LINER_FL_T),
      (LINER_TOP_R,H-LINER_FL_T),(LINER_BOT_R,zl),(-LINER_BOT_R,zl)]
ldx = (LINER_TOP_R-LINER_BOT_R)/(LINER_DEPTH-LINER_FL_T)
li = [(-LINER_TOP_R+LINER_T,H-3.0),(LINER_TOP_R-LINER_T,H),
      (LINER_BOT_R-LINER_T+ldx*LINER_BOT_T,zl+LINER_BOT_T),(-(LINER_BOT_R-LINER_T+ldx*LINER_BOT_T),zl+LINER_BOT_T)]
outer_l = rounded_closed([(-LINER_TOP_R,H-3.0),(LINER_TOP_R,H),(LINER_FL_R,H),(LINER_FL_R,H-LINER_FL_T),
                          (LINER_TOP_R,H-LINER_FL_T),(LINER_BOT_R,zl),(-LINER_BOT_R,zl)],[0.6,0,0.6,0.6,0.6,6,6])
inner_l = rounded_closed(li,[0,0,4,4])
d = "M"+" L".join(f"{SX+x:.2f},{Y(z):.2f}" for x,z in outer_l)+" Z M"+" L".join(f"{SX+x:.2f},{Y(z):.2f}" for x,z in inner_l)+" Z"
SOIL = H - 15
soil = [(x,z) for x,z in inner_l if z <= SOIL]
def lx(z): return LINER_BOT_R-LINER_T+ldx*(z-zl)
soil = rounded_closed([(-lx(SOIL),SOIL),(lx(SOIL),SOIL),(lx(zl+LINER_BOT_T),zl+LINER_BOT_T),(-lx(zl+LINER_BOT_T),zl+LINER_BOT_T)],[0,0,4,4])
path(P(soil), fill="#d9c3a5", stroke="none")
add(f'<path d="{d}" fill="url(#h2)" fill-rule="evenodd" stroke="#3d6b3a" stroke-width="0.5"/>')
text(SX+12, Y(zl+28), "грунт", 4, col="#8a6a44")
# зонд HW-080 в грунте, провод через паз сзади
pw, pl_, _ = SOIL_PROBE
rrect(SX-18, Y(SOIL-pl_/2+12), pw, pl_, 1, fill="#c8a24a", sw=0.4, op=0.85)
cab = [(-18,SOIL+12),(-30,H+2),(-LINER_TOP_R+1,H+2),(-CHAN_R+1.5,H-4),(-CHAN_R+1.5,H-RIM_ZH-2),(-58,80),(-50,50),(-24,Z_L2+7)]
path(P(cab), closed=False, stroke="#c0392b", sw=0.5, dash="2 1")
# трубка полива: выход помпы → назад по стенке → через паз → в грунт
tube = [(-PUMP_OUTLET[1],Z_L1+33),(-PUMP_OUTLET[1],48),(-55,62),(-CHAN_R+3,H-RIM_ZH-2),(-CHAN_R+3,H-3),(-LINER_TOP_R+4,H+1.5),(-36,SOIL+4)]
path(P(tube), closed=False, stroke="#2e86de", sw=0.9)

line(SX,Y(-8),SX,Y(H+8),THIN,"6 1.5 1 1.5")
add('</g>')
# --- выноски ---
L_ = SX-Rm-12
leader(SX-r_out(110)+1.2,Y(110),L_,Y(118),"t = 2.5","end")
leader(SX-CHAN_R+0.5,Y(H-5),L_,Y(H+6),"кабель-канал 12×5 (тыл)","end")
leader(SX-40,Y(SOIL+5),L_,Y(H-14),"трубка полива","end")
leader(SX-18,Y(SOIL-30),L_,Y(H-40),"зонд HW-080","end")
leader(SX-LINER_BOT_R+3,Y(zl+1),L_,Y(zl-6),"вкладыш, стенка 2","end")
R_ = SX+Rm+22
leader(SX+r_seat-1,Y(H-1),R_,Y(H+6),f"посадка вкладыша Ø{2*r_seat:.0f}×{SEAT_D}")
leader(SX+r_out(H)-1.5,Y(H-1.5),R_,Y(H-2),f"кромка R{RIM_R:.0f}")
leader(SX+bx,Y(Z_LID_TOP+BOSS_H-2),R_,Y(26),f"бобышка Ø{BOSS_D:.0f}, М3 (45°)")
leader(SX+30,Y(Z_L2+4),R_,Y(40),"уровень 2 (см. лист 2)")
leader(SX+40,Y(Z_L1+6),R_,Y(18),"уровень 1 (см. лист 2)")
leader(SX+r_lid-4,Y(Z_LID_TOP-1),R_,Y(10),f"крышка {LID_T:.0f} мм, 4×{SCREW}")
leader(SX+r_out(0)-1.5,Y(1.5),R_,Y(2),f"кромка R{BOT_R:.0f}")
leader(SX+FOOT_PCD/2,Y(LID_REC-FOOT_H+0.5),R_,Y(-6),f"ножки Ø{FOOT_D:.0f}×{FOOT_H:.0f}")
hdim(SX-Rt,SX+Rt,Y(H)-12,Y(H),Y(H),f"Ø{D_TOP:.0f}")
vdim(Y(H),Y(0),SX-Rm-6,SX-Rt,SX-Rb,f"{H:.0f}")
hdim(SX-Rm,SX+Rm,Y(zc),Y(zc),Y(zc),f"Ø{D_MID:.0f}")
vdim(Y(H),Y(zl),SX+LINER_TOP_R-8,SX+LINER_TOP_R,SX+LINER_BOT_R,f"{LINER_DEPTH:.0f}",3.4)
title(SX,22,"Разрез A–A")

# ---- узел Б: блок экрана крупно ----
DK = 2.0; DW, DH = 150, 196
dcx, dcz = SX + face_pt(0)[0] - 14, Y(zc-7)
DX, DY = 120, 355
add(f'<rect x="{dcx-DW/DK/2:.2f}" y="{dcz-DH/DK/2:.2f}" width="{DW/DK}" height="{DH/DK}" rx="3" fill="none" stroke="{INK}" stroke-width="0.3" stroke-dasharray="3 1.5"/>')
text(dcx+DW/DK/2+1.5,dcz-DH/DK/2+5,"Б",4.5,anchor="start",weight=700)
add(f'<clipPath id="cl"><rect x="{DX-DW/2}" y="{DY-DH/2}" width="{DW}" height="{DH}" rx="6"/></clipPath>')
add(f'<g clip-path="url(#cl)"><use href="#sec" xlink:href="#sec" transform="translate({DX} {DY}) scale({DK}) translate({-dcx:.2f} {-dcz:.2f})"/></g>')
add(f'<rect x="{DX-DW/2}" y="{DY-DH/2}" width="{DW}" height="{DH}" rx="6" fill="none" stroke="{INK}" stroke-width="0.5"/>')
text(DX,DY-DH/2-5,f"Узел Б ({DK:.0f}:1) — блок экрана в разрезе",5,weight=700)

# ================= ВИД СВЕРХУ (низ листа — фронт) =================
TX, TY = 525, 125
circle(TX,TY,Rm,sw=0.4,dash="3 1.5")
ymax = F2[0]; w2 = POD_W/2; yj = math.sqrt(Rm**2-w2**2)
def cpt(xx): return (xx, math.sqrt(Rm**2-xx**2))
pl = rounded([cpt(w2+16),(w2,yj),(w2,ymax),(-w2,ymax),(-w2,yj),cpt(-w2-16)],[0,R_BLEND_SIDE,R_EDGE_SIDE,R_EDGE_SIDE,R_BLEND_SIDE,0])
path([(TX+x,TY+y) for x,y in pl], fill="#e2e5ea", stroke="none")
path([(TX+x,TY+y) for x,y in pl], closed=False, sw=0.6)
circle(TX,TY,Rt,sw=0.7); circle(TX,TY,Rt-RIM_R,sw=0.3,dash="1.5 1")
circle(TX,TY,LINER_FL_R,fill="#dfe8d8",sw=0.5)
circle(TX,TY,LINER_TOP_R-LINER_T,fill="#d9c3a5",sw=0.5)
# кабель-канал сзади (верх листа) и паз USB-C справа (скрыт, снизу)
path([(TX-6,TY-r_open+1),(TX-6,TY-CHAN_R),(TX+6,TY-CHAN_R),(TX+6,TY-r_open+1)], fill="#fff", sw=0.5)
uy = -(-3.5)   # TP4056 по y = −3.5 плана → на листе +3.5 (ближе к фронту)
path([(TX+r_ledge,TY+uy-USB_W/2),(TX+Rb,TY+uy-USB_W/2),(TX+Rb,TY+uy+USB_W/2),(TX+r_ledge,TY+uy+USB_W/2)], sw=0.4, dash="1.5 1")
for a in BOSS_ANG:
    circle(TX+BOSS_PCD/2*math.cos(math.radians(a)), TY-BOSS_PCD/2*math.sin(math.radians(a)), BOSS_D/2, sw=0.3, dash="1.5 1")
line(TX-Rm-6,TY,TX+Rm+6,TY,THIN,"6 1.5 1 1.5"); line(TX,TY-Rm-6,TX,TY+Rm+6,THIN,"6 1.5 1 1.5")
text(TX,TY+ymax+6,"блок экрана (фронт)",3.4)
text(TX,TY-Rt-3,"кабель-канал (тыл)",3.2)
text(TX+Rb+2,TY+uy+1,"USB-C",3.2,anchor="start")
text(TX,TY+4,"грунт",3.6,col="#8a6a44")
hdim(TX-Rt,TX+Rt,TY-Rm-10,TY,TY,f"Ø{D_TOP:.0f}")
hdim(TX-r_open,TX+r_open,TY-r_open+12,TY,TY,f"Ø{2*r_open:.0f} сквозное",3.4)
title(TX,22,"Вид сверху")

# ================= ПРИМЕЧАНИЯ =================
NX, NY = 430, 232
notes = [
 "Примечания",
 f"1. Образующая — дуга R{ARC_R:.0f} через Ø{D_TOP:.0f} / Ø{D_MID:.0f} / Ø{D_BOT:.0f}; стенка {T}.",
 f"2. Кромки верх/низ R{RIM_R:.0f}. Обод: сквозное Ø{2*r_open:.0f}, посадка вкладыша Ø{2*r_seat:.0f}×{SEAT_D}.",
 f"3. Вкладыш (отдельная деталь): фланец Ø{2*LINER_FL_R:.1f}×{LINER_FL_T}, Ø{2*LINER_TOP_R:.0f}→Ø{2*LINER_BOT_R:.0f},",
 f"   глубина {LINER_DEPTH:.0f}, без дренажа. Сзади паз {LINER_NOTCH[0]:.0f}×3 под провод зонда и трубку.",
 f"4. Крышка Ø{2*r_lid:.1f}×{LID_T:.0f}, утоплена на {LID_REC:.0f}; 4×{SCREW} в бобышки Ø{BOSS_D:.0f} на Ø{BOSS_PCD:.0f}, 45°.",
 f"   Вся электроника, кроме экрана и зонда, — на крышке (2 яруса), см. лист 2.",
 f"5. Экран и зонд HW-080 — на разъёмах JST-XH (8P и 2P) на уровне 2.",
 f"6. Блок экрана {POD_W:.1f}×{POD_H:.1f}, наклон {TILT:.0f}°, вылет {OUT_TOP:.1f}/{OUT_MID:.1f}/{OUT_BOT:.1f}; проём {SCR_W:.1f}×{SCR_H:.1f}.",
 f"7. С ножками общая высота {H+FOOT_H-LID_REC:.0f} мм.",
]
for k,s in enumerate(notes):
    text(NX,NY+k*6,s,4.6 if k==0 else 3.6,anchor="start",weight=700 if k==0 else 500)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pot-2d.svg")
save(out, 625, 465)
print("written", out)
