#!/usr/bin/env python3
"""All96 complete native sessions or full raw replay with the original coordinator."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/"run-derivation.json").read_bytes()
need(identity(contract_raw)=={'bytes': 2731, 'sha256': 'a746e555d29eec3c40d6f68f4164521263be37e5cbb4611b0a0139a0cbf5efcf'},"whole run derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=path.read_bytes()
need(identity(raw)==contract["original"],"whole previous run wrapper")
basis=dict(__name__="retained96_original_complete_run",__file__=str(HERE/"run.py"))
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),basis)
source=basis["scope"]["source"]
need(identity(source.encode())==contract["basis_effective"],"whole previous effective coordinator")
previous=source
for a,b,n in contract["edits"]:
 need(source.count(a)==n,"whole run forward cardinality");source=source.replace(a,b)
need(identity(source.encode())==contract["effective"],"whole retained96 coordinator")
inverse=source
for a,b,n in reversed(contract["edits"]):
 need(inverse.count(b)==n,"whole run inverse cardinality");inverse=inverse.replace(b,a)
need(inverse==previous and path.read_bytes()==raw,"whole previous coordinator restored")
scope=dict(__name__="retained96_complete_native_or_pure",__file__=str(HERE/"run.py"))
exec(compile(source,str(HERE/"effective-run.py"),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(contract,previous_derivation=basis["DERIVATION"],native_executed=False,Torch_executed=False)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
