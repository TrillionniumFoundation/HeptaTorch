#!/usr/bin/env python3
"""Recover only the fixed ABI3 compiler source, using unchanged original source statements."""
from pathlib import Path
from types import FunctionType
import argparse, ast, hashlib, json, os, stat, sys, time
sys.dont_write_bytecode = True

FIXED = {
 "fixed-heptatorch/tools/stack_budget/adapt.py": (19026,"34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"),
 "fixed-heptatorch/tools/stack_budget/compiler_additions.txt": (1599,"6f43b58822aed620208b4d7300c704ce0fe9caf6cda23218a7797076f9584f96"),
 "fixed-heptatorch/tools/stack_budget/profile.json": (12361,"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"),
 "fixed-heptatorch/tools/owned_modules/profile.json": (10820,"79eed3cb308a1a38e8312ebdcc14bc8da4cca45a6119915f51a904bdfa792eb8"),
 "controls/FIXED_UPSTREAM34.json": (8010,"5a91880c43263999099914126195d5d7959bd859a3dd40266741e4310adb1092"),
 "original-abi2-source-v1/compiler-authoring.txt": (98544,"5c09e682d28b8542abb659ddc09b313dd36c94d960b6a2d451b7173dad01b3d3"),
 "original-abi2-source-v1/module-compiler.hepta": (482756,"3e75a4d6f6af8a962291a22c2490986dbea9f5733790a81909dadc4fb54a41da"),
 "original-abi2-source-v1/compiler-functions.json": (3197,"44f7f1fadb6d8ee1470ecceb5a5f70b2ff243db214e2c9b04a02ebbadcccfd7f"),
 "original-abi2-source-v1/compiler-adaptation.json": (9394,"97bce1e0d6ea5723a38ee01f07e4628d0532c12eef0b0b7f9d50b9d5f52659f3"),
}
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s): return {k:getattr(s,k) for k in FIELDS}
def read(path,want=None):
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and not path.is_symlink(),str(path)
 with path.open("rb") as f:
  first=os.fstat(f.fileno()); raw=f.read();last=os.fstat(f.fileno())
 after=path.lstat()
 assert fields(before)==fields(first)==fields(last)==fields(after),str(path)
 p=pin(raw)
 if want is not None: assert (p["bytes"],p["sha256"])==tuple(want),(str(path),p,want)
 return raw,{"path":str(path),**p,"nine_fields":fields(before)}
