"""Мини-набор для чертежей в SVG (единицы листа = мм)."""
import math

S = []
INK, THIN = "#1b1c1f", 0.25
def add(s): S.append(s)

def line(x1,y1,x2,y2,w=0.5,dash=None,col=INK):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{w}"{d}/>')
def text(x,y,s,size=4.2,anchor="middle",rot=0,weight=500,col=INK):
    tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ''
    add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{col}"{tr}>{s}</text>')
def arrow(x,y,ang):
    L,W = 2.6,0.9
    bx,by = x-L*math.cos(ang), y-L*math.sin(ang)
    px,py = -math.sin(ang)*W, math.cos(ang)*W
    add(f'<path d="M{x:.2f},{y:.2f} L{bx+px:.2f},{by+py:.2f} L{bx-px:.2f},{by-py:.2f}Z" fill="{INK}"/>')
def hdim(x1,x2,y,yref1,yref2,label,size=4.2):
    line(x1,yref1,x1,y+(1.5 if y>yref1 else -1.5),THIN); line(x2,yref2,x2,y+(1.5 if y>yref2 else -1.5),THIN)
    line(x1,y,x2,y,THIN); arrow(x1,y,math.pi); arrow(x2,y,0)
    text((x1+x2)/2,y-1.4,label,size)
def vdim(y1,y2,x,xref1,xref2,label,size=4.2):
    line(xref1,y1,x+(1.5 if x>xref1 else -1.5),y1,THIN); line(xref2,y2,x+(1.5 if x>xref2 else -1.5),y2,THIN)
    line(x,y1,x,y2,THIN); arrow(x,y1,-math.pi/2); arrow(x,y2,math.pi/2)
    text(x-1.4,(y1+y2)/2,label,size,rot=-90)
def rrect(cx,cy,w,h,r,fill="none",stroke=INK,sw=0.5,dash=None,op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o = f' fill-opacity="{op}"' if op != 1 else ''
    add(f'<rect x="{cx-w/2:.2f}" y="{cy-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>')
def circle(cx,cy,r,fill="none",stroke=INK,sw=0.5,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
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
def path(pts, closed=True, fill="none", stroke=INK, sw=0.5, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    add('<path d="M'+" L".join(f"{x:.2f},{y:.2f}" for x,y in pts)+(" Z" if closed else "")+
        f'" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{extra}/>')
def title(x,y,s,size=6): text(x,y,s,size=size,weight=700)
def leader(x1,y1,x2,y2,s,anchor="start",size=3.4):
    line(x1,y1,x2,y2,THIN); add(f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r="0.6" fill="{INK}"/>')
    text(x2+(1 if anchor=="start" else -1),y2+1.2,s,size,anchor=anchor)

HATCH = ('<defs>'
 '<pattern id="h" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
 '<line x1="0" y1="0" x2="0" y2="1.6" stroke="#1b1c1f" stroke-width="0.35"/></pattern>'
 '<pattern id="h2" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
 '<line x1="0" y1="0" x2="0" y2="2.2" stroke="#3d6b3a" stroke-width="0.35"/></pattern>'
 '</defs>')

# ---- скругления ломаных ----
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
    """открытая ломаная; radii[i] — радиус в вершине i (0 — без скругления)"""
    out = [pts[0]]
    for i in range(1,len(pts)-1):
        out += fillet(pts[i-1],pts[i],pts[i+1],radii[i]) if radii[i] else [pts[i]]
    return out + [pts[-1]]
def rounded_closed(pts, radii):
    n = len(pts); out = []
    for i in range(n):
        out += fillet(pts[i-1],pts[i],pts[(i+1)%n],radii[i]) if radii[i] else [pts[i]]
    return out

def save(fname, W, H, scale=3):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" '
           f'width="{W*scale}" height="{H*scale}" font-family="Manrope, Arial, sans-serif">'
           f'<rect width="100%" height="100%" fill="#fff"/>' + HATCH + "".join(S) + '</svg>')
    open(fname, "w").write(svg)
