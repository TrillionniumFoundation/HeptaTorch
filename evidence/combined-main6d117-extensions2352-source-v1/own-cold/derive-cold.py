#!/usr/bin/env python3
"""Derive only whole-pinned cold identity bindings from the completed own2303 recipe."""
import ast,hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"new full file")
def derive(original,edits):
 text=original.decode()
 for before,after,count in edits:
  need(text.count(before)==count,"exact forward "+before[:100]);text=text.replace(before,after)
 current=text
 for before,after,count in reversed(edits):
  need(text.count(after)==count,"exact inverse "+after[:100]);text=text.replace(after,before)
 need(text.encode()==original,"whole cold parent inverse")
 return current.encode()
def bodies(raw):
 text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
source=(R/"aggregate.hepta").read_bytes();manifest=(R/"source-partition-v1/manifest.json").read_bytes()
parsed=json.loads((R/"source-partition-v1/partition.json").read_text())
need(parsed["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and parsed["functions"]==2352 and parsed["blocks"]==25070 and parsed["instructions"]==101906 and parsed["units_planned"]==42,"actual independent original source gate")
need(pin(source)["sha256"]=="e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4","exact candidate")
write(R/"expected-manifest.json",manifest)
old=(R/"parent-cold-source/build.py").read_bytes()
need(pin(old)["sha256"]=="34dff8569d87a0216fae9e4787834134fbca407b6f4e91eb7a7889bbbb9aedec","whole completed own2303 build parent")
prefix="combined_main6d117_extensions2352_v1"
extra=["source-lock.json","whole-inverse.json","opcode-map.json","product/compose.py","inputs/base2275.hepta","inputs/main2313.hepta","inputs/select60003-v2.hepta","inputs/main-registry.json","inputs/main-request-modes.json"]
line="    bind(ROOT/'source-report.json','3a4b37676525c6247a1f5ae3c4933f5a428b8e147de0f52d46ce103a0906e027')"
new_line="    bind(ROOT/'source-report.json',"+repr(pin((R/"source-report.json").read_bytes())["sha256"])+")"
for path in extra:new_line+="\n    bind(ROOT/"+repr(path)+","+repr(pin((R/path).read_bytes())["sha256"])+")"
edits=[
 ('Build only the complete fixed2303 candidate','Build only the complete fixed2352 candidate',1),
 ("SOURCE = '20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f'","SOURCE = '"+pin(source)["sha256"]+"'",1),
 ("MANIFEST = '13c551f27afc9de2cb27fc8a2d778e019cd926357a39a052fb48eee8642d089d'","MANIFEST = '"+pin(manifest)["sha256"]+"'",1),
 ("PREFIX = 'saved60001_narrow60002_main2303_v1'","PREFIX = '"+prefix+"'",1),
 (line,new_line,1),
 ("schema='heptatorch.saved60001.narrow60002.main7fbd.own-cold.v1'","schema='heptatorch.fixed-main6d117.extensions2352.own-cold.v1'",1),
 ("fixed_main='7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88'","fixed_main='6d117db685b11021665edcd9c877fc85bae251b6'",1),
 ("source_functions=2303","source_functions=2352",1),
 ("'original_main2303_process_supervisor'","'original_main2352_process_supervisor'",1),
 ("'--name','saved60001-narrow60002-main2303-v1'","'--name','combined-main6d117-extensions2352-v1'",1),
 ("build['functions']==build['complete_core_bodies_matched']==2303","build['functions']==build['complete_core_bodies_matched']==2352",1),
 ("build['blocks']==24661 and build['instructions']==100102","build['blocks']==25070 and build['instructions']==101906",1),
 ("'whole_main2303_artifact_reader'","'whole_main2352_artifact_reader'",1),
 ("reader.bind(OUT/'native',2303,PREFIX,REPO)","reader.bind(OUT/'native',2352,PREFIX,REPO)",1),
 ("'PASS_OWN_MAIN2303_COLD_ONLY'","'PASS_OWN_MAIN2352_COLD_ONLY'",1),
 ("'FAIL_OWN_MAIN2303_COLD'","'FAIL_OWN_MAIN2352_COLD'",1)]
new=derive(old,edits);old_functions=bodies(old);new_functions=bodies(new)
need(set(old_functions)==set(new_functions) and all(old_functions[n]==new_functions[n] for n in old_functions if n!="main"),"all six original cold helpers unchanged")
write(R/"cold-source-v1/build.py",new)
reader_old=(R/"parent-cold-source/artifacts42.py").read_bytes()
need(pin(reader_old)["sha256"]=="14a3eb4c3f1f5745d5d39e9642e85cd77be42077908d3dda5dee2e7af261e2d3","whole original42 reader")
reader_edits=[
 ('all42 fixed-main SavedADleaf60001 units','all42 fixed-main2352 combined units',1),
 ('FUNCTIONS = 2303','FUNCTIONS = 2352',1),
 ("PREFIX = 'saved60001_narrow60002_main2303_v1'","PREFIX = '"+prefix+"'",1)]
reader_new=derive(reader_old,reader_edits);need(bodies(reader_old)==bodies(reader_new),"every original artifact reader function byte exact")
write(R/"cold-source-v1/artifacts42.py",reader_new)
runner_old=(R/"parent-cold-source/run-cold-supervised.py").read_bytes()
need(pin(runner_old)["sha256"]=="fe0c6918428653ef658af84ee29cddd57418b46537c8ce9d5e78fe390c83447f","whole original outer supervisor")
runner_edits=[('heptatorch.saved-adleaf60001.narrow60002.main2303.own-cold-complete-archive.v1','heptatorch.fixed-main6d117.extensions2352.own-cold-complete-archive.v1',1)]
runner_new=derive(runner_old,runner_edits);write(R/"run-cold-supervised.py",runner_new)
full=dict(schema="heptatorch.combined2352.own-cold-source-whole-inverse.v1",source=pin(source),expected_manifest=pin(manifest),functions=2352,units=42,tool_processes=43,complete_artifacts=132,files={})
for name,before,after,es in (("build.py",old,new,edits),("artifacts42.py",reader_old,reader_new,reader_edits),("run-cold-supervised.py",runner_old,runner_new,runner_edits)):
 full["files"][name]=dict(before=pin(before),after=pin(after),before_text=before.decode(),after_text=after.decode(),edits=[dict(before=a,after=b,count=n)for a,b,n in es],complete_forward_and_inverse=True)
full["all_original_artifact_reader_functions_unchanged"]=True
full["cold_helpers_unchanged"]=[n for n in old_functions if n!="main"]
full["actual_qualification"]=dict(cold=None,ELF=None,native=None,pure=None,official=None)
write(R/"cold-source-v1/whole-inverse.json",(json.dumps(full,sort_keys=True,indent=2)+"\n").encode())
preparation=dict(schema="heptatorch.combined2352.own-cold-preparation.v1",fixed_main="6d117db685b11021665edcd9c877fc85bae251b6",source=pin(source),expected_manifest=pin(manifest),source_original_report=pin((R/"source-partition-v1/partition.json").read_bytes()),original_42_reader_functions_byte_exact=True,original_helpers_unchanged=full["cold_helpers_unchanged"],image_bytes=16777216,link_bytes=33554432,parameters=16,results=3,minimum_free_bytes=512*1024**2,outer_timeout_seconds=2100,native_tool_timeout_seconds=120,objects=42,tool_processes=43,complete_artifacts=132,product_executable_will_be_run=False,torch_will_be_run=False,qualification_transferred=False)
write(R/"preparation.json",(json.dumps(preparation,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status="PASS_EXACT_WHOLE_COLD_DERIVATION_AND_AST_ONLY",outputs={n:pin((R/n).read_bytes())for n in ("cold-source-v1/build.py","cold-source-v1/artifacts42.py","cold-source-v1/whole-inverse.json","run-cold-supervised.py","expected-manifest.json","preparation.json")}),sort_keys=True))
