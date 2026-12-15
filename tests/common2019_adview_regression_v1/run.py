#!/usr/bin/env python3
"""Run unchanged original AD4 gates and raw replay on fully bound common2019."""
import argparse,collections,hashlib,json,sys,traceback,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
READER_SHA="14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"
SUPPORT_SHA="53ba1ef8482692e1c73ecc8b0ed5cd3243de72e487990d9eb7f7b3e0026583b0"
REFERENCE_SHA="d92dab5c39fbe3424e46e107a1c7425fe07d57db20b403430722cc13500eb626"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def need(ok,message):
 if not ok:raise AssertionError(message)

def load(path,pin,name):
 raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,"whole frozen dependency "+str(path))
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module

def setup(repository):
 old=repository/"tests/rankn_adview_common_v1"
 support=load(old/"support.py",SUPPORT_SHA,"support")
 reference=load(old/"reference_binding.py",REFERENCE_SHA,"unchanged_original48_reference_binding")
 reader=load(HERE.parent/"typed_view_vjp_combined_v1/build_binding.py",READER_SHA,"complete_common2019_build_reader")
 support.original_inventory()
 return support,reference,reader

def source_inventory(repository,support):
 old=repository/"tests/rankn_adview_common_v1"
 paths=[Path(__file__).resolve(),HERE.parent/"typed_view_vjp_combined_v1/build_binding.py",old/"support.py",old/"reference_binding.py",old/"original-manifest.json"]
 paths.extend(old/"original"/name for name in support.original_inventory()["files"])
 return {str(p):support.identity(p) for p in paths}

