#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

def assigned(s,key):
 ns=[n for n in ast.parse(s).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==key]
 need(len(ns)==1,"one exact original assigned role "+key);return ast.literal_eval(ns[0].value)
def main():
 a=args(("stage","run-id","attempt"));bounded(10,15,268435456);start=time.monotonic();cpu=time.process_time()
 need(a.stage in("bootstrap","native","machine","paired")and a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one new formal first attempt")
 _,mh=checkout(a);out=a.root/(a.stage+"-controls");out.mkdir(parents=True,exist_ok=False)
 restore=parse(read(a.root/"restore/REPORT.json")[0]);need(restore["status"]=="PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"and restore["head"]==a.head and restore["old_physical_identity_inherited"]is False,"new complete physical restoration")
 source=parse(read(a.root/"source/SOURCE_CHECK_REPORT.json")[0]);need(source["status"]=="PASS_EXACT_CURRENT113_SOURCE"and source["head"]==a.head,"actual original new113 source gate")
 admission=parse(read(a.root/"recovery-controls/BIND_ADMISSION.json")[0]);need(admission["status"]=="PASS_COMPLETE_NEW348_INPUT_BINDING"and admission["head"]==a.head and admission["all348_checked"]is True,"actual complete old-side recovery admission")
 read(RECOVERY/"controls/RECOVERED_NATIVE_IMAGE_BINDING.json",admission["binding"])
 e,c,_=package(a);edits=[];previous=None;functions={}
 if a.stage=="bootstrap":
  old=role(a,"bootstrap_runner")[1].decode();new=old;original_pins=assigned(old,"PINS");i,_=existing(a.repo,False);keys=i["bootstrap_canonical_roles"]
  rows=restore["bootstrap12_canonical_source_bindings"];actual={x["role"]:x for x in rows}
  need(len(rows)==len(actual)==len(keys)==12 and set(actual)==set(keys),"all12 original compiler source roles")
  need({k for k in original_pins if Path(k).is_absolute()}=={str(relative(CANONICAL_BASE/"source/rel8-short-jump-v2",n))for n in keys.values()},"all and only12 absolute original bootstrap inputs")
  for rolekey,name0 in keys.items():
   row=actual[rolekey];b=role(a,rolekey)[1];staged=relative(a.root/"compiler-source",name0);canonical=relative(CANONICAL_BASE/"source/rel8-short-jump-v2",name0)
   need(row["name"]==name0 and row["new_physical_entity"]is True and row["old_physical_identity_inherited"]is False,"new exact canonical input identity")
   bs,rs=read(staged);bc,rc=read(canonical);need(bs==bc==b,"entire staged and canonical fixed body")
   same(rs,row["staged"],"same staged physical identity");same(rc,row["canonical"],"same canonical physical identity")
   need(original_pins[str(canonical)]==(len(b),pin(b)["sha256"]),"whole original PINS accepts all12 actual inputs")
  name="RUN_BOOTSTRAP.py";argv=[str(out/name),"--root",str(a.root/"bootstrap-inputs"),"--output",str(a.root/"bootstrap/result")]
 elif a.stage=="native":
  previous,_=prior_stage(a,"bootstrap",a.run_id,a.attempt)
  report=parse(read(a.root/"bootstrap/result/REPORT.json",previous["original_report"])[0]);need(report["status"]=="PASS_NATIVE_REL8_BOOTSTRAP_COMPONENT"and report["actual_native_processes"]==17 and report["self_hosted_generation1_equals_generation2"]is True,"new actual17 full bootstrap")
  producer=a.root/"bootstrap/result/products/rel8-generation-2-compiler";pr=read(producer,COMPILER)[0];same(short(report["new_compiler"]),COMPILER,"actual newly bootstrapped compiler")
  tools=a.root/"toolchain";tools.mkdir(parents=True,exist_ok=False);put(tools/"stack-module-compiler",pr,0o500)
  lr=read(OLD_NATIVE/"cold/toolchain/stack-linker-session",c["profile"]["toolchain"]["linker"])[0];put(tools/"stack-linker-session",lr,0o500)
  old=role(a,"native_runner")[1].decode();new=old
  for key,value in(("PACKAGE","Path("+repr(str(a.root/"source/package"))+")"),("TOOLS","Path("+repr(str(tools))+")"),("OUT","Path("+repr(str(a.root/"native/result"))+")")):new=assignment(new,key,value,edits)
  name="RUN_NATIVE65.py";argv=[str(out/name)]
 elif a.stage=="machine":
  previous,_=prior_stage(a,"native",a.run_id,a.attempt);root=a.root/"native/result"
  nr=read(root/"REPORT.json",previous["original_report"])[0];native=parse(nr)
  need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["whole_inputs_after_equal"]is True,"same actual fresh65")
  br=read(root/"cold/build.json",native["build"])[0];image=read(root/"cold/heptatorch",IMAGE)[0]
  old=role(a,"machine_adapter")[1].decode();new=old
  for key,value in(("PACKAGE","Path("+repr(str(a.root/"source/package"))+")"),("BUILD_ROOT","Path("+repr(str(root))+")"),("EXPECTED_REPORT",repr(short(pin(nr)))),("EXPECTED_BUILD",repr(short(pin(br)))),("EXPECTED_IMAGE",repr(short(pin(image))))):new=assignment(new,key,value,edits)
  new=replace_exact(new,str(CANONICAL_BASE/"source/rel8-short-jump-v2/runtime-binding-v2/toolchain"),str(a.root/"toolchain"),edits)
  for filename,r in(("ORIGINAL_MACHINE64_CONTROLLER.py","machine_controller"),("ORIGINAL_SUPERVISED65.py","original_supervisor"),("CHECK_COMPLETE_ORIGINAL_HEADER.py","header_checker"),("ENTRY.py","new_entry"),("DERIVED_BUILDER_BLOCK.py","derived_builder_block"),("NEW_LOCAL_EXECUTED_BUILDER_RELATION.json","full_two_constant_builder_relation"),("RUN_MACHINE_ONCE.py","machine_supervisor")):put(out/filename,role(a,r)[1])
  specs=assigned(old,"BLOCK_SPEC");same(specs,assigned(new,"BLOCK_SPEC"),"all5 original computation block specifications")
  whole=role(a,"machine_controller")[1]
  for spec in specs:same(short(pin(whole[spec["offset"]:spec["offset"]+spec["bytes"]])),{"bytes":spec["bytes"],"sha256":spec["sha256"]},"whole original block "+spec["name"])
  name="RUN_MACHINE64.py";argv=[str(out/name)]
 else:
  previous,_=prior_stage(a,"machine",a.run_id,a.attempt);prior_stage(a,"native",a.run_id,a.attempt)
  root=a.root/"native/result";nr=read(root/"REPORT.json")[0];br=read(root/"cold/build.json")[0];read(root/"cold/heptatorch",IMAGE)
  binding_path=RECOVERY/"controls/RECOVERED_NATIVE_IMAGE_BINDING.json";binding=read(binding_path,admission["binding"])[0]
  machine_path=a.root/"machine-controls/result/REPORT.json";mr=read(machine_path,previous["original_report"])[0];m=parse(mr)
  terminal_path=a.root/"machine-process/TERMINAL.json";terminal=read(terminal_path)[0];t=parse(terminal)
  need(t["status"]=="PASS"and t["exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["actual_resources_pass"]is True and t["timed_out"]is False,"real completed MACHINE supervisor")
  old=role(a,"paired_reader")[1].decode();new=old;fixed=assigned(old,"FIXED");updated=assigned(old,"FIXED")
  updated["new"]["report"]=(len(nr),pin(nr)["sha256"]);updated["new"]["build"]=(len(br),pin(br)["sha256"])
  trial=assigned(old,"FIXED");trial["new"]["report"]=updated["new"]["report"];trial["new"]["build"]=updated["new"]["build"];same(trial,updated,"only actual new65 report/build roles")
  new=assignment(new,"FIXED",repr(updated),edits)
  pairs=[(297974,len(binding)),("e3d560cbef9689d4e9931658a3e2527b37af445a2e93fefef43607f63c34a68c",pin(binding)["sha256"]),(167696,len(mr)),("7ef57069642af0c58297ccb24ddcf611e46d77bf6a5672ccb19ed475dd6f1468",pin(mr)["sha256"]),(877,len(terminal)),("6f3925d55917bd61c9f1bcf10602ac3f9d82ab99b093206ceb5078614642da84",pin(terminal)["sha256"]),(4177576,m["complete_machine_proof"]["decoded"]["bytes"])]
  for oldsize,oldhash,data in((297974,pairs[1][0],binding),(167696,pairs[3][0],mr),(877,pairs[5][0],terminal)):
   new=replace_exact(new,'('+str(oldsize)+',"'+oldhash+'")',repr((len(data),pin(data)["sha256"])),edits)
  new=replace_exact(new,'comp["decoded"]["bytes"]==4177576','comp["decoded"]["bytes"]=='+str(pairs[-1][1]),edits)
  functions={"bind_recovered_and_current_machine":[[x,y]for x,y in pairs if type(x)is not type(y)or x!=y]}
  for dep in("ORIGINAL_ABI3_DECODER.txt","ORIGINAL_STACK_INSPECTOR.py","ORIGINAL_TOOL_LINKER_AUTHORING.txt","ORIGINAL_COMPLETE_BUILDER.py","ORIGINAL_LOCAL_MACHINE64_ADAPTER.py","ORIGINAL_COMPLETE_MACHINE64_CONTROLLER.py"):put(out/dep,role(a,"paired_dep:"+dep)[1])
  name="READ_COMPLETE_REL8_RELATION.py";argv=[str(out/name),"--old-cold",str(OLD_NATIVE/"cold"),"--new-cold",str(root/"cold"),"--old-report",str(OLD_NATIVE/"REPORT.json"),"--new-report",str(root/"REPORT.json"),"--old-recovery-binding",str(binding_path),"--new-machine-report",str(machine_path),"--new-machine-terminal",str(terminal_path),"--output",str(a.root/"paired/result")]
 cr,rr=write_control(out,name,old,new,edits,functions);e.recheck(c);recheck()
 report=dict(schema="heptatorch.rel8-exact-D7.formal-ci.stage-preparation.v1",status="PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS",stage=a.stage,run_id=a.run_id,attempt=1,head=a.head,manifest=mh,controller=cr,complete_controller_relation=rr,argv=argv,source=SOURCE,profile=PROFILE,original14_limits=LIMITS,all_original_inputs_unchanged=True,function_identity_constant_changes=functions,only_named_identity_constants_changed=True,predecessor=pin(enc(previous))if previous is not None else None,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_or_model_executed=False)
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original stage preparation10CPU15wall")
 rr=put(out/"PREPARE_REPORT.json",report);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=short(rr)),sort_keys=True))
if __name__=="__main__":main()
