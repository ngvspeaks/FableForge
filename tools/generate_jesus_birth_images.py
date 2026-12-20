# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - scene image generator (local SDXL via ComfyUI API, RTX 4050 friendly).
Two-pass "hires fix": base render -> latent upscale x1.5 -> refine (denoise 0.5) -> tiled VAE decode.
  16:9 : 1344x768  -> 2016x1152   storage/jesus_birth/images/<key>.png
  9:16 : 768x1344  -> 1152x2016   storage/jesus_birth/images/<key>_v.png
Usage:
  python tools/generate_jesus_birth_images.py                 # all missing images
  python tools/generate_jesus_birth_images.py manger --seed 7 # (re)generate one image with a new seed
Needs ComfyUI running on 127.0.0.1:8188 with sd_xl_base_1.0.safetensors in models/checkpoints.
"""
import os
import sys
import json
import time
import shutil
import argparse
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://127.0.0.1:8188"
COMFY_OUT = r"C:\Users\NIBIN G VARGHESE\ComfyUI_windows_portable\ComfyUI\output"
CKPT = "sd_xl_base_1.0.safetensors"


def workflow(prompt, neg, w, h, seed, prefix):
    """Base render -> pixel lanczos upscale x1.5 -> light img2img refine (denoise 0.35). Avoids latent-upscale smear."""
    tiles = {"tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": S.NEGATIVE + neg, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
              "latent_image": ["4", 0], "seed": seed, "steps": 32, "cfg": 7.0,
              "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
        "6": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["5", 0], "vae": ["1", 2], **tiles}},
        "7": {"class_type": "ImageScaleBy", "inputs": {"image": ["6", 0], "upscale_method": "lanczos", "scale_by": 1.5}},
        "8": {"class_type": "VAEEncodeTiled", "inputs": {"pixels": ["7", 0], "vae": ["1", 2], **tiles}},
        "10": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
               "latent_image": ["8", 0], "seed": seed + 1, "steps": 20, "cfg": 6.0,
               "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 0.35}},
        "11": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["10", 0], "vae": ["1", 2], **tiles}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": prefix}},
    }


def post(path, data):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(URL + path, timeout=10) as r:
        return json.loads(r.read())


def generate(key, vertical, seed):
    w, h = (768, 1344) if vertical else (1344, 768)
    dest = os.path.join(S.IMG_DIR, f"{key}{'_v' if vertical else ''}.png")
    prompt, neg = S.IMAGES[key]
    if vertical:
        prompt = "vertical portrait composition, subject centered, " + prompt
    t0 = time.time()
    pid = post("/prompt", {"prompt": workflow(prompt, neg, w, h, seed, f"jesus_birth/{key}")})["prompt_id"]
    while True:
        time.sleep(2)
        hist = get(f"/history/{pid}")
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st)[:800])
            if st.get("completed"):
                break
    img = hist[pid]["outputs"]["9"]["images"][0]
    src = os.path.join(COMFY_OUT, img["subfolder"], img["filename"])
    shutil.copyfile(src, dest)
    print(f"  {os.path.basename(dest)}  seed={seed}  {time.time() - t0:.0f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--vertical", action="store_true", help="only with explicit keys: make the 9:16 version")
    a = ap.parse_args()
    os.makedirs(S.IMG_DIR, exist_ok=True)
    get("/system_stats")  # fail fast if ComfyUI is down

    if a.keys:
        jobs = [(k, a.vertical) for k in a.keys]
        force = True
    else:
        jobs = [(k, False) for k in S.IMAGES] + [(k, True) for k in S.SHORT_IMAGES]
        force = False
    for i, (k, v) in enumerate(jobs):
        dest = os.path.join(S.IMG_DIR, f"{k}{'_v' if v else ''}.png")
        if os.path.exists(dest) and not force:
            continue
        seed = a.seed if a.seed is not None else 1225 + 17 * list(S.IMAGES).index(k) + (500 if v else 0)
        generate(k, v, seed)


if __name__ == "__main__":
    main()
