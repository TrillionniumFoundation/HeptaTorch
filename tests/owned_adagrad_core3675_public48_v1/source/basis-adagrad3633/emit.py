#!/usr/bin/env python3
"""Derive the ordinary dense Adagrad object interface from the complete 3595 parent."""
import argparse, hashlib, importlib.util, json, re, shutil, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
CLONES=("blob","command","defaults","word","group_payload","add_group","drop","zero",
        "plan_group","step","audit_config","audit_state","audit_entry","audit_group_base",
        "audit_group","audit_record","command_key","versions","option_good")
RENAMES={"owned_rmsprop_"+x:"owned_adagrad_"+x for x in CLONES}
RENAMES.update({"owned_rmsprop_create":"owned_adagrad_create",
                "owned_rmsprop_expected_mask":"owned_adagrad_expected_mask",
                "owned_rmsprop_mask_valid":"owned_adagrad_mask_valid",
                "owned_rmsprop_initialize":"owned_adagrad_initialize",
                "owned_rmsprop_apply":"owned_adagrad_apply"})
CHECKERS={
 "basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
 "basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
 "basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
 "basis-dense-builder.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
 "basis-typed-checker.py":{"bytes":10383,"sha256":"04d3a17bb0352edfdf0dfdd736e9bc50736a0122a3b74adb218c8b475c240ae3"}}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable whole source "+str(p))
 return raw
