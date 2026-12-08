"""3D-модель умного горшка -> pot/site/model.json (+ parts.json с описанием деталей).

Корпус строится через поле расстояний (SDF): тело вращения по тем же профилям, что и на
чертеже, плюс блок экрана, плавно слитый с корпусом (smooth union), затем marching cubes.
Остальные детали — точная CSG (manifold3d).
Запуск: python3 pot/build_3d.py   (зависимости: numpy scipy scikit-image manifold3d trimesh fast-simplification)
"""
import math, os, json, time
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import trimesh
from manifold3d import Manifold, CrossSection, Mesh
from params import *
from svgkit import rounded_closed

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
os.makedirs(OUT, exist_ok=True)
STEP = float(os.environ.get("POT_STEP", 0.45))      # шаг сетки SDF, мм
BLEND_K = 16.0                                       # «радиус» плавного слияния блока экрана с корпусом

# ---------------- 2D SDF полигонов (r, z) ----------------
def poly_sdf_grid(poly, r0, r1, z0, z1, h):
    rs = np.arange(r0, r1+h, h, dtype=np.float64); zs = np.arange(z0, z1+h, h, dtype=np.float64)
    R, Z = np.meshgrid(rs, zs, indexing="ij")
    d = np.full(R.shape, np.inf); inside = np.zeros(R.shape, bool)
    P = np.asarray(poly, dtype=np.float64); n = len(P)
    for i in range(n):
        ax, az = P[i]; bx, bz = P[(i+1) % n]
        ex, ez = bx-ax, bz-az; L2 = ex*ex+ez*ez or 1e-12
        t = np.clip(((R-ax)*ex + (Z-az)*ez)/L2, 0, 1)
        dx, dz = R-ax-t*ex, Z-az-t*ez
        d = np.minimum(d, dx*dx+dz*dz)
        cond = (az > Z) != (bz > Z)
        xint = ax + (Z-az)*(bx-ax)/np.where(bz-az == 0, 1e-12, bz-az)
        inside ^= cond & (R < xint)
    s = np.sqrt(d); s[inside] *= -1
    return s.astype(np.float32), (r0, z0, h)

def sample2d(grid, meta, r, z):
    r0, z0, h = meta
    return map_coordinates(grid, [(r-r0)/h, (z-z0)/h], order=1, mode="nearest")

def outer_poly():
    zz = [8 + (H-16)*k/120 for k in range(121)]
    pts = [(-3, -2), (-3, 0), (r_out(0), 0)] + [(r_out(z), z) for z in zz] + [(r_out(H), H), (-3, H)]
    rad = [0]*len(pts); rad[2] = BOT_R; rad[-2] = RIM_R
    return rounded_closed(pts, rad)

def cavity_poly():
    z_rim = H - RIM_ZH
    def solve(f, a, b):
        for _ in range(60):
            m = (a+b)/2; a, b = (m, b) if f(a)*f(m) > 0 else (a, m)
        return (a+b)/2
    zt = solve(lambda z: (r_in(z)-r_open) - (z_rim-z), z_rim-30, z_rim)
    z_l = Z_LID_TOP + LEDGE_H
    zb = solve(lambda z: (r_in(z)-r_ledge) - (z-z_l), z_l, z_l+30)
    inner = [(r_in(z), z) for z in [zb + (zt-zb)*k/80 for k in range(81)]]
    pts = ([(-3, -3), (rb_in, -3), (rb_in, Z_LID_TOP), (r_ledge, Z_LID_TOP), (r_ledge, z_l)] + inner +
           [(r_open, z_rim), (r_open, H-SEAT_D), (r_seat, H-SEAT_D), (r_seat, H+3), (-3, H+3)])
    rad = [0]*len(pts)
    k = 5 + len(inner)
    rad[3] = 0.5; rad[4] = 1.0; rad[k] = 2.0; rad[k+1] = 1.0; rad[k+2] = 0.8
    return rounded_closed(pts, rad)

# ---------------- примитивы SDF ----------------
def smin(a, b, k):
    h = np.clip(k - np.abs(a-b), 0, None) / k
    return np.minimum(a, b) - h*h*k*0.25
