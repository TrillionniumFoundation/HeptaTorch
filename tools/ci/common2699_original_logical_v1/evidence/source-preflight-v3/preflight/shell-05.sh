python3.12 -I -S -B tools/ci/split_evidence16_v1.py \
  --archive "$RUNNER_TEMP/hia2699-original-artifact/evidence.tar.gz" \
  --output "$RUNNER_TEMP/hia2699-original-parts"
python3.12 -I -S -B - <<'PYOUT'
import json, os
from pathlib import Path
root = Path(os.environ['RUNNER_TEMP']) / 'hia2699-original-parts'
report = json.loads((root / 'report.json').read_bytes())
assert report['status'] == 'PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY'
parts = sorted(p for p in root.glob('part-*') if p.is_dir())
assert 1 <= len(parts) <= 16
assert [p.name for p in parts] == [f'part-{i:02d}' for i in range(1, len(parts)+1)]
assert all((p / f'archive.{p.name}.bin').is_file() for p in parts)
with open(os.environ['GITHUB_OUTPUT'], 'a') as stream:
    stream.write(f'parts={len(parts)}\n')
PYOUT
