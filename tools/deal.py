"""Render a 9:16 deal video (SunSeek night/sun style) from one deal in the SunSeek feed.

Usage: python3 tools/deal.py deal.json da|en OUTNAME
deal.json = one deal object from KV namespace sunseek-feed, key "feed" (.deals[]).
Writes OUT/OUTNAME.mp4 and OUT/OUTNAME-cover.png. Prints the caption facts as JSON.
"""
import json, sys, os, re, math, random, subprocess, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
from render import hexc, font, wrap
from video import ease, pill

W, H, FPS, DUR = 1080, 1920, 30, 10.0
OUT = os.environ.get("OUT", "out")
EUR_DKK = 7.46  # DKK is pegged to EUR (ERM II); shown as "ca."

AIRPORT = {
    "CPH": ("København", "Copenhagen"), "BLL": ("Billund", "Billund"), "MAN": ("Manchester", "Manchester"),
    "LON": ("London", "London"), "FRA": ("Frankfurt", "Frankfurt"), "OSL": ("Oslo", "Oslo"),
    "HEL": ("Helsinki", "Helsinki"), "BRU": ("Bruxelles", "Brussels"), "ARN": ("Stockholm", "Stockholm"),
    "GOT": ("Göteborg", "Gothenburg"), "MAD": ("Madrid", "Madrid"), "CDG": ("Paris", "Paris"),
    "EDI": ("Edinburgh", "Edinburgh"), "AMS": ("Amsterdam", "Amsterdam"), "BER": ("Berlin", "Berlin"),
    "HAM": ("Hamburg", "Hamburg"),
}
DEST_DA = {"Milan": "Milano", "Rome": "Rom", "Lisbon": "Lissabon", "Athens": "Athen", "Brussels": "Bruxelles",
           "Vienna": "Wien", "Prague": "Prag", "Seville": "Sevilla", "Venice": "Venedig", "Naples": "Napoli",
           "Florence": "Firenze", "Cape Town": "Cape Town", "Gothenburg": "Göteborg"}

def facts(d, lang):
    note = d["noteDa"] if lang == "da" else d["note"]
    first = note.split(".")[0]  # "Tur/retur 7. jan. – 14. jan., direkte"  (may contain abbreviations)
    m = re.match(r"^(.*?\d{1,2}\.? ?[A-Za-zæøå]+\.? ?[–-] ?\d{1,2}\.? ?[A-Za-zæøå]+\.?)(?:,\s*(.*?))?(?:\.\s|$)", note)
    trip, stops = (m.group(1), (m.group(2) or "").strip()) if m else (first, "")
    trip = re.sub(r"^(Tur/retur|Round trip)\s+", "", trip.strip())
    tz = ZoneInfo("Europe/Copenhagen")
    v = datetime.datetime.fromisoformat(d["verifiedAt"].replace("Z", "+00:00")).astimezone(tz)
    if lang == "da":
        months = ["jan.", "feb.", "mar.", "apr.", "maj", "jun.", "jul.", "aug.", "sep.", "okt.", "nov.", "dec."]
        checked = f"Tjekket {v.day}. {months[v.month-1]} kl. {v:%H.%M}"
        dkk = int(round(d["price"] * EUR_DKK / 5.0) * 5)
        price_big, price_small = f"{d['price']} €", f"tur/retur · ca. {dkk} kr."
        dest = DEST_DA.get(d["dest"], d["dest"]); frm = AIRPORT.get(d["from"], (d["from"],))[0]
    else:
        checked = f"Checked {v.day} {v:%b} at {v:%H:%M} CET"
        price_big, price_small = f"€{d['price']}", "return"
        dest = d["dest"]; frm = AIRPORT.get(d["from"], (d["from"], d["from"]))[1]
    return dict(dest=dest, frm=frm, trip=trip.strip(), stops=stops, checked=checked,
                price_big=price_big, price_small=price_small, airline=d.get("airline", ""), endsAt=d["endsAt"])