def sd_round_rect(px, py, hx, hy, r):
    qx = np.abs(px) - hx + r; qy = np.abs(py) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def sd_slab_rounded(d2, a, a_lo, a_hi, re):
    """профиль d2 (в плоскости), вытянутый по оси a на [a_lo, a_hi], кромки скруглены re"""
    da = np.abs(a - (a_lo+a_hi)/2) - (a_hi-a_lo)/2 + re
    d2r = d2 + re
    return np.hypot(np.maximum(d2r, 0), np.maximum(da, 0)) + np.minimum(np.maximum(d2r, da), 0) - re
def sd_box(px, py, pz, cx, cy, cz, hx, hy, hz):
    qx = np.abs(px-cx)-hx; qy = np.abs(py-cy)-hy; qz = np.abs(pz-cz)-hz
    return (np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)
            + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0))

ct, st = math.cos(ta), math.sin(ta)
POD_DEPTH = 24.0
POD_CORNER = 8.0
def pod_local(x, y, z):
    u = -y                                   # к фронту
    a = (u - XM)*ct + (z - zc)*st            # по нормали грани (+ наружу)
    b = -(u - XM)*st + (z - zc)*ct           # вдоль грани (+ вверх)
    return a, b, x

def body_sdf(x, y, z, O2, Cv2):
    r = np.hypot(x, y)
    O = sample2d(*O2, r, z); Cv = sample2d(*Cv2, r, z)
    a, b, c = pod_local(x, y, z)
    pod = sd_slab_rounded(sd_round_rect(c, b, POD_W/2, POD_H/2, POD_CORNER), a, -POD_DEPTH, 0.0, R_EDGE_TOP)
    outer = smin(O, pod, BLEND_K)
    gate = pod - BLEND_K*1.3
    cav = np.minimum(Cv, np.maximum(outer + T, gate))
    sol = np.maximum(outer, -cav)
    # гнездо модуля (за лицевой рамкой) и проём экрана
    pocket = np.maximum(sd_round_rect(c, b, LCD_W/2+CLR, LCD_H/2+CLR, 0.8), np.maximum(-FACE_T - a, a + POD_DEPTH + 10))
    sol = np.maximum(sol, -pocket)
    opening = np.maximum(sd_round_rect(c, b - VA_OFF, SCR_W/2, SCR_H/2, SCR_SQ*0.7), np.maximum(-FACE_T - 1.0 - a, a - 10.0))
    sol = np.maximum(sol, -opening)
    # кабель-канал в ободе сзади
    sol = np.maximum(sol, -sd_box(x, y, z, 0, (r_open-2+CHAN_R)/2, H-12, 6.0, (CHAN_R-r_open+2)/2, 14.0))
    # ложемент платы зарядки на задней стенке: пол 2.5 мм + бортики по краям платы
    yc0, yc1 = CHG_Y1 - 20.0, CHG_FRONT + 6.0
    cradle = sd_box(x, y, z, 0, (yc0+yc1)/2, CHG_ZB-1.25, CHG_W/2+2.6, (yc1-yc0)/2, 1.25)
    for sg in (-1, 1):
        cradle = np.minimum(cradle, sd_box(x, y, z, sg*(CHG_W/2+1.45), (yc0+yc1)/2, CHG_ZB+1.25, 1.15, (yc1-yc0)/2, 1.25))
    zf = CHG_ZB - 2.5                       # косынка 45° под полом — печать без поддержек
    wedge = np.maximum(np.abs(x) - (CHG_W/2+2.6), ((zf - z) - (y - yc0))/math.sqrt(2))
    cradle = np.minimum(cradle, np.maximum(wedge, z - zf))
    sol = np.minimum(sol, np.maximum(cradle, outer))
    # окно Type-C сзади + выборка изнутри под гнездо (стенка перед гнездом USB_SKIN)
    hole = np.maximum(sd_round_rect(x, z - CHG_ZC, USB_HOLE[0]/2, USB_HOLE[1]/2, USB_HOLE[1]/2), CHG_FRONT - 4 - y)
    rec = np.maximum(sd_round_rect(x, z - CHG_ZC, USB_REC[0]/2, USB_REC[1]/2, 1.0), np.maximum(CHG_Y1 - 8 - y, y - CHG_FRONT))
    sol = np.maximum(sol, -np.minimum(hole, rec))
    # бобышки под винты крышки + отверстия Ø2.5
    for ang in BOSS_ANG:
        bx, by = BOSS_PCD/2*math.cos(math.radians(ang)), BOSS_PCD/2*math.sin(math.radians(ang))
        rr = np.hypot(x-bx, y-by)
        boss = np.maximum(rr - BOSS_D/2, np.abs(z - (Z_LID_TOP + BOSS_H/2)) - BOSS_H/2)
        sol = np.minimum(sol, boss)
        hole = np.maximum(rr - 1.25, np.abs(z - (Z_LID_TOP + BOSS_H/2 - 1.5)) - BOSS_H/2 - 0.1)
        sol = np.maximum(sol, -hole)
    return sol

