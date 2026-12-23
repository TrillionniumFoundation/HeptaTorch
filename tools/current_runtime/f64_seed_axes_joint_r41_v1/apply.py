#!/usr/bin/env python3
"""Apply or reverse the complete pinned 60-file F64 physical-seed increment."""
import argparse,copy,os,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
RUNTIME="tools/current_runtime/source/runtime.hepta"
MANIFEST="tools/current_runtime/source/manifest.json"
OWNER="f64_bcast_union_r38_v1"
UNIT="tools/current_runtime/source/units/"+OWNER+".hepta"
FUNCTION="stridedlayout60021_reduce"
def pin(raw):return {"bytes":len(raw),"sha256":c.sha(raw)}
def membership(root,files):
 found=set()
 for directory,dirs,names in os.walk(root,followlinks=False):
  for name in dirs:c.need(not(Path(directory)/name).is_symlink(),"no source symlink directory")
  for name in names:found.add(str((Path(directory)/name).relative_to(root)))
 extra=found-set(files);c.need(not extra or extra=={"apply-report.json"},"exact source membership")
 c.need(set(files)<=found and len(files)==60,"all sixty source files")
 if extra:
  old=c.parse(c.read(root/"apply-report.json")[0])
  c.need(old["schema"]in("heptatorch.seed-axes.whole60-transform.r41.v1","heptatorch.saved-error-compat.source-transform.r40.v1")and old["status"]=="PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM"
   and old["source_files"]==60 and set(old["output_files"])==set(files),"only the explicit preceding transform receipt")
  for name,row in old["output_files"].items():c.need({k:row[k]for k in("bytes","sha256")}==files[name],"preceding receipt content pins")
