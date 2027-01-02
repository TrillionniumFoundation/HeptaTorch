#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import contextlib,io,runpy
def main():
 a=args();bounded(10,15,268435456);start=time.monotonic();cpu=time.process_time();_,mh=checkout(a)
 restored=parse(read(a.root/"restore/REPORT.json")[0]);need(restored["status"]=="PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"and restored["head"]==a.head,"same actual new input restoration")
 checkargs=["/usr/bin/python3","-I","-S","-B",str(RECOVERY/"release-carrier/ENTRY.py"),"--package",str(OLD_PACKAGE),"check"]
 q=types.SimpleNamespace(**vars(a));q.root=RECOVERY/"controls"
 source_process=preceding_process(q,"source-process-v1",checkargs,10,15,268435456,"PASS_COMPLETE110_SOURCE_ONLY")
 base=a.root/"recovery-controls";raw=read(base/"CREATE_RECOVERED_BINDING.py",restored["recovery_binder"])[0]
 rel=parse(read(base/"COMPLETE_CONTROLLER_RELATION.json",restored["recovery_binder_complete_inverse"])[0])
 old=role(a,"recovery_binder")[1].decode();identity=str(RECOVERY/"controls/source-process-v1")
 expected=verify_control("CREATE_RECOVERED_BINDING.py",old,raw.decode(),rel["edits"],{"main":[[57918,identity]]});same(expected,rel,"complete fixed recovery binder inverse")
 stream=io.StringIO();saved=sys.argv
 try:
  sys.argv=[str(base/"CREATE_RECOVERED_BINDING.py")]
  with contextlib.redirect_stdout(stream):runpy.run_path(sys.argv[0],run_name="__main__")
 finally:sys.argv=saved
 put(base/"ORIGINAL_BINDER.stdout",stream.getvalue().encode())
 b,rr=read(RECOVERY/"controls/RECOVERED_NATIVE_IMAGE_BINDING.json");j=parse(b)
 need(j["status"]=="PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK"and j["source_gate_execution"]==identity and len(j["checked_inputs"])==348,"complete actual new348 role binding")
 need(j["original_physical_identity_inherited"]is False and j["completed_native_processes_this_recovery"]==0 and j["machine_execution_this_recovery"]is False,"no historical execution inherited")
 recheck();report=dict(schema="heptatorch.rel8-exact-D7.formal-ci.actual-recovery-binding.v1",status="PASS_COMPLETE_NEW348_INPUT_BINDING",head=a.head,manifest=mh,binding=rr,complete_inverse=pin(enc(rel)),old_source_process=source_process,source_gate_execution=identity,all348_checked=True,old_physical_identity_inherited=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original binder10CPU15wall")
 p=put(base/"BIND_ADMISSION.json",report);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=short(p)),sort_keys=True))
if __name__=="__main__":main()
