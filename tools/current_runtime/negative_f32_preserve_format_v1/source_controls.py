#!/usr/bin/env python3
"""Complete-source negative controls for the independent F32 Neg repair."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 sp=importlib.util.spec_from_file_location("negative_f32_source_controls_project",HERE/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;sp.loader.exec_module(p);return p
def variants(p,source):
 rows=[];bodies=p.bodies(source)
 def add(name,bad,edits):
  p.need(bad!=source and p.sha(bad)!=p.SOURCE,"actual changed full source");rows.append((name,bad,edits))
 for name in p.CHANGED:
  before=bodies[name];after=p.read(HERE/"original"/(name+".hepta"));add("restore-original-"+name,p.once(source,before,after),[dict(before=before.decode(),after=after.decode())])
 for name in p.ADDED:
  before=bodies[name];bad=source.replace(before,b"",1);p.need(source.count(before)==1,"unique omitted complete function");add("remove-complete-"+name,bad,[dict(before=before.decode(),after="")])
 def edit(name,fn,before,after):
  old=bodies[fn];new=p.once(old,before,after);add(name,p.once(source,old,new),[dict(before=old.decode(),after=new.decode())])
 edit("wrong-negative-sign-mask","native_f32_negative_preserve",b'negative_sign_mask:u64 = const() {"value":2147483648}',b'negative_sign_mask:u64 = const() {"value":0}')
 edit("wrong-forward-graph","native_f32_negative_preserve",b'graph_operation:u64 = const() {"value":6}',b'graph_operation:u64 = const() {"value":5}')
 edit("gradient-uses-input-layout","native_negative_incoming_layout",b'strides_offset:u64 = const() {"value":496}',b'strides_offset:u64 = const() {"value":128}')
 edit("wrong-incoming-dispatch","to_original_incoming_describe",b'code:u64 = const() {"value":6}',b'code:u64 = const() {"value":5}')
 marker="scalar_previous_incoming_mark_preserve_targets"
 edit("omit-neg-preserve-member",marker,b'negative_preserve_graph:u64 = const() {"value":6}',b'negative_preserve_graph:u64 = const() {"value":5}')
 edit("remove-old-expm-member",marker,b'expm1_preserve_graph:u64 = const() {"value":82}',b'expm1_preserve_graph:u64 = const() {"value":81}')
 edit("remove-old-rsqrt-member",marker,b'rsqrt_preserve_graph:u64 = const() {"value":83}',b'rsqrt_preserve_graph:u64 = const() {"value":82}')
 edit("change-original-live-check",marker,b'v28:u64 = const() {"value":304}',b'v28:u64 = const() {"value":0}')
 edit("change-original-epoch-check",marker,b'v45:u64 = const() {"value":168}',b'v45:u64 = const() {"value":0}')
 edit("change-original-error-priority",marker,b'v146:u64 = const() {"value":9}',b'v146:u64 = const() {"value":7}')
 add("unlisted-trailing-byte",source+b"\n",[dict(before="",after="\n")])
 p.need(len({p.sha(bad)for _,bad,_ in rows})==len(rows),"all full mutated sources distinct");return rows
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--parent-source",type=Path,required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 p=load();p.contract();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);source=p.construct(parent);positive=p.verify_parent(parent,source);local=p.local_inputs();args.output.mkdir(parents=True,exist_ok=False)
 records=[]
 for name,bad,edits in variants(p,source):
  results=[]
  for fn in (lambda:p.verify_parent(parent,bad),lambda:p.recover_parent(bad)):
   try:fn()
   except ValueError as exc:results.append(dict(rejected=True,error=str(exc)))
   else:raise AssertionError("complete production guard accepted "+name)
  reconstructed=source
  for edit in edits:
   if edit["before"]:reconstructed=p.once(reconstructed,edit["before"].encode(),edit["after"].encode())
   else:reconstructed+=edit["after"].encode()
  p.need(reconstructed==bad,"entire executed mutation reproducible from complete before/after bytes")
  records.append(dict(name=name,sha256=p.sha(bad),bytes=len(bad),complete_edits=edits,production_rejections=results))
 framework=[]
 for name in ("generic_preflight.py","preflight.py","seal.py"):
  for prefix in ("","framework-origin/"):
   path=HERE/(prefix+name);raw=local[path]
   for mode,bad in (("truncate",raw[:-1]),("append",raw+b"\\n"),("change-first-byte",bytes([raw[0]^1])+raw[1:])):
    trial=dict(local);trial[path]=bad
    try:p.verify_framework(trial)
    except (ValueError,KeyError)as exc:framework.append(dict(file=prefix+name,mutation=mode,bytes=len(bad),sha256=p.sha(bad),rejected=True,error=str(exc)))
    else:raise AssertionError("whole framework guard accepted "+prefix+name+"/"+mode)
 p.need(len(framework)==18,"complete original and projected framework corruption census")
 p.need(all(p.read(path)==raw for path,raw in local.items()),"all local and original complete inputs unchanged")
 report=dict(status="PASS_COMPLETE_NEGATIVE_SOURCE_CONTROLS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,positive_source=positive,variants=len(records),production_refusals=2*len(records),records=records,framework_corruption_refusals=len(framework),framework_controls=framework,numerical_or_native_qualification_transferred=False,native_executed=False,compiler_executed=False)
 (args.output/"base-source.hepta").write_bytes(source);(args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps({k:v for k,v in report.items()if k!="records"}),flush=True)
if __name__=="__main__":main()