def build_body():
    t0 = time.time()
    O2 = poly_sdf_grid(outer_poly(), -4, 90, -4, H+4, 0.12)
    Cv2 = poly_sdf_grid(cavity_poly(), -4, 90, -4, H+4, 0.12)
    print(f"  2D SDF: {time.time()-t0:.1f}s")
    pad = 2.0
    ymin = -(face_pt(-HW)[0] + 6)
    xs = np.arange(-Rm-pad, Rm+pad, STEP, dtype=np.float32)
    ys = np.arange(ymin-pad, Rm+pad, STEP, dtype=np.float32)
    zs = np.arange(-pad, H+pad, STEP, dtype=np.float32)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    X, Yg = np.meshgrid(xs, ys, indexing="ij")
    for k, zv in enumerate(zs):
        vol[:, :, k] = body_sdf(X, Yg, np.full_like(X, zv), O2, Cv2)
    print(f"  объём {vol.shape}: {time.time()-t0:.1f}s")
    v, f, _, _ = marching_cubes(vol, 0.0, spacing=(STEP, STEP, STEP))
    v += np.array([xs[0], ys[0], zs[0]])
    print(f"  marching cubes: {len(f)} треуг., {time.time()-t0:.1f}s")
    # через manifold: склеивает вершины и упрощает, сохраняя замкнутость (годится для печати)
    man = Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    man = man.simplify(0.02)
    assert man.status().name == "NoError" and man.volume() > 0, man.status()
    print(f"  упрощение: {man.num_tri()} треуг., объём {man.volume()/1000:.0f} см³, {time.time()-t0:.1f}s")
    return man

# ---------------- CSG-детали ----------------
SEG = 128
def to_tm(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=True)
def revolve(poly):
    area = sum(x0*z1 - x1*z0 for (x0, z0), (x1, z1) in zip(poly, poly[1:]+poly[:1]))
    if area < 0: poly = poly[::-1]
    return Manifold.revolve(CrossSection([poly]), circular_segments=SEG)
def cyl(r, h, x=0, y=0, z=0, seg=48):
    return Manifold.cylinder(h, r, r, seg).translate([x, y, z])
def box(cx, cy, cz, w, d, h):
    return Manifold.cube([w, d, h], center=True).translate([cx, cy, cz])

def build_liner():
    zl = H - LINER_DEPTH
    ldx = (LINER_TOP_R-LINER_BOT_R)/(LINER_DEPTH-LINER_FL_T)
    rib = LINER_BOT_R - LINER_T + ldx*LINER_BOT_T
    poly = rounded_closed([(LINER_TOP_R-LINER_T, H), (LINER_FL_R, H), (LINER_FL_R, H-LINER_FL_T), (LINER_TOP_R, H-LINER_FL_T),
                           (LINER_BOT_R, zl), (0, zl), (0, zl+LINER_BOT_T), (rib, zl+LINER_BOT_T)],
                          [0.6, 0.6, 0.6, 0.6, 6, 0, 0, 4])
    liner = revolve(poly) - box(0, CHAN_R-6, H, 12, 16, 6.0)       # паз сзади под провод и трубку
    SOIL = H - 15
    def lx(z): return LINER_BOT_R-LINER_T+ldx*(z-zl)
    soil = revolve(rounded_closed([(0, zl+LINER_BOT_T), (lx(zl+LINER_BOT_T)-0.3, zl+LINER_BOT_T), (lx(SOIL)-0.3, SOIL), (0, SOIL)],
                                  [0, 4, 0, 0]))
    return liner, soil, SOIL

