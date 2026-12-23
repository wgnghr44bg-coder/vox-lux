# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_COOL, I_AUTO, I_DAD = zi("Christmas morning"), zi("Whoa"), zi("Dad tries"), zi("Not on")
I_TUIN, I_DAK, I_FOHN, I_SCHOOR, I_MOM, I_LENTE, I_SLOT = zi("In the backyard"), zi("Up on the roof"), zi("Does anybody"), zi("So Santa"), zi("He ate"), zi("His sleigh"), zi("Would you")
def Zs(i): return Z[i][0] - 0.1
T_MIN40 = kw(I_OPEN, "minus", -0.2); T_GOOI = 0.15; T_SNEEUW = kw(I_OPEN, "snow", -0.45)   # 23 dec: beeld 1 = het water is al in de lucht
T_START = kw(I_AUTO, "start", -0.25); T_IJS = kw(I_AUTO, "frozen", -0.3)
T_BOOMIJS = kw(I_TUIN, "now", -0.2)   # 23 dec: ijs al bij "now", anders te kort in beeld
T_SLEE = kw(I_DAK, "frozen", -0.3)
T_KLIM = kw(I_SCHOOR, "climbs", -0.2); T_WARM = kw(I_SCHOOR, "warms", -0.2)
T_ATE = kw(I_MOM, "ate", -0.15)
I_IN = zi("So Santa is"); T_ZAK = kw(I_IN, "moving", -0.25)
T_VRAAG = Zs(I_SLOT) + 0.05
SC = [dict(t=0, naam="veranda"), dict(t=Zs(I_AUTO), naam="oprit"), dict(t=Zs(I_TUIN), naam="tuin"), dict(t=Zs(I_DAK), naam="dak"),
      dict(t=Zs(I_SCHOOR), naam="kamer"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"veranda": "veranda", "oprit": "oprit", "tuin": "tuin", "dak": "dak", "kamer": "kamer", "slot": "kamer"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "you" and T_SNEEUW <= t < Zs(I_AUTO): return True
    if naam == "dad" and T_IJS <= t < Zs(I_DAD): return True
    if naam == "santa" and T_SLEE <= t < Zs(I_SCHOOR): return True
    if naam == "mom" and T_ATE <= t: return True
    return False
def BOOS(naam, t):
    if naam == "dad" and Zs(I_DAD) <= t: return True
    return False

# ---------- thermometer (de regel) ----------
def graden(t):
    return -40   # 23 dec: de regel staat vanaf beeld 1 in beeld
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.35); g = graden(t)
    y0 = 40 - (1 - p) * 320; bx = (60, y0, W - 60, y0 + 190)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(30, 60, 110), outline=INK, width=6)
    # thermometer-icoon
    tx = bx[0] + 85; d.rounded_rectangle((tx - 18, bx[1] + 28, tx + 18, bx[1] + 140), 18, fill=(255, 255, 255), outline=INK, width=5)
    d.ellipse((tx - 32, bx[1] + 118, tx + 32, bx[1] + 178), fill=(90, 180, 255), outline=INK, width=5)
    d.rectangle((tx - 8, bx[1] + 108 if g is not None else bx[1] + 60, tx + 8, bx[1] + 130), fill=(90, 180, 255))
    d.text((bx[0] + 165, bx[1] + 60), "CHRISTMAS MORNING", font=font(FB, 40), fill=(255, 215, 80), anchor="lm", stroke_width=3, stroke_fill=INK)
    tekst = "-40°" if g is not None else "..."; flits_ = g is not None and t - T_MIN40 < 0.6 and int(t * 8) % 2 == 0
    d.text((bx[0] + 165, bx[1] + 128), tekst, font=font(FB, 84), fill=(150, 220, 255) if not flits_ else (255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=INK)
    for k in range(3):                                                         # sneeuwvlokjes rechts
        fx, fy = bx[2] - 70 - k * 95, bx[1] + 128 + 10 * math.sin(t * 2 + k)
        for a in range(3):
            r = math.radians(a * 60); d.line((fx - 26 * math.cos(r), fy - 26 * math.sin(r), fx + 26 * math.cos(r), fy + 26 * math.sin(r)), fill=(255, 255, 255), width=6)
    SCHERM.append("CHRISTMAS MORNING"); SCHERM.append(tekst); STAAT.add("hud"); WACHT.plaats("hud", bx, op="beeld")
    if g is not None: STAAT.add("min40")
BELLEN = []; HUDBOX = []

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    GROND.clear(); uit = []
    if n == "veranda":
        x, y = POS["jij_veranda"]
        g = ("hoek", -20, 150) if t < Zs(I_COOL) else "armen-open"   # 23 dec: arm blijft omhoog zolang de mok er is, zodat de boog uit de mok komt
        uit.append(("you", x, y, schaal("veranda", "you", y), g, -0.4, None))
    if n == "oprit":
        x, y = POS["papa_oprit"]
        g_d = ("hoek", -20, 100) if t < T_IJS else ("hoofdhanden" if t < Zs(I_DAD) else "armen-open")
        uit.append(("dad", x, y, schaal("oprit", "dad", y), g_d, 0.4, None))
    if n == "dak":
        x, y = POS["santa_dak"]; uit.append(("santa", x, y, schaal("dak", "santa", y), "armen-open" if Zs(I_FOHN) <= t else ("hoek", -16, 30), 0.4, None))
    if n in ("kamer", "slot") and (n == "slot" or t >= T_KLIM):
        sx, sy = santa_kamer(t); GROND["santa"] = POS["haard_vloer"]
        g_s = ("hoek", -60, 60) if T_WARM <= t < Zs(I_MOM) else ("duim" if Zs(I_LENTE) <= t else ("hoek", -16, 30))
        if n == "kamer" and t < T_WARM: g_s = ("hoek", -30, 30)
        uit.append(("santa", sx, sy, schaal("kamer", "santa", POS["haard_vloer"]), g_s, 0.3, None))
        if n == "kamer" and t >= Zs(I_MOM) - 0.4:
            x, y = POS["mama_kamer"]; uit.append(("mom", x, y, schaal("kamer", "mom", y), "wijslinks", -0.5, None))
    return uit
def santa_kamer(t):
    """Santa valt uit de schoorsteen (van boven de haard) naar de vloer voor de haard"""
    x, vloer = POS["santa_kamer"]
    if t < T_KLIM: return x, -400
    g = min(1.0, (t - T_KLIM) / 0.7)
    return x, POS["haard_top"] + (vloer - POS["haard_top"]) * g * g

# ---------- tekeningen ----------
def ijsblok(img, box, g=1.0, naam="ijsblok", op="vloer"):
    """doorzichtig blauw ijsblok over box (x0,y0,x1,y1); g = hoe ver het is gegroeid (0..1, van onder naar boven)"""
    if g <= 0: return
    x0, y0, x1, y1 = box; top = y1 - (y1 - y0) * min(1.0, g)
    laag = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
    d.rounded_rectangle((x0, top, x1, y1), 26, fill=(170, 225, 255, 150), outline=(60, 120, 180, 255), width=7)
    d.line((x0 + 30, top + 30, x0 + 30, y1 - 40), fill=(255, 255, 255, 200), width=10)
    d.line((x0 + 55, top + 30, x0 + 55, top + (y1 - top) * 0.4), fill=(255, 255, 255, 160), width=6)
    d.polygon([(x1 - 60, top + 20), (x1 - 25, top + 20), (x1 - 80, top + 120)], fill=(255, 255, 255, 140))
    if g >= 1:
        for k in range(5):                                                  # ijspegels aan de onderkant van de bovenrand
            px = x0 + 50 + k * (x1 - x0 - 100) / 4; d.polygon([(px - 14, top + 4), (px + 14, top + 4), (px, top + 60)], fill=(225, 245, 255, 220), outline=(60, 120, 180, 255))
    img.paste(laag, (0, 0), laag)
    WACHT.plaats(naam, (x0, top, x1, y1), op=op); STAAT.add(naam)
def stoom(img, x, y, t):
    d = ImageDraw.Draw(img)
    for k in range(3):
        f = (t * 0.8 + k / 3) % 1; yy = y - f * 120; a = int(255 * (1 - f))
        d.arc((x - 30 + k * 18, yy - 40, x + 10 + k * 18, yy), 90, 270, fill=(255, 255, 255), width=6)
    STAAT.add("stoom")
def waterboog(img, hx, hy, t):
    """het hete water vliegt in een boog uit de mok en wordt in de lucht sneeuw"""
    g = (t - T_GOOI) / 0.9
    if g < 0: return
    d = ImageDraw.Draw(img); doel = POS["sneeuwwolk"]; rng = np.random.default_rng(3)
    for k in range(26):
        f = k / 25
        if f > g: break
        px = hx + (doel[0] - hx) * f + rng.uniform(-10, 10); py = hy + (doel[1] - hy) * f - math.sin(math.pi * f) * 260 + rng.uniform(-10, 10)
        sneeuw_ = t >= T_SNEEUW or f > 0.55
        if sneeuw_:
            r = 10 + 8 * f; d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255), outline=(170, 200, 230), width=2)
        else:
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(90, 170, 240), outline=(40, 90, 160), width=2)
    STAAT.add("water-boog")
    if t >= T_SNEEUW - 0.1:
        sneeuwwolk(img, t)
