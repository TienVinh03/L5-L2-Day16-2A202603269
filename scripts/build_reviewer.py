"""Build an offline, single-file reviewer embedding the 39 selected originals."""
import base64
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    # Suggestions remain the initial AI review, even after importing team labels.
    with (ROOT / 'evidence/codex_initial_review.csv').open(encoding='utf-8-sig', newline='') as f:
        reviews = list(csv.DictReader(f))
    samples = {r['sample_id']:r for r in json.loads((ROOT/'data/samples.json').read_text(encoding='utf-8'))}
    with (ROOT/'data_manifest.csv').open(encoding='utf-8-sig', newline='') as f:
        manifest = {r['sample_id']:r for r in csv.DictReader(f)}
    hard = {1,14,23,25,33,34,36}
    items = []
    for i, r in enumerate(reviews, 1):
        p = ROOT / samples[r['sample_id']]['local_path']
        items.append(dict(id=r['sample_id'],number=i,hard=i in hard,ai=r,
                          url=manifest[r['sample_id']]['source_url'],
                          image='data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()))
    template = (ROOT/'scripts/reviewer_template.html').read_text(encoding='utf-8')
    payload = json.dumps(items, ensure_ascii=False).replace('<','\\u003c')
    (ROOT/'review_day16_B.html').write_text(template.replace('__REVIEW_DATA__',payload),encoding='utf-8')
    print(f'Built review_day16_B.html: {len(items)} originals; {(ROOT/"review_day16_B.html").stat().st_size/1e6:.2f} MB')


if __name__ == '__main__':
    main()
