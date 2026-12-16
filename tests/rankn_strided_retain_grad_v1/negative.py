#!/usr/bin/env python3
"""Use the complete original isolated-evidence controls on the new retained-gradient gate."""
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_autograd_v1/negative.py"
SPECIFICATION=HERE/"negative-edits.json"
ORIGINAL_SHA="7a8dccd06a25b26123ad6ed9cc728ba045504933fe2f1604deb8256a5b05b523"
raw=ORIGINAL.read_bytes();specraw=SPECIFICATION.read_bytes();spec=json.loads(specraw)
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA or spec["original_sha256"]!=ORIGINAL_SHA:
 raise ValueError("entire original isolated negative-control producer")
source=raw
for edit in spec["edits"]:
 before,after=edit["before"].encode(),edit["after"].encode()
 if source.count(before)!=edit["count"] or after in source:raise ValueError("whole counted negative admission adaptation")
 source=source.replace(before,after)
inverse=source
for edit in reversed(spec["edits"]):
 before,after=edit["before"].encode(),edit["after"].encode()
 if inverse.count(after)!=edit["count"]:raise ValueError("whole negative inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse!=raw:raise ValueError("all original private-copy and rejection predicates recovered")
DERIVATION=dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(source).hexdigest(),
 edits_sha256=hashlib.sha256(specraw).hexdigest(),complete_original_inverse=True)
namespace={"__name__":"retained2478_original_negative_predicates","__file__":str(Path(__file__).resolve())}
exec(compile(source,str(HERE/"derived-negative.py"),"exec"),namespace)
def main():
 wrapper=Path(__file__).read_bytes()
 namespace["main"]()
 if ORIGINAL.read_bytes()!=raw or SPECIFICATION.read_bytes()!=specraw or Path(__file__).read_bytes()!=wrapper:
  raise ValueError("every original negative derivation source unchanged")
 output=Path(sys.argv[sys.argv.index("--output")+1])
 (output/"whole-source-inverse.json").write_text(json.dumps(DERIVATION,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
