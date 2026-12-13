import cairocffi as cairo, math, random, subprocess, sys, os
from render import hexc, font, wrap
W, H, FPS, DUR = 1080, 1920, 30, 9.0
OUT = os.environ.get("OUT", "out")

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def draw_text_lines(c, lines, x, y, size, family, color, alpha, lh):
    font(c, family, size); r, g, b, _ = hexc(color)
    for ln in lines:
        y += size * lh; c.set_source_rgba(r, g, b, alpha); c.move_to(x, y); c.show_text(ln)
    return y

def pill(c, label, x, y, alpha, size=40):
    font(c, "Poppins SemiBold", size); tw = c.text_extents(label)[4]; h = size*2.0; w = tw + size*1.6; r = h/2
    c.new_path(); c.arc(x+r, y+r, r, math.pi/2, 3*math.pi/2); c.arc(x+w-r, y+r, r, -math.pi/2, math.pi/2); c.close_path()
    c.set_source_rgba(*hexc("#FFC24A")[:3], alpha); c.fill()
    c.set_source_rgba(*hexc("#0B1735")[:3], alpha); c.move_to(x+size*0.8, y+h/2+size*0.36); c.show_text(label)

def sunseek_video(name, eyebrow, headline, body, button, footer_left="thesunseek.com", footer_right="SunSeek", seed=7):
    rnd = random.Random(seed)
    stars = [(rnd.uniform(0,W), rnd.uniform(0,H*0.72), rnd.uniform(1.0,2.6), rnd.uniform(0,6.28)) for _ in range(170)]
    m = 96
    # layout (measure once)
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
    font(tmp, "Lora", 104); hl = wrap(tmp, headline, W-2*m)
    font(tmp, "Poppins", 50); bl = wrap(tmp, body, W-2*m-10)
    hy = 1420; R = 230
    p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-shortest","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","64k","-movflags","+faststart",f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    n = int(FPS*DUR)
    for f in range(n):
        t = f / FPS; c = cairo.Context(s)
        g = cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*hexc("#070F26")[:3]); g.add_color_stop_rgb(1,*hexc("#16275A")[:3]); c.set_source(g); c.paint()
        for (x,y,r,ph) in stars:
            a = 0.35 + 0.35*math.sin(ph + t*1.6); c.arc(x,y,r,0,2*math.pi); c.set_source_rgba(1,1,1,max(0.1,a)); c.fill()
        rise = ease(t/2.2); cy = hy + 140*(1-rise)
        glow = cairo.RadialGradient(W/2, cy, R*0.6, W/2, cy, R*3.4)
        glow.add_color_stop_rgba(0, *hexc("#FFC24A")[:3], 0.38*rise); glow.add_color_stop_rgba(1, *hexc("#FFC24A")[:3], 0); c.set_source(glow); c.paint()
        c.save(); c.rectangle(0,0,W,hy); c.clip()
        sg = cairo.LinearGradient(0,cy-R,0,cy); sg.add_color_stop_rgb(0,*hexc("#FFD36B")[:3]); sg.add_color_stop_rgb(1,*hexc("#FFB23F")[:3])
        c.arc(W/2, cy, R, 0, 2*math.pi); c.set_source(sg); c.fill(); c.restore()
        c.rectangle(0,hy,W,H-hy); c.set_source_rgb(*hexc("#0E1A40")[:3]); c.fill()
        c.set_line_width(2.5); c.set_source_rgba(*hexc("#FFC24A")[:3],0.8); c.move_to(0,hy); c.line_to(W,hy); c.stroke()
        for i,(w,a) in enumerate([(300,0.8),(220,0.6),(150,0.45),(90,0.3)]):
            yy = hy + 24 + i*20; sh = 6*math.sin(t*2 + i); c.set_source_rgba(*hexc("#FFC24A")[:3], a*rise); c.set_line_width(4)
            c.move_to(W/2-w/2+sh,yy); c.line_to(W/2+w/2+sh,yy); c.stroke()
        # text reveals
        y = 250
        a = ease((t-0.3)/0.6); font(c, "Poppins SemiBold", 38); c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.move_to(m, y+38); c.show_text(eyebrow.upper())
        y += 60
        for i, ln in enumerate(hl):
            a = ease((t-0.7-i*0.25)/0.6); dy = 30*(1-a); font(c, "Lora", 104)
            y += 104*1.16; c.set_source_rgba(*hexc("#F6F2E9")[:3], a); c.move_to(m, y+dy); c.show_text(ln)
        y += 30; start = 0.7 + len(hl)*0.25 + 0.4
        for i, ln in enumerate(bl):
            a = ease((t-start-i*0.15)/0.6); font(c, "Poppins", 50)
            y += 50*1.42; c.set_source_rgba(*hexc("#DCE3F2")[:3], a); c.move_to(m, y); c.show_text(ln)
        if button:
            a = ease((t-(start+len(bl)*0.15+0.5))/0.5); pill(c, button, m, y+60, a)
        c.set_source_rgba(*hexc("#FFC24A")[:3],0.5); c.set_line_width(2); c.move_to(m, H-170); c.line_to(W-m, H-170); c.stroke()
        font(c, "Poppins", 36); c.set_source_rgba(*hexc("#DCE3F2")); c.move_to(m, H-110); c.show_text(footer_left)
        tw = c.text_extents(footer_right)[4]; c.move_to(W-m-tw, H-110); c.show_text(footer_right)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if f == int(FPS*7): s.write_to_png(f"{OUT}/{name}-cover.png")
    p.stdin.close(); p.wait()

