"""Restore the frozen manifest without changing its data split or source listing."""
import argparse
import csv
import hashlib
import json
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path, PureWindowsPath

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_image(path, row):
    expected = row['checksum'].removeprefix('sha256:')
    if checksum(path) != expected:
        raise ValueError(f"Original SHA256 mismatch for {row['sample_id']}")
    with Image.open(path) as image:
        width, height = image.size
        pixel_hash = hashlib.sha256(
            f'{width}x{height}:'.encode() + image.convert('RGB').tobytes()
        ).hexdigest()
    if row['sample_id'] != 'img-' + pixel_hash[:16]:
        raise ValueError(f"Pixel SHA256 mismatch for {row['sample_id']}")
    return width, height, pixel_hash


def restore_image(row, source, cached_paths):
    extension = PureWindowsPath(source['source_path']).suffix.lower()
    destination = ROOT / 'data/images' / (row['source_item_id'] + extension)
    expected = row['checksum'].removeprefix('sha256:')
    cached = cached_paths.get(expected)
    transfer = 'existing'
    if not destination.exists():
        temporary = destination.with_suffix(destination.suffix + '.part')
        if cached:
            shutil.copy2(cached, temporary)
            validate_image(temporary, row)
            temporary.replace(destination)
            transfer = 'local_cache'
        else:
            for attempt in range(3):
                try:
                    response = requests.get(
                        'https://drive.usercontent.google.com/download',
                        params={'id': row['source_item_id'], 'export': 'download'},
                        timeout=30,
                    )
                    response.raise_for_status()
                    if 'text/html' in response.headers.get('Content-Type', ''):
                        raise ValueError('Drive returned HTML instead of an image')
                    temporary.write_bytes(response.content)
                    validate_image(temporary, row)
                    temporary.replace(destination)
                    transfer = 'download'
                    break
                except (requests.RequestException, ValueError, OSError):
                    if attempt == 2:
                        raise
                    time.sleep(attempt + 1)
    width, height, pixel_hash = validate_image(destination, row)
    sample = dict(
        folder_id=source['folder_id'], file_id=row['source_item_id'],
        path=source['source_path'], download_status='ok',
        local_path=destination.relative_to(ROOT).as_posix(), sha256=expected,
        pixel_sha256=pixel_hash, width=width, height=height,
        sample_id=row['sample_id'], role=row['role'],
    )
    return sample, transfer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-dir', type=Path, action='append', default=[])
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    rows = read_csv(ROOT / 'data_manifest.csv')
    inventory = read_csv(ROOT / 'evidence/source_inventory.csv')
    by_file_id = {row['file_id']: row for row in inventory}
    if len({row['sample_id'] for row in rows}) != len(rows):
        raise ValueError('Duplicate manifest sample IDs')
    wanted_names = {
        PureWindowsPath(by_file_id[row['source_item_id']]['source_path']).name
        for row in rows
    }
    wanted_checksums = {row['checksum'].removeprefix('sha256:') for row in rows}
    cached_paths = {}
    for folder in args.cache_dir:
        if not folder.is_dir():
            raise ValueError(f'Cache directory does not exist: {folder}')
        for path in folder.rglob('*'):
            if path.is_file() and path.name in wanted_names:
                digest = checksum(path)
                if digest in wanted_checksums:
                    cached_paths.setdefault(digest, path)
    print(f'Found {len(cached_paths)}/{len(rows)} originals in local caches', flush=True)
    (ROOT / 'data/images').mkdir(parents=True, exist_ok=True)
    samples, errors, transfers = [], [], {}
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        pending = {
            executor.submit(restore_image, row, by_file_id[row['source_item_id']], cached_paths): row
            for row in rows
        }
        for index, future in enumerate(as_completed(pending), 1):
            row = pending[future]
            try:
                sample, transfer = future.result()
                samples.append(sample)
                transfers[transfer] = transfers.get(transfer, 0) + 1
            except Exception as error:
                errors.append(dict(sample_id=row['sample_id'], error=str(error)))
            if index % 50 == 0 or index == len(rows):
                print(f'Checked {index}/{len(rows)}; successful={len(samples)}; failed={len(errors)}', flush=True)
    report = dict(expected=len(rows),successful=len(samples),transfers=transfers,errors=errors)
    (ROOT / 'data/restore_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if errors:
        raise SystemExit('Some originals could not be restored. See data/restore_report.json and retry.')
    samples.sort(key=lambda row: row['pixel_sha256'])
    pool_ids = sorted(row['sample_id'] for row in samples if row['role'] == 'pool')
    metadata = json.loads((ROOT / 'evidence/run_metadata.json').read_text(encoding='utf-8'))
    pool_hash = hashlib.sha256('\n'.join(pool_ids).encode()).hexdigest()
    if pool_hash != metadata['pool_sha256']:
        raise ValueError('Restored pool differs from recorded retrieval snapshot')
    temporary = ROOT / 'data/samples.json.part'
    temporary.write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(ROOT / 'data/samples.json')
    print(json.dumps(dict(restored=len(samples), pool=len(pool_ids), pool_sha256=pool_hash), indent=2))


if __name__ == '__main__':
    main()
