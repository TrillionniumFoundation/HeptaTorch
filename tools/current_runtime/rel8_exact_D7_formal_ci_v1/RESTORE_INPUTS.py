#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
_CAPSULE=Path(__file__).with_name("CAPSULES.py")
_CAPSULE_RAW=_CAPSULE.read_bytes()
assert len(_CAPSULE_RAW)==6089 and hashlib.sha256(_CAPSULE_RAW).hexdigest()=="4c8c21ce17eecb8d90db5a910923559a9778688320e2a6437a33b4c564112fb7"
exec(compile(_CAPSULE_RAW,str(_CAPSULE),"exec",dont_inherit=True,optimize=0),globals())
import contextlib,runpy
BOOTSTRAP_INPUTS=("original-compiler-linker-source-v1/fixed-bootstrap/compiler","original-compiler-linker-source-v1/fixed-bootstrap/bridge","original-compiler-linker-source-v1/compiler-linker/source.hepta","original-tool-linker-source-v1/tool-linker/source.hepta","original-abi3-source-v1/compiler/source.hepta","original-abi3-source-v1/compiler/functions.json","fixed-heptatorch/tools/stack_budget/bootstrap.py","fixed-heptatorch/tools/stack_budget/profile.json")
def invoke_reader(a,name,argv,log):
 p,raw,_=role(a,name);saved=list(sys.argv);stream=io.StringIO()
 try:
  sys.argv=[str(p),*argv]
  with contextlib.redirect_stdout(stream):runpy.run_path(str(p),run_name="__main__")
 finally:sys.argv=saved
 return put(a.root/log,stream.getvalue().encode())