def sneeuwwolk(img, t):
    """witte poederwolk + dwarrelende sneeuw op de plek waar het water was"""
    d = ImageDraw.Draw(img); cx, cy = POS["sneeuwwolk"]; g = min(1.0, (t - T_SNEEUW + 0.1) / 0.5)
    rng = np.random.default_rng(7)
    for k in range(9):
        a = k / 9 * 2 * math.pi; r = 60 + 50 * g
        bx_, by_ = cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.5; rr = 50 + 30 * g
        d.ellipse((bx_ - rr, by_ - rr, bx_ + rr, by_ + rr), fill=(250, 252, 255), outline=(180, 205, 235), width=3)
    for k in range(40):
        fx = cx + rng.uniform(-260, 260); val = (t - T_SNEEUW) * rng.uniform(120, 220) + rng.uniform(0, 300)
        fy = cy + val % 650; r = rng.uniform(5, 10)
        d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255), outline=(170, 200, 230), width=1)
    WACHT.plaats("sneeuw", (cx - 260, cy - 120, cx + 260, cy + 650), op="beeld"); STAAT.add("sneeuw")
def kerstboom(img, x, vloer, h=480, b=300):
    d = ImageDraw.Draw(img); d.rectangle((x - 22, vloer - 60, x + 22, vloer), fill=(120, 72, 40), outline=INK, width=5)
    for k, (yb, br) in enumerate(((vloer - 54, b), (vloer - 54 - h * 0.28, b * 0.78), (vloer - 54 - h * 0.52, b * 0.55))):
        top = yb - h * 0.42
        d.polygon([(x - br / 2, yb), (x + br / 2, yb), (x, top)], fill=(40, 110, 70), outline=INK, width=6)
        d.line((x - br / 2 + 10, yb - 4, x + br / 2 - 10, yb - 4), fill=(255, 255, 255), width=8)                # sneeuwrand
    for (dx, dy, kl) in ((-60, -110, (240, 70, 70)), (50, -180, (255, 215, 80)), (-25, -260, (90, 170, 240)), (65, -95, (255, 215, 80)), (10, -330, (240, 70, 70))):
        d.ellipse((x + dx - 14, vloer + dy - 14, x + dx + 14, vloer + dy + 14), fill=kl, outline=INK, width=3)
    st = vloer - 54 - h * 0.52 - h * 0.42; d.regular_polygon((x, st, 30), 5, fill=(255, 215, 80), outline=INK)
    WACHT.plaats("boom", (x - b / 2, st - 30, x + b / 2, vloer), op="gazon"); STAAT.add("boom")
    return (x - b / 2 - 40, st - 60, x + b / 2 + 40, vloer + 10)
