#!/usr/bin/env python3
"""Preserve the sealed manual entry and prepare a branch/path-limited push successor."""
from pathlib import Path
import json
import hashlib

BASE = Path(__file__).resolve().parent
ROOT = BASE / 'package/repository'
CI = 'tools/ci/select_backward60003_reference_v1'
WORKFLOW = '.github/workflows/select-backward60003-reference.yml'
OLD = BASE / 'evidence/manual-v1'
assert not OLD.exists()
OLD.mkdir()
for name, source in {
    'workflow.yml': ROOT / WORKFLOW,
    'verify.py': ROOT / CI / 'verify.py',
    'ci-source-lock.json': ROOT / CI / 'source-lock.json',
    'prepared-contract-pins.json': BASE / 'evidence/prepared-contract-pins.json',
    'README.md': BASE / 'README.md',
    'github-blob-receipts.json': BASE / 'github-blob-receipts.json',
    'upload-plan.json': BASE / 'upload-plan.json',
}.items():
    (OLD / name).write_bytes(source.read_bytes())
raw = (ROOT / WORKFLOW).read_text()
old = "'on':\n  workflow_dispatch: {}\n"
new = "'on':\n  workflow_dispatch: {}\n  push:\n    branches:\n    - codex/hia-native-20261210-closure\n    paths:\n    - tests/rankn_select_backward60003_v2_reference/**\n    - tools/ci/select_backward60003_reference_v1/**\n"
assert raw.count(old) == 1
(ROOT / WORKFLOW).write_text(raw.replace(old, new))
verify = ROOT / CI / 'verify.py'
raw = verify.read_text()
assert raw.count('workflow_is_observed_dispatch_source=True') == 1
verify.write_text(raw.replace('workflow_is_observed_dispatch_source=True', 'workflow_is_observed_trigger_source=True'))
print('Preserved the full sealed manual predecessor and prepared the narrow push successor')