def write_json(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 return pin(raw)
def main():
 start=time.monotonic();cpu=time.process_time()
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute()
 assert not out.exists();out.mkdir(parents=True,exist_ok=False)
 bound={};raws={}
 for rel,want in FIXED.items():raws[rel],bound[rel]=read(root/rel,want)
 ownraw,own=read(Path(__file__).resolve())
 upstream=json.loads(raws["controls/FIXED_UPSTREAM34.json"])
 assert upstream["repository"]=="TrillionniumFoundation/Hepta" and upstream["commit"]=="f33d8da316de8fdf27b504371f1a5310997ff548"
 assert len(upstream["files"])==34
 paths=[v["path"] for v in upstream["files"]];assert len(paths)==len(set(paths))
 for row in upstream["files"]:
  rel=row["path"];assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
  b,q=read(root/"fixed-upstream"/rel,(row["bytes"],row["sha256"]))
  assert q["git_blob_sha"]==row["git_blob_sha"]
  bound["fixed-upstream/"+rel]=q
 original=raws["fixed-heptatorch/tools/stack_budget/adapt.py"].decode()
 module=ast.parse(original)
 selected=["compiler_document","change","function_source","replace_function","write_source"]
 definitions={n.name:ast.get_source_segment(original,n) for n in module.body if isinstance(n,ast.FunctionDef)}
 assert all(n in definitions for n in selected)
 begin="base_compiler = (SOURCES / 'compiler/compiler-authoring.txt').read_text()\n"
 end="allocator = json.loads((SOURCES / 'compiler/compiler-adaptation.json').read_text())['allocator_helpers']\n"
 assert original.count(begin)==original.count(end)==1
 body=original[original.index(begin):original.index(end)]
 assert ast.parse(body).body and "compiler_result" in body and "allocator" not in body
 inputs=out/"inputs"/"compiler";inputs.mkdir(parents=True)
 copied=[]
 for n in ["compiler-authoring.txt","module-compiler.hepta","compiler-functions.json","compiler-adaptation.json"]:
  source=raws["original-abi2-source-v1/"+n]
  (inputs/n).write_bytes(source);copied_raw,copied_row=read(inputs/n)
  assert copied_raw==source
  copied.append({"source":bound["original-abi2-source-v1/"+n],"destination":copied_row,"complete_copy_equal":True})
 sys.path.insert(0,str(root/"fixed-upstream"))
 from tools import generate_hia_selfhost as compiler_generator
 from hepta.hia_agent_assembly import render_assembly,assemble_program
 owned=json.loads(raws["fixed-heptatorch/tools/owned_modules/profile.json"])
 context={"__builtins__":__builtins__,"SOURCES":out/"inputs","SPEC":root/"fixed-heptatorch/tools/stack_budget","OUT":out,
          "owned":owned,"sha":lambda b:hashlib.sha256(b).hexdigest(),"compiler_generator":compiler_generator,
          "render_assembly":render_assembly,"assemble_program":assemble_program,"FunctionType":FunctionType,"ast":ast,"json":json}
 for name in selected:exec(compile(definitions[name],str(root/"fixed-heptatorch/tools/stack_budget/adapt.py")+"::"+name,"exec"),context)
 exec(compile(body,str(root/"fixed-heptatorch/tools/stack_budget/adapt.py")+"::compiler_only","exec"),context)
 expected=json.loads(raws["fixed-heptatorch/tools/stack_budget/profile.json"])["compiler"]
 result=context["compiler_result"]
 assert result["source_sha256"]==expected["source_sha256"]
 assert result["authoring_sha256"]==expected["authoring_sha256"]
 assert result["structure"]==expected["aggregate_structure"],result["structure"]
 assert result["structure"]=={"functions":128,"blocks":1603,"instructions":8359,"source_bytes":490766,"maximum_block_parameters":14}
 files=[]
 for n in ["authoring.txt","source.hepta","functions.json"]:
  b,q=read(out/"compiler"/n);files.append(q)
 before=raws["original-abi2-source-v1/compiler-authoring.txt"].decode();after=context["source"]
 def bodies(text):return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body}
 old,new=bodies(before),bodies(after)
 changed=[n for n in old if old[n]!=new.get(n)]
 assert changed==["exports_finish","module_interface"],changed
 assert set(old).issubset(new) and set(new)-set(old)=={"stack_metadata"}
 assert len(old)==127 and len(new)==128
 relation={"schema":"heptatorch.exact.original.abi3.compiler.source.recovery.v1",
           "original_adapter":bound["fixed-heptatorch/tools/stack_budget/adapt.py"],"selected_original_helpers":{n:definitions[n] for n in selected},
           "exact_original_compiler_statement_segment":body,"excluded_original_stages":["session source checks","linker reconstruction","startup reconstruction","native bootstrap"],
           "abi2_authoring_complete":before,"abi3_authoring_complete":after,
           "old_complete_function_count":len(old),"new_complete_function_count":len(new),"changed_functions":changed,"added_functions":["stack_metadata"],
           "all_other_old_functions_byte_identical":all(old[n]==new[n] for n in old if n not in changed),
           "actual_copy_records":copied,"original_expected_profile_compiler":expected,"actual_result":result}
 relation_pin=write_json(out/"COMPLETE_SOURCE_RELATION.json",relation)
 loaded={}
 up=(root/"fixed-upstream").resolve()
 for m in tuple(sys.modules.values()):
  name=getattr(m,"__file__",None)
  if name:
   path=Path(name).resolve()
   if path.is_relative_to(up):
    rel=path.relative_to(up).as_posix();raw,current=read(path)
    assert current==bound["fixed-upstream/"+rel]
    loaded[rel]=pin(raw)
 for rel,record in bound.items():
  _,current=read(root/rel)
  assert current==record,rel
 _,own_after=read(Path(__file__).resolve());assert own_after==own
 report={"schema":"heptatorch.original.abi3.compiler.source-only.result.v1","status":"PASS",
         "scope":"Exact original compiler source recovery only; original full adapter and native qualification are not executed.",
         "controller":own,"inputs_before_after":bound,"loaded_complete_upstream_files":loaded,
         "outputs":files,"complete_source_relation":relation_pin,"compiler":result,
         "original_source_and_authoring_full_hashes_equal":True,"original_125_other_authoring_functions_byte_identical":True,
         "native_executed":False,"original_full_adapter_executed":False,"new_compiler_qualified":False,
         "whole_pytorch_rewrite_complete":False,"aggregate_cgroup_qualification":False,
         "elapsed_seconds":time.monotonic()-start,"process_CPU_seconds":time.process_time()-cpu}
 rp=write_json(out/"REPORT.json",report)
 print(json.dumps({"status":"PASS","report":rp,"compiler":{k:v for k,v in result.items() if k!="preserved_functions"}},sort_keys=True))
if __name__=="__main__":main()
