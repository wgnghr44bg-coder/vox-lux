
# ---------- video 11: Berkshire na Buffett (zinnummers = script.txt, zie bronnen.md) ----------
def KAP(nr, titel):                                     # hoofdstuktitel linksboven (geen apart scherm: geen stilstand)
    def g(img, t):
        d = ImageDraw.Draw(img, "RGBA"); a = ease(t / 0.5) * (1 - ease((t - 3.2) / 0.6))
        if a <= 0: return
        d.rectangle([90, 150, 104, 250], fill=ORANJE + (int(255 * a),))
        txt(d, (130, 150), f"CHAPTER {nr}", font(BOLD, 34), ORANJE, a)
        txt(d, (130, 190), titel.upper(), font(BLACK, 60), WIT, a)
    return g
def LAAG(s_, sub=None, kleur=WIT, size=110): return lambda img, t: groot(img, t, s_, kleur, y=860, size=size, sub=sub)
BN = lambda v: f"${v:,.0f}B"
YB = "Source: Yahoo Finance, daily closing prices"
SHOTS = [
 # --- opening ---
 (0.0, fasen(portret("premiere", 0.6), [(0, GR("$350 BILLION+", "in cash. Who decides now?", ORANJE, 160))])),
 (ZR(1) - 0.15, fasen(F("geld", (1.0, 1.1), 0.5, pan=(0.4, 0.5, 0.6, 0.5)), [(1, ON("Berkshire Hathaway's cash pile")), (2, GR("60 YEARS", "Buffett decided", WIT, 160))])),
 (ZR(3) - 0.15, fasen(portret("abel"), [(3, LT("GREG ABEL", "CEO, Berkshire Hathaway")), (4, ON("What does Berkshire become without Buffett?"))])),
 (ZR(5) - 0.15, lijst("meeting2025", "Three questions", [(5, "What will he do with the cash?"), (6, "Where does Buffett's fortune go?"), (7, "Will Berkshire change?")])),
 (ZR(8) - 0.15, fasen(F("omaha", (1.08, 1.0), 0.5), [(8, ON("What Abel controls, and 3 signs to watch"))])),
 # --- h1 ---
 (ZR(9) - 0.15, fasen(F("omaha2", (1.0, 1.1), 0.5), [(9, KAP(1, "What happened")), (10, ON("Berkshire: Buffett died peacefully, Tuesday Dec. 1")), (11, GR("96", "years old", WIT, 220))])),
 (ZR(12) - 0.15, fasen(F("omaha4", (1.0, 1.1), 0.6), [(12, LT("OMAHA, NEBRASKA", "Berkshire's home town"))])),
 (ZR(13) - 0.15, fasen(F("kiewit", (1.0, 1.1), 0.6, pan=(0.5, 0.6, 0.5, 0.4)), [(13, ON("Kiewit Plaza: Berkshire's small head office")), (14, GR("~$1.2 TRILLION", "Berkshire's market value", ORANJE, 150))])),
 (ZR(15) - 0.15, fasen(F("nyse", (1.0, 1.1), 0.5, grijs=True), [(15, ON("Many expected a crash")), (16, GR("IT DID NOT", None, WIT, 170)), (17, GR("-0.9%", "class B, after hours on the day of the news", ROOD, 180))])),
 (ZR(18) - 0.15, koersgrafiek("brkb", "2026-11-02", "2026-12-04", "BERKSHIRE (CLASS B)", "Daily close in US dollars, Nov. 2 to Dec. 4, 2026", YB,
                              markers=[("2026-12-01", "Buffett dies")], labels=[("2026-12-04", 1700, 330, "$581.95", GROEN)], teken=0.85, kleur=GROEN, eind_label=False)),
 (ZR(19) - 0.15, fasen(F("meeting2025", (1.0, 1.1), 0.5), [(19, GR("WHY SO CALM?", None, ORANJE, 150)), (20, ON("Buffett had already handed over the job"))])),
 (ZR(21) - 0.15, fasen(F("omaha4", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(21, GR("JAN. 1, 2026", "Greg Abel becomes CEO", WIT, 150)), (22, GR("11 MONTHS", "to watch him", ORANJE, 170))])),
 # --- h2 ---
 (ZR(23) - 0.15, fasen(F("looms", (1.0, 1.12), 0.6, grijs=True), [(23, KAP(2, "The dumbest stock")), (24, ON("Early 1960s: a struggling textile company in New England"))])),
 (ZR(25) - 0.15, fasen(F("mill", (1.0, 1.1), 0.55), [(25, ON("Losing the fight against cheaper rivals (illustration: an old New Bedford mill)"))])),
 (ZR(26) - 0.15, fasen(F("certificaat", (1.0, 1.12), 0.55), [(26, EN(GR("UNDER $8", "per share", ORANJE, 190), ST("ILLUSTRATION: AN OLD STOCK CERTIFICATE", DONKER))), (27, GR("1965", "Buffett takes control", WIT, 200)), (28, ON('Later: "the dumbest stock I ever bought"'))])),
 (ZR(29) - 0.15, fasen(F("geico", (1.0, 1.1), 0.55), [(29, ON("He turned it into something else")), (30, LT("INSURANCE", "premiums come in long before claims are paid"))])),
 (ZR(31) - 0.15, fasen(F("bnsf", (1.0, 1.12), 0.55), [(31, ON("Whole businesses, and big pieces of famous ones")), (32, LT("RAILROADS", "BNSF"))])),
 (ZR(32) + 1.0, fasen(F("sees", (1.0, 1.1), 0.55), [(32, LT("CANDY", "See's Candies"))])),
 (ZR(32) + 2.2, fasen(F("nfm", (1.0, 1.1), 0.55), [(32, LT("FURNITURE", "Nebraska Furniture Mart"))])),
 (ZR(33) - 0.15, fasen(F("nyse2", (1.0, 1.1), 0.5), [(33, ON("Two kinds of shares: class A was never split")), (34, GR("~$870,000", "one class A share", ORANJE, 170)), (35, ON("That is what Greg Abel now runs"))])),
 # --- h3 ---
 (ZR(36) - 0.15, fasen(portret("abel"), [(36, KAP(3, "Who is Greg Abel?")), (37, LAAG("64 YEARS OLD", None, WIT, 120))])),
 (ZR(38) - 0.15, fasen(F("edmonton", (1.0, 1.1), 0.6), [(38, LT("EDMONTON, CANADA", "where Abel grew up")), (39, ON("He started as an accountant"))])),
 (ZR(40) - 0.15, fasen(F("omaha3", (1.08, 1.0), 0.55, pan=(0.6, 0.5, 0.4, 0.5)), [(40, LT("BERKSHIRE HATHAWAY ENERGY", "power plants and power lines")), (41, ON("Buffett picked him as successor years ago"))])),
 (ZR(42) - 0.15, koersgrafiek("brkb", "2025-12-31", "2026-12-04", "BERKSHIRE (CLASS B) IN 2026", "Daily close in US dollars, Dec. 31, 2025 to Dec. 4, 2026", YB,
                              markers=[("2026-01-02", "Abel CEO")], labels=[("2026-12-04", 1700, 800, "+15.8%", GROEN)], teken=0.85, kleur=GROEN, eind_label=False)),
 (ZR(43) + 2.5, balken([("Berkshire B", 15.8), ("S&P 500", 6.6)], "2026 SO FAR", "Change from Dec. 31, 2025 to Dec. 4, 2026, percent", YB,
                       lambda v: f"+{v:.1f}%", [43.6, 44], hl=0, kleur=GROEN, schaal=18)),
 (ZR(45) - 0.15, fasen(portret("kuvisit", 0.7), [(45, ON("One difference nobody can change")), (46, ON("60 years of trust in one man"))])),
 (ZR(47) - 0.15, fasen(F("omaha2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(47, ON("Now they have to trust another one"))])),
 # --- h4 ---
 (ZR(48) - 0.15, fasen(F("geld2", (1.0, 1.1), 0.5), [(48, KAP(4, "The cash pile")), (49, GR("$350 BILLION+", "cash and short-term investments, Sept. 30", ORANJE, 150))])),
 (ZR(50) - 0.15, fasen(F("treasury", (1.0, 1.1), 0.55), [(50, LT("US TREASURY BILLS", "where most of it sits")), (51, ON("More than the whole market value of most S&P 500 companies"))])),
 (ZR(52) - 0.15, lijst("treasury2", "Abel's three choices", [(53, "Buy a giant company"), (54, "Buy back Berkshire's own shares"), (56, "Pay a dividend")])),
 (ZR(57) - 0.15, fasen(F("oval", (1.0, 1.08), 0.55), [(57, ON("Buffett: waiting for the right moment")), (58, ON("For years: prices too high"))])),
 (ZR(59) - 0.15, fasen(F("treasury2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(59, GR("THE PILE GREW", None, ORANJE, 150)), (60, ON("So far: no giant deal from Abel either"))])),
 # --- h5 ---
 (ZR(61) - 0.15, fasen(F("huis", (1.0, 1.1), 0.6), [(61, KAP(5, "Buffett's fortune")), (61.4, ON("Buffett's house in Omaha")), (62, GR("~$156 BILLION", "his Berkshire stock", ORANJE, 150))])),
 (ZR(63) - 0.15, fasen(F("westomaha", (1.0, 1.1), 0.5, pan=(0.5, 0.4, 0.5, 0.6)), [(63, GR("GIVEN AWAY", "almost all of it", WIT, 160)), (64, ON("July letter: to four family foundations")), (65, GR("BY END OF 2034", None, ORANJE, 150))])),
 (ZR(66) - 0.15, fasen(F("omaha5", (1.0, 1.1), 0.55), [(66, ON("Foundations run by Susan, Howard and Peter")), (67, ON("They steer the money, they don't keep it"))])),
 (ZR(68) - 0.15, fasen(F("geld2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(68, ON("He started giving before he died")), (69, GR("~$5.5 BILLION", "in shares, mid-November", ORANJE, 150))])),
 (ZR(70) - 0.15, fasen(F("nyse2", (1.08, 1.0), 0.45, pan=(0.6, 0.5, 0.4, 0.5)), [(70, GR("VOTING POWER", None, WIT, 150)), (71, ON("Slowly spreads out as shares are given away"))])),
 # --- h6 ---
 (ZR(72) - 0.15, fasen(F("certificaat", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(72, KAP(6, "The dividend question")), (73, GR("10 CENTS", "the dividend of 1967", ORANJE, 180)), (74, GR("NEVER AGAIN", None, ROOD, 160))])),
 (ZR(75) - 0.15, fasen(F("selectusa", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(75, ON("His reason was simple")), (76, ON("He could do more with each dollar than shareholders"))])),
 (ZR(77) - 0.15, doc("24/7 Wall St. · Dec. 5, 2026", "Analyst sees an opening for Berkshire to pay dividends",
                     ["Buffett's voting bloc is being given away", "Less of a barrier for investors", "to ask for cash dividends", "Nothing announced by Berkshire"], mark=2, achter="geico", mark_na=78)),
 # --- h7 ---
 (ZR(80) - 0.15, fasen(F("applepark", (1.0, 1.1), 0.55), [(80, KAP(7, "The famous stocks")), (81, ON("Abel's first shareholder letter: four names")), (82, LT("APPLE", "holding"))])),
 (ZR(82) + 0.9, fasen(F("coke", (1.0, 1.1), 0.55), [(82, LT("AMERICAN EXPRESS · COCA-COLA · MOODY'S", "holdings"))])),
 (ZR(83) - 0.15, fasen(F("nyse", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5), grijs=True), [(83, LAAG("FOR DECADES", "little trading, Abel said", WIT, 120)), (84, ON("For now: Buffett's portfolio"))])),
 # --- h8 ---
 (ZR(85) - 0.15, lijst("westomaha", "What to watch", [(85.2, "1. Annual report, end of February"), (85.45, "2. A big deal"), (85.7, "3. A dividend")])),
 (ZR(87) - 0.15, fasen(F("kiewit", (1.08, 1.0), 0.5, pan=(0.5, 0.4, 0.5, 0.6)), [(87, ON("Buybacks? How much cash is still waiting?"))])),
 (ZR(89) - 0.15, fasen(F("bnsf", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(89, ON("Spending the cash: the clearest sign of who he is"))])),
 (ZR(91) - 0.15, fasen(F("omaha3", (1.0, 1.08), 0.5, grijs=True), [(91, GR("END OF AN ERA?", "if Berkshire ever pays a dividend again", WIT, 140))])),
 (ZR(92) - 0.15, fasen(F("geld", (1.0, 1.1), 0.45, pan=(0.5, 0.4, 0.5, 0.6)), [(92, GR("NOT FINANCIAL ADVICE", None, WIT, 110)), (94, GR("TRUST ABEL, OR SELL?", "$350 billion. Your call.", ORANJE, 130))])),
 (Z[-1][1] + 0.4, slot_fade("omaha", "Trust Abel with $350 billion, or sell before his first big move?")),
]
SHOTS.sort(key=lambda x: x[0])
