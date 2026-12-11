#!/usr/bin/env python3
"""Reject complete corrupted incoming-cache source and contracts without changing original runtime gates."""
import argparse,copy,importlib.util,json,re,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load():
 spec=importlib.util.spec_from_file_location("incoming_cache1179_source_controls_project",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
def variants(p,parent,candidate):
 bodies=p.bodies(candidate)
 def whole(name,body):return p.once(candidate,bodies[name],body)
 def edit(name,needle,replacement,count=1,ordinal=None):
  body=bodies[name];p.need(body.count(needle)==count and needle!=replacement,"exact whole-source mutant seam")
  if ordinal is None:body=body.replace(needle,replacement)
  else:
   positions=[m.start() for m in re.finditer(re.escape(needle),body)];at=positions[ordinal]
   body=body[:at]+replacement+body[at+len(needle):]
  return whole(name,body)
 def constant(name,value,replacement):
  needle=('{"value":'+str(value)+'}').encode()
  return edit(name,needle,('{"value":'+str(replacement)+'}').encode())
 prepare="native_incoming_preserve_prepare";replace="native_incoming_preserve_replace"
 yield "restore-original-known-failing-incoming-constructor",whole("incoming_construct",p.read(HERE/"original-incoming_construct.hepta")),False
 for name in p.ORDER:
  yield "missing-complete-helper-"+name,p.once(candidate,bodies[name],b""),True
  renamed=bodies[name].replace(("fn "+name+"(").encode(),("fn damaged_"+name+"(").encode(),1)
  yield "required-helper-binding-missing-"+name,whole(name,renamed),True
  yield "extra-unexpected-function-"+name,candidate+renamed,True
 yield "occupied-branch-selection-inverted",edit(prepare,b"compare.ne(q6,q9)",b"compare.eq(q6,q9)"),False
 for label,old,new in (("hold-count",b"compare.ne(q62,q54)",b"compare.ne(q62,q62)"),
  ("public-hold",b"compare.ne(q66,q53)",b"compare.ne(q66,q66)"),
  ("storage-shared-count",b"compare.lt(q70,q55)",b"compare.lt(q70,q70)"),
  ("owned-storage",b"compare.ne(q74,q54)",b"compare.ne(q74,q74)"),
  ("version-shared-count",b"compare.lt(q78,q55)",b"compare.lt(q78,q78)"),
  ("incoming-version",b"compare.ne(q82,q49)",b"compare.ne(q82,q82)"),
  ("extent",b"compare.ne(q89,q90)",b"compare.ne(q89,q89)"),
  ("cached-data-pointer",b"compare.ne(q99,q96)",b"compare.ne(q99,q99)")):
  yield "bypassed-original-invariant-"+label,edit(prepare,old,new),False
 yield "unknown-preserve-callee",edit(prepare,b'{"function":"dview_trim_preserve"}',b'{"function":"missing_preserve_callee"}'),True
 yield "wrong-allocator-call-ABI",edit(replace,b'{"function":"alloc"}',b'{"function":"native_incoming_preserve_prepare"}'),True
 yield "wrong-version-preflight-kind",edit(replace,b'{"value":3}',b'{"value":2}',count=3,ordinal=0),False
 for value,replacement in ((544,448),(552,256),(560,536),(568,456)):
  yield "early-or-wrong-cache-publication-field-"+str(value),constant(replace,value,replacement),False
 yield "wrong-old-storage-release-type",edit(replace,b'{"function":"hold_release"}',b'{"function":"so_version_release"}',count=2,ordinal=1),False
 yield "wrong-old-version-release-type",edit(replace,b'{"function":"so_version_release"}',b'{"function":"hold_release"}'),False
 oldtrim=bodies["dview_trim_preserve"]
 needle=b"compare.ne(v108,v109)"
 p.need(oldtrim.count(needle)==1,"original complete trim ownership guard")
 yield "original-trim-guard-weakened",whole("dview_trim_preserve",oldtrim.replace(needle,b"compare.lt(v108,v109)")),False
 source=bodies[prepare];needle=b"q14"
 p.need(source.count(needle)==2,"original block-local duplicated-name control")
 yield "cross-block-SSA-binder-duplicated",whole(prepare,source.replace(needle,b"q0")),True
 header=source[:source.index(b"\n")+1]
 badblock=b"block control_overbound("+b",".join(("u"+str(i)+":u64").encode() for i in range(17))+b")\n"
 yield "original-seventeen-block-parameter-limit",whole(prepare,source.replace(header,header+badblock,1)),True
 body=bodies[replace];needle=b'{"function":"storage_capacity"}'
 yield "removed-version-slot-preflight-by-wrong-ABI",whole(replace,body.replace(needle,b'{"function":"so_slot_available"}',1)),True
 yield "helper-entry-ABI-mismatch",whole(prepare,bodies[prepare].replace(b"q0:mutbuf",b"q0:u64",1)),True
 yield "helper-return-ABI-mismatch",whole(replace,bodies[replace].replace(b" -> (u64)",b" -> (bool)",1)),True
def check(p,parent,candidate,output):
 output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 p.need(p.construct(parent)==candidate and p.recover_parent(candidate)==parent,"whole positive source inverse")
 parsed=p.generic_parse(candidate);watched=p.verify_inputs();rows=[];seen=set()
 for index,(label,bad,parser_refusal) in enumerate(variants(p,parent,candidate)):
  digest=p.sha(bad);p.need(digest!=p.SOURCE and digest not in seen,"all declared complete mutants distinct");seen.add(digest)
  rejected=0;errors=[]
  for gate in ("verify_parent","recover_parent"):
   try:
    if gate=="verify_parent":p.verify_parent(parent,bad)
    else:p.recover_parent(bad)
   except (ValueError,AssertionError,KeyError) as ex:rejected+=1;errors.append(dict(gate=gate,error=str(ex)))
   else:raise AssertionError("complete corrupted source admitted: "+label+"/"+gate)
  parser_error=None
  if parser_refusal:
   try:p.generic_parse(bad)
   except (ValueError,AssertionError,KeyError) as ex:parser_error=str(ex)
   else:raise AssertionError("frozen generic/SSA/ABI parser admitted "+label)
  path=output/("source-%03d.hepta"%index);path.write_bytes(bad)
  rows.append(dict(label=label,source_sha256=digest,bytes=len(bad),production_refusals=rejected,
   original_parser_or_SSA_or_ABI_refusal_required=parser_refusal,parser_error=parser_error,errors=errors))
 p.need(len(rows)==31,"all31 declared source mutation roles")
 pristine=p.contract();contract_rows=[];oldread=p.read
 changes=[
  ("wrong-function-count",lambda x:x.update(functions=x["functions"]+1)),
  ("unknown-contract-key",lambda x:x.update(unrecognized=True)),
  ("missing-allocation-atomicity-key",lambda x:x.pop("allocator_failure_preserves_all_old_incoming_cache_and_data")),
  ("allow-early-old-release",lambda x:x.update(release_old_cache_hold_then_version_after_new_pair_is_ready=False)),
  ("rewrite-old-version",lambda x:x.update(original_version_counters_not_rewritten=False))]
 try:
  for label,change in changes:
   value=copy.deepcopy(pristine);change(value);damaged=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
   p.read=lambda path,pin=None,raw=damaged:raw if Path(path)==HERE/"source-contract.json" else oldread(path,pin)
   try:p.contract()
   except (ValueError,AssertionError,KeyError) as ex:contract_rows.append(dict(label=label,sha256=p.sha(damaged),error=str(ex)))
   else:raise AssertionError("corrupted source contract admitted: "+label)
 finally:p.read=oldread
 p.need(p.contract()==pristine and all(p.read(path)==raw for path,raw in watched.items()),"complete source inputs unchanged after all controls")
 report=dict(status="PASS_INCOMING_CACHE1179_LOCAL_COMPLETE_SOURCE_AND_CONTRACT_REFUSALS",
  source_sha256=p.SOURCE,functions=p.FUNCTIONS,blocks=parsed["blocks"],
  corrupted_candidates=len(rows),production_refusals=sum(r["production_refusals"] for r in rows),
  source_mutations=rows,contract_refusals=contract_rows,
  complete_parent_source_inverse=True,original_parser_parameter_limits_unmodified=True,
  inherited_source_controls_executed=False,native_execution_performed=False,
  numerical_qualification_transferred=False,seconds=time.monotonic()-started)
 save(output/"report.json",report);print(json.dumps({k:report[k] for k in ("status","source_sha256","corrupted_candidates","production_refusals","seconds")},sort_keys=True),flush=True)
 return report
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--parent-source",type=Path,required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 p=load();p.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure source process")
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 try:check(p,parent,candidate,args.output)
 except BaseException:
  args.output.mkdir(parents=True,exist_ok=True);save(args.output/"failure.json",dict(status="FAIL_SOURCE_CONTROLS",traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
