"""Shared premium motion layers for 9:16 videos (1080x1920): night-sky scenes, grain, vignette, safe zones.

Safe zone (TikTok/Reels/Shorts UI): keep text inside x 96..930 and y 200..1430.
"""
import cairocffi as cairo, math, random
from render import hexc, font, wrap

W, H = 1080, 1920
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 96, 930, 200, 1430

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def ease_io(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def make_grain(seed=1, n=4, alpha=0.06):
    rnd = random.Random(seed); out = []
    for k in range(n):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2); c = cairo.Context(s)
        for _ in range(26000):
            x, y = rnd.uniform(0, W / 2), rnd.uniform(0, H / 2); v = rnd.random()
            c.rectangle(x, y, 1, 1); c.set_source_rgba(v, v, v, alpha); c.fill()
        out.append(s)
    return out

def make_vignette(strength=0.55):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.78)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, strength)
    c.set_source(g); c.paint(); return s

def overlay(c, t, grain, vignette, fps=30):
    c.set_source_surface(vignette, 0, 0); c.paint()
    g = grain[int(t * fps / 2) % len(grain)]
    c.save(); c.scale(2, 2); c.set_source_surface(g, 0, 0); c.paint(); c.restore()

class NightScene:
    """SunSeek / Prisfejl.dk night sky with sun. scene = 'coast' | 'city'."""
    def __init__(self, seed=7, scene="coast", horizon=1500, sun_r=220):
        rnd = random.Random(seed)
        self.stars = [(rnd.uniform(0, W), rnd.uniform(0, horizon - 180), rnd.uniform(0.8, 2.6), rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.8)) for _ in range(210)]
        self.scene, self.hy, self.R = scene, horizon, sun_r
        # city skyline silhouette (deterministic)
        self.sky = []
        x = -20
        while x < W + 40:
            w = rnd.uniform(38, 92); h = rnd.uniform(60, 260) * (1.25 if abs(x - W / 2) < 260 else 1.0)
            self.sky.append((x, w, h, rnd.random() < 0.18)); x += w + rnd.uniform(-6, 4)
        self.windows = [(rnd.uniform(0, W), rnd.uniform(0, 1), rnd.uniform(0, 6.28)) for _ in range(90)]

    def draw(self, c, t, rise_t=2.2):
        hy, R = self.hy, self.R
        zoom = 1.0 + 0.035 * ease_io(t / 10.0)                      # slow camera push
        c.save(); c.translate(W / 2, H * 0.55); c.scale(zoom, zoom); c.translate(-W / 2, -H * 0.55)
        g = cairo.LinearGradient(0, 0, 0, hy)
        g.add_color_stop_rgb(0, *hexc("#050B1F")[:3]); g.add_color_stop_rgb(0.62, *hexc("#0F1D49")[:3]); g.add_color_stop_rgb(1, *hexc("#2A2D63")[:3])
        c.rectangle(-60, -60, W + 120, hy + 60); c.set_source(g); c.fill()
        for (x, y, r, ph, sp) in self.stars:
            a = 0.25 + 0.45 * (0.5 + 0.5 * math.sin(ph + t * sp))
            c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, a); c.fill()
        rise = ease(t / rise_t); cy = hy + 150 * (1 - rise)
        pulse = 1 + 0.03 * math.sin(t * 1.3)
        glow = cairo.RadialGradient(W / 2, cy, R * 0.5, W / 2, cy, R * 3.6 * pulse)
        glow.add_color_stop_rgba(0, *hexc("#FFB347")[:3], 0.42 * rise); glow.add_color_stop_rgba(0.45, *hexc("#FF8A3D")[:3], 0.12 * rise)
        glow.add_color_stop_rgba(1, *hexc("#FF8A3D")[:3], 0); c.set_source(glow); c.rectangle(-60, -60, W + 120, hy + 60); c.fill()
        c.save(); c.rectangle(-60, -60, W + 120, hy + 60); c.clip()
        sg = cairo.LinearGradient(0, cy - R, 0, cy + R * 0.2)
        sg.add_color_stop_rgb(0, *hexc("#FFE08A")[:3]); sg.add_color_stop_rgb(0.7, *hexc("#FFB23F")[:3]); sg.add_color_stop_rgb(1, *hexc("#FF8F3A")[:3])
        c.arc(W / 2, cy, R, 0, 2 * math.pi); c.set_source(sg); c.fill()
        if self.scene == "city":
            base = hy
            for (x, w, h, spire) in self.sky:
                c.rectangle(x, base - h, w, h); c.set_source_rgb(*hexc("#0A1233")[:3]); c.fill()
                if spire:
                    c.move_to(x + w / 2 - 4, base - h); c.line_to(x + w / 2, base - h - 60); c.line_to(x + w / 2 + 4, base - h); c.fill()
            for (wx, wy, ph) in self.windows:
                for (x, w, h, sp) in self.sky:
                    if x <= wx <= x + w:
                        yy = base - h * (0.15 + 0.75 * wy); a = 0.35 + 0.35 * math.sin(ph + t * 0.7)
                        c.rectangle(wx, yy, 6, 9); c.set_source_rgba(*hexc("#FFD27A")[:3], a * rise); c.fill(); break
        c.restore()
        sea = cairo.LinearGradient(0, hy, 0, H)
        sea.add_color_stop_rgb(0, *hexc("#152457")[:3]); sea.add_color_stop_rgb(1, *hexc("#070E2A")[:3])
        c.rectangle(-60, hy, W + 120, H - hy + 60); c.set_source(sea); c.fill()
        for i in range(14):                                           # light path on the water
            yy = hy + 14 + i * 22; w = (R * 1.5) * (1 - i / 16) + 20 * math.sin(t * 1.7 + i)
            a = (0.75 - i * 0.05) * rise
            if a <= 0: break
            c.set_source_rgba(*hexc("#FFC266")[:3], a); c.set_line_width(max(1.5, 5 - i * 0.3))
            off = 10 * math.sin(t * 2.1 + i * 0.8); c.move_to(W / 2 - w / 2 + off, yy); c.line_to(W / 2 + w / 2 + off, yy); c.stroke()
        c.set_line_width(2); c.set_source_rgba(*hexc("#FFC24A")[:3], 0.7); c.move_to(-60, hy); c.line_to(W + 60, hy); c.stroke()
        c.restore()

