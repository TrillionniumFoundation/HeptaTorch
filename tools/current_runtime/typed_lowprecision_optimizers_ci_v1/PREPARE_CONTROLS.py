#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==8926 and hashlib.sha256(_RAW).hexdigest()=="d91a163c78196b708f5d7240392ec19b14d06d6ab02f8a3739bbe7a19adc4887"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

def edit_all(before,changes):
 after=before;edits=[]
 for old,new,count in changes:
  need(old!=new and after.count(old)==count and new not in after,"one exact controller binding")
  after=after.replace(old,new);edits.append({"before":old,"after":new,"count":count})
 inverse=after
 for row in reversed(edits):
  need(inverse.count(row["after"])==row["count"],"unique whole controller reverse")
  inverse=inverse.replace(row["after"],row["before"])
 need(inverse==before,"entire original controller recovered");ast.parse(after);compile(after,"new-controller","exec",dont_inherit=True,optimize=0)
 return after,edits
def assignment(text,name,value):
 rows=re.findall("^"+re.escape(name)+"=.*$",text,re.M);need(len(rows)==1,"one original assignment "+name);return(rows[0],name+"="+value,1)
def controls(repo):
 return{n:read(repo/PREFIX/"frozen"/n,w)[0]for n,w in FIXED.items()}
def source_gate(a):
 return preceding_process(a,"source-process",["/usr/bin/python3","-I","-S","-B",str(a.root/"alpha-source/ENTRY.py"),"--package",str(a.root/"alpha-source/package"),"check"],10,15,268435456,"PASS_COMPLETE110_SOURCE_ONLY")
