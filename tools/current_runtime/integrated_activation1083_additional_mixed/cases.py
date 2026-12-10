#!/usr/bin/env python3
"""Additional final1083 same-shape Mish/SELU mixed graphs with the frozen six-operator fixtures."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL=ROOT/"tools/current_runtime/integrated_activation1052_mixed/cases.py"
ORIGINAL_SHA="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
GATE_SHA="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
OPERATION_INPUTS={
 "mish":("tools/current_runtime/mish_f32/source-contract.json","8b9c218d9742bf5cda90c901d5f2aa80518a300c4c18956a905c06e551313b1b",65553,74),
 "selu":("tools/current_runtime/selu_f32/source-contract.json","ccc440db542394c5bb24adca414da9cc294217af86cfed7e02e846ddc4f6390c",65555,76)}
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin):
 a=path.lstat();need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link fixture input")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and sha(raw)==pin,"complete stable frozen fixture input")
 return raw
_raw=read(ORIGINAL,ORIGINAL_SHA)
_spec=importlib.util.spec_from_file_location("additional1083_frozen_original_geometry_and_graphs",ORIGINAL)
BASE=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=BASE
exec(compile(_raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),BASE.__dict__)
OPS=copy.deepcopy(BASE.OPS)
for _name,(_,_,_wire,_graph) in OPERATION_INPUTS.items():
 OPS[_name]=dict(wire=_wire,graph=_graph,arguments=[])
NAMES=tuple(OPS)
NEW=tuple(OPERATION_INPUTS)
GEOMETRIES=copy.deepcopy(BASE.GEOMETRIES)
FAMILIES=dict(matrix=540,release=192,rollback=112)
def verify_inputs():
 result={ORIGINAL:read(ORIGINAL,ORIGINAL_SHA)}
 for name,(relative,pin,wire,graph) in OPERATION_INPUTS.items():
  path=ROOT/relative;raw=read(path,pin);own=json.loads(raw)
  need(own["operation"]==dict(command=3,wire=wire,graph=graph),"both exact source-declared new operation identities")
  result[path]=raw
 return result
def pair_graphs():
 return [BASE.chain((a,b)) for a in NAMES for b in NAMES
  if a!=b and (a in NEW or b in NEW)]+[BASE.chain((op,op)) for op in NEW]
def focused_diamonds():
 return [BASE.diamond("silu","mish","selu",combine) for combine in ("add","mul")]+[
  BASE.diamond("mish","softsign","tanhshrink","mul"),
  BASE.diamond("selu","softsign","tanhshrink","add")]
def graphs():
 rows=pair_graphs()
 pairs=(("mish","tanhshrink"),("mish","softsign"),("mish","selu"),
        ("selu","tanhshrink"),("selu","softsign"))
 rows += [BASE.diamond(prefix,left,right,combine)
  for prefix in ("silu","mish","selu","tanhshrink") for left,right in pairs for combine in ("add","mul")]
 long_chain=("silu","mish","softsign","selu","logsigmoid","softplus","tanhshrink","leaky_relu")
 rows += [BASE.chain(long_chain),BASE.chain(tuple(reversed(long_chain)))]
 for op in NEW:
  for other in NAMES:
   if op==other:continue
   row=BASE.chain((op,other))
   row["steps"].append(dict(name="n2",operation="add",inputs=["n0","n1"]))
   row.update(name="reuse-prefix-"+op+"-"+other,output="n2")
   rows.append(row)
  for combine in ("add","mul"):
   rows.append(dict(name="duplicate-edge-"+op+"-"+combine,
    steps=[dict(name="n0",operation=op,inputs=["input"]),
           dict(name="n1",operation=combine,inputs=["n0","n0"])],
    output="n1",first_activation=op,middle="n0"))
 for row in focused_diamonds():
  if not any(current["name"]==row["name"] for current in rows):rows.append(row)
 need(len(rows)==90 and len({row["name"] for row in rows})==90,"all ninety new mixed topologies")
 need(all(any(step["operation"] in NEW for step in row["steps"]) for row in rows),
  "every new graph includes Mish or SELU")
 return rows
def cases():
 rows=[]
 def append(family,graph,geom,**extra):
  row=dict(index=len(rows),family=family,graph=graph,geometry=geom,**extra)
  rows.append(json.loads(json.dumps(row,sort_keys=True,allow_nan=False)))
 for graph in graphs():
  for geom in GEOMETRIES:
   append("matrix",graph,geom,backward_rounds=2,hold_first_gradient_aliases=True)
 release_graphs=pair_graphs()+focused_diamonds()
 need(len(release_graphs)==32 and len({g["name"] for g in release_graphs})==32,"all thirty-two release graph identities")
 for graph in release_graphs:
  for geom in GEOMETRIES[:2]:
   for mode in ("intermediates","root","root-and-intermediates"):
    append("release",graph,geom,release_mode=mode,backward_rounds=1)
 for graph in pair_graphs():
  for geom in GEOMETRIES[:2]:
   for mode in ("allocations-then-error","mutation-then-error"):
    append("rollback",graph,geom,rollback_mode=mode,backward_rounds=2,hold_first_gradient_aliases=True)
 need({name:sum(row["family"]==name for row in rows) for name in FAMILIES}==FAMILIES,
  "all declared additional matrix, release and rollback fixtures")
 need(len(rows)==844 and sum(row["backward_rounds"] for row in rows)==1496,
  "all844 fixtures and1496 declared backward rounds")
 return rows
def contract():
 verify_inputs()
 original=BASE.contract();rows=cases()
 need(set(BASE.OPS)==set(OPS)-set(NEW) and all(BASE.OPS[name]==OPS[name] for name in BASE.OPS),
  "every original native selector, graph identity and parameter word unchanged")
 need(data(GEOMETRIES)==data(BASE.GEOMETRIES),"all six complete original layouts and source/seed bits unchanged")
 return dict(schema="heptatorch.final1083.additional-mixed.oracle.v1",
  candidate_source_sha256="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214",
  functions=1083,original_case_module_sha256=ORIGINAL_SHA,whole_frozen_gate_sha256=GATE_SHA,
  operators=OPS,new_operators=list(NEW),cases=844,families=FAMILIES,
  matrix_graphs=90,matrix_geometries=6,release_graphs=32,
  backward_successes=1496,saved_version_refusals=0,rollback_cases=112,
  mutation_cases=0,glu_mixed_cases=0,
  generated_cases_sha256=sha(data(rows)),complete_original_geometry_sha256=sha(data(GEOMETRIES)),
  comparison=original["comparison"],native_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
if __name__=="__main__":print(json.dumps(contract(),sort_keys=True,indent=2,allow_nan=False))