def build_lid():
    lid = cyl(r_lid, LID_T, z=LID_REC, seg=SEG)
    for ang in BOSS_ANG:
        bx, by = BOSS_PCD/2*math.cos(math.radians(ang)), BOSS_PCD/2*math.sin(math.radians(ang))
        lid -= cyl(1.7, LID_T+2, bx, by, LID_REC-1)
        lid -= Manifold.cylinder(1.8, 3.2, 1.7, 32).translate([bx, by, LID_REC-0.01])   # зенковка
    for sx_, sy_ in STANDOFFS:
        lid += cyl(STANDOFF_D/2, STANDOFF_H, sx_, sy_, Z_LID_TOP) - cyl(1.25, STANDOFF_H, sx_, sy_, Z_LID_TOP+3)
    # ложементы помпы: 2 седла под корпус Ø24 + прорези в крышке под стяжку
    _, pcx, pcy, _ = next((l, cx_, cy_, r) for k, l, cx_, cy_, r in LAYOUT if k == "pump")
    for sx in PUMP_SADDLES:
        x = pcx + sx
        lid += box(x, pcy, Z_LID_TOP+4, 4, 22, 8) - Manifold.cylinder(10, 12.3, 12.3, 64).rotate([0, 90, 0]).translate([x-5, pcy, Z_LID_TOP+12])
        for sg in (-1, 1):
            lid -= box(x, pcy + sg*14.5, LID_REC+LID_T/2, 4.5, 2.2, LID_T+2)
    feet = None
    for ang in FOOT_ANG:
        fx, fy = FOOT_PCD/2*math.cos(math.radians(ang)), FOOT_PCD/2*math.sin(math.radians(ang))
        f = Manifold.cylinder(FOOT_H, FOOT_D/2-1, FOOT_D/2, 32).translate([fx, fy, LID_REC-FOOT_H])
        feet = f if feet is None else feet + f
    plate = cyl(PLATE_R, PLATE_T, z=Z_L2-PLATE_T, seg=SEG)
    for sx_, sy_ in STANDOFFS:
        plate -= cyl(1.6, PLATE_T+2, sx_, sy_, Z_L2-PLATE_T-1)
    for (hx, hy), hd in PLATE_HOLES:
        plate -= cyl(hd/2, PLATE_T+2, hx, hy, Z_L2-PLATE_T-1)
    return lid, feet, plate

def pump_dummy():
    """макет помпы JT80SL в натуральную величину — пока нет настоящей; выход полый Ø4 под трубку"""
    m = Manifold.cylinder(45, 12, 12, 96).rotate([0, 90, 0]).translate([-17, 0, 12])
    m += Manifold.cylinder(11, 4, 4, 48).rotate([0, -90, 0]).translate([-17, 0, 12])
    m += cyl(3.9, 33-12, 20, 0, 12, seg=48)
    m -= cyl(2.0, 12, 20, 0, 33-11)                        # канал выхода
    m -= Manifold.cylinder(12, 2.0, 2.0, 32).rotate([0, -90, 0]).translate([-17, 0, 12])   # вход
    m -= box(0, 0, -5+0.6, 200, 200, 10)                     # срез 0.6 мм снизу — плоское основание для стола
    return m