def brand_top(c, label, alpha, color="#DCE3F2"):
    font(c, "Poppins SemiBold", 34); c.set_source_rgba(*hexc(color)[:3], 0.85 * alpha)
    c.move_to(SAFE_L, 140); c.show_text(label)

def content_alpha(t, dur, fade=0.45, lead=1.9):
    """Alpha for the main content: 1 until the end card, then fades to 0."""
    return 1.0 - ease((t - (dur - lead)) / fade)

def end_card(c, t, start, title, sub, accent="#FFC24A", fg="#F6F2E9", bg=None):
    """Clean end card. sub may contain '\n' for a second line."""
    a = ease((t - start) / 0.55)
    if a <= 0: return
    font(c, "Lora", 104); tw = c.text_extents(title)[4]
    c.set_source_rgba(*hexc(fg)[:3], a); c.move_to((W - tw) / 2, 860 + 26 * (1 - a)); c.show_text(title)
    c.set_source_rgba(*hexc(accent)[:3], 0.8 * a); c.set_line_width(2); c.move_to(W / 2 - 70, 905); c.line_to(W / 2 + 70, 905); c.stroke()
    font(c, "Poppins", 44); y = 925
    for ln in sub.split("\n"):
        tw = c.text_extents(ln)[4]; y += 64; c.set_source_rgba(*hexc(accent)[:3], a); c.move_to((W - tw) / 2, y); c.show_text(ln)
