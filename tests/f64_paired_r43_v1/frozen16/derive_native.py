#!/usr/bin/env python3
"""Replay and invert the explicit controller transformation."""
import argparse,hashlib,json
from pathlib import Path
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument("--basis",type=Path,required=True)
p.add_argument("--derivation",type=Path,required=True)
p.add_argument("--output",type=Path,required=True)
a=p.parse_args()
assert all(x.is_absolute() for x in (a.basis,a.derivation,a.output))
assert not a.output.exists() and a.output.parent.is_dir()
basis=a.basis.read_bytes();proof=json.loads(a.derivation.read_bytes())
assert pin(basis)==proof["basis"]
text=basis.decode()
for patch in proof["patches"]:
 assert text.count(patch["before"])==1
 text=text.replace(patch["before"],patch["after"],1)
result=text.encode();assert pin(result)==proof["result"]
compile(result,str(a.output),"exec")
for patch in reversed(proof["patches"]):
 assert text.count(patch["after"])==1
 text=text.replace(patch["after"],patch["before"],1)
assert text.encode()==basis
with a.output.open("xb") as stream:stream.write(result)
assert a.output.read_bytes()==result
print(json.dumps({"status":"PASS_FULL_CONTROLLER_FORWARD_AND_INVERSE","result":pin(result)},sort_keys=True))
