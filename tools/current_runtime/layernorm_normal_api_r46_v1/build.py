#!/usr/bin/env python3
"""Compile all 53 units and link the exact LayerNorm native image with unchanged limits."""
import pathlib,sys,types,hashlib,json
P=pathlib.Path(__file__).absolute().parent
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
pos=sys.argv.index("--source-inputs-sha256");expected=sys.argv[pos+1];ib=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==expected
for name,row in json.loads(ib)["files"].items():
 rel=pathlib.PurePosixPath(name);assert not rel.is_absolute()and".."not in rel.parts
 raw=(P/rel).read_bytes();assert len(raw)==row["bytes"]and hashlib.sha256(raw).hexdigest()==row["sha256"],name
m=types.ModuleType("common");m.__file__=str(P/"common.py");sys.modules["common"]=m;exec(compile((P/"common.py").read_bytes(),m.__file__,"exec"),m.__dict__)
from common import *

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source","source-report","parent-native","compiler","linker","output","source-inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();P,C=package(P,a.source_inputs_sha256);G=pathlib.Path(a.source).absolute();O=new_output(a.output,(P,G));put(O/"PUBLIC_REQUEST.json",enc(vars(a)))
try:
 S=source_state(G,C);sr=json.loads(read(pathlib.Path(a.source_report).absolute()));assert sr["status"]=="PASS_COMPLETE_SOURCE71_CLIENT14_RECONSTRUCTION"and sr["source"]==entry_pin(G/"SOURCE_PROOF.json");verify_receipt(sr["process"])
 for path,e in json.loads(read(sr["inputs"]["path"],sr["inputs"])).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 tools={}
 for name,path in(("compiler",a.compiler),("linker",a.linker)):
  path=pathlib.Path(path).absolute();read(path,C["tools"][name]);tools[name]=entry_pin(path)
 parent=pathlib.Path(a.parent_native).absolute();read(parent,C["parent_native"])
 original=read(P/"source/COLD.original.py",C["cold_original"]);derived=read(P/"source/COLD.public.py",C["cold_public"]);d=json.loads(read(P/"source/COLD_TRANSFORM.json"))
 assert original.decode().count(d["before"])==1 and original.decode().replace(d["before"],d["after"],1)==derived.decode()and derived.decode().replace(d["after"],d["before"],1)==original.decode()
 q=dict(output=str(O/"control"),program=derived.decode(),source=entry_pin(G/"SOURCE_PROOF.json"),cold=str(O/"native"),base_native=entry_pin(parent),tools=tools,source_process=sr["process"])
 proc,receipt=child([sys.executable,"-I","-B","-S",str(P/"source/COLD.public.py")],O/"process",enc(q),timeout=600);verify_receipt(receipt)
 cold=json.loads(read(O/"control/REPORT.json"));assert cold["status"]=="PASS_NATIVE_BUILD_ONLY"and cold["source"]==q["source"]and cold["processes"]==54 and cold["external_calls"]==22345
 read(cold["native"]["path"],C["native"]);assert set(cold["products"])==set(C["products54"])
 for n,e in C["products54"].items():read(O/"native"/n,e)
 done(O,dict(schema="heptatorch.layernorm.public-cold54.r46.v1",status="PASS_PUBLIC_COLD54",source=q["source"],source_reconstruction=entry_pin(pathlib.Path(a.source_report).absolute()),native=cold["native"],cold=entry_pin(O/"control/REPORT.json"),build=cold["build"],process=receipt,functions=4234,units=53,sources=71,processes=54,external_calls=22345,all54_products_exactly_match_qualified_image=True,all14_limits_unchanged=True,objects_reused=False,behavior_qualified=False,default_profile="HOLD",full_pytorch_rewrite_complete=False))
except BaseException as e:failure(O,e);raise
