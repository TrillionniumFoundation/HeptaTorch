#!/usr/bin/env python3
"""The entire original P8-before/fresh-reference/P8-after stage, with the new complete96 counts."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/"stage-derivation.json").read_bytes()
need(identity(contract_raw)=={"bytes":1517,"sha256":"9b2a05fe04e8b5cb5d7e4f950d58d02e8381c5000eaa851fff2c6dedb1e90480"},"whole stage derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=path.read_bytes()
need(identity(raw)==contract["original"],"whole previous original reference supervisor")
basis=dict(__name__="retained96_original_stage",__file__=str(HERE/"reference_stage.py"))
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),basis)
source=basis["source"];need(identity(source.encode())==contract["basis_effective"],"whole previous effective stage")
for a,b,n in contract["edits"]:
 need(source.count(a)==n,"stage complete forward cardinality");source=source.replace(a,b)
need(identity(source.encode())==contract["effective"],"complete new stage")
inverse=source
for a,b,n in reversed(contract["edits"]):
 need(inverse.count(b)==n,"stage complete inverse cardinality");inverse=inverse.replace(b,a)
need(inverse==basis["source"] and path.read_bytes()==raw,"whole original stage restored")
scope=dict(__name__="retained96_complete_reference_stage",__file__=str(HERE/"reference_stage.py"))
exec(compile(source,str(HERE/"effective-reference-stage.py"),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=contract
main=scope["main"]
if __name__=="__main__":main()
