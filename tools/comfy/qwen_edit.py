"""Qwen-Image-Edit 2511 (GGUF Q3_K_M + Lightning 4 stappen, lokaal, gratis) via ComfyUI.
Houdt hetzelfde personage vast (eigenaar 17 dec 2026: "allemaal andere poppetjes ... gebruik een ander programma").
Geef 1-3 referentiebeelden (bv. het vaste personage) en beschrijf de nieuwe scène.

  python tools/comfy/qwen_edit.py --uit pad.png --ref held.png [--ref ...] --prompt "..." [--w 1664 --h 928] [--seed 1] [--steps 4]
"""
import argparse, json, random, time, urllib.request, uuid
from pathlib import Path

URL = "http://127.0.0.1:8188"
a = argparse.ArgumentParser()
a.add_argument("--uit", required=True); a.add_argument("--prompt", required=True); a.add_argument("--ref", action="append", required=True)
a.add_argument("--w", type=int, default=1664); a.add_argument("--h", type=int, default=928)
a.add_argument("--seed", type=int, default=None); a.add_argument("--steps", type=int, default=4)
A = a.parse_args()


def upload(p):
    g = uuid.uuid4().hex; data = Path(p).read_bytes(); naam = f"qref_{uuid.uuid4().hex[:8]}{Path(p).suffix}"
    body = (f"--{g}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{naam}\"\r\nContent-Type: image/png\r\n\r\n").encode() + data + \
           f"\r\n--{g}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{g}--\r\n".encode()
    r = urllib.request.Request(URL + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={g}"})
    return json.loads(urllib.request.urlopen(r).read())["name"]


g = {
    "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "qwen-image-edit-2511-Q3_K_M.gguf"}},
    "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors", "strength_model": 1.0}},
    "3": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["2", 0], "shift": 3.1}},
    "4": {"class_type": "CFGNorm", "inputs": {"model": ["3", 0], "strength": 1.0}},
    "5": {"class_type": "CLIPLoaderGGUF", "inputs": {"clip_name": "Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf", "type": "qwen_image"}},
    "6": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
}
pos = {"clip": ["5", 0], "prompt": A.prompt, "vae": ["6", 0]}
neg = {"clip": ["5", 0], "prompt": "", "vae": ["6", 0]}
for k, p in enumerate(A.ref[:3], 1):
    g[str(20 + k)] = {"class_type": "LoadImage", "inputs": {"image": upload(p)}}
    g[str(30 + k)] = {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": [str(20 + k), 0], "upscale_method": "lanczos", "megapixels": 1.0, "resolution_steps": 8}}
    pos[f"image{k}"] = [str(30 + k), 0]; neg[f"image{k}"] = [str(30 + k), 0]
g["7"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": pos}
g["8"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": neg}
g["9"] = {"class_type": "EmptySD3LatentImage", "inputs": {"width": A.w, "height": A.h, "batch_size": 1}}
g["10"] = {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": A.seed if A.seed is not None else random.randint(1, 2**31),
                                                 "steps": A.steps, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                                                 "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "denoise": 1.0}}
g["11"] = {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}}
g["12"] = {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": "qwen"}}

t0 = time.time()
pid = json.loads(urllib.request.urlopen(urllib.request.Request(URL + "/prompt", data=json.dumps({"prompt": g}).encode(),
                                                                headers={"Content-Type": "application/json"})).read())["prompt_id"]
while True:
    h = json.loads(urllib.request.urlopen(f"{URL}/history/{pid}").read())
    if pid in h:
        st = h[pid].get("status", {})
        if st.get("status_str") == "error": raise SystemExit("FOUT: " + json.dumps(st)[:1500])
        im = h[pid]["outputs"]["12"]["images"][0]; break
    time.sleep(2)
data = urllib.request.urlopen(f"{URL}/view?filename={im['filename']}&subfolder={im['subfolder']}&type={im['type']}").read()
Path(A.uit).parent.mkdir(parents=True, exist_ok=True); Path(A.uit).write_bytes(data)
print(f"{A.uit} klaar ({time.time() - t0:.0f} s)")
