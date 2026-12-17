#!/usr/bin/env python3
"""Complete actual retained-target optimizer reference, with explicit whole-source inverses."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/"reference-derivation.json").read_bytes()
need(identity(contract_raw)=={"bytes":17287,"sha256":"5302427a1807e251018c6c4b962b76c09130e1c79a743a7d1b9f8bb3cfb41126"},"whole reference derivation")
contract=json.loads(contract_raw)
original=ROOT/contract["original_wrapper"];raw=original.read_bytes()
need(identity(raw)==contract["original_wrapper_identity"],"whole original Saved56 wrapper")
basis=dict(__name__="retained_optimizer_original56_reference_basis",__file__=str(HERE/"reference.py"))
exec(compile(raw,str(original),"exec",dont_inherit=True,optimize=0),basis)
source=basis["source"]
need(identity(source.encode())==contract["basis_effective"],"whole effective original56 collector")
for before,after,count in contract["edits"]:
 need(source.count(before)==count,"complete reference forward cardinality")
 source=source.replace(before,after)
need(identity(source.encode())==contract["effective"],"whole new actual96 collector")
inverse=source
for before,after,count in reversed(contract["edits"]):
 need(inverse.count(after)==count,"complete reference reverse cardinality")
 inverse=inverse.replace(after,before)
need(inverse==basis["source"] and original.read_bytes()==raw,"whole original56 reference restored")
warning_path=HERE/"warning_admission.py";warning_raw=warning_path.read_bytes()
warning_lock=json.loads((HERE/"warning-lock.json").read_bytes())
need(identity(warning_raw)==warning_lock["admission_source"],"complete exact-warning helper")
spec=importlib.util.spec_from_file_location("retained_optimizer_full_warning",warning_path)
warning=importlib.util.module_from_spec(spec);spec.loader.exec_module(warning)
need(warning_path.read_bytes()==warning_raw,"complete warning helper unchanged")
scope=dict(__name__="retained_optimizer_complete_reference",__file__=str(HERE/"reference.py"),
 _WARNING_SOURCES=warning.sources,_WARNING_CONTEXT=warning.backward_context,
 _WARNING_EVENT=warning.finish_event,_WARNING_ROW=warning.finish_row)
exec(compile(source,str(HERE/"effective-reference.py"),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(whole_original_reference_inverse=True,whole_previous_wrapper_unchanged=True,
 original_wrapper=contract["original_wrapper_identity"],basis_effective=contract["basis_effective"],
 effective=contract["effective"],counts=contract["counts"],whole_original_derivations=basis["DERIVATION"],
 actual_reference_executed=False,native_executed=False)
def main():
 scope["main"]()
 warning.collector_complete()
if __name__=="__main__":main()
