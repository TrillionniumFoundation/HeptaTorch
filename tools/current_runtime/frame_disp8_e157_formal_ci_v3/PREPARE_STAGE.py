#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==11419 and hashlib.sha256(_RAW).hexdigest()=="3f467f1926ae802b4dd9ee14a884a1c5a27eeb017a39b3f72638652082cee76f"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())

def main():
 a=args(("stage","run-id","attempt"));bounded(10,15,268435456);start=time.monotonic();cpu=time.process_time()
 need(a.stage in("bootstrap","native","machine","paired")and a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one new stage identity")
 _,mh=checkout(a);out=a.root/(a.stage+"-controls");out.mkdir(parents=True,exist_ok=False)
 restore=parse(read(a.root/"restore/REPORT.json")[0]);need(restore["status"]=="PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"and restore["head"]==a.head and restore["old_physical_identity_inherited"]is False,"new complete physical input restoration")
 source_gate=parse(read(a.root/"source/SOURCE_CHECK_REPORT.json")[0]);need(source_gate["status"]=="PASS_EXACT_CURRENT113_SOURCE"and source_gate["head"]==a.head,"actual original whole source gate")
 e,c,_=package(a);edits=[];previous=None
 if a.stage=="bootstrap":
  old=role(a,"bootstrap_runner")[1].decode();new=old
  keys={"derived-source-v1/compiler/source.hepta":"new_compiler_source","derived-source-v1/partition/frontend.hepta":"new_frontend","derived-source-v1/partition/backend.hepta":"new_backend","derived-source-v1/REPORT.json":"compiler_source_report","independent-proof-v1/REPORT.json":"compiler_proof_report","independent-proof-v1/COMPLETE_PROOF.json":"compiler_proof"}
  original_ast=ast.parse(old)
  pins_nodes=[n for n in original_ast.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="PINS"]
  need(len(pins_nodes)==1,"one complete original bootstrap PINS declaration")
  original_pins=ast.literal_eval(pins_nodes[0].value)
  rows=restore["bootstrap6_canonical_source_bindings"];need(len(rows)==6,"all6 actual canonical bootstrap source bindings")
  actual={r["role"]:r for r in rows};need(len(actual)==6 and set(actual)==set(keys.values()),"exact canonical6 source roles")
  absolute={k for k in original_pins if Path(k).is_absolute()}
  need(absolute=={str(relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name))for name in keys},"all and only original absolute source roles")
  for name,k in keys.items():
   target=relative(a.root/"compiler-source",name);canonical=relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name)
   original=role(a,k)[1];row=actual[k]
   need(row["name"]==name and row["new_physical_entity"]is True and row["old_physical_identity_inherited"]is False,"explicit new physical source restoration")
   staged_bytes,staged=read(target);canonical_bytes,current=read(canonical)
   need(staged_bytes==canonical_bytes==original,"whole staged/canonical/fixed original source equality")
   same(staged,row["staged"],"same complete staged input entity since restoration");same(current,row["canonical"],"same complete canonical input entity since restoration")
   need(original_pins[str(canonical)]==(len(original),pin(original)["sha256"]),"original full PINS accepts the actual canonical body")
  need(new==old and not edits,"whole bootstrap controller unchanged; no path substitution")
  name="RUN_BOOTSTRAP.py";argv=[str(out/name),"--root",str(a.root/"bootstrap-inputs"),"--output",str(a.root/"bootstrap/result")]
 elif a.stage=="native":
  previous,previous_row=prior_stage(a,"bootstrap",a.run_id,a.attempt)
  report=parse(read(a.root/"bootstrap/result/REPORT.json",previous["original_report"])[0])
  need(report["status"]=="PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT"and report["actual_native_processes"]==17 and report["self_hosted_generation1_equals_generation2"]is True,"new actual complete bootstrap")
  producer=a.root/"bootstrap/result/products/disp8-generation-2-compiler";pr=read(producer,COMPILER)[0];same(short(report["new_compiler"]),COMPILER,"actual17 producer identity")
  tools=a.root/"toolchain";tools.mkdir(parents=True,exist_ok=False)
  put(tools/"stack-module-compiler",pr,0o500)
  linker=CANONICAL_BASE/"integration38b5-mov32-v1/toolchain/stack-linker-session";lr=read(linker,c["profile"]["toolchain"]["linker"])[0];put(tools/"stack-linker-session",lr,0o500)
  old=role(a,"native_runner")[1].decode();new=old
  new=assignment(new,"PACKAGE","Path("+repr(str(a.root/"source/package"))+")",edits)
  new=assignment(new,"TOOLS","Path("+repr(str(tools))+")",edits)
  new=assignment(new,"OUT","Path("+repr(str(a.root/"native/result"))+")",edits)
  name="RUN_NATIVE65.py";argv=[str(out/name)]
 elif a.stage=="machine":
  previous,previous_row=prior_stage(a,"native",a.run_id,a.attempt)
  native_root=a.root/"native/result";nr=read(native_root/"REPORT.json",previous["original_report"])[0];native=parse(nr)
  need(native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native["whole_inputs_after_equal"]is True,"new actual original65")
  br=read(native_root/"cold/build.json",native["build"])[0];image=read(native_root/"cold/heptatorch",IMAGE)[0]
  old=role(a,"machine_adapter")[1].decode();new=old
  for key,value in(("PACKAGE","Path("+repr(str(a.root/"source/package"))+")"),("BUILD_ROOT","Path("+repr(str(native_root))+")"),("EXPECTED_REPORT",repr(short(pin(nr)))),("EXPECTED_BUILD",repr(short(pin(br)))),("EXPECTED_IMAGE",repr(short(pin(image))))):new=assignment(new,key,value,edits)
  new=replace_exact(new,str(CANONICAL_BASE/"source/frame-disp8-compiler-v1/runtime-e157-binding-v1/toolchain"),str(a.root/"toolchain"),edits)
  for file,r in(("ORIGINAL_MACHINE64_CONTROLLER.py","machine_controller"),("ORIGINAL_SUPERVISED65.py","original_supervisor"),("CHECK_COMPLETE_ORIGINAL_HEADER.py","header_checker"),("ENTRY.py","new_entry")):put(out/file,role(a,r)[1])
  def assigned(s,k):
   n=[x for x in ast.parse(s).body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id==k];need(len(n)==1,"one original block specification");return ast.literal_eval(n[0].value)
  specs=assigned(old,"BLOCK_SPEC");same(specs,assigned(new,"BLOCK_SPEC"),"all5 original computation block specifications unchanged")
  whole=role(a,"machine_controller")[1]
  for s in specs:
   block=whole[s["offset"]:s["offset"]+s["bytes"]];same(short(pin(block)),{"bytes":s["bytes"],"sha256":s["sha256"]},"whole original algorithm block "+s["name"])
  name="RUN_MACHINE64.py";argv=[str(out/name)]
 else:
  previous,previous_row=prior_stage(a,"machine",a.run_id,a.attempt);prior_stage(a,"native",a.run_id,a.attempt)
  native_root=a.root/"native/result";nr=read(native_root/"REPORT.json")[0];br=read(native_root/"cold/build.json")[0];read(native_root/"cold/heptatorch",IMAGE)
  old=role(a,"paired_reader")[1].decode();new=old
  nodes=[n for n in ast.parse(old).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="FIXED"];need(len(nodes)==1,"one complete paired fixed map")
  original=ast.literal_eval(nodes[0].value);updated=ast.literal_eval(nodes[0].value);updated["new"]["build"]=(len(br),pin(br)["sha256"]);updated["new"]["report"]=(len(nr),pin(nr)["sha256"])
  trial=ast.literal_eval(repr(updated));trial["new"]["build"]=original["new"]["build"];trial["new"]["report"]=original["new"]["report"];need(trial==original,"paired map only actual new REPORT/build change")
  new=assignment(new,"FIXED",repr(updated),edits)
  for dep in("ORIGINAL_ABI3_DECODER.txt","ORIGINAL_STACK_INSPECTOR.py","ORIGINAL_TOOL_LINKER_AUTHORING.txt","ORIGINAL_COMPLETE_BUILDER.py","ORIGINAL_LOCAL_MACHINE64_ADAPTER.py","ORIGINAL_COMPLETE_MACHINE64_CONTROLLER.py"):put(out/dep,role(a,"paired_dep:"+dep)[1])
  name="READ_COMPLETE_DISP8_RELATION.py";argv=[str(out/name),"--old-cold",str(OLD_NATIVE/"cold"),"--new-cold",str(native_root/"cold"),"--old-report",str(OLD_NATIVE/"REPORT.json"),"--new-report",str(native_root/"REPORT.json"),"--output",str(a.root/"paired/result")]
 cr,rr=write_control(out,name,old,new,edits);e.recheck(c);recheck()
 r={"schema":"heptatorch.disp8-e157.formal-ci.stage-preparation.v1","status":"PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS","stage":a.stage,"run_id":a.run_id,"attempt":1,"head":a.head,"manifest":mh,"controller":cr,"complete_controller_relation":rr,"argv":argv,"source":SOURCE,"profile":PROFILE,"original14_limits":LIMITS,"all_original_inputs_unchanged":True,"original_function_ASTs_unchanged":True,"predecessor":pin(enc(previous))if previous is not None else None,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"native_or_model_executed":False}
 need(r["CPU_seconds"]<=10 and r["wall_seconds"]<=15,"original stage preparation budget")
 rp=put(out/"PREPARE_REPORT.json",r);signal.alarm(0);print(json.dumps({"status":r["status"],"report":short(rp)},sort_keys=True))
if __name__=="__main__":main()
