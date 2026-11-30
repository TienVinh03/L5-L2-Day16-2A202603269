"""Freeze two top-K lists before visual verification. Never writes verified labels."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import torch
import transformers
from PIL import Image, ImageDraw, ImageOps
from transformers import CLIPModel, CLIPProcessor

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def features(output):
    # Transformers 4 returns a tensor; version 5 returns a pooling output.
    value = output if isinstance(output, torch.Tensor) else output.pooler_output
    return torch.nn.functional.normalize(value.float(), dim=-1)


def contact_sheets(rows, folder, prefix, per_page=8):
    folder.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(rows), per_page):
        part = rows[start:start + per_page]
        sheet = Image.new("RGB", (1440, ((len(part)+1)//2)*450), "white")
        draw = ImageDraw.Draw(sheet)
        for i, r in enumerate(part):
            x, y = (i % 2)*720, (i//2)*450
            with Image.open(ROOT / r["local_path"]) as im:
                pic = ImageOps.contain(ImageOps.exif_transpose(im).convert("RGB"), (714, 410))
                sheet.paste(pic, (x, y))
            draw.text((x+4,y+412), f"{start+i+1}: {r['sample_id']}", fill="black")
            draw.text((x+4,y+430), r.get("method", "blind verification"), fill="black")
        sheet.save(folder / f"{prefix}-{start//per_page+1:02}.jpg", quality=94)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-size", type=int, default=32)
    args = ap.parse_args()
    config_bytes = (ROOT / "config.json").read_bytes().replace(b"\r\n", b"\n")
    cfg = json.loads(config_bytes)
    samples = json.loads((ROOT / "data/samples.json").read_text(encoding="utf-8"))
    pool = sorted([r for r in samples if r["role"] == "pool"], key=lambda r:r["sample_id"])
    if len(pool) < cfg["k"]:
        raise ValueError("Pool is smaller than K")
    torch.manual_seed(cfg["seed"])
    np.random.seed(cfg["seed"])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = CLIPModel.from_pretrained(cfg["model"], revision=cfg["revision"]).to(device).eval()
    processor = CLIPProcessor.from_pretrained(cfg["model"], revision=cfg["revision"])
    texts = [cfg["baseline"]] + cfg["positive"] + cfg["negative"]
    vectors = []
    with torch.inference_mode():
        text_input = processor(text=texts, return_tensors="pt", padding=True).to(device)
        text_vectors = features(model.get_text_features(**text_input)).cpu().numpy()
        for start in range(0, len(pool), args.batch_size):
            images = []
            for r in pool[start:start+args.batch_size]:
                with Image.open(ROOT / r["local_path"]) as im:
                    images.append(ImageOps.exif_transpose(im).convert("RGB"))
            inputs = processor(images=images, return_tensors="pt").to(device)
            vectors.append(features(model.get_image_features(**inputs)).cpu().numpy())
            print(f"Encoded {min(start+args.batch_size,len(pool))}/{len(pool)} on {device}", flush=True)
    image_vectors = np.concatenate(vectors)
    scores = image_vectors @ text_vectors.T
    baseline = scores[:,0]
    npos = len(cfg["positive"])
    proposed = scores[:,1:1+npos].mean(1) - scores[:,1+npos:].max(1)
    ranked = []
    for method, values in [("baseline",baseline),("proposed",proposed)]:
        order = sorted(range(len(pool)), key=lambda i:(-float(values[i]),pool[i]["sample_id"]))
        for rank, i in enumerate(order,1):
            ranked.append(dict(method=method,rank=rank,sample_id=pool[i]["sample_id"],score=float(values[i])))
    top = [r for r in ranked if r["rank"] <= cfg["k"]]
    top_path = ROOT / "evidence/topk_locked.json"
    if top_path.exists():
        existing = json.loads(top_path.read_text(encoding="utf-8"))
        if [(r['method'],r['rank'],r['sample_id']) for r in existing] != [(r['method'],r['rank'],r['sample_id']) for r in top]:
            raise RuntimeError("Locked top-K differs. Keep existing experiment intact and use a new checkout.")
    write_csv(ROOT / "evidence/ranking.csv",ranked)
    top_path.write_text(json.dumps(top,indent=2),encoding="utf-8")
    by_id = {r["sample_id"]:r for r in pool}
    unique = sorted({r["sample_id"] for r in top},key=lambda sid:hashlib.sha256(("blind16"+sid).encode()).hexdigest())
    # Labels remain blank until a human or visual reviewer has inspected each image.
    review_path = ROOT / "evidence/review.csv"
    if not review_path.exists():
        write_csv(review_path,[dict(sample_id=sid,verified="",reason="",scene_id="unknown",reviewer="") for sid in unique])
    contact_sheets([by_id[sid] for sid in unique],ROOT / "outputs/private","review")
    for method in ["baseline","proposed"]:
        contact_sheets([dict(by_id[r["sample_id"]],method=method) for r in top if r["method"]==method],
                       ROOT / "evidence/examples",method)
    metadata = dict(python=platform.python_version(),torch=torch.__version__,transformers=transformers.__version__,
                    numpy=np.__version__,device=device,gpu=torch.cuda.get_device_name(0) if device=='cuda' else None,
                    config_sha256=hashlib.sha256(config_bytes).hexdigest(),
                    pool_sha256=hashlib.sha256('\n'.join(r['sample_id'] for r in pool).encode()).hexdigest(),
                    pool_size=len(pool),topk_unique=len(unique),seed=cfg['seed'],model=cfg['model'],revision=cfg['revision'])
    (ROOT/'evidence/run_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    np.savez_compressed(ROOT/'data/features.npz',images=image_vectors,text=text_vectors)
    print(metadata,flush=True)


if __name__ == '__main__':
    main()
