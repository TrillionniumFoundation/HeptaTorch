#!/usr/bin/env python3
"""Verify complete original gate recovery before reference or native execution."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
CASE_SHA="05f0f5d69f0421c9f46941e5e1a941fbac1f824f92982cefc821964826a667fa"
GATE_SHA="f7c3215b776b20abacc6a12238da31cb6e6ed15c5f7b80201b52968c1ee59d46"
OLD_GATE_SHA="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
CHANGED={"labels","native_command","torch_operation","_release_labels","_torch_build",
 "_observe_primary","_native_build","_execute_primary"}
ADDED={"_mutation_label","_torch_aliases","_native_aliases","_packet_rollback"}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular private source")
 raw=p.read_bytes();b=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete fixed source")
 return raw
def functions(source):
 tree=ast.parse(source);rows=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
 need(len(rows)==len({n.name for n in rows}),"no duplicate predicate definition")
 return {n.name:ast.get_source_segment(source,n) for n in rows}
def inverse(raw,proof):
 need(sha(raw)==GATE_SHA==proof["derived_sha256"]
  and proof["original_sha256"]==OLD_GATE_SHA,"fixed derived and full original gate identities")
 current=raw.decode()
 need({c["function"] for c in proof["changes"]}==CHANGED and len(proof["changes"])==len(CHANGED),
  "exact eight original modified functions")
 for change in reversed(proof["changes"]):
  need(change["count"]==1 and current.count(change["after"])==1,"unique entire function inverse site")
  current=current.replace(change["after"],change["before"])
 need(current==proof["original_utf8"] and sha(current.encode())==OLD_GATE_SHA,"complete old gate recovered")
 old,new=functions(current),functions(raw.decode())
 need(set(new)==set(old)|ADDED,"only four explicit new helpers")
 need({name for name in old if old[name]!=new[name]}==CHANGED,"all other entire original functions unchanged")
 need("need(final_forward == actual[\"post_action\"][name]" in new["_execute_primary"],
  "whole forward storage/version/bits assertion preserved")
 return current.encode()
def verify():
 raw=read(HERE/"gate.py",GATE_SHA);proof=json.loads(read(HERE/"gate-derivation.json"))
 original=inverse(raw,proof)
 need(original==read(HERE.parent/"integrated_activation1052_mixed/gate.py",OLD_GATE_SHA),
  "entire frozen repository gate recovered")
 read(HERE/"cases.py",CASE_SHA)
 observer=read(HERE/"observe_without_policy.py");op=json.loads(read(HERE/"observer-derivation.json"))
 need(sha(observer)==op["derived_sha256"] and op["original_gate_sha256"]==GATE_SHA,
  "exact reference-only observer and native gate binding")
 text=observer.decode()
 for c in reversed(op["changes"]):
  need(c["count"]==1 and text.count(c["after"])==1,"whole reference observer inverse site")
  text=text.replace(c["after"],c["before"])
 need(text==op["original_utf8"] and functions(text)["_observe_primary"]==
  functions(raw.decode())["_observe_primary"],"whole normal classified reference observer recovered")
 return dict(status="PASS_COMPLETE_ORIGINAL_MIXED_GATE_AND_CLASSIFIED_OBSERVER_INVERSES",
  original_gate_sha256=OLD_GATE_SHA,derived_gate_sha256=GATE_SHA,cases_sha256=CASE_SHA,
  changed_original_functions=sorted(CHANGED),added_functions=sorted(ADDED),
  unchanged_numeric_comparator=True,native_executed=False,Torch_executed=False)
if __name__=="__main__":print(json.dumps(verify(),sort_keys=True))
