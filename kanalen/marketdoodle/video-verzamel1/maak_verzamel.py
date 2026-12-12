"""Verzamelvideo Market Doodle (za 12 dec 2026): 16 eigen openbare shorts, best bekeken eerst.
Alleen ffmpeg + bestaande mp4's. Liggend 1920x1080, short in het midden, vervaagde vergrote versie als achtergrond."""
import json, subprocess, re
from pathlib import Path
M = Path(__file__).parent; D = M.parent
# (map, youtube-id, titel zonder emoji) - volgorde = views op 12 dec (hoogste eerst)
SHORTS = [
 ("respawn", "qTNbQnMl2Mk", "What If You Respawned Every Time You Died?"),
 ("schermtijd", "nV7gkvVlwow", "What If Everyone Could See Your Screen Time?"),
 ("gta", "e9bXZ2wQiS0", "What If GTA 6 Was Real Life?"),
 ("nvidia", "3Tk4Cf0zR2w", "What If You Invested $100 in NVIDIA in 1999?"),
 ("kaart", "VUBnhKl4LPw", "What If Your Card Never Declined for 24 Hours?"),
 ("blackfriday", "Lg-Beh3sS7M", "What If Black Friday Never Ended?"),
 ("miljoen", "K8i1CWqi7r8", "What If Everyone Got $1 Million?"),
 ("batterij", "wfX42-2utAM", "What If Your Phone Battery Was Your Life?"),
 ("cyborg", "-tP-eeJUYtU", "What If You Built a Real Cyborg?"),
 ("krachten", "WGVadL3aciY", "What If Your Family Had Superpowers?"),
 ("prijzen", "tZm4GxdZwgY", "What If Prices Doubled Every Hour?"),
 ("miljard", "4RqOmDMXfKo", "What If You Had to Spend $1 Billion in 24 Hours?"),
 ("healthbar", "XkhDxNFu3oo", "What If Real Life Had a Health Bar?"),
 ("leugen", "MmwBMajcbI8", "What If Everyone Had a Lie Detector?"),
 ("saldo", "wxhRCpH1cEc", "What If Everyone Could See Your Bank Account?"),
 ("dollar", "aAyN2icMqqk", "What If You Earned $1 Every Second?"),
]
N = len(SHORTS); TITEL_S = 6.0
def run(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, cwd=M)
def duur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
(M / "seg").mkdir(exist_ok=True)
import shutil; shutil.copy("C:/Windows/Fonts/impact.ttf", M / "font.ttf")  # niet in git (Windows-lettertype)
# titelkaart: wazig beeld uit de best bekeken short + tekst
run("-ss", "6", "-i", str(D / "short-respawn/short-respawn.mp4"), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(TITEL_S),
    "-filter_complex",
    "[0:v]scale=1920:-2,crop=1920:1080,gblur=sigma=28,eq=brightness=-0.18,loop=-1:1:0,trim=0:%s,setpts=N/30/TB,"
    "drawtext=fontfile=font.ttf:text='%d WHAT IF SCENARIOS':fontsize=150:fontcolor=white:borderw=10:bordercolor=black:x=(w-tw)/2:y=330,"
    "drawtext=fontfile=font.ttf:text='THAT WOULD CHANGE YOUR LIFE':fontsize=96:fontcolor=0xFFD23C:borderw=8:bordercolor=black:x=(w-tw)/2:y=530,"
    "fade=t=in:st=0:d=0.4,fade=t=out:st=%s:d=0.4[v]" % (TITEL_S, N, TITEL_S - 0.4), "-map", "[v]", "-map", "1:a", "-t", str(TITEL_S), *ENC, "seg/00.mp4")
hoofdstukken = [("0:00", "Intro")]; t = TITEL_S
for i, (naam, vid, titel) in enumerate(SHORTS, 1):
    src = D / f"short-{naam}/short-{naam}.mp4"; d = duur(src)
    m, s = divmod(int(t), 60); hoofdstukken.append((f"{m}:{s:02d}", titel))
    run("-i", str(src), "-filter_complex",
        "[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,gblur=sigma=30,eq=brightness=-0.12[bg];[b]scale=-2:1080[fg];"
        "[bg][fg]overlay=(W-w)/2:0,"
        f"drawtext=fontfile=font.ttf:text='{i}/{N}':fontsize=110:fontcolor=white:borderw=8:bordercolor=black:x=150:y=80,"
        f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.3:.2f}:d=0.3[v];"
        f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=in:st=0:d=0.2,afade=t=out:st={d-0.3:.2f}:d=0.3[au]",
        "-map", "[v]", "-map", "[au]", "-t", f"{d:.3f}", *ENC, f"seg/{i:02d}.mp4")
    t += duur(M / f"seg/{i:02d}.mp4")
(M / "seg/lijst.txt").write_text("".join(f"file '{p.name}'\n" for p in sorted((M / "seg").glob("*.mp4"))))
run("-f", "concat", "-safe", "0", "-i", "seg/lijst.txt", "-c", "copy", "ruw.mp4")
# luidheid: 2 keer loudnorm naar -14 LUFS, piek -1,5
r = subprocess.run(["ffmpeg", "-i", "ruw.mp4", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], cwd=M, capture_output=True, text=True).stderr
j = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
run("-i", "ruw.mp4", "-c:v", "copy", "-af",
    f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "verzamel1.mp4")
json.dump(dict(hoofdstukken=hoofdstukken, shorts=SHORTS), open(M / "hoofdstukken.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for h in hoofdstukken: print(*h)
print("duur", duur(M / "verzamel1.mp4"))
