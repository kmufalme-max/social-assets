"""Premium 9:16 motion videos (v2). Code-made motion graphics, no AI imagery.

sunseek_video(...)  SunSeek / Prisfejl.dk evergreen (night sky + sun, coast or city)
luxe_video(...)     Luxe Flows (espresso / cream / gold, light sweep, gold dust)
"""
import cairocffi as cairo, math, random, subprocess, os
from render import hexc, font, wrap
from scene import (W, H, SAFE_L, SAFE_R, ease, ease_io, make_grain, make_vignette, overlay,
                   NightScene, brand_top, end_card, content_alpha)

FPS = 30
OUT = os.environ.get("OUT", "out")

PRISFEJL = ("Prisfejl.dk", "En del af SunSeek\nthesunseek.com")

def is_danish(*texts):
    """Danish videos belong to Prisfejl.dk, English ones to SunSeek."""
    t = " ".join(texts).lower()
    return any(k in t for k in ("søndagsmail", "link i bio", "kommentar", " og ", " du ", "æ", "ø", "å"))

def voice_seconds(path):
    """Length of a voice-over file in seconds (0 without a file)."""
    if not path: return 0.0
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))

def _encoder(name, voice=None):
    """voice = optional recording (any audio format); without it the video gets a silent track."""
    os.makedirs(OUT, exist_ok=True)
    audio = ["-i", voice, "-af", "loudnorm=I=-16:TP=-1.5,aresample=44100,apad"] if voice else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", *audio, "-map", "0:v:0", "-map", "1:a:0", "-shortest",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)

def pill(c, label, x, y, alpha, size=40, bg="#FFC24A", fg="#0B1735"):
    if alpha <= 0: return
    font(c, "Poppins SemiBold", size); tw = c.text_extents(label)[4]; h = size * 2.0; w = tw + size * 1.6; r = h / 2
    c.new_path(); c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2); c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgba(*hexc(bg)[:3], alpha); c.fill()
    c.set_source_rgba(*hexc(fg)[:3], alpha); c.move_to(x + size * 0.8, y + h / 2 + size * 0.36); c.show_text(label)

def url_cta(c, url, x, base, t, size=84, color="#FFFFFF", accent="#FFC24A"):
    """Big web address under the button: rises in, gold underline draws left to right, arrow nudges."""
    a = ease(t / 0.45)
    if a <= 0: return
    font(c, "Poppins SemiBold", size); tw = c.text_extents(url)[4]
    c.set_source_rgba(*hexc(color)[:3], a); c.move_to(x, base + 22 * (1 - a)); c.show_text(url)
    u = ease((t - 0.3) / 0.6)
    if u > 0:
        c.set_source_rgba(*hexc(accent)[:3], a); c.rectangle(x, base + 22, tw * u, 7); c.fill()
    ar = ease((t - 0.7) / 0.4)
    if ar > 0:
        nud = 10 * math.sin(max(0, t - 1.1) * 4.0) if t > 1.1 else 0
        ax = x + tw + 34 + 12 * (1 - ar) + nud; ay = base - size * 0.34
        c.set_source_rgba(*hexc(accent)[:3], ar); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(ax, ay); c.line_to(ax + 52, ay); c.stroke()
        c.move_to(ax + 30, ay - 22); c.line_to(ax + 52, ay); c.line_to(ax + 30, ay + 22); c.stroke()

