#!/usr/bin/env python3
"""Materialize the pinned 3335 source with the original canonical build interface."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"whole ordinary input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return raw
def save(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def relative(root,name):
 p=PurePosixPath(name);need(isinstance(name,str) and name and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"contained source path")
 q=Path(root)
 for s in p.parts:q/=s;need(not q.is_symlink(),"direct source path")
 return q
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def inverse(original,derived,proof):
 need(pin(original)==proof["original"] and pin(derived)==proof["derived"],"whole original and derived source identities")
 raw=derived
 for e in reversed(proof["edits"]):
  at=e["offset"];before=e["before"].encode();after=e["after"].encode()
  need(raw[at:at+len(after)]==after,"whole inverse position")
  raw=raw[:at]+before+raw[at+len(after):]
 need(raw==original and proof["whole_original_inverse"],"complete original source inverse")
def check_package():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"entire source package census")
 for name,want in index["files"].items():
  raw=read(HERE/name);need(pin(raw)==want,"complete source package: "+name)
  if name.endswith(".py"):ast.parse(raw)
 return index_raw,index
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source materialization")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--partition",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 os.umask(0o022);index_raw,index=check_package();policy=json.loads(read(HERE/"policy.json"))
 original_builder=read(HERE/"original-build.py");builder=read(HERE/"build.py")
 original_qualification=read(HERE/"original-qualification.py");qualification=read(HERE/"qualification.py")
 bi=json.loads(read(HERE/"build-inverse.json"));qi=json.loads(read(HERE/"qualification-inverse.json"))
 inverse(original_builder,builder,bi);inverse(original_qualification,qualification,qi)
 need(len(bi["edits"])==4 and len(qi["edits"])==1,"only documented capacity/support bindings and qualification linker identity")
 need(qi["edits"][0]["before"].startswith('LINKER = "') and qi["edits"][0]["after"].startswith('LINKER = "'),"entire original admission function unchanged")
 old_raw=read(HERE/"original-manifest.json");raw=read(HERE/"manifest.json")
 old=json.loads(old_raw);manifest=json.loads(raw)
 need(read(a.partition/"manifest.json")==old_raw,"complete actual parent partition")
 restored=json.loads(raw);native=restored.pop("expected_native_sha256")
 need(native==policy["native"]["sha256"],"whole final image identity")
 for row in restored["units"]:
  value=row.pop("expected_object_sha256");need(len(value)==64 and all(c in "0123456789abcdef" for c in value),"whole expected object identity")
 need(restored==old and manifest["runtime"]["sha256"]==policy["source"]["sha256"] and len(manifest["units"])==29,"all original runtime and unit records preserved")
 a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
 target=a.output/"tools/current_runtime";source_root=target/"source";source_root.mkdir(parents=True)
 inputs={str(a.partition/"manifest.json"):pin(old_raw)}
 for row in [old["runtime"],*old["units"]]:
  src=relative(a.partition,row["path"]);body=read(src);need(pin(body)["sha256"]==row["sha256"],"entire original source: "+row["path"]);inputs[str(src)]=pin(body)
  dst=relative(source_root,row["path"]);dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open("xb") as f:f.write(body)
  dst.chmod(0o644)
 for dst,body in ((source_root/"manifest.json",raw),(target/"build.py",builder),(target/"qualification.py",qualification),(a.output/"tools/stack_budget/inspect_stack.py",read(HERE/"inspect_stack.py"))):
  dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open("xb") as f:f.write(body)
  dst.chmod(0o644)
 bound={}
 def bind(path,expected=None):
  body=read(path)
  if expected is not None:need(pin(body)["sha256"]==expected,"complete prepared binding")
  bound[str(path)]=pin(body);return body
 gate=module(target/"build.py","canonical3335_actual_builder")
 source,units,summary=gate.check_sources(manifest,source_root,bind)
 need(pin(source)==policy["source"] and summary["functions"]==3335 and len(units)==29,"whole prepared source")
 need(gate.LINKER==policy["linker"]["sha256"] and gate.COMPILER==policy["compiler"]["sha256"] and gate.SUPPORT["owners"]==policy["owners"]["sha256"],"exact canonical tools and Owner")
 need(gate.LIMITS["objects"]==64 and gate.LIMITS["link_bytes"]==33554432 and gate.LIMITS["image_bytes"]==16777216 and gate.LIMITS["stack_bytes"]==8388608,"established exact native capacities")
 for path,want in inputs.items():need(pin(read(path))==want,"entire parent source unchanged")
 for name,want in index["files"].items():need(pin(read(HERE/name))==want,"entire producer unchanged")
 need(read(HERE/"source-index.json")==index_raw,"source index unchanged")
 inventory={str(p.relative_to(a.output)):dict(mode=stat.S_IMODE(p.stat().st_mode),**pin(read(p))) for p in sorted(a.output.rglob("*")) if p.is_file()}
 need(len(inventory)==34,"complete staged canonical source inventory")
 report=dict(schema="heptatorch.canonical3335.complete-preparation.r137.v1",status="PASS_COMPLETE_SOURCE_ONLY",source=pin(source),manifest=pin(raw),original_manifest=pin(old_raw),summary=summary,source_inputs=inputs,staged_files=inventory,source_index=pin(index_raw),original_builder=pin(original_builder),builder=pin(builder),original_qualification=pin(original_qualification),qualification=pin(qualification),whole_builder_inverse=True,whole_qualification_inverse=True,entire_original_admit_build_function_unchanged=True,complete_manifest_expected_pins_added=True,all_inputs_unchanged=True,native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/"preparation.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","manifest","entire_original_admit_build_function_unchanged")}),flush=True)
if __name__=="__main__":main()
