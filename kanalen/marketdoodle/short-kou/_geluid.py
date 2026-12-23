def geluid():
    """geen zoemer, geen watergeluid: ting bij de thermometer, klik bij de sleutel, ting bij het ijs, plof bij Santa, hap bij de koekjes"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); klik = _fade(_drukste(_laad("klik"), 0.3)); plof = _fade(_drukste(_laad("plof"), 0.4)); hap = _fade(_drukste(_laad("hap"), 0.5))
    zet_(T_MIN40, "ting", ting, 0.35, "hud")
    zet_(T_START, "klik", klik, 0.4, "auto")
    zet_(T_IJS, "ting", ting, 0.35, "ijsblok")
    zet_(T_BOOMIJS, "ting", ting, 0.35, "boomijs")
    zet_(T_SLEE, "ting", ting, 0.35, "slee-ijs")
    zet_(T_KLIM + 0.55, "plof", plof, 0.4, "santa")
    zet_(T_ATE, "hap", hap, 0.35, "bord")
    zet_(T_ZAK + 0.3, "plof", plof, 0.35, "zak")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