def url_focus(c, t, start, url, eyebrow="GET THE FREE SUNDAY EMAIL", note="Free · every Sunday at 19:00",
              gold="#FFC24A", navy="#0B1735"):
    """Full-screen call to action: the web address as a big glowing gold button in the middle of the screen.
    Pops in with a small overshoot, glow breathes, a light sweep crosses it once, then a gentle pulse."""
    lt = t - start
    if lt <= 0: return
    a = ease(lt / 0.3)
    cx, cy = W / 2, 880
    # eyebrow
    font(c, "Poppins SemiBold", 42); ew = c.text_extents(eyebrow)[4]
    c.set_source_rgba(*hexc(gold)[:3], a); c.move_to(cx - ew / 2, cy - 150 + 16 * (1 - a)); c.show_text(eyebrow)
    # pop scale with overshoot, then slow pulse
    p = min(1.0, lt / 0.42); k = 1.70158
    pop = 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2 if lt > 0.08 else 0
    pulse = 1 + 0.025 * math.sin(max(0, lt - 0.9) * 5.2) if lt > 0.9 else 1
    sc = max(0.001, (0.82 + 0.18 * pop) * pulse)
    size = 104; font(c, "Poppins SemiBold", size); tw = c.text_extents(url)[4]
    bw, bh = tw + 130, size * 2.05; r = bh / 2
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    # glow
    gl = 0.55 + 0.25 * math.sin(lt * 3.0)
    c.save(); c.scale(1.0, 0.55)
    g = cairo.RadialGradient(0, 0, bh * 0.3, 0, 0, bw * 0.72)
    g.add_color_stop_rgba(0, *hexc(gold)[:3], 0.42 * gl * a); g.add_color_stop_rgba(0.6, *hexc(gold)[:3], 0.12 * gl * a); g.add_color_stop_rgba(1, *hexc(gold)[:3], 0)
    c.set_source(g); c.paint(); c.restore()
    # button
    def rr():
        c.new_path(); c.arc(-bw / 2 + r, 0, r, math.pi / 2, 3 * math.pi / 2); c.arc(bw / 2 - r, 0, r, -math.pi / 2, math.pi / 2); c.close_path()
    rr(); c.set_source_rgba(*hexc(gold)[:3], a); c.fill_preserve()
    # light sweep (once, after the pop)
    sw = (lt - 0.45) / 0.7
    if 0 < sw < 1:
        c.save(); c.clip()
        x0 = -bw / 2 - 160 + (bw + 320) * sw
        lg = cairo.LinearGradient(x0 - 90, 0, x0 + 90, 0)
        lg.add_color_stop_rgba(0, 1, 1, 1, 0); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.55); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(lg); c.rectangle(-bw, -bh, bw * 2, bh * 2); c.fill(); c.restore()
    c.new_path()
    font(c, "Poppins SemiBold", size); c.set_source_rgba(*hexc(navy)[:3], a)
    c.move_to(-tw / 2, size * 0.36); c.show_text(url)
    c.restore()
    # note under the button
    na = ease((lt - 0.5) / 0.4)
    if na > 0 and note:
        font(c, "Poppins", 44); nw = c.text_extents(note)[4]
        c.set_source_rgba(*hexc("#F6F2E9")[:3], 0.92 * na); c.move_to(cx - nw / 2, cy + bh / 2 + 110); c.show_text(note)

def end_brand(c, t, start, title, fg="#F6F2E9", sub=None, accent="#FFC24A"):
    """End card with only the brand name (optional small line under it), quick fade and slight scale."""
    a = ease((t - start) / 0.3)
    if a <= 0: return
    sz = 132 + 12 * (1 - a); font(c, "Lora", sz); tw = c.text_extents(title)[4]
    c.set_source_rgba(*hexc(fg)[:3], a); c.move_to((W - tw) / 2, 900); c.show_text(title)
    if sub:
        font(c, "Poppins", 42); sw = c.text_extents(sub)[4]
        c.set_source_rgba(*hexc(accent)[:3], 0.9 * a); c.move_to((W - sw) / 2, 985); c.show_text(sub)

def reveal_lines(c, lines, x, y, size, family, color, t0, t, step=0.18, lh=1.16, rise=34):
    for i, ln in enumerate(lines):
        a = ease((t - t0 - i * step) / 0.55); font(c, family, size); y += size * lh
        if a > 0:
            c.set_source_rgba(*hexc(color)[:3], a); c.move_to(x, y + rise * (1 - a)); c.show_text(ln)
    return y