def transform(data,reverse,contract,builder,pkg):
 before=c.read(pkg/"patch/before/stridedlayout60021_reduce.hepta")[0]
 after=c.read(pkg/"patch/after/stridedlayout60021_reduce.hepta")[0]
 helpers=[(name,c.read(pkg/"patch/after"/(name+".hepta"))[0])for name in contract["helper_order"]]
 initial=builder.parse_source(data[RUNTIME]);definitions=initial["definitions"];runtime=data[RUNTIME]
 c.need(builder.signature(builder.HEADER.match(before))==builder.signature(builder.HEADER.match(after)),"existing ABI byte types unchanged")
 if reverse:
  for name,body in reversed(helpers):
   c.need(definitions[name]==body and runtime.endswith(body),"complete helper suffix reverse");runtime=runtime[:-len(body)]
  c.need(definitions[FUNCTION]==after and runtime.count(after)==1,"whole target function reverse");runtime=runtime.replace(after,before,1)
 else:
  c.need(definitions[FUNCTION]==before and runtime.count(before)==1,"whole parent function forward");runtime=runtime.replace(before,after,1)
  for name,body in helpers:
   c.need(name not in definitions and body.startswith(("fn "+name+"(").encode())and body.endswith(b"end\n"),"complete new helper body")
   runtime+=body
 target=builder.parse_source(runtime);newdefs=target["definitions"]
 oldnames=set(definitions);newnames=set(newdefs);helper_names={name for name,_ in helpers}
 c.need((oldnames-newnames==helper_names and not newnames-oldnames)if reverse else(newnames-oldnames==helper_names and not oldnames-newnames),"exact added helper set")
 c.need({name for name in oldnames&newnames if definitions[name]!=newdefs[name]}=={FUNCTION},"all other whole function bodies unchanged")
 manifest=c.parse(data[MANIFEST]);heads={};owners={};parts={}
 for entry in manifest["units"]:
  relative="tools/current_runtime/source/"+entry["path"];body=data[relative];parsed=builder.parse_source(body,unit=True);parts[entry["name"]]=(entry,body,parsed)
  for name in parsed["exports"]:heads[name]=builder.HEADER.match(parsed["definitions"][name])[0]
  if entry["name"]not in builder.SUPPORT:owners[entry["name"]]=list(parsed["definitions"])
 heads.update({name:builder.HEADER.match(body)[0]for name,body in newdefs.items()})
 entry,body,parsed=parts[OWNER];names=list(parsed["definitions"]);order=[name for name,_ in helpers]
 if reverse:
  c.need(names[-len(order):]==order,"exact helper local order inverse");names=names[:-len(order)]
 else:names+=order
 local=set(names);imports=sorted({name.decode()for fun in names for name in builder.CALL.findall(newdefs[fun])}-local)
 declarations=[re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",heads[name])for name in imports]
 c.need(all(x.endswith(b"external()\n")for x in declarations),"all full external declarations regenerated")
 unit=body.splitlines(keepends=True)[0]+b"exports("+",".join(names).encode()+b")\n"+b"".join(declarations)+b"".join(newdefs[name]for name in names)
 out=dict(data);out[RUNTIME]=runtime;out[UNIT]=unit
 target_manifest=c.read(pkg/("manifest.before.json"if reverse else"manifest.after.json"))[0];expected=c.parse(target_manifest)
 derived=copy.deepcopy(manifest);derived["name"]=expected["name"]
 for key in("functions","blocks","instructions"):derived["runtime"][key]=target[key]
 derived["runtime"]["sha256"]=c.sha(runtime)
 for item in derived["units"]:
  if item["name"]==OWNER:item["sha256"]=c.sha(unit)
 c.need(c.encoded(derived)==target_manifest,"complete manifest inverse with only declared identity/census changes")
 out[MANIFEST]=target_manifest
 c.need({name for name in data if data[name]!=out[name]}=={RUNTIME,MANIFEST,UNIT},"exact three changed files")
 calls=0;after_owners={}
 for item in derived["units"]:
  relative="tools/current_runtime/source/"+item["path"];p=builder.parse_source(out[relative],unit=True)
  calls+=sum(name.decode()in p["imports"]for name in builder.CALL.findall(out[relative]))
  if item["name"]not in builder.SUPPORT:after_owners[item["name"]]=list(p["definitions"])
 for name,sequence in owners.items():
  if name==OWNER:
   c.need([x for x in sequence if x not in helper_names]==[x for x in after_owners[name]if x not in helper_names],"all old numeric owners/local order")
  else:c.need(sequence==after_owners[name],"every other unit owner/order")
 side=contract["before"if reverse else"after"]
 c.need(calls==side["external_calls"]and target["functions"]==side["functions"],"recount complete source census")
 c.need(builder.LIMITS==contract["limits"]and calls<=32768,"all original fourteen fixed limits")
 for name,expected_pin in side["files"].items():c.need(pin(out[name])==expected_pin,"complete target file bytes: "+name)
 return out,{"changed_functions":[FUNCTION],"added_helpers":order,"changed_units":[OWNER],"functions":target["functions"],"external_calls":calls,
  "call_headroom":32768-calls,"all_other_whole_functions_unchanged":True,"all_existing_934_owner_migrations_and_local_order_retained":True}
def main():
 c.guard();ap=argparse.ArgumentParser(description=__doc__)
 for name in("basis","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--reverse",action="store_true");a=ap.parse_args()
 pkg=c.direct(Path(__file__).absolute().parent);basis=c.direct(a.basis);out=c.direct(a.output)
 raw,index_pin=c.read(pkg/"INPUTS.json");c.need(c.sha(raw)==a.inputs_sha256,"fixed public input index");idx=c.parse(raw)
 c.need(idx["schema"]=="heptatorch.seed-axes.inputs.r41.v1","fixed seed source schema")
 for name,record in idx["files"].items():c.read(pkg/c.relative(name),record)
 contract=c.parse(c.read(pkg/"CONTRACT.json",idx["files"]["CONTRACT.json"])[0])
 parent=c.parse(c.read(pkg/"parent-INPUTS.json",idx["parent_index"])[0])
 c.need(parent["source_outputs"]==contract["before"]["files"]and parent["whole_function_owner_migrations_retained"]==934
  and parent["limits"]==contract["limits"]and parent["modules"]==idx["modules"],"whole published parent60,934 owners,13 clients")
 c.need(set(contract["before"]["files"])==set(contract["after"]["files"])and len(contract["before"]["files"])==60,"same complete source membership")
 source_side=contract["after"if a.reverse else"before"];target_side=contract["before"if a.reverse else"after"]
 membership(basis,source_side["files"]);data={name:c.read(basis/c.relative(name),record)[0]for name,record in source_side["files"].items()}
 builder=c.module(basis/"tools/current_runtime/build.py",source_side["files"]["tools/current_runtime/build.py"],"seed_axes_pinned_builder")
 def bind(path,digest):
  body,_=c.read(path);c.need(c.sha(body)==digest,"complete source manifest-bound input");return body
 _,units,summary=builder.check_sources(c.parse(data[MANIFEST]),basis/"tools/current_runtime/source",bind)
 c.need(summary==source_side["source_check"]and len(units)==42,"complete source14 limits and census")
 output,proof=transform(data,a.reverse,contract,builder,pkg)
 restored,inverse_proof=transform(output,not a.reverse,contract,builder,pkg)
 c.need(restored==data,"all sixty full bytes invert exactly")
 c.need(not out.exists()and out.parent.is_dir()and basis!=out and basis not in out.parents and pkg not in out.parents,"fresh independent transform output")
 out.mkdir(mode=0o700);output_files={}
 for name,body in output.items():output_files[name]=c.put(out/c.relative(name),body)
 _,newunits,newsummary=builder.check_sources(c.parse(output[MANIFEST]),out/"tools/current_runtime/source",bind)
 c.need(newsummary==target_side["source_check"]and len(newunits)==42,"complete emitted source fourteen limits and census")
 for name,record in output_files.items():c.need(c.read(out/c.relative(name),target_side["files"][name])[1]==record,"whole emitted bytes and nine fields")
 membership(basis,source_side["files"]);c.unchanged()
 report={"schema":"heptatorch.seed-axes.whole60-transform.r41.v1","status":"PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM",
  "direction":"reverse"if a.reverse else"forward","source_files":60,"all60_whole_byte_inverse":True,"proof":proof,
  "inverse_proof":inverse_proof,"source_check":newsummary,"paired13_frontend_modules_unchanged":True,
  "historical_native_or_transform_credit_transferred":False,"all_source_input_and_output_bytes_and_nine_fields_unchanged":True,
  "native_executed":False,"full_pytorch_rewrite_complete":False,"input_index":index_pin,"output_files":output_files}
 receipt=c.put(out/"apply-report.json",c.encoded(report));print(c.encoded({"status":report["status"],"direction":report["direction"],"report":receipt}).decode(),end="",flush=True)
if __name__=="__main__":main()