def export_print(body, liner, lid, plate):
    """STL для печати: мм, Z вверх, деталь стоит на столе (z = 0) в рекомендуемой ориентации"""
    out = os.path.join(os.path.dirname(OUT), "print"); os.makedirs(out, exist_ok=True)
    def save(man, name):
        bb = man.bounding_box(); man = man.translate([0, 0, -bb[2]])
        tm = to_tm(man); assert tm.is_watertight and tm.is_volume, name
        tm.export(os.path.join(out, name + ".stl"))
        x0, y0, z0, x1, y1, z1 = man.bounding_box()
        print(f"  {name}.stl: {x1-x0:.1f}×{y1-y0:.1f}×{z1-z0:.1f} мм, {man.volume()/1000:.1f} см³, {man.num_tri()} треуг.")
    save(body, "1_korpus")                 # стоя, дном на столе
    save(liner, "2_vkladysh")              # стоя, дном на столе
    save(lid, "3_kryshka")                 # наружной стороной на столе, стойки вверх
    save(plate, "4_polka")
    save(pump_dummy(), "5_maket_pompy")

def build_electronics():
    parts = {}
    for k, lvl, cx_, cy_, rot in LAYOUT:
        name, w, d, h, _ = PARTS[k]
        if rot: w, d = d, w
        z0 = Z_L1 if lvl == 1 else Z_L2
        if k == "pump":
            body = Manifold.cylinder(45, 12, 12, 48).rotate([0, 90, 0]).translate([cx_-17, cy_, z0+12])
            body += Manifold.cylinder(11, 4, 4, 24).rotate([0, -90, 0]).translate([cx_-17, cy_, z0+12])   # вход
            body += cyl(3.9, 33-24+12, PUMP_OUTLET[0], PUMP_OUTLET[1], z0+12, seg=24)
            parts[k] = body
        elif k == "bat":
            # покупной держатель 18650: основание, торцы с контактами во всю высоту, низкие боковины
            holder = box(cx_, cy_, z0+0.6, w, d, 1.2)
            for sg in (-1, 1):
                holder += box(cx_+sg*(w/2-1.5), cy_, z0+h/2, 3, d, h)                 # торец
                holder += box(cx_, cy_+sg*(d/2-0.6), z0+4, w-6, 1.2, 8)               # боковина
                holder += box(cx_+sg*(w/2-3.5), cy_, z0+1.5+9.25, 1, 8, 8)            # пружина/контакт
            cell = Manifold.cylinder(65, 9.25, 9.25, 48).rotate([0, 90, 0]).translate([cx_-32.5, cy_, z0+1.5+9.25])
            parts[k] = holder + cell
        elif k in ("jlcd", "jsoil", "jchg"):
            parts[k] = box(cx_, cy_, z0+h/2, w, d, h) - box(cx_, cy_-0.6, z0+h/2+1.2, w-1.6, d-2.2, h)
        else:
            pcb_t = 1.6
            m = box(cx_, cy_, z0+pcb_t/2, w, d, pcb_t)
            if k == "esp":
                m += box(cx_, cy_+2, z0+pcb_t+0.4, 12, 12, 0.8) + box(cx_, cy_-d/2+3.5, z0+pcb_t+1.6, 9, 7.5, 3.2)
            elif k == "drv":
                m += box(cx_, cy_, z0+pcb_t+0.8, 6, 5, 1.6) + box(cx_+w/2-3, cy_, z0+pcb_t+3, 4, 14, 6)
            elif k == "boost":
                m += box(cx_-6, cy_, z0+pcb_t+6, 12, 12, 12) + box(cx_+8, cy_, z0+pcb_t+3.5, 8, 8, 7) \
                     + box(cx_+15, cy_+4, z0+pcb_t+5, 9.5, 4.5, 10)
            elif k == "soil":
                m += box(cx_, cy_, z0+pcb_t+3, 9.5, 9.5, 6) + box(cx_-w/2+3, cy_, z0+pcb_t+4, 2.5, 10, 8)
            elif k == "dht":
                m += box(cx_-4, cy_, z0+pcb_t+4.25, 15.5, 12, 8.5)
            parts[k] = m
    # TP4056 на ложементе задней стенки, длинной стороной вдоль y, гнездо Type-C в окне
    _, L, Wc, _, _ = PARTS["chg"]
    parts["chg"] = (box(0, CHG_CY, CHG_ZB+0.8, Wc, L, 1.6)
                    + box(0, CHG_FRONT-3.75, CHG_ZC, 8.94, 7.5, 3.26)        # гнездо, торец в CHG_FRONT
                    + box(0, CHG_CY-4, CHG_ZB+1.6+0.6, 5, 5, 1.2)            # TP4056
                    + box(-5, CHG_CY+2, CHG_ZB+1.6+0.6, 3, 3, 1.2)           # DW01
                    + box(0, CHG_Y1-27, CHG_ZB+1.6+0.9, 9, 2.5, 1.8))        # контакты B+ B− OUT+ OUT−
    return parts

