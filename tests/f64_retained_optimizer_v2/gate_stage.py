#!/usr/bin/env python3
"""Original complete resource and process gate for every retained96 native/pure session."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding
contract_raw=binding.read(HERE/"gate-stage-derivation.json")
binding.need(dict(bytes=len(contract_raw),sha256=hashlib.sha256(contract_raw).hexdigest())=={'bytes': 1711, 'sha256': '4c00b4e195512e98974539797a4735ea396bdcb74e98cd1306979c689f8e2454'},"whole resource derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=binding.read(path)
binding.need(dict(bytes=len(raw),sha256=binding.sha(raw))==contract["original"],"whole previous resource wrapper")
basis=dict(__name__="retained96_original_resource",__file__=str(HERE/"gate_stage.py"))
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),basis)
source=basis["source"];previous=source
binding.need(dict(bytes=len(source.encode()),sha256=binding.sha(source.encode()))==contract["basis_effective"],"whole previous effective resource stage")
for a,b,n in contract["edits"]:
 binding.need(source.count(a)==n,"whole resource forward cardinality");source=source.replace(a,b)
binding.need(dict(bytes=len(source.encode()),sha256=binding.sha(source.encode()))==contract["effective"],"whole retained96 resource gate")
inverse=source
for a,b,n in reversed(contract["edits"]):
 binding.need(inverse.count(b)==n,"whole resource inverse cardinality");inverse=inverse.replace(b,a)
binding.need(inverse==previous and binding.read(path)==raw,"entire original resource/profile/process body restored")
scope=dict(__name__="retained96_complete_resource",__file__=str(HERE/"gate_stage.py"))
exec(compile(source,str(HERE/"effective-gate-stage.py"),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(contract,previous_derivation=basis["DERIVATION"])
main=scope["main"]
if __name__=="__main__":main()