def render(d, lang, name):
    f = facts(d, lang)
    eyebrow = (f"Flytilbud fra {f['frm']}" if lang == "da" else f"Flight deal from {f['frm']}").upper()
    detail = f"{f['trip']}" + (f" · {f['stops']}" if f['stops'] else "")
    bag = "Uden indchecket bagage" if lang == "da" else "Checked bag not included"
    warn = "Priser kan forsvinde når som helst." if lang == "da" else "Fares can disappear at any time."
    btn = "Se tilbud og søndagsmail · link i bio" if lang == "da" else "Free Sunday email · link in bio"
    rnd = random.Random(hash(name) & 0xffff)
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H*0.7), rnd.uniform(1, 2.6), rnd.uniform(0, 6.28)) for _ in range(170)]
    m = 96; hy = 1480; R = 210
    os.makedirs(OUT, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10)); font(tmp, "Lora", 150); dl = wrap(tmp, f["dest"], W-2*m)
    for fr in range(int(FPS*DUR)):
        t = fr/FPS; c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#070F26")[:3]); g.add_color_stop_rgb(1, *hexc("#16275A")[:3]); c.set_source(g); c.paint()
        for (x, y, r, ph) in stars:
            c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, max(0.1, 0.35+0.35*math.sin(ph+t*1.6))); c.fill()
        rise = ease(t/2.0); cy = hy + 130*(1-rise)
        gl = cairo.RadialGradient(W/2, cy, R*0.6, W/2, cy, R*3.3); gl.add_color_stop_rgba(0, *hexc("#FFC24A")[:3], 0.36*rise); gl.add_color_stop_rgba(1, *hexc("#FFC24A")[:3], 0); c.set_source(gl); c.paint()
        c.save(); c.rectangle(0, 0, W, hy); c.clip(); sg = cairo.LinearGradient(0, cy-R, 0, cy); sg.add_color_stop_rgb(0, *hexc("#FFD36B")[:3]); sg.add_color_stop_rgb(1, *hexc("#FFB23F")[:3])
        c.arc(W/2, cy, R, 0, 2*math.pi); c.set_source(sg); c.fill(); c.restore()
        c.rectangle(0, hy, W, H-hy); c.set_source_rgb(*hexc("#0E1A40")[:3]); c.fill()
        c.set_line_width(2.5); c.set_source_rgba(*hexc("#FFC24A")[:3], 0.8); c.move_to(0, hy); c.line_to(W, hy); c.stroke()
        y = 230
        a = ease((t-0.2)/0.5); font(c, "Poppins SemiBold", 38); c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.move_to(m, y+38); c.show_text(eyebrow)
        y += 50
        for i, ln in enumerate(dl):
            a = ease((t-0.5-i*0.2)/0.6); font(c, "Lora", 150); y += 150*1.08; c.set_source_rgba(*hexc("#F6F2E9")[:3], a); c.move_to(m, y+30*(1-a)); c.show_text(ln)
        a = ease((t-1.3)/0.5); sc = 0.85+0.15*a; y += 40
        font(c, "Poppins SemiBold", int(130*sc)); c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.move_to(m, y+130); c.show_text(f["price_big"])
        y += 130 + 20; font(c, "Poppins", 46); c.set_source_rgba(*hexc("#DCE3F2")[:3], a); c.move_to(m, y+46); c.show_text(f["price_small"])
        y += 46 + 40
        for i, ln in enumerate([detail, bag, f["checked"]]):
            a = ease((t-2.0-i*0.25)/0.5); font(c, "Poppins", 44)
            for sub in wrap(c, ln, W-2*m):
                y += 44*1.45; c.set_source_rgba(*hexc("#DCE3F2")[:3], a); c.move_to(m, y); c.show_text(sub)
        a = ease((t-3.0)/0.5); font(c, "Poppins", 36); y += 70; c.set_source_rgba(*hexc("#FFC24A")[:3], a*0.9); c.move_to(m, y); c.show_text(warn)
        pill(c, btn, m, y+40, ease((t-3.5)/0.5), size=38)
        c.set_source_rgba(*hexc("#FFC24A")[:3], 0.5); c.set_line_width(2); c.move_to(m, H-170); c.line_to(W-m, H-170); c.stroke()
        font(c, "Poppins", 36); c.set_source_rgba(*hexc("#DCE3F2")); c.move_to(m, H-110); c.show_text("thesunseek.com")
        lbl = "SunSeek"; tw = c.text_extents(lbl)[4]; c.move_to(W-m-tw, H-110); c.show_text(lbl)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if fr == int(FPS*6): s.write_to_png(f"{OUT}/{name}-cover.png")
    p.stdin.close(); p.wait()
    print(json.dumps(f, ensure_ascii=False))

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    render(d, sys.argv[2], sys.argv[3])
