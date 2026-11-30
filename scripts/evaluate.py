"""Validate frozen selection, merge independently recorded reviews, compute P@K."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    metadata = json.loads((ROOT / "evidence/run_metadata.json").read_text())
    config_bytes = (ROOT / "config.json").read_bytes()
    # Git can convert line endings while preserving the recorded configuration.
    config_hashes = {
        hashlib.sha256(config_bytes).hexdigest(),
        hashlib.sha256(config_bytes.replace(b"\r\n", b"\n")).hexdigest(),
    }
    if metadata["config_sha256"] not in config_hashes:
        raise ValueError("Config changed after retrieval")
    manifest = read_csv(ROOT / "data_manifest.csv")
    by_id = {r["sample_id"]:r for r in manifest}
    reviews = read_csv(ROOT / "evidence/review.csv")
    if len({r["sample_id"] for r in reviews}) != len(reviews):
        raise ValueError("Duplicate review IDs")
    review = {r["sample_id"]:r for r in reviews}
    top = json.loads((ROOT / "evidence/topk_locked.json").read_text())
    if {r['sample_id'] for r in reviews} != {r['sample_id'] for r in top}:
        raise ValueError('Review IDs must match the union of the two frozen top-K lists')
    selected, summary = [], []
    for method in ["baseline", "proposed"]:
        items = sorted([r for r in top if r['method']==method],key=lambda r:r['rank'])
        if [r['rank'] for r in items] != list(range(1,cfg['k']+1)):
            raise ValueError('Invalid ranks or K')
        if len({r['sample_id'] for r in items}) != cfg['k']:
            raise ValueError('Duplicate sample within a method')
        checked = []
        for r in items:
            sid = r['sample_id']
            if by_id[sid]['role'] != 'pool' or by_id[sid]['rights_status'] != 'allowed':
                raise ValueError('Selected sample is not an allowed pool sample')
            label = review[sid]['verified'].strip().lower()
            if label not in {'true','false',''}:
                raise ValueError('Use true, false or blank for unreviewed')
            if label:
                checked.append(dict(review[sid], verified=label))
                selected.append(dict(method=method,rank=r['rank'],sample_id=sid,verified=label,
                                     reference=f'evidence/review.csv; evidence/examples/{method}-{(r["rank"]-1)//8+1:02}.jpg'))
        ntrue = sum(r['verified']=='true' for r in checked)
        scenes = {r['scene_id'] for r in checked if r['scene_id']!='unknown'}
        complete = len(checked)==cfg['k']
        summary.append(dict(method=method,k=cfg['k'],checked=len(checked),correct=ntrue,
                            precision_at_k=ntrue/cfg['k'] if complete else None,
                            scene_groups_estimated=len(scenes),
                            unknown_scene_count=sum(r['scene_id']=='unknown' for r in checked)))
    with (ROOT/'evidence/selected.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['method','rank','sample_id','verified','reference'])
        w.writeheader();w.writerows(selected)
    complete = all(r['checked']==cfg['k'] for r in summary)
    delta = round(100*(summary[1]['precision_at_k']-summary[0]['precision_at_k']),10) if complete else None
    result = dict(status='completed' if complete else 'partial',methods=summary,
                  difference_percentage_points=delta,
                  scene_basis='visual estimates among selected images; source scene IDs unavailable',
                  reviewers=sorted({r.get('reviewer','chưa ghi') for r in reviews}),
                  reviewer_type='See reviewer field in evidence/review.csv')
    (ROOT/'evidence/metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    submission = json.loads((ROOT/'submission.json').read_text(encoding='utf-8-sig'))
    # No team ID or student demo/contribution is invented by this script.
    if not complete:
        submission['status']='partial'
    # Preserve the submission status set after reviewing the assignment requirements.
    (ROOT/'submission.json').write_text(json.dumps(submission,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# Kết quả thực nghiệm','', '| Phương pháp | Đúng / đã kiểm / K | Precision@K | Nhóm cảnh ước lượng | Cảnh chưa rõ |',
           '|---|---:|---:|---:|---:|']
    for r in summary:
        p=f'{100*r["precision_at_k"]:.1f}%' if r['precision_at_k'] is not None else 'Chưa xác minh đủ K'
        lines.append(f'| {r["method"]} | {r["correct"]}/{r["checked"]}/{r["k"]} | {p} | {r["scene_groups_estimated"]} | {r["unknown_scene_count"]} |')
    if delta is not None:
        lines += ['',f'Chênh lệch proposed − baseline: **{delta:+.1f} điểm phần trăm**.']
    lines += ['', 'Các nhóm cảnh là ước lượng từ bối cảnh nhìn thấy, không phải mã chuyến/video đã xác minh.',
              'Người kiểm và ghi chú xác minh được ghi ở cột reviewer trong evidence/review.csv.',
              'Không dùng điểm CLIP làm nhãn đúng/sai. Không suy ra độ hiếm của toàn kho từ top-K.']
    (ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True,indent=2))


if __name__=='__main__':
    main()
