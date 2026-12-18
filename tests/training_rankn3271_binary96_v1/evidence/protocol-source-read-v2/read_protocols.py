#!/usr/bin/env python3
"""Read complete fixed source bodies; do not execute any native image or Torch."""
import hashlib,json,re,sys
from pathlib import Path
G=Path("/tmp/HeptaTorch-training-rankn3271-binary-protocol-read-v2")
C=Path("/tmp/HeptaTorch-training-rankn3271-paired-H-v1/build/composed")
INPUTS={
"training3168":(C/"training3168/aggregate.hepta",10356583,"d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09",3168),
"rankn3227":(C/"rankn3227/aggregate.hepta",10640117,"629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39",3227),
"current3271":(C/"aggregate.hepta",10787059,"88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55",3271)}
EXPECTED={"gradient_get_public":{"bytes":1010,"sha256":"157963e7844fcb04ce91b78e6ecf9ac22e7354e495df218c00119e0e681f8065"},"rankn_previous_public_node":{"bytes":2495,"sha256":"1933a367a5d16aaef2b82b126e1a368315a138b2fd21f7b82857b916797f1065"},"typed_fill":{"bytes":3732,"sha256":"05196bd09f98702863244d393e1586c8f8bb071f0a5ac5f91f5d81a2b2f1cc1a"},"view_previous_typed_command":{"bytes":23779,"sha256":"fe248c401cc47bde45ede72eb399e99ca5c3ad529038bb4b5347cfef8eba7c7c"}}
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'"function"\s*:\s*"(\w+)"')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 return pin(raw)
def read(path,size,sha):
 raw=path.read_bytes();need(pin(raw)==dict(bytes=size,sha256=sha),"entire physical input "+str(path));return raw
def parse(raw,count):
 need(raw.startswith(HEADER),"exact HIA header");cursor=len(HEADER);result={}
 for m in FUNCTION.finditer(raw):
  name=m[1].decode();need(m.start()==cursor and name not in result,"every whole top-level byte")
  result[name]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(result)==count,"whole source count and EOF")
 return result
def canonical(raw):return re.sub(rb"^fn \w+\(",b"fn __whole_declaration_alias(",raw,count=1)
def closure(table,roots):
 found=set();external=set();todo=list(roots)
 while todo:
  name=todo.pop()
  if name in found:continue
  if name not in table:external.add(name);continue
  found.add(name);todo.extend(x.decode() for x in CALL.findall(table[name]))
 return sorted(found),sorted(external)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only read")
G.mkdir(parents=True,exist_ok=False)
sources={};records={};tables={}
for label,(path,size,sha,count) in INPUTS.items():
 raw=read(path,size,sha);sources[label]=raw;tables[label]=parse(raw,count);records[label]=dict(path=str(path),**pin(raw),functions=count)
for name,expected in EXPECTED.items():need(pin(tables["training3168"][name])==expected,"complete original four-function contract "+name)
original_results={};aliases={}
for name,expected in EXPECTED.items():
 body=tables["current3271"][name]
 original_results[name]=dict(expected=expected,current=pin(body),whole_original_identity_pass=pin(body)==expected,unchanged_from_rankn3227=body==tables["rankn3227"][name])
 aliases[name]=[n for n,b in tables["current3271"].items() if canonical(b)==canonical(tables["training3168"][name])]
selection={};full_closures={};external_symbols={}
for label,table in tables.items():
 roots=set(EXPECTED)
 if label=="current3271":roots.update(n for value in aliases.values() for n in value)
 selected=roots|{x.decode() for n in roots for x in CALL.findall(table[n])}
 selection[label]={}
 for name in sorted(selected):
  raw=table[name];path=G/"bodies"/label/(name+".hepta");path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb") as f:f.write(raw)
  selection[label][name]=dict(path=str(path),**pin(raw))
 names,external=closure(table,roots)
 full_closures[label]={n:pin(table[n]) for n in names}
 external_symbols[label]=external
closure_pin=save(G/"complete-closure-pins.json",full_closures)
for label,(path,size,sha,count) in INPUTS.items():need(read(path,size,sha)==sources[label],"complete source unchanged after read "+label)
report=dict(schema="heptatorch.training-rankn3271.binary-protocol-source-read.v2",status="PASS_FIXED_DECLARED_FUNCTION_READ_WITH_EXPLICIT_EXTERNALS",inputs=records,original_four_results=original_results,complete_declaration_only_aliases=aliases,selected_complete_functions=selection,external_symbols=external_symbols,external_symbol_bodies_not_in_runtime_aggregate=True,complete_closure_pin=closure_pin,complete_closure_counts={k:len(v) for k,v in full_closures.items()},all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False)
rp=save(G/"report.json",report)
print(json.dumps(dict(status=report["status"],report=rp,source=records,original_four_results=original_results,aliases=aliases,external_symbols=external_symbols,closure_counts=report["complete_closure_counts"])),flush=True)