def build_display():
    """модуль TFT в гнезде блока экрана: стекло + плата, в системе координат грани"""
    N = np.array([0, -ct, st]); S = np.array([0, st, ct]); Xv = np.array([1, 0, 0])
    Fc = np.array([0, -XM, zc])
    def place(man, c, b, a):
        M = np.column_stack([Xv, S, N, Fc + c*Xv + b*S + a*N])
        return man.transform(M.tolist())
    glass = place(Manifold.cube([GLASS_W, GLASS_H, GLASS_T], center=True), 0, GLASS_OFF, -(FACE_T+GLASS_T/2))
    va = place(Manifold.cube([VA_W, VA_H, 0.2], center=True), 0, VA_OFF, -(FACE_T+0.05))
    pcb = place(Manifold.cube([LCD_W, LCD_H, PCB_T], center=True), 0, 0, -(FACE_T+GLASS_T+PCB_T/2))
    hdr = place(Manifold.cube([20.3, 2.5, 8.5], center=True), 0, LCD_H/2-3.0, -(FACE_T+GLASS_T+PCB_T+4.25))
    return glass, va, pcb + hdr

def tube_path(pts, r):
    m = None
    for p, q in zip(pts[:-1], pts[1:]):
        p, q = np.array(p, float), np.array(q, float); v = q - p; L = np.linalg.norm(v)
        seg = Manifold.cylinder(L, r, r, 16)
        zax = np.array([0, 0, 1.0]); vn = v / L
        axis = np.cross(zax, vn); s = np.linalg.norm(axis); c_ = float(np.dot(zax, vn))
        if s < 1e-9: R = np.eye(3) if c_ > 0 else np.diag([1, -1, -1])
        else:
            k = axis / s; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
            R = np.eye(3) + s*Kx + (1-c_)*Kx@Kx
        seg = seg.transform(np.column_stack([R, p]).tolist()) + Manifold.sphere(r, 16).translate(q.tolist())
        m = seg if m is None else m + seg
    return m

