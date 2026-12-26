"""Exact three-entry finalizer bridge; original methods remain available by inverse."""
import json,pathlib
EDITS=json.loads((pathlib.Path(__file__).with_name("EXACT_EDITS.json")).read_bytes())
def apply(raw,direction):
    result=raw
    rows=EDITS if direction else list(reversed(EDITS))
    for row in rows:
        before=row["old" if direction else "new"].encode()
        after=row["new" if direction else "old"].encode()
        if result.count(before)!=1:raise ValueError("exact single finalizer bridge span")
        result=result.replace(before,after,1)
    return result
def transform(raw):return apply(raw,True)
def inverse(raw):return apply(raw,False)
