import os
import cairocffi as cairo, random, math, os
W, H = 1080, 1350
OUT = os.environ.get("OUT", "out")

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

def font(ctx, family, size, bold=False):
    ctx.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def wrap(ctx, text, maxw):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if ctx.text_extents(t)[4] <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def text_block(ctx, text, x, y, maxw, family, size, color, lh=1.25, bold=False):
    font(ctx, family, size, bold); ctx.set_source_rgba(*hexc(color) if isinstance(color,str) else color)
    for line in wrap(ctx, text, maxw):
        y += size * lh; ctx.move_to(x, y); ctx.show_text(line)
    return y

def pill(ctx, label, x, y, bg, fg, family="Poppins SemiBold", size=30):
    font(ctx, family, size); tw = ctx.text_extents(label)[4]; h = size*2.0; w = tw + size*1.6; r = h/2
    ctx.new_path(); ctx.arc(x+r, y+r, r, math.pi/2, 3*math.pi/2); ctx.arc(x+w-r, y+r, r, -math.pi/2, math.pi/2); ctx.close_path()
    ctx.set_source_rgba(*hexc(bg)); ctx.fill()
    ctx.set_source_rgba(*hexc(fg)); ctx.move_to(x+size*0.8, y+h/2+size*0.36); ctx.show_text(label)

# ---------------- SunSeek: navy night, stars, sun over the sea ----------------
def sunseek(name, eyebrow, headline, body, button, seed=1):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*hexc("#070F26")[:3]); g.add_color_stop_rgb(1,*hexc("#16275A")[:3])
    c.set_source(g); c.paint()
    rnd = random.Random(seed)
    for _ in range(110):
        x, y, r = rnd.uniform(0,W), rnd.uniform(0,H*0.78), rnd.uniform(0.8,2.2)
        c.arc(x,y,r,0,2*math.pi); c.set_source_rgba(1,1,1,rnd.uniform(0.25,0.8)); c.fill()
    hy = 1060; cx = W/2; R = 170
    glow = cairo.RadialGradient(cx, hy, R*0.6, cx, hy, R*3.2)
    glow.add_color_stop_rgba(0, *hexc("#FFC24A",0.35)[:3], 0.35); glow.add_color_stop_rgba(1, *hexc("#FFC24A")[:3], 0)
    c.set_source(glow); c.paint()
    c.save(); c.rectangle(0,0,W,hy); c.clip()
    sg = cairo.LinearGradient(0,hy-R,0,hy); sg.add_color_stop_rgb(0,*hexc("#FFD36B")[:3]); sg.add_color_stop_rgb(1,*hexc("#FFB23F")[:3])
    c.arc(cx, hy, R, 0, 2*math.pi); c.set_source(sg); c.fill(); c.restore()
    c.rectangle(0,hy,W,H-hy); c.set_source_rgb(*hexc("#0E1A40")[:3]); c.fill()
    c.set_line_width(2); c.set_source_rgba(*hexc("#FFC24A",0.8)[:3],0.8); c.move_to(0,hy); c.line_to(W,hy); c.stroke()
    for i,(w,a) in enumerate([(230,0.8),(170,0.6),(120,0.45),(70,0.3)]):
        y = hy + 18 + i*16; c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.set_line_width(3); c.move_to(cx-w/2,y); c.line_to(cx+w/2,y); c.stroke()
    m = 92; y = 100
    font(c, "Poppins SemiBold", 26); c.set_source_rgba(*hexc("#FFC24A")); c.move_to(m, y+26); c.show_text(eyebrow.upper())
    y = text_block(c, headline, m, y+40, W-2*m, "Lora", 76, "#F6F2E9", lh=1.18)
    y = text_block(c, body, m, y+26, W-2*m-20, "Poppins", 38, "#DCE3F2", lh=1.42)
    if button: pill(c, button, m, y+44, "#FFC24A", "#0B1735")
    c.set_source_rgba(*hexc("#FFC24A",0.5)[:3],0.5); c.set_line_width(1.5); c.move_to(m, H-118); c.line_to(W-m, H-118); c.stroke()
    font(c, "Poppins", 26); c.set_source_rgba(*hexc("#DCE3F2")); c.move_to(m, H-70); c.show_text("thesunseek.com")
    tw = c.text_extents("SunSeek")[4]; c.move_to(W-m-tw, H-70); c.show_text("SunSeek")
    s.write_to_png(f"{OUT}/{name}.png")

