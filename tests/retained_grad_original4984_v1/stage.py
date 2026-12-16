#!/usr/bin/env python3
"""Stage exact2478 inheritance without editing any original numerical, Owner or negative-control producer."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

SOURCE="bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7"
NATIVE="6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d"
CHECKER="2cd739cf8d76a35cff4f72bd867bf77b62d40da9995216e96ae9ddeaee8d2a16"
OLD_SOURCE="3ab2ff79f720e0b5d1db364939b6c4ddd791e42ab50277c1584dd1b9ba1b65a7"
OLD_NATIVE="702c14c063f75f6a00c39a1417637b0bab36e3e44aafdcfb0608fcde424e2c21"
OLD_CHECKER="054ea4aa37f6f0b52cbf334890011616a55515be382f593de3ec76c8d4c3bd2a"
PLAN_SHA="77bcaf5c5d8797b56de6d2107beda038ba0439251e8c388bbc3df4ded52ccf03"
COORDINATORS={
 "probe.py":("prepare_and_probe_chain_layout2436_gate_v1.py","05ff356c55fabe32f7820392ace29f41bd857059129ab14185fe8a42123cac85"),
 "native1692.py":("run_chain_layout2436_full1692_v1.py","7e306f10422c78bae2776d9705a0b646d3ebdb4e6242ddb1393b54f50bd8c499"),
 "native3292.py":("run_chain_layout2436_original3292_v1.py","775be218c2f9f7679ede7578ba3daf5c8f3d3d47e3b42da57f77b6f940376740"),
 "read1692.py":("read_complete_chain_layout2436_1692_v1.py","62d2f0b558784c7ad8eeb3fe229eb203d264d7725838269c03653643d47f6615"),
 "read3292.py":("read_chain_layout2436_original3292_v1.py","51f139dbd5539553c77557cb0419acd64f53a78aa5c1e9276a026680936f96d4"),
}
SPECS={
 "rankn_strided_chained_layout_v1/native-edits.json":"5a0aacd38fd2e9872bd3ca131474c382bbd17a643ab6fb9f778ea2fc58b626c7",
 "rankn_strided_chained_layout_legacy_v1/native-edits.json":"d84bf8c9adf8bb332843ea5a31602725408124b3c2ea0cb4050b2924280fdf3b",
 "rankn_strided_chained_layout_regression_v1/admission-edits.json":"90721b8e59b0e82ed6713dfdef8c036ca4d16550743ad8d95c78b7b6941a1307",
}

def need(condition, label):
 if not condition:raise ValueError(label)

def digest(raw):return hashlib.sha256(raw).hexdigest()

def identity(path):
 p=Path(path);s=p.lstat()
 need(p.is_file() and not p.is_symlink(),"regular non-symlink complete input: "+str(p))
 raw=p.read_bytes()
 return dict(bytes=len(raw),sha256=digest(raw),mode=s.st_mode&0o7777)

def dump(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

def write(path,raw,mode=0o600):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(mode)

def replace(source,before,after,count,label,edits):
 need(source.count(before)==count and before!=after and after not in source,
      "exact counted forward source edit: "+label)
 value=source.replace(before,after)
 edits.append(dict(name=label,before=before,after=after,count=count))
 return value

def inverse(source,raw,edits):
 value=source
 for edit in reversed(edits):
  need(value.count(edit["after"])==edit["count"],"complete inverse occurrence count: "+edit["name"])
  value=value.replace(edit["after"],edit["before"])
 need(value.encode()==raw,"every original byte restored")
 return dict(original=dict(bytes=len(raw),sha256=digest(raw)),
             derived=dict(bytes=len(source.encode()),sha256=digest(source.encode())),
             edits=edits,complete_original_inverse=True)

def modify_spec(raw,kind):
 value=json.loads(raw);source=raw.decode();outer=[];fields=[]
 if kind==0:
  entry=next(e for e in value["edits"] if e["name"]=="whole_new_build_admission")
  old=entry["after"];new=old;changes=[]
  substitutions=[
   ("tools/current_runtime/rankn_strided_chained_layout_v1/recheck.py","tools/current_runtime/rankn_strided_retain_grad_v1/recheck.py"),
   (OLD_CHECKER,CHECKER),(OLD_SOURCE,SOURCE),(OLD_NATIVE,NATIVE),
   ('top["functions"]==2436','top["functions"]==2478'),
   ("PASS_COMPLETE_STRIDED_CHAINED_LAYOUT_BUILD_RECORD_RECHECK","PASS_COMPLETE_STRIDED_RETAINED_GRADIENT_BUILD_RECORD_RECHECK"),
   ('top["parent_mode"] in ("provided_exact_2414","reconstructed_and_cold_built_2414")','top["parent_mode"]=="provided_exact_2448"'),
   ("native_products=278,native_processes=90","native_products=284,native_processes=92"),
   ('coordinator_processes=4 if top["parent_mode"]=="provided_exact_2414" else 5',"coordinator_processes=(4)"),
   ("return dict(functions=2436","return dict(functions=2478"),
  ]
  for i,(before,after) in enumerate(substitutions):new=replace(new,before,after,1,"1692-admission-"+str(i),changes)
  fields.append((old,new,changes))
 elif kind==1:
  substitutions={
   "tools/current_runtime/rankn_strided_chained_layout_v1/recheck.py":"tools/current_runtime/rankn_strided_retain_grad_v1/recheck.py",
   OLD_CHECKER:CHECKER,OLD_SOURCE:SOURCE,OLD_NATIVE:NATIVE,
   'top["functions"]==2436':'top["functions"]==2478',
   "return dict(functions=2436":"return dict(functions=2478",
   "PASS_COMPLETE_STRIDED_CHAINED_LAYOUT_BUILD_RECORD_RECHECK":"PASS_COMPLETE_STRIDED_RETAINED_GRADIENT_BUILD_RECORD_RECHECK",
   "provided_exact_2414":"provided_exact_2448","actual2436 HIA image":"actual2478 HIA image",
   "native_products=278,native_processes=90":"native_products=284,native_processes=92",
  }
  for entry in value["edits"]:
   if entry["after"] in substitutions:fields.append((entry["after"],substitutions[entry["after"]],[]))
  need(len(fields)==10,"exact ten legacy image-only fields")
 else:
  substitutions={
   'SOURCE="'+OLD_SOURCE+'"':'SOURCE="'+SOURCE+'"',
   'NATIVE="'+OLD_NATIVE+'"':'NATIVE="'+NATIVE+'"',
   'value["functions"]!=2436':'value["functions"]!=2478',
  }
  for entry in value["edits"]:
   if entry["after"] in substitutions:fields.append((entry["after"],substitutions[entry["after"]],[]))
  need(len(fields)==3,"exact three shared image-only fields")
 for i,(before,after,inner) in enumerate(fields):
  source=replace(source,json.dumps(before),json.dumps(after),1,"complete-after-field-"+str(i),outer)
 proof=inverse(source,raw,outer)
 proof["field_changes"]=[dict(before=a,after=b,inner_edits=e) for a,b,e in fields]
 old,new=json.loads(raw),json.loads(source)
 rebuilt=json.loads(source)
 for original,changed in zip(old["edits"],rebuilt["edits"]):changed["after"]=original["after"]
 need(rebuilt==old,"only explicit after strings changed in the original derivation specifications")
 proof.update(numerical_population_or_reference_changed=False,original_python_producers_changed=False)
 return source.encode(),proof

def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ("plan","candidate","output","coordinators-root"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                      "isolated source qualification")
 plan_raw=a.plan.read_bytes();need(digest(plan_raw)==PLAN_SHA,"entire observed original/retained source census")
 plan=json.loads(plan_raw)
 need(plan["changed_common"]=={},"every shared original source byte and mode unchanged")
 original=Path(plan["roots"]["original"]);retained=Path(plan["roots"]["retained"])
 for key,root in (("original",original),("retained",retained)):
  for relative,pin in plan["inventories"][key].items():need(identity(root/relative)==pin,"entire planned original source: "+relative)
 candidate=a.candidate.resolve(strict=True)
 binary=candidate/"paired-v1/native-first/heptatorch";paired=candidate/"paired-v1/report.json"
 need(identity(binary)["sha256"]==NATIVE and identity(candidate/"paired-v1/native-first/runtime.hepta")["sha256"]==SOURCE,
      "exact2478 unchanged image and source, no rebuilding")
 D=a.output.resolve();D.mkdir(exist_ok=False);R=D/"source"
 selected=dict(plan["inventories"]["original"]);origins={name:original/name for name in selected}
 for relative,pin in plan["inventories"]["retained"].items():
  if relative.startswith("tools/"):
   if relative in selected:need(pin==selected[relative],"every overlapping tool byte/mode preserved")
   else:selected[relative]=pin;origins[relative]=retained/relative
 for relative,pin in selected.items():
  raw=origins[relative].read_bytes();need(dict(bytes=len(raw),sha256=digest(raw),mode=identity(origins[relative])["mode"])==pin,"copy source pin")
  write(R/relative,raw,pin["mode"]);need(identity(R/relative)==pin,"every staged byte and mode")
 S=R/"tests/retained_grad_original4984_v1";S.mkdir()
 write(S/"stage.py",Path(__file__).read_bytes())
 write(S/"original-input-census.json",plan_raw)
 proofs={};changed={}
 for kind,(relative,sha) in enumerate(SPECS.items()):
  path=R/"tests"/relative;raw=path.read_bytes();need(digest(raw)==sha,"complete frozen2436 specification")
  basis=S/"basis"/relative;write(basis,raw,identity(path)["mode"])
  derived,proof=modify_spec(raw,kind)
  path.write_bytes(derived);need(path.read_bytes()==derived,"complete derived admission specification")
  changed["tests/"+relative]=identity(path);proofs[relative]=proof
 payload_paths={
  "native-payload.json":a.coordinators_root/"chain-layout2436-native-payload-v2.json",
  "legacy-payload.json":a.coordinators_root/"chain-layout2436-legacy-regressions-payload-v1.json",
 }
 payload_proofs={}
 for name,path in payload_paths.items():
  raw=path.read_bytes();need(identity(path)==plan["payloads"][path.name]["identity"],"whole original producer payload")
  value=json.loads(raw);old=json.loads(raw)
  if name=="native-payload.json":
   value["native-edits.json"]=(R/"tests/rankn_strided_chained_layout_v1/native-edits.json").read_text()
  else:
   value["legacy"]["native-edits.json"]=(R/"tests/rankn_strided_chained_layout_legacy_v1/native-edits.json").read_text()
   value["direct"]["admission-edits.json"]=(R/"tests/rankn_strided_chained_layout_regression_v1/admission-edits.json").read_text()
  current=json.loads(json.dumps(value))
  if name=="native-payload.json":current["native-edits.json"]=old["native-edits.json"]
  else:
   current["legacy"]["native-edits.json"]=old["legacy"]["native-edits.json"]
   current["direct"]["admission-edits.json"]=old["direct"]["admission-edits.json"]
  need(current==old,"every original payload field preserved except exact three admission specifications")
  write(S/"basis"/name,raw);dump(S/name,value)
  payload_proofs[name]=dict(original=identity(path),derived=identity(S/name),complete_original_object_inverse=True)
 coordinator_proofs={}
 for name,(oldname,sha) in COORDINATORS.items():
  raw=(a.coordinators_root/oldname).read_bytes();need(digest(raw)==sha,"entire original coordinator: "+oldname)
  write(S/"basis"/oldname,raw);source=raw.decode();edits=[]
  source=replace(source,'C=B/"chain-layout2436-candidate02"',"C=Path("+json.dumps(str(candidate))+")",1,"exact candidate path",edits)
  source=replace(source,'D=B/"chain-layout2436-gates-v1"',"D=Path("+json.dumps(str(D))+")",1,"fresh evidence path",edits)
  if name=="probe.py":
   source=replace(source,";D.mkdir(exist_ok=False)",";assert D.is_dir()",1,"prepared source directory",edits)
   source=replace(source,'R=D/"source";shutil.copytree(C/"source",R,ignore=shutil.ignore_patterns(".hepta-*","__pycache__"))',
     'R=D/"source";assert R.is_dir()',1,"verify pre-staged complete source",edits)
   source=replace(source,'(B/"chain-layout2436-native-payload-v2.json")',"Path("+json.dumps(str(S/"native-payload.json"))+")",1,"exact admission payload",edits)
   source=replace(source,' with p.open("x") as stream:stream.write(text)',' assert p.read_text()==text,"every prepared complete probe producer"',1,"verify frozen source instead of rewriting",edits)
  if name=="native3292.py":
   source=replace(source,'(B/"chain-layout2436-legacy-regressions-payload-v1.json")',"Path("+json.dumps(str(S/"legacy-payload.json"))+")",1,"exact shared admission payload",edits)
  if name=="read3292.py":
   source=replace(source,OLD_SOURCE,SOURCE,1,"exact inherited source",edits)
   source=replace(source,OLD_NATIVE,NATIVE,1,"exact inherited ELF",edits)
  proof=inverse(source,raw,edits)
  oldtree=ast.parse(raw.decode());newtree=ast.parse(source)
  oldfunctions={n.name:ast.get_source_segment(raw.decode(),n) for n in oldtree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  newfunctions={n.name:ast.get_source_segment(source,n) for n in newtree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  need(oldfunctions==newfunctions,"every complete coordinator function byte unchanged")
  proof["complete_unchanged_function_names"]=sorted(oldfunctions)
  proof["numerical_owner_negative_or_population_predicates_changed"]=False
  coordinator_proofs[name]=proof;write(S/name,source.encode())
 dump(S/"complete-source-inverses.json",dict(specifications=proofs,payloads=payload_proofs,coordinators=coordinator_proofs,
      all_original_python_gate_files_byte_identical=True,only_original_specifications_changed=sorted(changed),
      historical2436_schema_and_status_labels_retained_as_literal_comparator_contract=True,
      effective_image_functions=2478,source_sha256=SOURCE,native_sha256=NATIVE))
 for relative,pin in selected.items():
  need(identity(R/relative)==changed.get(relative,pin),"exact full source census after three explicit admission changes")
  need(identity(origins[relative])==pin,"all original input bytes and modes unchanged")
 helps=[]
 for package,entry in (
  ("rankn_strided_chained_layout_v1","native.py"),("rankn_strided_chained_layout_v1","replay.py"),
  ("rankn_strided_chained_layout_v1","negative.py"),("rankn_strided_chained_layout_legacy_v1","native.py"),
  ("rankn_strided_chained_layout_legacy_v1","replay.py"),("rankn_strided_chained_layout_legacy_v1","negative.py"),
  ("rankn_strided_chained_layout_regression_v1","native.py"),("rankn_strided_chained_layout_regression_v1","targeted.py"),
  ("rankn_strided_chained_layout_regression_v1","replay.py"),("rankn_strided_chained_layout_regression_v1","targeted_replay.py"),
  ("rankn_strided_chained_layout_regression_v1","negative.py"),("rankn_strided_chained_layout_regression_v1","targeted_negative.py")):
  path=R/"tests"/package/entry;ast.parse(path.read_bytes())
  r=subprocess.run([sys.executable,"-I","-S","-B",str(path),"--help"],stdin=subprocess.DEVNULL,
                   stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  label=package+"-"+entry
  write(D/(label+".help.stdout.bin"),r.stdout);write(D/(label+".help.stderr.bin"),r.stderr)
  helps.append(dict(entry=str(path),exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr)))
  dump(D/(label+".help.json"),helps[-1])
  need(r.returncode==0 and not r.stderr,"complete original CLI import: "+label)
 modules={}
 for label,package in (("1692","rankn_strided_chained_layout_v1"),("1032","rankn_strided_chained_layout_legacy_v1"),("2260","rankn_strided_chained_layout_regression_v1")):
  module=load(R/"tests"/package/"native.py","exact2478_original_"+label)
  proof=module.bind(binary,paired,SOURCE,NATIVE) if label=="2260" else module.bind(binary,paired)
  need(proof["functions"]==2478 and proof["source_sha256"]==SOURCE and proof["native_sha256"]==NATIVE,
       "complete strict same2478 original gate admission")
  need(proof["complete_build_proof"]["counts"]==dict(native_products=284,native_processes=92,coordinator_processes=4),
       "all original paired cold processes and products")
  modules[label]=proof
 paths={p.relative_to(R).as_posix():identity(p) for p in sorted(R.rglob("*")) if p.is_file()}
 report=dict(status="PASS_SOURCE_ONLY_EXACT2478_ORIGINAL4984_ADMISSION",candidate=str(candidate),output=str(D),
  source_sha256=SOURCE,native_sha256=NATIVE,original_source_files=len(plan["inventories"]["original"]),
  unchanged_original_source_files=len(plan["inventories"]["original"])-3,
  changed_original_specifications=changed,source_census=paths,cli_help=helps,admission=modules,
  complete_source_inverse=identity(S/"complete-source-inverses.json"),original_inputs=identity(S/"original-input-census.json"),
  native_executed=False,torch_executed=False,original4984_qualified=False,parent_pass_transferred=False,
  note="The original2436 status/schema strings remain literal old comparator labels; all effective image bindings are exact2478.")
 dump(D/"source-stage.json",report)
 need(a.plan.read_bytes()==plan_raw,"whole original source census stable")
 print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","original_source_files","unchanged_original_source_files","native_executed","torch_executed")}),flush=True)
 print(json.dumps(dict(source_files=len(paths),source_stage=identity(D/"source-stage.json"))),flush=True)
if __name__=="__main__":main()

