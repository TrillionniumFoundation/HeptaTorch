"""Whole original producer with exact complete inverse and fixed unary specialization."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_mixed_compare_v1/reference.py'
ORIGINAL_SHA256 = '264dd66689b1e1939d9c3abbde251477ac5cd6f905e21001b7f5c1c1793fcc38'
DERIVED_SHA256 = 'f3d821b891ddc52660d9fd61eaf28abc23001485f3687ed2a4d880d80a352269'
EDITS = (('(\'observed["dtype"] == common_dtype\', \'observed["dtype"] == "torch.bool"\')', '(\'observed["dtype"] == common_dtype\', \'observed["dtype"] == "torch.bool"\'), (\'getattr(torch, operation)(tensors[0], tensors[1])\', \'getattr(torch, operation)(tensors[0])\')', 1), ("'heptatorch.rankn-mixed-compare.'", "'heptatorch.rankn-logical-not.'", 1), ("('1029', '1125')", '(\'and len(rows) == fixed["cases"] == 1029\', \'and len(rows) == fixed["cases"] == 731\')', 1), ("('2058', '6750')", '(\'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058\', \'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 731\')', 1), ('result = getattr(torch, operation)(tensors[0], tensors[1])', 'result = getattr(torch, operation)(tensors[0])', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original producer identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact unary specialization site")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact unary inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("every byte of the entire original producer restores")
scope = dict(__name__="logical_not_complete_reference_py", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / 'derived-reference.py'), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_mixed_compare_v1/reference.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
collect = scope['collect']
main = scope['main']

if __name__ == "__main__":
    main()