def slee(img, x, vloer, breed=520, op="dak"):
    """Santa's slee (zelf getekend): rode bak op gouden glijders, zak cadeaus erin"""
    d = ImageDraw.Draw(img); s = breed / 520
    def P(a, b): return (x + a * s, vloer + b * s)
    d.line([P(-260, -10), P(220, -10)], fill=(220, 170, 40), width=int(14 * s)); d.arc([P(180, -70), P(280, 0)], 270, 90, fill=(220, 170, 40), width=int(14 * s))
    for a in (-170, 110): d.line([P(a, -10), P(a, -60)], fill=(220, 170, 40), width=int(12 * s))
    d.polygon([P(-250, -60), P(170, -60), P(210, -150), P(150, -200), P(-180, -200), P(-250, -260), P(-270, -140)], fill=(160, 30, 45), outline=INK)
    d.line([P(-250, -60), P(170, -60), P(210, -150), P(150, -200), P(-180, -200), P(-250, -260), P(-270, -140), P(-250, -60)], fill=INK, width=int(7 * s))
    d.line([P(-220, -110), P(160, -110)], fill=(255, 215, 80), width=int(10 * s))
    d.ellipse([P(-150, -330), P(60, -170)], fill=(150, 100, 60), outline=INK, width=int(7 * s))                       # zak
    for (a, b_, kl) in ((-120, -250, (70, 170, 90)), (-30, -290, (60, 140, 220))):
        d.rounded_rectangle([P(a, b_), P(a + 70, b_ + 70)], 8, fill=kl, outline=INK, width=int(5 * s))
    box = (x - 280 * s, vloer - 330 * s, x + 290 * s, vloer); WACHT.plaats("slee", box, op=op); STAAT.add("slee"); return box
