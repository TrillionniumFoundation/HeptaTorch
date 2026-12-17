#!/usr/bin/env python3
"""Run the whole frozen2398 entrypoint with strict successor-only image admission."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_autograd_fix_v1/native.py"
ORIGINAL_SHA="a2a8c23616419bbe5ea9a7ab197abf4daaae1222ddb7b212c36c88d3f4300e4e"
ADMISSION_SHA="593d9fd16ca180559938e086e461c5afccc6e3e02ac5ac361db707f7ea5c60f1"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("whole frozen2398 native entrypoint")
edits=(
 ('_HERE.parent/"rankn_strided_autograd_fix_build_v1/admission.py"','_HERE/"admission.py"'),
 ('"b5e2720f1a3dc34b599fec700a7422f8189995ffa9aca4e449ad724b372aae45"','"'+ADMISSION_SHA+'"'),
)
source=raw.decode()
for before,after in edits:
 if source.count(before)!=1 or after in source:raise ValueError("whole counted admission-only entrypoint edit")
 source=source.replace(before,after)
inverse=source
for before,after in reversed(edits):
 if inverse.count(after)!=1:raise ValueError("whole entrypoint inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw:raise ValueError("complete original entrypoint inverse")
ENTRYPOINT_DERIVATION=dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
 edits=[dict(before=a,after=b,count=1) for a,b in edits],complete_original_inverse=True)
namespace={"__name__":"chain2414_original2398_entrypoint","__file__":str(Path(__file__).resolve())}
exec(compile(source,str(HERE/"derived-entrypoint.py"),"exec"),namespace)
for key,value in namespace.items():
 if not key.startswith("__"):globals()[key]=value
if __name__=="__main__":main()