# ---------------- Luxe Flows: espresso, cream, gold ----------------
def luxe(name, headline, body, detail, footer_note, seed=2):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(W*0.7, H*0.35, 50, W*0.5, H*0.5, H*0.95)
    g.add_color_stop_rgb(0, *hexc("#4A3324")[:3]); g.add_color_stop_rgb(1, *hexc("#1C130D")[:3]); c.set_source(g); c.paint()
    gold = "#C9A35C"
    c.set_source_rgba(*hexc(gold,0.55)[:3],0.55); c.set_line_width(2); c.rectangle(46,46,W-92,H-92); c.stroke()
    c.set_line_width(1); c.rectangle(58,58,W-116,H-116); c.stroke()
    # monogram ring
    cx, cy = W/2, 190
    c.set_source_rgba(*hexc(gold)); c.set_line_width(2.5); c.arc(cx, cy, 54, 0, 2*math.pi); c.stroke()
    font(c, "DM Serif Display", 46); tw = c.text_extents("LF")[4]; c.move_to(cx-tw/2-2, cy+16); c.show_text("LF")
    m = 110
    def draw(c, y0, dry=False):
        if dry:
            tmp = cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10); c = cairo.Context(tmp)
        y = text_block(c, headline, m, y0, W-2*m, "DM Serif Display", 118, "#F3EADB", lh=1.04)
        c.set_source_rgba(*hexc(gold)); c.set_line_width(2); c.move_to(m, y+50); c.line_to(m+140, y+50); c.stroke()
        y = text_block(c, body, m, y+80, W-2*m, "DM Sans", 46, "#EADFCB", lh=1.40)
        if detail:
            y += 34
            for line in detail.split("\n"):
                parts = line.split("|")
                font(c, "DM Sans Medium", 42); c.set_source_rgba(*hexc(gold))
                y += 42*1.6; c.move_to(m, y); c.show_text(parts[0].strip())
                if len(parts) > 1:
                    tw = c.text_extents(parts[1].strip())[4]; c.move_to(W-m-tw, y); c.show_text(parts[1].strip())
        return y
    top, bottom = 290, H-170
    h = draw(c, 0, dry=True)
    draw(c, top + max(0, (bottom-top-h)/2) - 40)
    font(c, "DM Sans", 26); c.set_source_rgba(*hexc("#EADFCB")); c.move_to(m, H-112); c.show_text(footer_note)
    font(c, "DM Sans Medium", 24); lbl = "LUXE FLOWS"; tw = c.text_extents(lbl)[4]
    c.set_source_rgba(*hexc(gold)); c.move_to(W-m-tw, H-112); c.show_text(lbl)
    s.write_to_png(f"{OUT}/{name}.png")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    sunseek("ss-23dec-airport", "Tell us your airport", "Where are you flying first in 2027?",
            "Comment your home airport and where you'd go. Your answers help us choose which routes to watch.", "Comment below", seed=11)
    sunseek("ss-26dec-founder", "Founder price", "The first 100 keep their price.",
            "Join Premium or VIP among the first 100 paying members and keep the founder price as long as your membership is active.",
            "14-day money-back guarantee", seed=12)
    sunseek("ss-27dec-sunday", "Free every Sunday", "This week's deals land tonight.",
            "One short email with the week's deals from your home airport. No card. Unsubscribe anytime.", "Sign up · link in bio", seed=13)
    luxe("lf-21dec-10days", "10 days left.", "The Christmas set is included with every Brand Bundle until 31 December.",
         "5 Instagram posts\n5 matching Klaviyo emails", "Offer ends 31 December. Link in bio.")
    luxe("lf-23dec-rest", "Your emails work while you rest.", "A welcome series and an abandoned cart flow keep running over the holidays, even when you're offline.",
         "Core Flows · ready to load into Klaviyo", "getluxeflows.com")
    luxe("lf-26dec-valentine", "Valentine's\nis next.", "A new campaign pack lands 2 January: 5 Instagram posts and 5 matching Klaviyo emails.",
         "$19 · on sale 2 January – 14 February", "Included in both Brand Bundles in that period.")
    luxe("lf-27dec-prices", "New prices\nfrom 1 January.", "Launch prices end 31 December.",
         "Social Kit | $29 → $39\nCore Flows | $59 → $89\nComplete Flows | $109 → $169", "Last days at launch price. Link in bio.")
    print(sorted(os.listdir(OUT)))
