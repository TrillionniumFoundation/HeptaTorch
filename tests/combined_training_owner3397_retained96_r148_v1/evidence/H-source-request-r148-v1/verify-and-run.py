#!/usr/bin/env python3
"""Verify the complete original retained96 controller inverse, then execute it."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated complete source preparation")
contract_raw=(HERE/"whole-controller-inverse.json").read_bytes()
contract=json.loads(contract_raw)
original=Path(contract["original_path"]);raw=original.read_bytes()
need(pin(raw)==contract["original"],"whole original controller")
source=raw.decode()
for edit in contract["edits"]:
 need(source.count(edit["before"])==edit["count"],"whole controller forward cardinality")
 source=source.replace(edit["before"],edit["after"])
inverse=source
for edit in reversed(contract["edits"]):
 need(inverse.count(edit["after"])==edit["count"],"whole controller inverse cardinality")
 inverse=inverse.replace(edit["after"],edit["before"])
code=source.encode()
need(inverse.encode()==raw and pin(code)==contract["effective"],"complete original inverse and exact effective controller")
compile(code,str(HERE/"controller.py"),"exec",dont_inherit=True,optimize=0)
with (HERE/"controller.py").open("xb") as stream:stream.write(code)
need((HERE/"controller.py").read_bytes()==code,"whole newly materialized controller")
need(original.read_bytes()==raw and (HERE/"whole-controller-inverse.json").read_bytes()==contract_raw,"whole frozen derivation inputs unchanged")
compile(code,str(HERE/"controller.py"),"exec",dont_inherit=True,optimize=0)
with (HERE/"actual-whole-inverse.json").open("x") as stream:
 json.dump(dict(original=contract["original"],effective=contract["effective"],entire_original_controller_restored=True,all_original_source_reference_process_and_resource_predicates_retained=True,native_executed=False,Torch_executed=False),stream,sort_keys=True,indent=2);stream.write(chr(10))
scope=dict(__name__="__main__",__file__=str(HERE/"controller.py"))
exec(compile(code,str(HERE/"controller.py"),"exec",dont_inherit=True,optimize=0),scope)
