#!/usr/bin/env python3
"""Fresh two-case clone oracle through the complete fixed actual24 collector."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/common2711_f64_seed_version_probe_v1/reference.py"
ORIGINAL_SHA = "948abede8a38607d6df27dda4d9919ef29d7c6675aa6090b69f4c3f1052ce962"


def derive():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire fixed actual24 collector")
    edits = [
        ("        identity = helper.identity(tensor)\n",
         "        identity = helper.identity(tensor)\n"
         "        identity['retains_grad'] = bool(tensor.retains_grad)\n", 1),
        ("    target = leaf if sample['target'] == 'direct' else (-leaf if sample['target'] == 'neg' else leaf.clone())\n",
         "    pin.need(sample['target'] == 'clone' and sample['memory_format'] == 1\n"
         "             and sample['opcode'] in (18,143), 'explicit two-case fresh clone scope')\n"
         "    target = leaf.clone() if sample['opcode'] == 18 else leaf.clone(memory_format=torch.preserve_format)\n", 1),
        ("retain_graph=True", "retain_graph=False", 3),
        ("'heptatorch.f64-seed-version-boundary.'", "'heptatorch.f64-clone-smoke.'", 1),
        ("'and len(rows) == fixed[\"cases\"] == 24'",
         "'and len(rows) == fixed[\"cases\"] == 2'", 1),
        ("'and sum(len(row[\"actions\"]) for row in rows) == fixed[\"calls\"] == 96,'",
         "'and sum(len(row[\"actions\"]) for row in rows) == fixed[\"calls\"] == 8,'", 1),
        ("                  cases=24, events=96, backward_calls=72, numerical_qualification_granted=False,",
         "                  cases=2, events=8, backward_calls=6, numerical_qualification_granted=False,", 1),
    ]
    source = raw.decode()
    for before, after, count in edits:
        if source.count(before) != count or after in source:
            raise ValueError("one complete fresh two-case oracle specialization")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        if inverse.count(after) != count:
            raise ValueError("one complete original oracle inverse")
        inverse = inverse.replace(after, before)
    if inverse.encode() != raw or ORIGINAL.read_bytes() != raw:
        raise ValueError("every original actual24 collector byte restores")
    return source, dict(original_sha256=ORIGINAL_SHA,
        effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits],
        complete_original_file_inverse=True, actual_Torch_retention_metadata_added=True,
        fresh_reference_population=2, actual_events=8, actual_backward_calls=6,
        complete_original_Torch_member_lock_and_EOF_predicates_preserved=True,
        full_wheel_or_installation_custody_claimed_here=False,
        numerical_native_qualification_claimed=False)


source, WHOLE_ORACLE_DERIVATION = derive()
scope = dict(__name__="f64_clone_smoke_complete_original_oracle", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(ORIGINAL) + ":fresh-two-clone-cases", "exec", dont_inherit=True, optimize=0), scope)
main = scope["main"]
if __name__ == "__main__":
    main()
