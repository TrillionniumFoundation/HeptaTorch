#!/usr/bin/env python3
"""Reverse all sixty source files, then reapply the exact bounded native delta."""
import argparse,hashlib,importlib.util,json,os,stat,sys,types
from pathlib import Path
HERE=Path(__file__).absolute().parent
sp=importlib.util.spec_from_file_location("sgd_source_entry",HERE/"build.py");B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
C=B.parse(B.read(HERE/"INVERSE_INPUTS.json"));S=B.clean(a.source.absolute());O=B.clean(a.output.absolute());assert not O.exists();O.mkdir(parents=True,mode=0o700)
assert C["schema"]=="heptatorch.sgd-lowrank-owned.all60-inverse.r43.v1"and len(C["before"])==len(C["after"])==60 and B.membership(S)==sorted(C["after"])
actual={n:B.read(B.relative(S,n),v)for n,v in C["after"].items()}
bp=S/"tools/current_runtime/build.py";builder=B.load_module(bp,"exact_source_builder")
runtime="tools/current_runtime/source/runtime.hepta";manifest="tools/current_runtime/source/manifest.json"
parsed=builder.parse_source(actual[runtime]);current=parsed["definitions"];assert len(current)==3974
prior=dict(current)
for row in C["changed"]:
 before=B.read(HERE/row["before"]);after=B.read(HERE/row["after"]);assert current[row["name"]]==after
 x=before
 for e in row["edits"]:
  left,right=e["before"].encode(),e["after"].encode();assert x.count(left)==1;x=x.replace(left,right,1)
 assert x==after
 for e in reversed(row["edits"]):
  left,right=e["before"].encode(),e["after"].encode();assert x.count(right)==1;x=x.replace(right,left,1)
 assert x==before;prior[row["name"]]=before
for row in C["added"]:
 assert current[row["name"]]==B.read(HERE/row["path"]);del prior[row["name"]]
assert len(prior)==3969 and set(prior)==set(C["runtime_before_order"])
reverse=dict(actual);reverse[runtime]=C["runtime_before_prefix"].encode()+b"".join(prior[n]for n in C["runtime_before_order"])
reverse[manifest]=C["manifest_before"].encode()
for u in C["units"]:
 name=u["path"]
 if u["changed"]:
  np=builder.parse_source(actual[name],unit=True);assert list(np["definitions"])==u["after_order"]
  reverse[name]=u["before_prefix"].encode()+b"".join(prior[n]for n in u["before_order"])
 assert B.pin(reverse[name])=={k:C["before"][name][k]for k in("bytes","sha256")}
assert set(reverse)==set(C["before"])
for name,value in sorted(reverse.items()):
 expected=C["before"][name];assert B.pin(value)=={k:expected[k]for k in("bytes","sha256")}
 assert stat.S_IMODE(B.relative(S,name).stat().st_mode)==expected["mode"]==0o600
 B.write(B.relative(O/"source60",name),value)
assert B.membership(O/"source60")==sorted(C["before"])
forward_defs=dict(prior)
for r in C["changed"]:forward_defs[r["name"]]=B.read(HERE/r["after"])
for r in C["added"]:forward_defs[r["name"]]=B.read(HERE/r["path"])
assert forward_defs==current
forward=dict(reverse);forward[runtime]=C["runtime_after_prefix"].encode()+b"".join(forward_defs[n]for n in C["runtime_after_order"]);forward[manifest]=C["manifest_after"].encode()
for u in C["units"]:
 if u["changed"]:forward[u["path"]]=u["after_prefix"].encode()+b"".join(forward_defs[n]for n in u["after_order"])
assert forward==actual
for n,v in C["after"].items():B.read(B.relative(S,n),v)
assert B.membership(S)==sorted(C["after"]);B.stable()
report=dict(schema=C["schema"],status="PASS_ALL60_REVERSE_AND_FORWARD_BYTES_AND_MODES",files=60,changed_whole_functions=len(C["changed"]),added_whole_functions=len(C["added"]),owner_moves=C["owner_moves"],original934_positions_preserved=C["original934_positions_preserved"],source=str(S),inverse=str(O/"source60"),all_original60_pins_verified=True,all_current60_bytes_reproduced=True,all_inputs_bytes_and_nine_fields_unchanged=True,native_executed=False,full_pytorch_rewrite_complete=False)
r=B.write(O/"REPORT.json",B.encode(report));print(json.dumps(dict(status=report["status"],report=r)),flush=True)