def bord(img, x, vloer, vol):
    d = ImageDraw.Draw(img); d.ellipse((x - 90, vloer - 34, x + 90, vloer + 6), fill=(250, 250, 250), outline=INK, width=6)
    if vol:
        for k, dx in enumerate((-45, 0, 45, -22, 22)):
            yy = vloer - 30 - (18 if k > 2 else 0); d.ellipse((x + dx - 28, yy - 16, x + dx + 28, yy + 12), fill=(200, 140, 70), outline=INK, width=4)
            d.ellipse((x + dx - 6, yy - 6, x + dx + 2, yy + 2), fill=(70, 40, 30))
        STAAT.add("koekjes")
    else:
        for dx, dy in ((-40, -18), (10, -22), (35, -14), (-10, -12)): d.ellipse((x + dx - 6, vloer + dy - 5, x + dx + 6, vloer + dy + 5), fill=(200, 140, 70))
        STAAT.add("bord-leeg")
    WACHT.plaats("bord", (x - 90, vloer - 80, x + 90, vloer + 6), op="vloer"); STAAT.add("bord")
def zak(img, x, vloer, t):
    """Santa zet zijn grote zak neer: hij trekt in"""
    g = min(1.0, (t - T_ZAK) / 0.4)
    if g < 0: return
    y = vloer - (1 - g) ** 2 * 500; d = ImageDraw.Draw(img)
    d.ellipse((x - 120, y - 250, x + 120, y), fill=(150, 100, 60), outline=INK, width=7)
    d.polygon([(x - 40, y - 240), (x + 40, y - 240), (x + 60, y - 300), (x - 60, y - 300)], fill=(150, 100, 60), outline=INK)
    d.line((x - 45, y - 245, x + 45, y - 245), fill=(170, 20, 40), width=12)
    WACHT.plaats("zak", (x - 120, y - 300, x + 120, y), op="vloer"); STAAT.add("zak")