def main():
 a=args(("mode",));need(a.mode in("native","machine"),"one explicit preparation")
 bounded(10,15,268435456);begin=time.monotonic();cpu=time.process_time()
 out=a.root/(a.mode+"-controls");out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.composed-alpha.full65-ci.prepare.v1","status":"FAIL","mode":a.mode,"compiler_or_linker_or_VM_or_Torch_executed":False}
 try:
  manifest,manifest_pin=checkout(a);f=controls(a.repo);gate=source_gate(a)
  e,c,_=package(a);p=c["profile"];base=a.root/"v6-restore/restored";toolroot=base/"input/toolchain"
  for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(toolroot/name,p["toolchain"][role])
  package_path=a.root/"alpha-source/package";native=a.root/"native/result"
  if a.mode=="native":
   before=f["ORIGINAL_NATIVE65.py"].decode()
   changes=[assignment(before,"PACKAGE","Path("+repr(str(package_path))+")"),assignment(before,"TOOLS","Path("+repr(str(toolroot))+")"),assignment(before,"OUT","Path("+repr(str(native))+")"),assignment(before,"EXPECTED_PROFILE",json.dumps(PROFILE,separators=(",",":"))),assignment(before,"SOURCE",json.dumps(SOURCE,separators=(",",":"))),
    ('{"blocks":44684,"functions":4580,"instructions":211154,"units_planned":64}','{"blocks":45030,"functions":4634,"instructions":213070,"units_planned":64}',2),
    ('build["complete_core_bodies_matched"]==4580','build["complete_core_bodies_matched"]==4634',1),
    ('exact96c6d961 low-precision Adam v6 runtime','exacte157e693 typed low-precision optimizer runtime',1),
    ('heptatorch.current96c6d961-lowprecision-adam-v6.new-local-original65-diagnostic.v1','heptatorch.typede157e693.new-ci-original65-observer.v1',1),
    ('RLIMIT_AS per-process; actual cgroup unavailable','RLIMIT_AS per-process; separate CI_STAGE_REPORT records actual aggregate cgroup',1)]
   after,edits=edit_all(before,changes);controller_name="RUN_ORIGINAL65.py"
   computational_blocks_unchanged=True;expected_counts=None
  else:
   nr,native_report_row=read(native/"REPORT.json");s=parse(nr)
   stage_raw,_=read(a.root/"native/CI_STAGE_REPORT.json");stage=parse(stage_raw)
   need(stage["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and stage["stage"]=="native"and stage["exit_code"]==0 and stage["all_final_inputs_unchanged"]is True and stage["head"]==a.head,"actual successful native aggregate stage")
   need(stage["original_report"]==pin(nr),"same actual whole native report")
   need(s["schema"]=="heptatorch.typede157e693.new-ci-original65-observer.v1"and s["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and s["exit_code"]==0 and s["stdout_EOF"]is True and s["stderr_EOF"]is True and s["whole_inputs_after_equal"]is True and not s["cleanup_actions"],"complete original native success")
   br,_=read(native/"cold/build.json");build=parse(br);image,_=read(native/"cold/heptatorch")
   need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["all_inputs_unchanged"]is True and build["complete_core_bodies_matched"]==4634 and len(build["units"])==64 and len(build["processes"])==65,"fresh complete64/65 counts")
   need(short(pin(br))==short(s["build"])and short(pin(image))==short(s["products"]["image"])and len(image)<=LIMITS["image_bytes"],"actual full native/build identities")
   same(build["limits"],LIMITS,"all original14 limits")
   need(all(build[k]==v for k,v in COUNTS.items()),"exact source aggregate population")
   for r in build["processes"]:need(r["started"]is True and r["exit_code"]==0 and r["stdout_EOF"]is True and r["stderr_EOF"]is True and not r.get("timed_out",False)and r["elapsed_seconds"]<=120 and r["stderr_bytes"]==0,"all65 original terminal records")
   oldbuilder_path=package_path/"source82/tools/current_runtime/build.py";oldbuilder_raw,_=read(oldbuilder_path,p["files"]["source82/tools/current_runtime/build.py"])
   M=module(oldbuilder_raw,oldbuilder_path,"_composed_alpha_original_import_census");mr=c["data"][p["source_manifest"]];sm=parse(mr);need(len(sm["units"])==64,"all original64 units")
   source_root=package_path/"source82/tools/current_runtime/source";census=[];imported=0
   for u in sm["units"]:
    source,row=read(source_root/u["path"]);need(row["sha256"]==u["sha256"],"whole manifest unit identity")
    parsed=M.parse_source(source,unit=True)
    count=sum(target.decode()in parsed["imports"]for b in parsed["definitions"].values()for target in M.CALL.findall(b))
    need(count==sum(target.decode()in parsed["imports"]for target in M.CALL.findall(source)),"entire source and full-body imported call census agree")
    census.append({"name":u["name"],"source":pin(source),"counts":{k:parsed[k]for k in("functions","blocks","instructions")},"imported_call_occurrences":count});imported+=count
   need(imported==27263,"fixed independently read whole64 imported-call population")
   expected_counts={"functions":4634,"blocks":45030,"instructions":213070,"external_calls":imported,"unit_count":64}
   put(out/"COMPLETE_IMPORTED_CALL_CENSUS.json",{"schema":"heptatorch.composed-alpha.full65-ci.actual-fixed-source-import-census.v1","counts":expected_counts,"all64":census,"source":SOURCE,"profile":PROFILE,"original_parser":pin(oldbuilder_raw),"native_executed":False})
   before=f["ORIGINAL_LOCAL_MACHINE64.py"].decode()
   changes=[assignment(before,"PACKAGE","Path("+repr(str(package_path))+")"),assignment(before,"BUILD_ROOT","Path("+repr(str(native))+")"),assignment(before,"ARTIFACT","Path("+repr(str(base))+")"),assignment(before,"EXPECTED_COUNTS",json.dumps(expected_counts,separators=(",",":"))),assignment(before,"EXPECTED_ENTRY",json.dumps(short(FIXED["ENTRY.py"]),separators=(",",":"))),assignment(before,"EXPECTED_PROFILE",json.dumps(PROFILE,separators=(",",":"))),assignment(before,"EXPECTED_REPORT",json.dumps(short(pin(nr)),separators=(",",":"))),assignment(before,"EXPECTED_BUILD",json.dumps(short(pin(br)),separators=(",",":"))),assignment(before,"EXPECTED_IMAGE",json.dumps(short(pin(image)),separators=(",",":"))),
    ('profile["source_counts"]=={"functions":4580,"blocks":44684,"instructions":211154,"units_planned":64}','profile["source_counts"]=={"functions":4634,"blocks":45030,"instructions":213070,"units_planned":64}',1),
    ('J["complete_core_bodies_matched"]==4580','J["complete_core_bodies_matched"]==4634',1),
    ('heptatorch.current96c6d961-lowprecision-adam-v6.new-local-original65-diagnostic.v1','heptatorch.typede157e693.new-ci-original65-observer.v1',1),
    ('Path("/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1/toolchain")','Path('+repr(str(toolroot))+')',1),
    ('toolchain/build/sources/parent-linker.hepta','input/machine-extra/0002/parent-linker.hepta',1),
    ('toolchain/build/sources/candidate-linker.hepta','input/machine-extra/0000/candidate-linker.hepta',1),
    ('toolchain/build/sources/page_stack_source.py','input/machine-extra/0001/page_stack_source.py',1),
    ('new96c6d961lowpadam','typedlowpe157e693',5),
    ('"aggregate_cgroup_unavailable":True','"aggregate_cgroup_verified_by_this_observer":False',1)]
   after,edits=edit_all(before,changes);controller_name="RUN_MACHINE64.py"
   # These five complete blocks and all17 selected original helpers are never rewritten.
   old_tree,new_tree=ast.parse(before),ast.parse(after)
   old_block=next(n for n in old_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="BLOCK_SPEC"for t in n.targets))
   new_block=next(n for n in new_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="BLOCK_SPEC"for t in n.targets))
   same(ast.literal_eval(old_block.value),ast.literal_eval(new_block.value),"every exact original computational block")
   for spec in ast.literal_eval(old_block.value):
    whole=f["ORIGINAL_MACHINE64_CONTROLLER.py"][spec["offset"]:spec["offset"]+spec["bytes"]]
    need(short(pin(whole))==short(spec),"complete unchanged original block bytes")
   for n in("ENTRY.py","ORIGINAL_MACHINE64_CONTROLLER.py","ORIGINAL_SUPERVISED65.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"):put(out/n,f[n])
   computational_blocks_unchanged=True
  cp=put(out/controller_name,after.encode())
  relation={"schema":"heptatorch.composed-alpha.full65-ci.controller-whole-inverse.v1","mode":a.mode,"before":{"text":before,**pin(before.encode())},"after":{"text":after,**pin(after.encode())},"edits":edits,"entire_inverse_equal":True,"all_original_operations_of_build_decoder_stack_header_algorithms_preserved":True,"original14_limits":LIMITS,"original_stage_wall600_per_tool120_4GiB_unchanged":True,"original_local_conservative_qualification_flags_preserved":True,"actual_aggregate_admission_recorded_separately":True}
  put(out/"COMPLETE_CONTROLLER_RELATION.json",relation)
  e.recheck(c);recheck();elapsed=time.monotonic()-begin;cpu_used=time.process_time()-cpu
  need(elapsed<=15 and cpu_used<=10,"original10CPU15wall prepare boundary")
  report.update(status="PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS",manifest=manifest_pin,controller=cp,source=SOURCE,profile=PROFILE,counts=COUNTS,expected_machine_counts=expected_counts,source_gate=gate,all_original_inputs_unchanged=True,all_original_computational_blocks_unchanged=computational_blocks_unchanged,original14_limits=LIMITS,CPU_seconds=cpu_used,wall_seconds=elapsed,inputs=list(WATCH.values()))
 except BaseException as ex:report.update(error_type=type(ex).__name__,error=str(ex),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-begin)
 finally:
  put(out/"PREPARE_REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