def sunseek_video(name, eyebrow, headline, body, button, scene="coast", end_title=None,
                  end_sub=None, dur=10.0, seed=7, brand=None, cta_url=None, end_brand_only=False, focus=None):
    """Danish text gets the Prisfejl.dk brand line automatically; brand="..." overrides it.
    cta_url: big call-to-action line (e.g. "thesunseek.com") right under the button.
    end_brand_only: end card shows only the brand name, coming in fast right after the CTA."""
    danish = is_danish(eyebrow, headline, body, button)
    if not danish:  # SunSeek house style (Keston, 21 Dec 2026): button, then big thesunseek.com, then only "SunSeek"
        if cta_url is None: cta_url = "thesunseek.com"
        if "thesunseek.com" in button.lower() or button.strip().lower() in ("join free", "sign up"): button = "Get the free Sunday email"
        end_brand_only = True
        if focus is None: focus = True
        if focus and dur == 10.0: dur = 11.0  # room for the full-screen thesunseek.com moment
    else:  # Prisfejl.dk house style (Keston, 21 Dec 2026): same premium ending, in Danish, ending on Prisfejl.dk
        if cta_url is None: cta_url = "thesunseek.com"
        if "kommentar" not in button.lower(): button = "Få den gratis søndagsmail"
        end_brand_only = True
        if focus is None: focus = True
        if focus and dur == 10.0: dur = 11.0
    brand = brand or ("Prisfejl.dk · en del af SunSeek" if danish else "SunSeek")
    if danish and end_title in (None, "SunSeek"):
        end_title, end_sub = PRISFEJL[0], PRISFEJL[1] if end_sub in (None, "thesunseek.com") else "En del af SunSeek\n" + end_sub
    end_title, end_sub = end_title or "SunSeek", end_sub or "thesunseek.com"
    sc = NightScene(seed=seed, scene=scene); grain = make_grain(seed); vig = make_vignette()
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
    font(tmp, "Lora", 112); hl = wrap(tmp, headline, SAFE_R - SAFE_L)
    font(tmp, "Poppins", 50); bl = wrap(tmp, body, SAFE_R - SAFE_L)
    p = _encoder(name); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); n = int(FPS * dur)
    for f in range(n):
        t = f / FPS; c = cairo.Context(s); sc.draw(c, t)
        ca = (content_alpha(t, dur, fade=0.35, lead=3.6) if focus else content_alpha(t, dur, fade=0.35, lead=1.8)) if end_brand_only else content_alpha(t, dur)
        if ca > 0:
            c.push_group()
            brand_top(c, brand, ease(t / 0.4))
            y = 250
            a = ease((t - 0.05) / 0.35); font(c, "Poppins SemiBold", 38); c.set_source_rgba(*hexc("#FFC24A")[:3], a)
            c.move_to(SAFE_L, y + 38); c.show_text(eyebrow.upper()); y += 60
            y = reveal_lines(c, hl, SAFE_L, y, 112, "Lora", "#F6F2E9", 0.12, t, step=0.14)
            y = reveal_lines(c, bl, SAFE_L, y + 28, 50, "Poppins", "#DCE3F2", 0.9 + 0.14 * len(hl), t, step=0.12, lh=1.42, rise=18)
            t_btn = 1.5 + 0.12 * len(bl)
            pill(c, button, SAFE_L, y + 56, ease((t - t_btn) / 0.45))
            if cta_url: url_cta(c, cta_url, SAFE_L, y + 56 + 80 + 118, t - t_btn - 0.35)
            c.pop_group_to_source(); c.paint_with_alpha(ca)
        if end_brand_only and focus:
            fa = 1.0 - ease((t - (dur - 1.05)) / 0.25)
            if fa > 0:
                c.push_group()
                if danish: url_focus(c, t, dur - 3.3, cta_url or "thesunseek.com", eyebrow="FÅ DEN GRATIS SØNDAGSMAIL", note="Gratis · hver søndag kl. 19.00")
                else: url_focus(c, t, dur - 3.3, cta_url or "thesunseek.com")
                c.pop_group_to_source(); c.paint_with_alpha(fa)
            end_brand(c, t, dur - 0.85, end_title, sub="en del af SunSeek" if danish else None)
        elif end_brand_only:
            end_brand(c, t, dur - 1.45, end_title)
        else:
            end_card(c, t, dur - 1.4, end_title, end_sub)
        overlay(c, t, grain, vig, FPS)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if f == int(FPS * (dur - (4.0 if focus else 2.4))): s.write_to_png(f"{OUT}/{name}-cover.png")
        if focus and f == int(FPS * (dur - 1.5)): s.write_to_png(f"{OUT}/{name}-cta.png")
    p.stdin.close(); p.wait()