if __name__ == "__main__" and False:
    os.makedirs(OUT, exist_ok=True)
    sunseek_video("pf-23dec-lufthavn", "Fortæl os din lufthavn", "Hvor flyver du først hen i 2027?",
        "København eller Billund? Skriv, hvor du flyver fra, og hvor du helst vil hen.", "Skriv i kommentarerne", seed=21)
    sunseek_video("pf-26dec-founder", "Founder-pris", "De første 100 beholder prisen.",
        "Premium 99\u00a0kr./md. og VIP 149\u00a0kr./md., så længe dit medlemskab er aktivt. Derefter 129\u00a0kr. og 199\u00a0kr.",
        "14 dages tilbagebetalingsgaranti", seed=22)
    sunseek_video("pf-27dec-soendag", "Gratis hver søndag", "Ugens tilbud lander i aften.",
        "Kl.\u00a019 får du én kort mail med ugens fund fra din lufthavn. Gratis, og du kan afmelde dig når som helst.", "Tilmeld dig · link i bio", seed=23)
    print(sorted(x for x in os.listdir(OUT) if x.startswith("pf-")))

def luxe_video(name, headline, body, detail="", footer_note="Link in bio.", dur=9.0):
    """Luxe Flows 9:16 video: espresso/cream/gold, text reveals. detail lines may use 'Label | value'."""
    gold = "#C9A35C"; m = 110
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10))
    font(tmp, "DM Serif Display", 128); hl = wrap(tmp, headline, W-2*m)
    font(tmp, "DM Sans", 52); bl = wrap(tmp, body, W-2*m)
    dl = [x for x in detail.split("\n") if x.strip()]
    p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-shortest","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","64k","-movflags","+faststart",f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    block = len(hl)*128*1.04 + 90 + len(bl)*52*1.4 + (40 + len(dl)*46*1.6 if dl else 0)
    y0 = max(420, (H - block)/2 - 60)
    for f in range(int(FPS*dur)):
        t = f/FPS; c = cairo.Context(s)
        g = cairo.RadialGradient(W*(0.65+0.05*math.sin(t*0.4)), H*0.35, 60, W*0.5, H*0.5, H*0.95)
        g.add_color_stop_rgb(0, *hexc("#4A3324")[:3]); g.add_color_stop_rgb(1, *hexc("#1C130D")[:3]); c.set_source(g); c.paint()
        fa = ease(t/0.8); c.set_source_rgba(*hexc(gold)[:3], 0.55*fa); c.set_line_width(2); c.rectangle(50,50,W-100,H-100); c.stroke()
        c.set_line_width(1); c.rectangle(64,64,W-128,H-128); c.stroke()
        cx, cy = W/2, 250; c.set_source_rgba(*hexc(gold)[:3], fa); c.set_line_width(3)
        c.arc(cx, cy, 64, -math.pi/2, -math.pi/2 + 2*math.pi*ease(t/1.2)); c.stroke()
        font(c, "DM Serif Display", 54); tw = c.text_extents("LF")[4]; c.move_to(cx-tw/2-2, cy+19); c.show_text("LF")
        y = y0
        for i, ln in enumerate(hl):
            a = ease((t-0.6-i*0.25)/0.7); font(c, "DM Serif Display", 128); y += 128*1.04
            c.set_source_rgba(*hexc("#F3EADB")[:3], a); c.move_to(m, y+30*(1-a)); c.show_text(ln)
        st = 0.6 + len(hl)*0.25 + 0.5
        c.set_source_rgba(*hexc(gold)[:3], ease((t-st)/0.5)); c.set_line_width(2); c.move_to(m, y+50); c.line_to(m+160*ease((t-st)/0.6), y+50); c.stroke()
        y += 90
        for i, ln in enumerate(bl):
            a = ease((t-st-0.3-i*0.15)/0.6); font(c, "DM Sans", 52); y += 52*1.4
            c.set_source_rgba(*hexc("#EADFCB")[:3], a); c.move_to(m, y); c.show_text(ln)
        st2 = st + 0.4 + len(bl)*0.15 + 0.4
        if dl: y += 40
        for i, ln in enumerate(dl):
            a = ease((t-st2-i*0.25)/0.5); parts = ln.split("|"); font(c, "DM Sans Medium", 46); y += 46*1.6
            c.set_source_rgba(*hexc(gold)[:3], a); c.move_to(m, y); c.show_text(parts[0].strip())
            if len(parts) > 1:
                tw = c.text_extents(parts[1].strip())[4]; c.move_to(W-m-tw, y); c.show_text(parts[1].strip())
        font(c, "DM Sans", 36); c.set_source_rgba(*hexc("#EADFCB")); c.move_to(m, H-130); c.show_text(footer_note)
        font(c, "DM Sans Medium", 32); lbl = "LUXE FLOWS"; tw = c.text_extents(lbl)[4]
        c.set_source_rgba(*hexc(gold)); c.move_to(W-m-tw, H-130); c.show_text(lbl)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if f == int(FPS*(dur-1.5)): s.write_to_png(f"{OUT}/{name}-cover.png")
    p.stdin.close(); p.wait()