def functions(text):
 rows=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",text,re.M))
 result={m[1]:m[0] for m in rows}
 need(len(result)==len(rows)==len(re.findall(r"^fn ",text,re.M)),"unique whole function inventory")
 return result
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive(raw,kernels):
 need(pin(raw)==PARENT,"whole fixed production parent")
 old=functions(raw.decode());need(len(old)==3595,"all original production functions")
 need(not any("adagrad" in n.lower() for n in old),"fresh Adagrad function namespace")
 authored=functions(kernels.decode())
 need(len(authored)==16 and b"".join(x.encode() for x in authored.values())==kernels,"complete authored HIA functions without extra bytes")
 need(all(n.startswith("owned_adagrad_") for n in authored),"dedicated Adagrad namespace")
 patches={
  "blob":[('v40:u64 = const() {"value":4}','v40:u64 = const() {"value":5}'),('v43:u64 = const() {"value":4}','v43:u64 = const() {"value":5}')],
  "audit_record":[('v19:u64 = const() {"value":4}','v19:u64 = const() {"value":5}'),('v22:u64 = const() {"value":4}','v22:u64 = const() {"value":5}')],
  "group_payload":[('v23:u64 = const() {"value":127}','v23:u64 = const() {"value":63}')],
  "option_good":[('six:u64 = const() {"value":6}','six:u64 = const() {"value":5}')],
  "versions":[('count:u64 = select(double,two,aone)','count:u64 = const() {"value":1}')],
  "command":[('v171:u64 = const() {"value":4}','v171:u64 = const() {"value":2}')],
  "create":[('v6:u64 = const() {"value":4}','v6:u64 = const() {"value":5}'),('v8:u64 = const() {"value":4}','v8:u64 = const() {"value":5}')]}
 new={};inverses=[]
 def clone(source,target,edits=(),calls=True):
  original=old[source];current=original;changes=[]
  sequence=[("fn "+source+"(","fn "+target+"(")]
  if calls:sequence.extend(('"function":"'+a+'"','"function":"'+b+'"') for a,b in RENAMES.items() if '"function":"'+a+'"' in original)
  sequence.extend(edits)
  for before,after in sequence:
   count=current.count(before);need(count>0 and before!=after and after not in current,("unambiguous complete source edit",source,before))
   current=current.replace(before,after);changes.append(dict(before=before,after=after,count=count))
  restored=current
  for row in reversed(changes):
   need(restored.count(row["after"])==row["count"],"complete clone inverse count "+target)
   restored=restored.replace(row["after"],row["before"])
  need(restored==original and target not in old and target not in new,"whole original clone inverse "+source)
  new[target]=current
  inverses.append(dict(source_function=source,derived_function=target,original=pin(original),derived=pin(current),
                       edits=changes,whole_original_function_inverse=True))
 for suffix in CLONES:clone("owned_rmsprop_"+suffix,"owned_adagrad_"+suffix,patches.get(suffix,()))
 clone("owned_rmsprop_create","owned_adagrad_create_base",patches["create"])
 for name in ("owned_optimizer_command","optimizer_audit_record"):
  clone(name,"adagrad_previous_"+name,calls=False)
 replaced={}
 for name,constant_fields in (("owned_optimizer_command",("b18","b56")),("optimizer_audit_record",("b5",))):
  before=old[name];current=before;changes=[]
  pairs=[(v+':u64 = const() {"value":4}',v+':u64 = const() {"value":5}') for v in constant_fields]
  if name=="owned_optimizer_command":
   pairs.extend([('"function":"owned_rmsprop_command"','"function":"owned_adagrad_command"'),
                 ('"function":"rmsprop_previous_owned_optimizer_command"','"function":"adagrad_previous_owned_optimizer_command"')])
  else:
   pairs.extend([('"function":"owned_rmsprop_audit_record"','"function":"owned_adagrad_audit_record"'),
                 ('"function":"rmsprop_previous_optimizer_audit_record"','"function":"adagrad_previous_optimizer_audit_record"')])
  for a,b in pairs:
   need(current.count(a)==1 and b not in current,"exact whole wrapper transformation")
   current=current.replace(a,b);changes.append(dict(before=a,after=b,count=1))
  restored=current
  for row in reversed(changes):restored=restored.replace(row["after"],row["before"])
  need(restored==before,"whole original wrapper inverse")
  replaced[name]=current
  inverses.append(dict(source_function=name,derived_function=name,original=pin(before),derived=pin(current),
                       edits=changes,whole_original_function_inverse=True))
 need(not(set(authored)&set(new)) and not(set(authored)&set(old)),"nonoverlapping new function sets")
 new.update(authored)
 api={n:b for n,b in new.items() if n not in authored and "audit" not in n}
 checks={n:b for n,b in new.items() if n not in authored and "audit" in n}
 files={"inherited-api.hepta":"".join(api.values()),"inherited-checks.hepta":"".join(checks.values()),
        "wrappers.hepta":"".join(replaced.values()),"derivations.json":json.dumps(inverses,sort_keys=True,indent=2)+"\n"}
 return old,new,replaced,files,inverses
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated asserted emitter")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=read(a.parent);kernels=read(HERE/"kernels.hepta")
 old,new,replaced,derived,inverses=derive(raw,kernels)
 copies=["emit.py","compose.py","contract.json","README.md","kernels.hepta",*CHECKERS,
         "official/adagrad.py","official/optimizer.py","official/PointwiseOpsKernel.cpp","official/source-identities.json"]
 inputs={name:read(HERE/name) for name in copies}
 for name,want in CHECKERS.items():need(pin(inputs[name])==want,"whole unchanged original checker "+name)
 a.output.mkdir(parents=True,exist_ok=False)
 for name,data in inputs.items():
  target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as stream:stream.write(data)
 for name,text in derived.items():
  with (a.output/name).open("x") as stream:stream.write(text)
 allfiles={name:pin(read(a.output/name)) for name in [*copies,*derived]}
 lock=dict(schema="heptatorch.owned-adagrad-dense.source-lock.v1",parent=PARENT,parent_functions=3595,
           functions=3595+len(new),files=allfiles,added_functions=list(new),changed_parent_functions=list(replaced))
 with (a.output/"source-lock.json").open("x") as stream:stream.write(json.dumps(lock,sort_keys=True,indent=2)+"\n")
 need(read(a.parent)==raw and all(read(HERE/n)==v for n,v in inputs.items()),"all complete input rereads")
 print(json.dumps(dict(status="PASS_DERIVED_SOURCE_PACKAGE_ONLY",files=len(allfiles)+1,functions=lock["functions"],
                       added=len(new),cloned_original_inverses=len(inverses),parent=PARENT)),flush=True)
if __name__=="__main__":main()
