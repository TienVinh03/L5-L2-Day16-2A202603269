"""Inventory public Drive folders, download originals, and record provenance."""
import argparse
import csv
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import gdown
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "1Jr9deXKCq8qmtY1ljo8fsvIFpS8LfLKG": "180anhGiaoThongBinhThuong",
    "1jjD1BGxkRXxMjemgEqrA5iJAnUbcKicp": "838 ảnh đạt chuẩn",
    "1rD0XzjG7JytrmjhU58BdjfPtzq9bfFfC": "Biển báo + đèn giao thông",
    "1In-cG7jnUPmdoFvoGgfqZRgS2G9JXQiH": "caKHo",
}


def write_csv(path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def download(row):
    ext = Path(row["path"]).suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        return dict(row, download_status="non_image")
    dest = ROOT / "data" / "images" / (row["file_id"] + ext)
    dest.parent.mkdir(parents=True, exist_ok=True)
    error = ""
    for attempt in range(3):
        try:
            if not dest.exists():
                r = requests.get(
                    "https://drive.usercontent.google.com/download",
                    params={"id": row["file_id"], "export": "download"}, timeout=45,
                )
                r.raise_for_status()
                if "text/html" in r.headers.get("Content-Type", ""):
                    raise ValueError("Drive returned an HTML page instead of an original image")
                temp = dest.with_suffix(".tmp")
                temp.write_bytes(r.content)
                with Image.open(temp) as im:
                    im.verify()
                temp.replace(dest)
            with Image.open(dest) as im:
                w, h = im.size
                pixels = im.convert("RGB")
                pixel_hash = hashlib.sha256(f"{w}x{h}:".encode() + pixels.tobytes()).hexdigest()
            return dict(row, download_status="ok", local_path=dest.relative_to(ROOT).as_posix(),
                        sha256=hashlib.sha256(dest.read_bytes()).hexdigest(), pixel_sha256=pixel_hash,
                        width=w, height=h)
        except Exception as e:
            error = str(e)
            time.sleep(attempt + 1)
    return dict(row, download_status="failed", error=error)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-listing", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    records, source_status = [], []
    for fid, name in SOURCES.items():
        cache = ROOT / "data" / f"listing-{fid}.json"
        try:
            if cache.exists() and not args.refresh_listing:
                rows = json.loads(cache.read_text(encoding="utf-8"))
            else:
                files = gdown.download_folder(id=fid, skip_download=True, quiet=True,
                                             use_cookies=False, timeout=45)
                rows = [dict(folder_id=fid, file_id=f.id, path=f.path) for f in files]
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
            records.extend(rows)
            source_status.append(dict(folder_id=fid, name=name, listed_files=len(rows),
                                      status="listed" if rows else "no_files_publicly_visible"))
        except Exception as e:
            source_status.append(dict(folder_id=fid, name=name, status="error", error=str(e)))
    (ROOT / "evidence" / "source_status.json").write_text(
        json.dumps(source_status, ensure_ascii=False, indent=2), encoding="utf-8")
    # A Drive file can occur in more than one folder. Keep every provenance record,
    # but transfer its original bytes only once.
    unique_files = {r["file_id"]: r for r in records}
    downloaded = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = {pool.submit(download, r): r for r in unique_files.values()}
        for i, future in enumerate(as_completed(pending), 1):
            item = future.result()
            downloaded[item["file_id"]] = item
            if i % 50 == 0 or item["download_status"] == "failed":
                print(f"Downloaded {i}/{len(pending)}; latest={item['download_status']}", flush=True)
    result = [dict(downloaded[r["file_id"]], **r) for r in records]
    (ROOT / "data" / "inventory.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    good = [r for r in result if r["download_status"] == "ok"]
    # Exact decoded-pixel duplicates cannot inflate the retrieval pool.
    by_hash = {}
    for r in sorted(good, key=lambda r: (r["file_id"], r["folder_id"], r["path"])):
        by_hash.setdefault(r["pixel_sha256"], r)
    canonical = sorted(by_hash.values(), key=lambda r: r["pixel_sha256"])
    # Development inspection is selected deterministically before retrieval.
    # Remaining near duplicates are a documented limitation, not assumed independent.
    pilot_path = ROOT / "evidence" / "pilot_ids.json"
    pilot_ids = set(json.loads(pilot_path.read_text()) if pilot_path.exists() else [])
    pilot_hashes = {r["pixel_sha256"] for r in good if r["file_id"] in pilot_ids}
    for i, r in enumerate(canonical):
        r["sample_id"] = "img-" + r["pixel_sha256"][:16]
        r["role"] = "dev" if int(r["pixel_sha256"][:8],16) % 10 == 0 or r["pixel_sha256"] in pilot_hashes else "pool"
    (ROOT / "data" / "samples.json").write_text(
        json.dumps(canonical, ensure_ascii=False, indent=2), encoding="utf-8")
    hash_to_id = {r['pixel_sha256']:r['sample_id'] for r in canonical}
    write_csv(ROOT / 'evidence/source_inventory.csv', [dict(
        folder_id=r['folder_id'], file_id=r['file_id'], source_path=r['path'],
        download_status=r['download_status'], sha256=r.get('sha256',''),
        canonical_sample_id=hash_to_id.get(r.get('pixel_sha256'),'')) for r in result])
    manifest = []
    for r in canonical:
        manifest.append(dict(
            sample_id=r["sample_id"], source_name=SOURCES[r["folder_id"]],
            source_url="https://drive.google.com/file/d/" + r["file_id"] + "/view",
            source_version="snapshot-2026-11-30", source_item_id=r["file_id"],
            access_date="2026-11-30", license_ref="User permission recorded in evidence/rights.md; no blanket public license asserted",
            rights_status="allowed", approved_use="Day16 lab and public illustrative images, user confirmation 2026-11-30",
            rights_checked_on="2026-11-30", rights_checked_by="user-confirmed; recorded by Codex",
            share_allowed="yes", transformations="none; exact decoded-pixel deduplication",
            checksum="sha256:" + r["sha256"], role=r["role"], group_id="unknown"))
    write_csv(ROOT / "data_manifest.csv", manifest)
    stats = dict(listed_records=len(records), valid_image_records=len(good),
                 unique_images=len(canonical), dev=sum(r["role"] == "dev" for r in canonical),
                 pool=sum(r["role"] == "pool" for r in canonical),
                 failed=sum(r["download_status"] == "failed" for r in result))
    (ROOT / "evidence" / "data_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(stats, flush=True)


if __name__ == "__main__":
    main()
