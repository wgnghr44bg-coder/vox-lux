"""FLUX.2 Klein 4B (GGUF, lokaal, gratis) via ComfyUI: beeld maken, of hetzelfde personage in een nieuwe scène
door een of meer referentiebeelden mee te geven (eigenaar 16 dec 2026: cartoons met een vast personage, zoals Ink Explainer).

  python tools/comfy/klein.py --uit pad.png --prompt "..." [--ref personage.png [--ref ...]] [--w 1920 --h 1080] [--seed 1] [--steps 4]
"""
import argparse, json, random, time, urllib.request, uuid
from pathlib import Path

URL = "http://127.0.0.1:8188"
a = argparse.ArgumentParser()
a.add_argument("--uit", required=True); a.add_argument("--prompt", required=True)
a.add_argument("--ref", action="append", default=[]); a.add_argument("--w", type=int, default=1920); a.add_argument("--h", type=int, default=1080)
a.add_argument("--seed", type=int, default=None); a.add_argument("--steps", type=int, default=4)
A = a.parse_args()


def upload(p):
    grens = uuid.uuid4().hex; data = Path(p).read_bytes(); naam = f"ref_{uuid.uuid4().hex[:8]}{Path(p).suffix}"
    body = (f"--{grens}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{naam}\"\r\nContent-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{grens}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{grens}--\r\n".encode()
    r = urllib.request.Request(URL + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={grens}"})
    return json.loads(urllib.request.urlopen(r).read())["name"]


g = {
    "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux-2-klein-4b-Q4_K_M.gguf"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b_fp8_mixed.safetensors", "type": "flux2"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
    "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": A.prompt}},
    "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
    "6": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": A.w, "height": A.h, "batch_size": 1}},
    "7": {"class_type": "Flux2Scheduler", "inputs": {"steps": A.steps, "width": A.w, "height": A.h}},
    "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
    "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": A.seed if A.seed is not None else random.randint(1, 2**31)}},
}
pos, neg = ["4", 0], ["5", 0]
for k, p in enumerate(A.ref):
    b = 20 + k * 4
    g[str(b)] = {"class_type": "LoadImage", "inputs": {"image": upload(p)}}
    g[str(b + 1)] = {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": [str(b), 0], "upscale_method": "lanczos", "megapixels": 1.0, "resolution_steps": 16}}
    g[str(b + 2)] = {"class_type": "VAEEncode", "inputs": {"pixels": [str(b + 1), 0], "vae": ["3", 0]}}
    g[str(b + 3)] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": pos, "latent": [str(b + 2), 0]}}
    pos = [str(b + 3), 0]
    g[str(b + 50)] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": neg, "latent": [str(b + 2), 0]}}
    neg = [str(b + 50), 0]
g["10"] = {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": pos, "negative": neg, "cfg": 1.0}}
g["11"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["10", 0], "sampler": ["8", 0], "sigmas": ["7", 0], "latent_image": ["6", 0]}}
g["12"] = {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}}
g["13"] = {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "klein"}}

t0 = time.time()
pid = json.loads(urllib.request.urlopen(urllib.request.Request(URL + "/prompt", data=json.dumps({"prompt": g}).encode(),
                                                                headers={"Content-Type": "application/json"})).read())["prompt_id"]
while True:
    h = json.loads(urllib.request.urlopen(f"{URL}/history/{pid}").read())
    if pid in h:
        st = h[pid].get("status", {})
        if st.get("status_str") == "error": raise SystemExit("FOUT: " + json.dumps(st)[:800])
        im = h[pid]["outputs"]["13"]["images"][0]; break
    time.sleep(1)
data = urllib.request.urlopen(f"{URL}/view?filename={im['filename']}&subfolder={im['subfolder']}&type={im['type']}").read()
Path(A.uit).parent.mkdir(parents=True, exist_ok=True); Path(A.uit).write_bytes(data)
print(f"{A.uit} klaar ({time.time() - t0:.0f} s)")
