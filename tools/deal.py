"""Render a 9:16 deal video (SunSeek night/sun style) from one deal in the SunSeek feed.

Usage: python3 tools/deal.py deal.json da|en OUTNAME
deal.json = one deal object from KV namespace sunseek-feed, key "feed" (.deals[]).
Optional voice-over: VOICE=recording.m4a (video is extended to fit it).
Writes OUT/OUTNAME.mp4 and OUT/OUTNAME-cover.png. Prints the caption facts as JSON.
"""
import json, sys, os, re, math, random, subprocess, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
import cairocffi as cairo
from render import hexc, font, wrap
from video import pill, reveal_lines, voice_seconds, _encoder, FPS, url_cta, url_focus, end_brand
from scene import W, H, SAFE_L, SAFE_R, ease, make_grain, make_vignette, overlay, NightScene, brand_top, end_card, content_alpha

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
        checked = f"Pris set {v.day}. {months[v.month-1]} kl. {v:%H.%M}"
        dkk = int(round(d["price"] * EUR_DKK / 5.0) * 5)
        price_big, price_small = f"ca.\u00a0{dkk:,}\u00a0kr.".replace(",", "."), f"tur/retur · omregnet fra {d['price']}\u00a0€"
        dest = DEST_DA.get(d["dest"], d["dest"]); frm = AIRPORT.get(d["from"], (d["from"],))[0]
    else:
        checked = f"Price seen {v.day} {v:%b} at {v:%H:%M} CET"
        price_big, price_small = f"€{d['price']}", "return"
        dest = d["dest"]; frm = AIRPORT.get(d["from"], (d["from"], d["from"]))[1]
    return dict(dest=dest, frm=frm, trip=trip.strip(), stops=stops, checked=checked,
                price_big=price_big, price_small=price_small, airline=d.get("airline", ""), endsAt=d["endsAt"])

def render(d, lang, name, dur=10.0, voice=None):
    en = lang != "da"   # house ending (Keston, 21 Dec 2026): thesunseek.com moment, then only the brand
    if dur == 10.0: dur = 11.0
    dur = max(dur, voice_seconds(voice) + 3.6)
    brand = "Prisfejl.dk · en del af SunSeek" if lang == "da" else "SunSeek"
    f = facts(d, lang)
    eyebrow = (f"Flytilbud fra {f['frm']}" if lang == "da" else f"Flight deal from {f['frm']}").upper()
    detail = f"{f['trip']}" + (f" · {f['stops']}" if f['stops'] else "")
    bag = "Uden indchecket bagage" if lang == "da" else "Checked bag not included"
    warn = "Prisen kan være væk nu." if lang == "da" else "This fare may be gone now."
    btn = "Få den gratis søndagsmail" if lang == "da" else "Get the free Sunday email"
    end_sub = "En del af SunSeek\nGratis søndagsmail · thesunseek.com" if lang == "da" else "More deals every Sunday\nthesunseek.com"
    seed = sum(map(ord, d.get("id", name)))
    sc = NightScene(seed=seed, scene="city" if d.get("scene") == "city" else "coast")
    grain = make_grain(seed); vig = make_vignette()
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10)); font(tmp, "Lora", 150); dl = wrap(tmp, f["dest"], SAFE_R - SAFE_L)
    p = _encoder(name, voice); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for fr in range(int(FPS * dur)):
        t = fr / FPS; c = cairo.Context(s); sc.draw(c, t)
        ca = content_alpha(t, dur, fade=0.35, lead=3.6)
        if ca > 0:
            c.push_group()
            brand_top(c, brand, 1)
            y = 230
            a = 1; font(c, "Poppins SemiBold", 38); c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.move_to(SAFE_L, y + 38); c.show_text(eyebrow)
            y = reveal_lines(c, dl, SAFE_L, y + 46, 150, "Lora", "#F6F2E9", -9, t, step=0.14, lh=1.06)  # visible from frame 0
            a = 1; y += 30                                        # price is on screen from the first frame, with a short pop
            if a > 0:
                font(c, "Poppins SemiBold", 136 * (1 + 0.07 * math.sin(math.pi * max(0.0, min(1.0, (t - 0.25) / 0.5))))); c.set_source_rgba(*hexc("#FFC24A")[:3], a); c.move_to(SAFE_L, y + 136); c.show_text(f["price_big"])
                font(c, "Poppins", 46); c.set_source_rgba(*hexc("#DCE3F2")[:3], a); c.move_to(SAFE_L, y + 136 + 66); c.show_text(f["price_small"])
            y += 136 + 66 + 30
            y = reveal_lines(c, [detail, bag, f["checked"]], SAFE_L, y, 44, "Poppins", "#DCE3F2", 1.1, t, step=0.2, lh=1.45, rise=14)
            a = ease((t - 1.9) / 0.5); font(c, "Poppins", 36); y += 66
            if a > 0: c.set_source_rgba(*hexc("#FFC24A")[:3], 0.9 * a); c.move_to(SAFE_L, y); c.show_text(warn)
            pill(c, btn, SAFE_L, y + 36, ease((t - 2.3) / 0.45), size=38)
            url_cta(c, "thesunseek.com", SAFE_L, y + 36 + 76 + 104, t - 2.65, size=72)
            c.pop_group_to_source(); c.paint_with_alpha(ca)
        fa = 1.0 - ease((t - (dur - 1.05)) / 0.25)
        if fa > 0:
            c.push_group()
            if en: url_focus(c, t, dur - 3.3, "thesunseek.com")
            else: url_focus(c, t, dur - 3.3, "thesunseek.com", eyebrow="FÅ DEN GRATIS SØNDAGSMAIL", note="Gratis · hver søndag kl. 19.00")
            c.pop_group_to_source(); c.paint_with_alpha(fa)
        end_brand(c, t, dur - 0.85, "SunSeek" if en else "Prisfejl.dk", sub=None if en else "en del af SunSeek")
        overlay(c, t, grain, vig, FPS)
        s.flush(); p.stdin.write(bytes(s.get_data()))
        if fr == int(FPS * 6): s.write_to_png(f"{OUT}/{name}-cover.png")
    p.stdin.close(); p.wait()
    print(json.dumps(f, ensure_ascii=False))

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    render(d, sys.argv[2], sys.argv[3], voice=os.environ.get("VOICE"))