def vuur(img, t):
    """vlammen in de haard (bewegen)"""
    d = ImageDraw.Draw(img); cx, vl = 540, 1150
    for k, (dx, h, kl) in enumerate(((-90, 150, (255, 160, 40)), (0, 210, (255, 190, 50)), (85, 160, (255, 160, 40)), (-40, 110, (255, 230, 110)), (40, 120, (255, 230, 110)))):
        hh = h * (0.85 + 0.15 * math.sin(t * 9 + k * 1.7)); w = 60 + (h > 140) * 25
        d.polygon([(cx + dx - w, vl), (cx + dx + w, vl), (cx + dx + 10 * math.sin(t * 7 + k), vl - hh)], fill=kl, outline=(120, 40, 20))
    STAAT.add("vuur")
def sneeuwval(img, t, n=45):
    """vallende sneeuw over het hele beeld (beweging)"""
    d = ImageDraw.Draw(img); rng = np.random.default_rng(11)
    for k in range(n):
        x0 = rng.uniform(0, W); v = rng.uniform(80, 160); y = (rng.uniform(0, H) + t * v) % H; x = x0 + 20 * math.sin(t * 1.5 + k)
        r = rng.uniform(4, 9); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
def kerstmuts(img, naam, x, y, s, t):
    """23 dec: echte kerstmuts (rode punt, witte rand, pompon) óp het hoofd van Santa (hoedwachter: rand sluit aan op de bovenkant van het hoofd)"""
    S = s * ps.C[naam].get("groot", 1.0); hx, hy = hoofd(naam, x, y, s); d = ImageDraw.Draw(img); zw = 6 * math.sin(t * 3)
    tip = (hx + 78 * S + zw, hy - 105 * S)
    d.polygon([(hx - 56 * S, hy - 36 * S), (hx + 56 * S, hy - 36 * S), (hx + 40 * S, hy - 95 * S), tip], fill=(170, 20, 40), outline=INK)
    d.line([(hx - 56 * S, hy - 36 * S), (hx - 10 * S, hy - 110 * S), (hx + 40 * S, hy - 95 * S), tip], fill=INK, width=max(3, int(5 * S)))
    d.polygon([(hx - 56 * S, hy - 36 * S), (hx - 10 * S, hy - 110 * S), (hx + 40 * S, hy - 95 * S), tip, (hx + 56 * S, hy - 36 * S)], fill=(170, 20, 40))
    d.rounded_rectangle((hx - 66 * S, hy - 52 * S, hx + 66 * S, hy - 22 * S), int(14 * S), fill=(250, 250, 250), outline=INK, width=max(3, int(5 * S)))
    r = 16 * S; d.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=(250, 250, 250), outline=INK, width=max(2, int(4 * S)))
    STAAT.add("kerstmuts"); WACHT.plaats("kerstmuts", (hx - 66 * S, hy - 110 * S, tip[0] + r, hy - 22 * S), op=f"aan:{naam}", punt=(hx, hy - 40 * S))
def gedachte(img, t):
    """23 dec: tekstwachter 'sleigh' in de kamer: denkwolk boven Santa met de bevroren slee"""
    g = ps.ease((t - Zs(I_LENTE)) / 0.3)
    if g <= 0: return
    d = ImageDraw.Draw(img); cx, cy, r = 770, 760, 175 * g
    for (dx, dy, rr) in ((-0.55, 0.85, 0.16), (-0.75, 1.15, 0.09)):
        d.ellipse((cx + dx * 175 - rr * 175, cy + dy * 175 - rr * 175, cx + dx * 175 + rr * 175, cy + dy * 175 + rr * 175), fill=(255, 255, 255), outline=INK, width=5)
    d.ellipse((cx - r * 1.2, cy - r, cx + r * 1.2, cy + r), fill=(255, 255, 255), outline=INK, width=6)
    if g >= 0.9:
        sb = slee(img, cx, cy + 70, breed=230, op="beeld"); ijsblok(img, (sb[0] - 12, sb[1] - 18, sb[2] + 12, sb[3] + 6), 1.0, naam="slee-ijs", op="beeld")
    WACHT.plaats("denkwolk", (cx - r * 1.2, cy - r, cx + r * 1.2, cy + r), op="beeld"); STAAT.add("denkwolk")
