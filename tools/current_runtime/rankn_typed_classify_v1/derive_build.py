"""Reconstruct the complete cold builder and prove its whole inverse."""
import argparse
import hashlib
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA256 = '0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213'
CHANGES = (('protocol60026', 'protocol60027'), ('021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb', '4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d'), ('logical_not_builder_compose', 'typed_classify_builder_compose'), ('heptatorch.rankn-logical-not.build.v1', 'heptatorch.rankn-typed-classify.build.v1'), ('rankn-logical-not-v2', 'rankn-typed-classify-v1'), ('"hianot"', '"hiaclass"'))

def verify():
    raw = ORIGINAL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA256
    current = raw.decode()
    for before, after in CHANGES:
        assert current.count(before) == 1 and after not in current
        current = current.replace(before, after)
    inverse = current
    for before, after in reversed(CHANGES):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before)
    assert inverse.encode() == raw
    assert (HERE / "build.py").read_bytes() == current.encode()
    recorded = json.loads((HERE / "build-derivation.json").read_text())
    assert recorded["original_sha256"] == ORIGINAL_SHA256
    assert recorded["derived_sha256"] == hashlib.sha256(current.encode()).hexdigest()
    assert recorded["changes"] == [dict(before=a, after=b) for a,b in CHANGES]
    return recorded

if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(verify(), sort_keys=True))
