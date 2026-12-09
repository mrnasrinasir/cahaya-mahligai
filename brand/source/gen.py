"""Generate Cahaya Mahligai logo SVG. Coordinates follow the original logo.jpg pixel space (402x337)."""
import math, sys, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

P = json.load(open('/tmp/logo/params.json'))

RED = P['red']; WHITE = '#FFFFFF'; YEL = P['yellow']; INK = '#111111'; NAVY = P['navy']

class Font:
    def __init__(self, path):
        self.f = TTFont(path); self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap()
        self.upm = self.f['head'].unitsPerEm; self.cap = self.f['OS/2'].sCapHeight
    def adv(self, ch): return self.gs[self.cmap[ord(ch)]].width
    def glyph_path(self, ch, transform):
        pen = SVGPathPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(TransformPen(pen, transform))
        return pen.getCommands()

ARCH = Font('/tmp/logo/archivo.woff'); NUN = Font('/tmp/logo/nunito900.woff')

def bezier(pts):
    """Return function t->(point, tangent) for cubic/quadratic bezier, plus arc-length table."""
    n = len(pts) - 1
    def pt(t):
        x = y = 0
        for i, (px, py) in enumerate(pts):
            b = math.comb(n, i) * (1 - t) ** (n - i) * t ** i
            x += b * px; y += b * py
        return x, y
    N = 2000; table = [(0.0, 0.0)]; prev = pt(0); L = 0
    for k in range(1, N + 1):
        t = k / N; p = pt(t); L += math.dist(p, prev); prev = p; table.append((L, t))
    def at(s):  # arc length -> point, angle
        s = max(0, min(L, s))
        lo, hi = 0, N
        while hi - lo > 1:
            m = (lo + hi) // 2
            if table[m][0] < s: lo = m
            else: hi = m
        t = table[hi][1]
        p = pt(t); q = pt(min(1, t + 1e-4)); r = pt(max(0, t - 1e-4))
        return p, math.atan2(q[1] - r[1], q[0] - r[0])
    return at, L

def text_on_path(font, text, cap_px, path_pts, center_s=None, spacing=0.0, sx=1.0, start=None):
    """Place text so its vertical cap-centre sits on the path. Returns list of path d strings."""
    at, L = bezier(path_pts)
    scale = cap_px / font.cap
    advs = [font.adv(c) * scale * sx + (spacing if c != ' ' else 0) for c in text]
    total = sum(advs) - spacing
    s0 = (L / 2 - total / 2) if start is None else start
    if center_s is not None: s0 = center_s - total / 2
    out = []; s = s0
    for c, a in zip(text, advs):
        if c != ' ':
            gw = font.adv(c) * scale * sx
            (px, py), ang = at(s + gw / 2)
            ca, sa = math.cos(ang), math.sin(ang)
            # glyph space: x' = (gx*scale*sx - gw/2), y' = -(gy*scale) + cap_px/2  (flip y, centre on cap)
            a_ = scale * sx; d_ = -scale
            e0 = -gw / 2; f0 = cap_px / 2
            # rotate + translate
            T = (ca * a_, sa * a_, -sa * d_, ca * d_, px + ca * e0 - sa * f0, py + sa * e0 + ca * f0)
            out.append(font.glyph_path(c, T))
        s += a
    return ' '.join(out), (s0, s0 + total, L)

def rounded_poly(pts, r):
    d = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        v1 = (p0[0] - p1[0], p0[1] - p1[1]); l1 = math.hypot(*v1)
        v2 = (p2[0] - p1[0], p2[1] - p1[1]); l2 = math.hypot(*v2)
        a = (p1[0] + v1[0] / l1 * r, p1[1] + v1[1] / l1 * r)
        b = (p1[0] + v2[0] / l2 * r, p1[1] + v2[1] / l2 * r)
        d.append(f"{'M' if i == 0 else 'L'}{a[0]:.2f},{a[1]:.2f} Q{p1[0]:.2f},{p1[1]:.2f} {b[0]:.2f},{b[1]:.2f}")
    return ' '.join(d) + 'Z'

def star(cx, cy, R, rot):
    r = R * 0.382
    pts = []
    for k in range(10):
        ang = math.radians(rot - 90 + k * 36)
        rr = R if k % 2 == 0 else r
        pts.append(f"{cx + rr * math.cos(ang):.2f},{cy + rr * math.sin(ang):.2f}")
    return 'M' + ' L'.join(pts) + 'Z'