def worker(args):
 repository=args.repository.resolve(strict=True);support,reference,reader=setup(repository)
 binary=args.binary.resolve(strict=True);build_report=args.build_report.resolve(strict=True)
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 sources=source_inventory(repository,support);build=reader.bind_current(build_report,binary);ref=reference.bind(args.reference)
 need(build["functions"]==2019 and build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==NATIVE_SHA,"entire current2019 bound image")
 fw=support.framework();rows=fw.cases.source();plan=fw.cases.plan()
 pure=support.load(repository/"tests/rankn_adview_common_v1/original/replay.py","unchanged_original_adview4_pure_reader")
 native=out/"native";native.mkdir();children=[];files={};counts=collections.Counter();current=None
 expected=dict(snapshots=88,AD_view_snapshots=18,noAD_snapshots=70,tensors_created=20,tensors_released=20,successful_fill_calls=2,AD_view_grad_refusals=2,late_create_rollbacks=4,committed_views=4,base_first_orders=2,view_first_orders=2,lazy_refreshes=2)
 try:
  for row in rows:
   name="case-"+str(row["index"]);current=fw.native.CapturedRun(fw.wire,fw.observe,binary,native/name)
   final=fw.gate.execute_case(current,row);current.finish()
   census={str(p.relative_to(native)):support.file_record(p) for p in sorted((native/name).rglob("*")) if p.is_file()};files.update(census)
   children.append(dict(name=name,path=name,geometry_index=row["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,files={n:census[name+"/"+n] for n in sorted(pure.PRINCIPAL)},final=final))
   counts.update(final["actual_counts"]);current=None
  need([r["geometry_index"] for r in children]==[36,37,38,39] and dict(counts)==expected and sum(r["frames"] for r in children)==72,"every unchanged original4 denominator and finite control")
  need(pure.E.file_census(native)==set(files),"complete actual original4 raw population")
  actual=dict(schema="heptatorch.common2019.inherited-adview4.native.v1",status="PASS_ORIGINAL4_ON_COMMON2019",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,build=build,reference=ref,sources=sources,original_plan=plan,children=children,files=files,actual_counts=dict(counts),frames=72,original_snapshot_fields=1496,original_reference_cases=48,original_gate_and_observers_unmodified=True,automatic_backward=False)
  support.dump(native/"report.json",actual);report_identity=support.identity(native/"report.json")
  reconstructed=[];replayed_counts=collections.Counter()
  for row,child in zip(rows,children):
   session=pure.ReplaySession(native,child,files,NATIVE_SHA)
   run=fw.native.CapturedRun(fw.wire,fw.observe,None,native/child["path"],session=session,persist=False)
   final=fw.gate.execute_case(run,row);run.finish()
   reconstructed.append(session.check_reconstruction(run,final,row["index"]));replayed_counts.update(final["actual_counts"])
  need(reconstructed==children and dict(replayed_counts)==expected,"complete unchanged original4 gates reexecuted from physical Owner and wire bytes")
  need(len(pure.E.FILES)==len(files) and {str(Path(p).relative_to(native)) for p in pure.E.FILES}==set(files),"every original4 raw file consumed")
  for name,row in files.items():
   pure.E.compare_file_record(pure.E.FILES[str(native/name)],row);pure.E.read(native/name,row["sha256"])
   need(support.file_record(native/name)==row,"complete raw physical file unchanged after replay")
  need(pure.E.file_census(native)==set(files)|{"report.json"} and support.identity(native/"report.json")==report_identity,"unchanged complete raw census and report")
  need(source_inventory(repository,support)==sources and reader.bind_current(build_report,binary)==build and reference.bind(args.reference)==ref,"all full sources,build ancestry and original48 custody unchanged")
  result=dict(schema="heptatorch.common2019.inherited-adview4.raw-replay.v1",status="PASS_ORIGINAL4_ON_COMMON2019_WITH_COMPLETE_RAW_REPLAY",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,native_report=report_identity,sources=sources,actual_counts=expected,frames=72,files_consumed=len(files),original_snapshot_fields=1496,original_reference_cases=48,all_original_reclamation_and_rollback_predicates_reexecuted=True,replay_executable_or_torch_launched=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
  support.dump(out/"report.json",result);print(json.dumps({k:result[k] for k in ("status","frames","files_consumed","actual_counts")},sort_keys=True))
 except BaseException as error:
  failure=dict(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),complete_children=children)
  if current is not None:
   try:failure["failed_child_exit_code"]=current.failure()
   except BaseException:failure["cleanup_error"]=traceback.format_exc()
  support.dump(out/"failure.json",failure);raise

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("binary","build-report","reference","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--repository",type=Path,default=HERE.parents[1]);p.add_argument("--worker",action="store_true");a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete original4 regression")
 if a.worker:return worker(a)
 repository=a.repository.resolve(strict=True);support,reference,reader=setup(repository)
 sources=source_inventory(repository,support);supervisor_path=repository/"tests/current_runtime_process.py"
 process=load(supervisor_path,SUPERVISOR_SHA,"unchanged_original_process_supervisor")
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);destination=out/"process";destination.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(Path(__file__).resolve()),"--worker","--repository",str(repository),"--binary",str(a.binary.resolve(strict=True)),"--build-report",str(a.build_report.resolve(strict=True)),"--reference",str(a.reference.resolve(strict=True)),"--output",str(out/"records")]
 receipt=process.execute(argv,destination,900,cwd=repository)
 need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt.get("timed_out") and not receipt.get("execution_error") and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"],"whole successful original4 worker process and cleanup")
 for channel in ("stdout","stderr"):
  need(support.identity(destination/("runner."+channel))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete worker stream")
 result=json.loads((out/"records/report.json").read_bytes())
 need(result["status"]=="PASS_ORIGINAL4_ON_COMMON2019_WITH_COMPLETE_RAW_REPLAY" and result["frames"]==72 and result["files_consumed"]==68,"complete original4 actual and raw-replay result")
 need(source_inventory(repository,support)==sources and support.identity(supervisor_path)["sha256"]==SUPERVISOR_SHA,"entire regression producers unchanged")
 summary=dict(schema="heptatorch.common2019.inherited-adview4.supervised.v1",status=result["status"],sources=sources,worker_report=support.identity(out/"records/report.json"),receipt=support.identity(destination/"runner.json"),actual_counts=result["actual_counts"],frames=72,files_consumed=68,native_sha256=NATIVE_SHA,source_sha256=SOURCE_SHA,automatic_backward=False,full_pytorch_rewrite_complete=False)
 support.dump(out/"report.json",summary);print(json.dumps({k:summary[k] for k in ("status","frames","files_consumed","actual_counts")},sort_keys=True))
if __name__=="__main__":main()