def main():
 a=args();bounded(60,90,536870912);start=time.monotonic();cpu=time.process_time()
 need(not CANONICAL_BASE.exists()and not ORIGINAL_ARTIFACT.exists(),"new hosted reconstruction roots; never overwrite a historical entity")
 _,mh=checkout(a);i,_=existing(a.repo,False);out=a.root/"restore";out.mkdir(parents=True,exist_ok=False)
 audits={};archives={}
 for key in KEYS:
  raw,m,r=capsule(a,key);archives[key]=put(out/(key+".zip"),raw);audits[key]=put(out/(key+"-complete-audit.json"),r)
  del raw
 native_carrier=role(a,"native_capture")[0].parent
 logs=[invoke_reader(a,"native_restore",["--carrier",str(native_carrier),"--output",str(RECOVERY/"native-restored")],"restore-native.stdout")]
 native_report=parse(read(RECOVERY/"native-restored/RESTORE_REPORT.json")[0])
 need(native_report["status"]=="PASS_ALL_ORIGINAL_BYTES_RESTORED"and native_report["files"]==204 and native_report["bytes"]==92050140,"complete original native204 reconstruction")
 same(short(native_report["ZIP"]),short(i["capsules"]["native"]["archive"]),"same entire native archive")
 native_manifest=parse(role(a,"native_manifest")[1]);native_rows=[]
 for row in native_manifest["files"]:
  target=relative(OLD_NATIVE,row["path"]);mode=stat.S_IMODE(int(row["physical_decimal_strings"]["st_mode"]))
  need(not target.is_symlink(),"ordinary restored original native role");target.chmod(mode)
  b,q=read(target,row["content"]);need(stat.S_IMODE(target.stat().st_mode)==mode,"original restored native file mode");native_rows.append(q)
 put(RECOVERY/"native-carrier/COMPLETE_ORIGINALS.MANIFEST.json",role(a,"native_manifest")[1])
 logs.append(invoke_reader(a,"release_install",["--output",str(RECOVERY/"installed")],"restore-release.stdout"))
 installation=parse(read(RECOVERY/"installed/INSTALLATION.json")[0]);need(installation["status"]=="PASS_COMPLETE_OFFLINE_INSTALL","original full132 installation")
 put(RECOVERY/"release-carrier/ENTRY.py",role(a,"old_entry")[1])
 put(RECOVERY/"release-carrier/MANIFEST.json",role(a,"release_manifest")[1])
 release=parse(role(a,"release_manifest")[1])
 for row in release["files"]:
  p=relative(RECOVERY/"installed",row["path"]);read(p,row);need(stat.S_IMODE(p.stat().st_mode)==row["mode"],"all132 source/client/image modes")
 tool_index=parse(role(a,"tools_index")[1]);tool_rows=[]
 with zipfile.ZipFile(out/"tools.zip")as z:
  for row in tool_index["files"]:
   b=z.read(row["path"]);same(pin(b),{k:row[k]for k in("bytes","sha256","git_blob_sha")},"complete fixed original linker authority")
   tool_rows.append(put(relative(ORIGINAL_ARTIFACT,row["path"]),b,row["mode"]))
 fixed_tools=CANONICAL_BASE/"owner/optimizer-scheduler-v1/compact-native-v3/toolchain"
 for name in("stack-module-compiler","stack-linker-session"):
  b=read(OLD_NATIVE/"cold/toolchain"/name)[0]
  need(b==read(ORIGINAL_ARTIFACT/"input/toolchain"/name)[0],"original native/tool capsule equality")
  put(fixed_tools/name,b,0o500)
 put(HISTORICAL_BASE/"native-controls-v1/RUN_NATIVE65.v1.py",role(a,"old_native_controller")[1])
 put(HISTORICAL_BASE/"native-binding-v1/NATIVE_IMAGE_BINDING.json",role(a,"old_native_binding")[1])
 put(HISTORICAL_BASE/"durable-machine/controls/result/REPORT.json",role(a,"old_machine_report")[1])
 put(CANONICAL_BASE/"owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1/MANIFEST.json",role(a,"client16_manifest")[1])
 logs.append(invoke_reader(a,"bootstrap_reader",["--transport",str(role(a,"bootstrap_transport")[0].parent),"--output",str(out/"bootstrap-audit")],"restore-bootstrap.stdout"))
 br=parse(read(out/"bootstrap-audit/REPORT.json")[0]);need(br["status"]=="PASS"and br["original_actual_native_processes"]==17 and br["native_executed_during_readback"]is False,"entire frozen old bootstrap reader")
 bootstrap_manifest=parse(role(a,"bootstrap_manifest")[1]);selected=[]
 with zipfile.ZipFile(out/"bootstrap.zip")as z:
  for name in BOOTSTRAP_INPUTS:
   want=bootstrap_manifest["files"][name];b=z.read(name);same(pin(b),{k:want[k]for k in("bytes","sha256","git_blob_sha")},"exact original bootstrap input")
   selected.append(put(relative(a.root/"bootstrap-inputs",name),b,stat.S_IMODE(int(want["nine_fields"]["st_mode"]))))
 compiler_rows=[]
 for r,name in i["bootstrap_canonical_roles"].items():
  b=role(a,r)[1];staged=put(relative(a.root/"compiler-source",name),b)
  canonical=put(relative(CANONICAL_BASE/"source/rel8-short-jump-v2",name),b)
  compiler_rows.append(dict(role=r,name=name,staged=staged,canonical=canonical,new_physical_entity=True,old_physical_identity_inherited=False))
 oldraw=read(OLD_PACKAGE/"PROFILE.json",i["old_profile"])[0];old=parse(oldraw)
 newraw=role(a,"new_profile")[1];new=parse(newraw);projection=parse(newraw)
 projection["toolchain"]["compiler"]=old["toolchain"]["compiler"];projection["builder"]=old["builder"]
 same(projection,old,"entire PROFILE two compiler identity fields only")
 oldbuilder=read(OLD_PACKAGE/old["builder"]["path"],old["builder"])[0];newbuilder=role(a,"new_builder")[1]
 before=b'COMPILER = "'+old["toolchain"]["compiler"]["sha256"].encode()+b'"\n';after=b'COMPILER = "'+COMPILER["sha256"].encode()+b'"\n'
 need(oldbuilder.count(before)==newbuilder.count(after)==1 and oldbuilder.replace(before,after)==newbuilder and newbuilder.replace(after,before)==oldbuilder,"entire one-constant builder forward/inverse")
 allrows=dict(old["files"])
 for k in("builder","stack_inspector"):
  row=old[k];need(row["path"]not in allrows,"unique complete helper role");allrows[row["path"]]=short(row)
 need(len(allrows)==112,"all112 nonprofile package inputs")
 sourcefiles=[]
 for name,want in sorted(allrows.items()):
  b=read(relative(OLD_PACKAGE,name),want)[0]
  if name==new["builder"]["path"]:b=newbuilder
  sourcefiles.append(put(relative(a.root/"source/package",name),b))
 sourcefiles.append(put(a.root/"source/package/PROFILE.json",newraw));put(a.root/"source/ENTRY.py",role(a,"new_entry")[1])
 entry,context,_=package(a)
 binder=role(a,"recovery_binder")[1].decode();edits=[];identity=str(RECOVERY/"controls/source-process-v1")
 newer=replace_exact(binder,"source_gate_execution=57918","source_gate_execution="+repr(identity),edits)
 bc,bi=write_control(a.root/"recovery-controls","CREATE_RECOVERED_BINDING.py",binder,newer,edits,{"main":[[57918,identity]]})
 entry.recheck(context);recheck()
 result=dict(schema="heptatorch.rel8-exact-D7.formal-ci.complete-input-restoration.v1",status="PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113",head=a.head,manifest=mh,all_complete_capsule_archives=archives,all_complete_capsule_audits=audits,original_reader_streams=logs,all204_original_native_entities=native_rows,old_physical_identity_inherited=False,old_reports_bytes_unmodified=True,bootstrap8_inputs=selected,bootstrap12_canonical_source_bindings=compiler_rows,source113=sourcefiles,new_profile=pin(newraw),source=SOURCE,all14_limits=LIMITS,recovery_binder=bc,recovery_binder_complete_inverse=bi,native_or_model_executed=False,old_execution_replayed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(result["CPU_seconds"]<=60 and result["wall_seconds"]<=90,"original full restoration budget")
 rr=put(out/"REPORT.json",result);signal.alarm(0);print(json.dumps(dict(status=result["status"],report=short(rr)),sort_keys=True))
if __name__=="__main__":main()
