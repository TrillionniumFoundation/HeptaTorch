#!/usr/bin/env python3
"""Replay retained lifecycle controls through one shared native protocol module."""
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ORIGINAL_CONTROL=HERE/"controls.py"
ORIGINAL_SHA="6429b1b9466d99b506c03568edb1635223eed0b51f78cce0346c57fed460e4b3"
EDITS=(
 ('native=load(HERE/"native.py","retained2478_lifetime_native")\n',
  '_SHARED_REPLAY=load(HERE/"replay.py","retained2478_lifetime_shared_protocol")\nnative=_SHARED_REPLAY.native\n'),
 ('replay=load(HERE/"replay.py","retained2478_lifetime_pure");root=a.native.resolve(strict=True)',
  'replay=_SHARED_REPLAY;root=a.native.resolve(strict=True)'),
 ('{Path(__file__),HERE/"replay.py"}','{Path(__file__),HERE/"replay.py",ORIGINAL_CONTROL}'),
)
raw=ORIGINAL_CONTROL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("whole original native12 lifetime control")
source=raw.decode()
for before,after in EDITS:
 if source.count(before)!=1 or after in source:raise ValueError("exact shared protocol-module adaptation")
 source=source.replace(before,after)
inverse=source
for before,after in reversed(EDITS):
 if inverse.count(after)!=1:raise ValueError("whole shared module inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw:raise ValueError("all lifetime/control/comparison functions recovered")
scope={"__name__":"retained2478_shared_lifetime_protocol","__file__":str(Path(__file__).resolve()),
       "ORIGINAL_CONTROL":ORIGINAL_CONTROL}
exec(compile(source,str(HERE/"derived-shared-controls.py"),"exec"),scope)
def main():
 before=Path(__file__).read_bytes()
 scope["main"]()
 if ORIGINAL_CONTROL.read_bytes()!=raw or Path(__file__).read_bytes()!=before:
  raise ValueError("all old and corrected source bytes unchanged")
 output=Path(sys.argv[sys.argv.index("--output")+1])
 proof=dict(original=dict(bytes=len(raw),sha256=ORIGINAL_SHA),
  derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
  complete_original_inverse=True,all_native_lifetime_and_numerical_predicates_unchanged=True,
  only_protocol_module_identity_and_producer_binding_changed=True,
  edits=[dict(before=a,after=b,count=1) for a,b in EDITS])
 with (output/"source-inverse.json").open("x") as stream:
  stream.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