def parts_meta(SOIL):
    """описание деталей для сайта: id, группа, название, строки с размерами"""
    zl = H - LINER_DEPTH
    E = lambda k: PARTS[k]
    lvl = {k: l for k, l, *_ in LAYOUT}
    m = [
     ("body", "Корпус", "Корпус", [f"Ø{D_TOP:.0f} / Ø{D_MID:.0f} / Ø{D_BOT:.0f}, высота {H:.0f}, стенка {T}",
        f"Образующая — дуга R{ARC_R:.0f}; кромки верх/низ R{RIM_R:.0f}",
        f"Обод: сквозное Ø{2*r_open:.0f}, посадка вкладыша Ø{2*r_seat:.0f}×{SEAT_D}; кабель-канал 12×5 сзади",
        f"Блок экрана {POD_W:.1f}×{POD_H:.1f}, наклон {TILT:.0f}°, проём {SCR_W:.1f}×{SCR_H:.1f}",
        f"4 бобышки Ø{BOSS_D:.0f} под М3 на Ø{BOSS_PCD:.0f}",
        f"Сзади окно Type-C {USB_HOLE[0]}×{USB_HOLE[1]}, стенка перед гнездом {USB_SKIN}; ложемент платы зарядки на высоте {CHG_ZB:.0f}"]),
     ("liner", "Вкладыш", "Вкладыш (горшок с грунтом)", [f"Фланец Ø{2*LINER_FL_R:.1f}×{LINER_FL_T}, корпус Ø{2*LINER_TOP_R:.0f}→Ø{2*LINER_BOT_R:.0f}",
        f"Глубина {LINER_DEPTH:.0f}, стенка {LINER_T}, дно {LINER_BOT_T}, без дренажа", "Сзади паз 12×3 под провод зонда и трубку полива"]),
     ("soil", "Вкладыш", "Грунт", [f"Уровень на {H-SOIL:.0f} мм ниже обода", f"≈{math.pi*((LINER_TOP_R+LINER_BOT_R)/2-LINER_T)**2*(SOIL-zl)/1e6:.2f} л"]),
     ("probe", "Полив и датчики", "Зонд HW-080", [f"{SOIL_PROBE[0]:.0f}×{SOIL_PROBE[1]:.0f}×{SOIL_PROBE[2]}, в грунте", "Провод — через кабель-канал на разъём 2P"]),
     ("tube", "Полив и датчики", "Трубка полива", ["Ø4 внутр. / Ø7.8 по выходу помпы", "Помпа → по задней стенке → паз → в грунт"]),
     ("cable_soil", "Полив и датчики", "Провод зонда", ["К разъёму JST-XH 2P на полке"]),
     ("lcd_glass", "Экран", "Стекло TFT", [f"{GLASS_W}×{GLASS_H}×{GLASS_T}"]),
     ("lcd_va", "Экран", "Видимая область", [f"{VA_W}×{VA_H}, 170×320 пикс."]),
     ("lcd_pcb", "Экран", "Плата TFT ST7789 1.9″", [f"{LCD_W:.0f}×{LCD_H:.0f}×{PCB_T}, полная толщина {LCD_TOTAL}", "8 выводов: GND VCC SCL SDA RES DC CS BLK"]),
     ("cable_lcd", "Экран", "Шлейф экрана", ["К разъёму JST-XH 8P на полке"]),
     ("cable_chg", "Электроника", "Провод зарядки", ["4 провода: B+ B− к 18650, OUT+ OUT− к XL6009", "К разъёму JST-XH 4P на полке — крышка снимается"]),
     ("lid", "Крышка", "Донная крышка со стойками", [f"Ø{2*r_lid:.1f}×{LID_T:.0f}, утоплена на {LID_REC:.0f}", f"4×{SCREW} в бобышки корпуса",
        f"4 стойки Ø{STANDOFF_D:.0f}×{STANDOFF_H:.0f} под полку", "2 седла под помпу Ø24 + прорези под стяжку"]),
     ("feet", "Крышка", "Ножки", [f"4× Ø{FOOT_D:.0f}×{FOOT_H:.0f} на Ø{FOOT_PCD:.0f}"]),
     ("plate", "Крышка", "Полка (уровень 2)", [f"Ø{2*PLATE_R:.0f}×{PLATE_T:.0f} на высоте {Z_L2-PLATE_T:.0f}", "Отверстия: выход помпы Ø12, жгут Ø10"]),
    ]
    out = [dict(id=i, group=g, name=n, info=inf) for i, g, n, inf in m]
    for k in ["esp", "drv", "boost", "chg", "soil", "dht", "pump", "bat", "jlcd", "jsoil", "jchg"]:
        name, w, d, h, src = E(k)
        where = (f"Уровень {lvl[k]} ({'на крышке' if lvl[k]==1 else 'на полке'})" if k in lvl
                 else f"На ложементе задней стенки корпуса, гнездо Type-C в окне {USB_HOLE[0]}×{USB_HOLE[1]}")
        out.append(dict(id="e_"+k, group="Электроника", name=name, info=[f"{w:g}×{d:g}×{h:g} мм", where, src]
                        + (["Покупной держатель, не печатается; к крышке на двусторонний скотч"] if k == "bat" else [])))
    return out