def luxe_video(name, headline, body, detail="", footer_note="Link in bio.", dur=10.0, seed=3):
    """detail lines may use 'Label | value' (right-aligned value)."""
    gold = "#C9A35C"; m = SAFE_L + 14; right = SAFE_R
    grain = make_grain(seed, alpha=0.05); vig = make_vignette(0.6)
    rnd = random.Random(seed)
    dust = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.8, 2.2), rnd.uniform(6, 22), rnd.uniform(0, 6.28)) for _ in range(70)]
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
    font(tmp, "DM Serif Display", 124); hl = wrap(tmp, headline, right - m)
    font(tmp, "DM Sans", 50); bl = wrap(tmp, body, right - m)
    dl = [x for x in detail.split("\n") if x.strip()]
    block = len(hl) * 124 * 1.04 + 90 + len(bl) * 50 * 1.42 + (40 + len(dl) * 46 * 1.6 if dl else 0)
    y0 = max(440, min(1400 - block, (1430 + 440 - block) / 2 - 60))
    p = _encoder(name); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(int(FPS * dur)):
        t = f / FPS; c = cairo.Context(s)
        g = cairo.RadialGradient(W * (0.62 + 0.06 * math.sin(t * 0.35)), H * 0.33, 60, W * 0.5, H * 0.52, H * 0.95)
        g.add_color_stop_rgb(0, *hexc("#55392A")[:3]); g.add_color_stop_rgb(0.55, *hexc("#2E1F16")[:3]); g.add_color_stop_rgb(1, *hexc("#160F0A")[:3])
        c.set_source(g); c.paint()
        sx = -500 + (W + 1000) * ease_io((t - 0.4) / 3.2)               # slow light sweep
        sw = cairo.LinearGradient(sx - 260, 0, sx + 260, H * 0.4)
        sw.add_color_stop_rgba(0, 1, 0.9, 0.7, 0); sw.add_color_stop_rgba(0.5, 1, 0.88, 0.65, 0.07); sw.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        c.set_source(sw); c.paint()
        for (x, y, r, sp, ph) in dust:
            yy = (y - t * sp) % H; a = 0.15 + 0.25 * (0.5 + 0.5 * math.sin(ph + t * 1.2))
            c.arc(x + 6 * math.sin(ph + t * 0.5), yy, r, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E2C17E")[:3], a); c.fill()
        fa = ease(t / 0.7)
        c.set_source_rgba(*hexc(gold)[:3], 0.5 * fa); c.set_line_width(2); c.rectangle(52, 52, W - 104, H - 104); c.stroke()
        c.set_line_width(1); c.rectangle(66, 66, W - 132, H - 132); c.stroke()
        cx, cy = W / 2, 250; c.set_source_rgba(*hexc(gold)[:3], fa); c.set_line_width(3)
        c.arc(cx, cy, 62, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ease(t / 1.0)); c.stroke()
        font(c, "DM Serif Display", 52); tw = c.text_extents("LF")[4]; c.set_source_rgba(*hexc(gold)[:3], fa); c.move_to(cx - tw / 2 - 2, cy + 18); c.show_text("LF")
        ca = content_alpha(t, dur)
        if ca > 0:
            c.push_group()
            y = reveal_lines(c, hl, m, y0, 124, "DM Serif Display", "#F3EADB", 0.15, t, step=0.16, lh=1.04)
            st = 0.15 + len(hl) * 0.16 + 0.35
            la = ease((t - st) / 0.6); c.set_source_rgba(*hexc(gold)[:3], la); c.set_line_width(2); c.move_to(m, y + 50); c.line_to(m + 160 * la, y + 50); c.stroke()
            y = reveal_lines(c, bl, m, y + 70, 50, "DM Sans", "#EADFCB", st + 0.25, t, step=0.12, lh=1.42, rise=16)
            st2 = st + 0.4 + len(bl) * 0.12 + 0.3
            if dl: y += 40
            for i, ln in enumerate(dl):
                a = ease((t - st2 - i * 0.2) / 0.5); parts = ln.split("|"); font(c, "DM Sans Medium", 46); y += 46 * 1.6
                if a <= 0: continue
                c.set_source_rgba(*hexc(gold)[:3], a); c.move_to(m, y); c.show_text(parts[0].strip())
                if len(parts) > 1:
                    tw = c.text_extents(parts[1].strip())[4]; c.move_to(right - tw, y); c.show_text(parts[1].strip())
            a = ease((t - (st2 + 0.3 + 0.2 * len(dl))) / 0.5)
            font(c, "DM Sans", 38); c.set_source_rgba(*hexc("#EADFCB")[:3], a); c.move_to(m, 1440); c.show_text(footer_note)
            font(c, "DM Sans Medium", 30); lbl = "LUXE FLOWS"; tw = c.text_extents(lbl)[4]
            c.set_source_rgba(*hexc(gold)[:3], fa); c.move_to(W / 2 - tw / 2, 360); c.show_text(lbl)
            c.pop_group_to_source(); c.paint_with_alpha(ca)
        end_card(c, t, dur - 1.4, "Luxe Flows", "Premium templates for beauty brands\ngetluxeflows.com", accent=gold, fg="#F3EADB")
        overlay(c, t, grain, vig, FPS)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if f == int(FPS * (dur - 2.3)): s.write_to_png(f"{OUT}/{name}-cover.png")
    p.stdin.close(); p.wait()