def offset_curve(pts, off, n=80, s0=0, s1=None):
    at, L = bezier(pts)
    if s1 is None: s1 = L
    res = []
    for k in range(n + 1):
        (x, y), a = at(s0 + (s1 - s0) * k / n)
        res.append((x - math.sin(a) * off, y + math.cos(a) * off))
    return res

def poly(points):
    return 'M' + ' L'.join(f"{x:.2f},{y:.2f}" for x, y in points)

def build(bg=None):
    D = P['diamond']
    T, R_, B, L_ = D['top'], D['right'], D['bottom'], D['left']
    diamond = rounded_poly([T, R_, B, L_], D['radius'])
    s1, s2 = P['split']
    # red half-plane polygon (big) on the right of the split line
    dx, dy = s2[0] - s1[0], s2[1] - s1[1]
    far = 2000
    p_a = (s1[0] - dx * far, s1[1] - dy * far); p_b = (s1[0] + dx * far, s1[1] + dy * far)
    nx, ny = dy, -dx  # normal pointing up-right
    redpoly = f"M{p_a[0]},{p_a[1]} L{p_b[0]},{p_b[1]} L{p_b[0]+nx*far},{p_b[1]+ny*far} L{p_a[0]+nx*far},{p_a[1]+ny*far}Z"
    rs1, rs2 = P['ribbon_split']
    rdx, rdy = rs2[0] - rs1[0], rs2[1] - rs1[1]
    q_a = (rs1[0] - rdx * far, rs1[1] - rdy * far); q_b = (rs1[0] + rdx * far, rs1[1] + rdy * far)
    rnx, rny = rdy, -rdx
    ribredpoly = f"M{q_a[0]},{q_a[1]} L{q_b[0]},{q_b[1]} L{q_b[0]+rnx*far},{q_b[1]+rny*far} L{q_a[0]+rnx*far},{q_a[1]+rny*far}Z"

    C = P['crescent']
    cres = (f"M0,0")
    o, i = C['outer'], C['inner']
    # crescent = outer circle minus inner circle via evenodd mask -> use mask
    stars = ' '.join(star(x, y, P['star_r'], rot) for x, y, rot in P['stars'])

    # ribbon
    rc = P['ribbon_center']; h = P['ribbon_half']
    bs0, bs1 = P['band_range']
    top = offset_curve(rc, -h, s0=bs0, s1=bs1); bot = offset_curve(rc, h, s0=bs0, s1=bs1)
    band = poly(top + bot[::-1]) + 'Z'
    # region above the band bottom (to hide the diamond's lower corner)
    bot_full = offset_curve(rc, h)
    above = poly([(bot_full[0][0], -500)] + bot_full + [(bot_full[-1][0], -500)]) + 'Z'
    tails = []
    at, Lc = bezier(rc)
    for end, tp in (('L', P['tail_left']), ('R', P['tail_right'])):
        s = bs0 if end == 'L' else bs1
        (cx, cy), a = at(s)
        nx, ny = -math.sin(a), math.cos(a)
        sign = -1 if end == 'L' else 1
        th = a + math.radians(tp['turn'] * sign)
        d = (sign * math.cos(th), sign * math.sin(th))
        lift = tp['lift']; Lt = tp['len']; nd = tp['notch']
        Pl = (cx + nx * h * tp['low'], cy + ny * h * tp['low'])
        Ph = (cx - nx * (h + lift), cy - ny * (h + lift))
        Et = (cx - nx * h, cy - ny * h)
        A = (Ph[0] + d[0] * Lt, Ph[1] + d[1] * Lt); Bp = (Pl[0] + d[0] * Lt, Pl[1] + d[1] * Lt)
        M = ((A[0] + Bp[0]) / 2 - d[0] * nd, (A[1] + Bp[1]) / 2 - d[1] * nd)
        k = 30
        dpath = poly([(Ph[0] - d[0] * k, Ph[1] - d[1] * k), A, M, Bp, (Pl[0] - d[0] * k, Pl[1] - d[1] * k)]) + 'Z'
        fd = tp['fold']
        shade = poly([Et, Pl, (Ph[0] + d[0] * fd, Ph[1] + d[1] * fd)]) + 'Z'
        tails.append({'d': dpath, 'fill': tp['fill'], 'shade': shade, 'shade_fill': tp['shade_fill']})

    t1, _ = text_on_path(ARCH, 'KUMPULAN', P['k1']['cap'], P['k1']['path'], spacing=P['k1']['sp'], sx=P['k1'].get('sx', 1))
    t2, _ = text_on_path(ARCH, 'KOMPANG', P['k2']['cap'], P['k2']['path'], spacing=P['k2']['sp'], sx=P['k2'].get('sx', 1))
    t3, info3 = text_on_path(ARCH, 'CAHAYA MAHLIGAI', P['cm']['cap'], P['cm'].get('path', rc), center_s=P['cm'].get('center'), spacing=P['cm']['sp'], sx=P['cm'].get('sx', 1))
    t4, _ = text_on_path(NUN, 'Belia Kudrat Singapura', P['bk']['cap'], P['bk']['path'], spacing=P['bk']['sp'], sx=P['bk'].get('sx', 1))

    vb = P['viewbox']
    sw = P['stroke']
    o_ = []
    o_.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" width="{vb[2]*P["out_scale"]:.0f}" height="{vb[3]*P["out_scale"]:.0f}">')
    o_.append('<title>Kumpulan Kompang Cahaya Mahligai</title>')
    o_.append('<defs>')
    o_.append(f'<clipPath id="dia"><path d="{diamond}"/></clipPath>')
    o_.append(f'<clipPath id="above"><path d="{above}"/></clipPath>')
    o_.append(f'<clipPath id="band"><path d="{band}"/></clipPath>')
    o_.append(f'<clipPath id="redside"><path d="{redpoly}"/></clipPath>')
    o_.append(f'<mask id="cres"><rect x="-100" y="-100" width="700" height="600" fill="#000"/>'
              f'<circle cx="{o[0]}" cy="{o[1]}" r="{o[2]}" fill="#fff"/><circle cx="{i[0]}" cy="{i[1]}" r="{i[2]}" fill="#000"/></mask>')
    o_.append('</defs>')
    if bg:
        o_.append(f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{bg}"/>')
    ol = P['outline']
    # back tails
    for tail in tails:
        o_.append(f'<path d="{tail["d"]}" fill="{tail["fill"]}" stroke="{NAVY}" stroke-width="{ol}" stroke-linejoin="round"/>')
        if tail.get('shade'):
            o_.append(f'<path d="{tail["shade"]}" fill="{tail["shade_fill"]}"/>')
    # diamond
    o_.append(f'<g clip-path="url(#above)">')
    o_.append(f'<path d="{diamond}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{ol}"/>')
    o_.append(f'<g clip-path="url(#dia)"><path d="{redpoly}" fill="{RED}"/></g>')
    o_.append(f'<path d="{diamond}" fill="none" stroke="{NAVY}" stroke-width="{ol}"/>')
    o_.append('</g>')
    o_.append(f'<rect x="0" y="0" width="400" height="300" fill="{WHITE}" mask="url(#cres)"/>')
    o_.append(f'<path d="{stars}" fill="{WHITE}"/>')
    txt = f'stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke"'
    o_.append(f'<path d="{t1}" fill="{YEL}" {txt}/>')
    o_.append(f'<path d="{t2}" fill="{YEL}" {txt}/>')
    bksw = P['bk']['stroke']
    o_.append(f'<path d="{t4}" fill="{YEL}" stroke="{INK}" stroke-width="{bksw}" stroke-linejoin="round" paint-order="stroke"/>')
    if P['bk'].get('red_on_red'):
        o_.append(f'<g clip-path="url(#redside)"><path d="{t4}" fill="{P["bk"]["red_fill"]}"/></g>')
    # front band
    o_.append(f'<path d="{band}" fill="{WHITE}"/>')
    o_.append(f'<g clip-path="url(#band)"><path d="{ribredpoly}" fill="{RED}"/></g>')
    o_.append(f'<path d="{band}" fill="none" stroke="{NAVY}" stroke-width="{ol}" stroke-linejoin="round"/>')
    o_.append(f'<path d="{t3}" fill="{YEL}" {txt}/>')
    o_.append('</svg>')
    return '\n'.join(o_), info3

if __name__ == '__main__':
    svg, info = build(bg=sys.argv[2] if len(sys.argv) > 2 else None)
    import re
    svg = re.sub(r'-?\d+\.\d+', lambda m: ('%.2f' % float(m.group())).rstrip('0').rstrip('.'), svg)
    open(sys.argv[1], 'w').write(svg)
    print('cm text span', info)