def main():
    t0 = time.time()
    print("корпус (SDF)…")
    body = build_body()
    meshes = {"body": to_tm(body)}
    liner, soil, SOIL = build_liner()
    lid, feet, plate = build_lid()
    glass, va, lcd_pcb = build_display()
    elec = build_electronics()
    probe = box(0, 18, SOIL-48+30, SOIL_PROBE[0], SOIL_PROBE[2], SOIL_PROBE[1]) + box(0, 18, SOIL+10, 16, 5, 6)
    zt = H - RIM_ZH
    tube = tube_path([(PUMP_OUTLET[0], PUMP_OUTLET[1], Z_L1+33), (PUMP_OUTLET[0], PUMP_OUTLET[1], 48), (0, 50, 66),
                      (0, CHAN_R-3, zt-14), (0, CHAN_R-3, H-3), (0, LINER_TOP_R-4, H+2), (0, 36, SOIL+4)], 2.0)
    cable_soil = tube_path([(0, 18, SOIL+13), (0, 30, H+3), (-2.5, CHAN_R-1.5, H-1), (-2.5, CHAN_R-1.5, zt-14),
                            (-20, 58, 60), (-30, 24, Z_L2+7)], 0.9)
    # жгут к экрану: от разъёма 8P к хвосту модуля
    hdr_end = np.array([0, -XM, zc]) + (LCD_H/2-3.0)*np.array([0, st, ct]) - (FACE_T+GLASS_T+PCB_T+8.5)*np.array([0, -ct, st])
    cable_lcd = tube_path([(-8, -16, Z_L2+7), (-8, -30, 60), (0, -48, 95), tuple(hdr_end)], 1.2)
    cable_chg = tube_path([(24, 30, Z_L2+7), (24, 34, Z_L2+14), (6, CHG_Y1-27, CHG_ZB+3.5), (0, CHG_Y1-27, CHG_ZB+3)], 1.1)
    for k, v in [("cable_chg", cable_chg), ("liner", liner), ("soil", soil), ("lid", lid), ("feet", feet), ("plate", plate),
                 ("lcd_glass", glass), ("lcd_va", va), ("lcd_pcb", lcd_pcb), ("probe", probe),
                 ("tube", tube), ("cable_soil", cable_soil), ("cable_lcd", cable_lcd)]:
        meshes[k] = to_tm(v)
    for k, v in elec.items():
        meshes["e_"+k] = to_tm(v)

    COL = {"body": "#f1efe9", "liner": "#c97a52", "soil": "#5b3d2a", "lid": "#d7dade", "feet": "#3a3c40",
           "plate": "#e9e1cf", "lcd_glass": "#1d2430", "lcd_va": "#59c2ff", "lcd_pcb": "#2f7d4f", "probe": "#c8a24a",
           "tube": "#4aa3ff", "cable_soil": "#d0453a", "cable_lcd": "#7a4bd1", "cable_chg": "#e08a1e"}
    scene = trimesh.Scene()
    for k, m in meshes.items():
        col = COL.get(k) or COLORS.get(k[2:], "#888888")
        if len(col) == 4: col = "#" + "".join(ch*2 for ch in col[1:])
        rgba = [int(col[i:i+2], 16) for i in (1, 3, 5)] + [255]
        rough = 0.35 if k in ("lcd_glass",) else (0.9 if k == "soil" else 0.6)
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=k, baseColorFactor=rgba, metallicFactor=0.0, roughnessFactor=rough, doubleSided=True))
        scene.add_geometry(m, node_name=k, geom_name=k)
    # GLB в Y-up (как принято в three.js): z -> y, y -> -z
    scene.apply_transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]], float))
    # glTF с встроенными буферами: это JSON, его можно отдавать как model.json
    gl = scene.export(file_type="gltf", embed_buffers=True)
    glb = next(iter(gl.values()))
    open(os.path.join(OUT, "model.json"), "wb").write(glb)
    stats = {k: {"tris": int(len(m.faces)), "bbox": [[round(float(a), 1) for a in m.bounds[0]], [round(float(a), 1) for a in m.bounds[1]]]}
             for k, m in meshes.items()}
    json.dump(stats, open(os.path.join(OUT, "stats.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(parts_meta(SOIL), open(os.path.join(OUT, "parts.json"), "w"), ensure_ascii=False, indent=1)
    print("STL для печати…")
    export_print(body, liner, lid, plate)
    print(f"готово за {time.time()-t0:.0f}s: model.json {len(glb)/1e6:.1f} МБ, "
          f"корпус watertight={meshes['body'].is_watertight}")

if __name__ == "__main__":
    main()
