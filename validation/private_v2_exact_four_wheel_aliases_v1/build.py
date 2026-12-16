"""Retain the original custodian and derive exactly two explicit alias clauses."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/workspace/scratch/26f138161a0c/build_integration_resume_v6/f64-wide2448/basis/tests/rankn_float_copysign_v1/reference_environment.py')
SHA='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
EDITS=[
    dict(before='need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1, "ordinary singly-linked private file")',
         after='need(stat.S_ISREG(current.st_mode) and (current.st_nlink == 1 or exact_current_wheel_alias(path, current)), "ordinary private file with only the four exact wheel aliases")',count=1),
    dict(before='all_regular_files=True, all_single_link=True, all_private_inodes_unique=True,',
         after='all_regular_files=True, all_single_link=False, all_other_private_files_single_link=True,\n                exact_preserved_wheel_aliases=exact_current_wheel_alias_proof(), all_private_inodes_unique=True,',count=1),
]
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
raw=SOURCE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
text=raw.decode()
for edit in EDITS:
    assert text.count(edit['before'])==edit['count'] and edit['after'] not in text
    text=text.replace(edit['before'],edit['after'])
derived=text.encode()
for edit in reversed(EDITS):
    assert text.count(edit['after'])==edit['count'];text=text.replace(edit['after'],edit['before'])
assert text.encode()==raw
(ROOT/'original_reference_environment.py').write_bytes(raw)
(ROOT/'derived_reference_environment.py').write_bytes(derived)
manifest=dict(schema='heptatorch.private-v2.exact-four-wheel-aliases.source-inverse.v1',original=identity(raw),derived=identity(derived),edits=EDITS,
    every_original_source_byte_recovered=True,all_other_original_predicates_preserved=True,historical_reports_modified=False)
(ROOT/'source-inverse.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
print(json.dumps(manifest,sort_keys=True))
