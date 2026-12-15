#!/usr/bin/env python3
"""Execute all148 real typed backward cases, binding complete builds and fresh references."""
import argparse,collections,json,os,signal,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import support,reference_binding,build_binding,gate,model,execution_support as X
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("binary","build-report","reference","original-package","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled whole148 gate")
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);producer=X.producer_inventory()
 f=gate.framework(a.original_package);original_sources=f.old.original_inventory()
 report=dict(schema="heptatorch.typed-backward221.native148.v1",status="RUNNING",source_sha256=build_binding.SOURCE_SHA,native_sha256=build_binding.NATIVE_SHA,
     producers=producer,original_package=str(a.original_package.resolve(strict=True)),original_sources=original_sources,children=[],files={},native_executed=False,full_pytorch_rewrite_complete=False)
 current=None
 try:
  build=build_binding.bind_current(a.build_report,a.binary);reference=reference_binding.bind(a.reference)
  raw=(a.reference/"reference/observations.jsonl").read_bytes();refraw=(a.reference/"reference/report.json").read_bytes();recipes=(HERE/"recipes.jsonl").read_bytes()
  validation=model.validate(raw,json.loads(refraw),recipes)
  support.need(validation==reference["complete_reference_validation"],"complete fresh actual148 and independent IEEE validation")
  rows=[json.loads(x)for x in raw.splitlines()];report.update(build=build,native_sha256=build["native_sha256"],reference=reference,expected_counts=X.expected_counts(rows))
  for name,body in zip(X.REFERENCE_FILES,(raw,refraw,recipes)):
   with(out/name).open("xb")as stream:stream.write(body)
   report["files"][name]=X.file_record(out/name)
  counts=collections.Counter()
  for row in rows:
   name="case-"+str(row["spec"]["index"]).zfill(6);current=f.native.CapturedRun(f.wire,f.observe,a.binary,out/name);report["native_executed"]=True
   final=gate.execute_case(f,current,row);current.finish()
   census={str(q.relative_to(out)):X.file_record(q)for q in sorted((out/name).rglob("*"))if q.is_file()};report["files"].update(census)
   child=dict(name=name,path=name,geometry_index=row["spec"]["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),
       exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,
       files={n:census[name+"/"+n]for n in sorted(f.replay.PRINCIPAL)},final=final)
   report["children"].append(child);counts.update(final["actual_counts"]);current=None
   print(json.dumps(dict(completed=row["spec"]["index"]+1,name=row["spec"]["name"],counts=final["actual_counts"])),flush=True)
  totals=X.complete_counts(counts,report["children"],rows)
  support.need(build_binding.bind_current(a.build_report,a.binary)==build,"complete actual source/native/117 artifacts/ancestry unchanged")
  support.need(reference_binding.bind(a.reference)==reference,"entire148 actual reference and custody unchanged")
  support.need(X.producer_inventory()==producer and f.old.original_inventory()==original_sources,"all current and frozen original producers unchanged")
  support.need(f.replay.E.file_census(out)==set(report["files"]),"complete raw file census including every Owner CAS")
  for name,record in report["files"].items():support.need(X.file_record(out/name)==record,"every whole physical raw file unchanged")
  report.update(status="PASS_COMPLETE_TYPED_BACKWARD148_NATIVE",actual_counts=dict(counts),**totals,
      all132_automatic_backwards_qualified=True,original_reference_cases=148,complete_build_bound_before_and_after=True,
      complete_fresh_reference_bound_before_and_after=True,actual_leaf_grad_binding_accumulation_clear_release=True,
      all_full17_fields_and_IEEE_gradient_bits_equal=True,all_full_Owner_late_rollbacks=True,
      all_Tensor_Storage_Version_geometry_and_reclamation_checked=True,retained_graph_only=True,
      native_allocator_faults_executed=False,raw_replay_required_separately=True)
 except BaseException as error:
  report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
  if current is not None:
   try:
    code=current.failure()
    if code is None:
     os.kill(current.session.pid,signal.SIGKILL);until=time.monotonic()+5
     while current.session.poll()is None and time.monotonic()<until:time.sleep(.01)
    report["failed_child_exit_code"]=current.session.poll()
   except BaseException:report["cleanup_error"]=traceback.format_exc()
  raise
 finally:support.dump(out/"report.json",report)
 print(json.dumps(dict(status=report["status"],actual_counts=report["actual_counts"],frames=report["frames"],owner_observations=report["owner_observations"],ordered_events=report["ordered_events"])),flush=True)
if __name__=="__main__":main()
