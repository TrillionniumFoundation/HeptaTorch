#!/usr/bin/env python3
"""Execute all unchanged original24 recipes under an explicit successor scope."""
import argparse,collections,json,os,signal,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import core

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("profile","inherited","repository","binary","build-report","reference","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--mode",choices=("extension","inherited212"),required=True);a=p.parse_args()
 core.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete successor numerical gate")
 c=core.Context(a.profile,a.inherited,a.mode);fw=c.framework;binary=a.binary.resolve(strict=True)
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);producer=c.inventory()
 report=dict(schema="heptatorch.original24-successor-scope.native.v1",status="RUNNING",scope=c.description,source_sha256=c.profile.SOURCE_SHA,native_sha256=c.profile.NATIVE_SHA,functions=c.profile.FUNCTIONS,producers=producer,children=[],files={},native_executed=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
 current=None
 try:
  build=c.bind_build(a.repository,a.build_report,binary);reference=c.reference_binding.bind(a.reference)
  source_reference=a.reference.resolve(strict=True)/"reference"
  observed=(source_reference/"observations.jsonl").read_bytes();reference_raw=(source_reference/"report.json").read_bytes();recipes_raw=(c.inherited_path/"original/frozen-recipes24.jsonl").read_bytes()
  rows,validation,additional=c.bind_rows(recipes_raw,observed,json.loads(reference_raw))
  core.need(validation==reference["complete_reference_validation"],"unchanged complete original12 reference validation and all24 custody")
  plan=fw.cases.plan(recipes_raw)
  report.update(build=build,reference=reference,protocol_plan=plan,additional_reference_checks=additional)
  for name,raw in zip(core.REFERENCE_FILES,(observed,reference_raw,recipes_raw)):
   (out/name).write_bytes(raw);report["files"][name]=core.file_record(out/name)
  counts=collections.Counter()
  for row in rows:
   name="case-"+str(row["index"]).zfill(6);current=fw.native.CapturedRun(fw.wire,fw.observe,binary,out/name);report["native_executed"]=True
   final=fw.gate.execute_case(current,row);current.finish()
   census={str(p.relative_to(out)):core.file_record(p) for p in sorted((out/name).rglob("*")) if p.is_file()};report["files"].update(census)
   child=dict(name=name,path=name,geometry_index=row["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,files={n:census[name+"/"+n] for n in sorted(c.raw_reader.PRINCIPAL)},final=final)
   report["children"].append(child);counts.update(final["actual_counts"]);current=None
  complete=c.complete_counts(counts,report["children"],plan)
  core.need(c.bind_build(a.repository,a.build_report,binary)==build,"all successor/ancestor artifacts and source unchanged")
  core.need(c.reference_binding.bind(a.reference)==reference,"all original fresh24 bytes and private custody unchanged")
  core.need(c.inventory()==producer,"all original, copied and new scope producers unchanged")
  core.need(c.raw_reader.E.file_census(out)==set(report["files"]),"all actual raw files including every Owner CAS")
  for name,row in report["files"].items():core.need(core.file_record(out/name)==row,"final complete physical record reread")
  core.need("torch" not in sys.modules,"native gate has no Torch dependency")
  report.update(status="PASS_FIXED24_SUCCESSOR_SCOPE_NATIVE",actual_counts=dict(counts),complete_denominators=complete,original_reference_cases=24,scope_supported=12+len(c.added),scope_refused=12-len(c.added),complete_original_files_unmodified=True,new_gate_cases_complete_byte_inverse=True,reference_recipes_and_original12_12_labels_unmodified=True,actual_new_opcodes_retained_in_raw_frames=True,complete_build_binding_before_and_after=True,all_original_Tensor_Storage_Version_geometry_and_reclamation_checks=True,all_full_Owner_rollback_checks=True,explicit_seeded_VJP_executed=True,raw_gradient_reference_only=True,native_allocator_failures_executed=False,raw_replay_required_separately=True,parent_native_acceptance_inherited=False)
 except BaseException as error:
  report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
  if current is not None:
   try:
    code=current.failure()
    if code is None:
     os.kill(current.session.pid,signal.SIGKILL);until=time.monotonic()+5
     while current.session.poll() is None and time.monotonic()<until:time.sleep(.01)
    report["failed_child_exit_code"]=current.session.poll()
   except BaseException:report["cleanup_error"]=traceback.format_exc()
  raise
 finally:core.dump(out/"report.json",report)
 print(json.dumps(dict(status=report["status"],scope=c.profile.SCOPE,mode=c.mode,actual_counts=report["actual_counts"],complete_denominators=complete),sort_keys=True),flush=True)
if __name__=="__main__":main()
