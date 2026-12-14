#!/usr/bin/env python3
"""Run every unchanged original24 VJP gate on fully bound common1988."""
import argparse,collections,json,os,signal,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support,reference_binding
PRODUCERS=("support.py","build_binding.py","reference.py","collect.py","reference_binding.py","qualify.py","read_record.py","original-manifest.json")
REFERENCE_FILES=("reference-observations.jsonl","reference-report.json","reference-recipes.jsonl")

def producer_inventory():
 result={name:support.identity(HERE/name) for name in PRODUCERS}
 for name,row in support.original_inventory()["files"].items():
  result["original/"+name]={key:row[key] for key in ("bytes","sha256")}
 return result

def complete_counts(counts,children,plan):
 need=support.need;totals=plan["totals"]
 for actual,planned in (("snapshots","snapshot_positions"),("tensors_created","tensors_created"),("tensors_released","tensors_released"),("exported_gradients","planned_exported_gradients"),("domain_refusals","planned_domain_refusals"),("late_vjp_rollbacks","planned_late_vjp_rollbacks")):
  need(counts[actual]==totals[planned],("full original24 count",actual))
 need(set(counts)=={"snapshots","AD_base_snapshots","AD_view_snapshots","noAD_snapshots","readonly_query_packets","committed_views","exported_gradients","domain_refusals","late_vjp_rollbacks","base_first_orders","view_first_orders","tensors_created","tensors_released"},"complete actual counter population")
 need(counts["AD_base_snapshots"]+counts["AD_view_snapshots"]+counts["noAD_snapshots"]==264 and counts["committed_views"]==24 and counts["readonly_query_packets"]==108 and counts["base_first_orders"]==counts["view_first_orders"]==12,"all public17 roles and both original release orders")
 need(len(children)==24 and [x["geometry_index"] for x in children]==list(range(24)) and sum(x["frames"] for x in children)==totals["planned_exchange_frames"]==324 and sum(x["owner_observations"] for x in children)==totals["planned_owner_observations"]==1128 and sum(x["final"]["ordered_events"] for x in children)==totals["planned_ordered_events"]==1452,"every original child, frame, Owner observation and ordered event")

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("binary","build-report","reference","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--repository",type=Path,default=HERE.parents[1]);a=p.parse_args()
 support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unchanged complete numerical gate")
 binary=a.binary.resolve(strict=True);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 producer=producer_inventory();fw=support.framework()
 raw_reader=support.load(HERE/"original/replay.py","common_typed_vjp_original_raw_replay")
 report=dict(schema="heptatorch.typed-view-vjp-common.native24.v1",status="RUNNING",source_sha256=support.SOURCE_SHA,native_sha256=support.NATIVE_SHA,opcodes={str(k):v for k,v in support.OPCODES.items()},producers=producer,children=[],files={},native_executed=False,automatic_backward=False,full_pytorch_rewrite_complete=False)
 current=None
 try:
  build=support.bind(a.repository,a.build_report,binary);reference=reference_binding.bind(a.reference)
  source_reference=a.reference.resolve(strict=True)/"reference"
  observed=(source_reference/"observations.jsonl").read_bytes();reference_raw=(source_reference/"report.json").read_bytes();recipes_raw=(HERE/"original/frozen-recipes24.jsonl").read_bytes()
  plan=fw.cases.plan(recipes_raw);rows,validation=fw.cases.bind_rows(recipes_raw,observed,json.loads(reference_raw))
  support.need(validation==reference["complete_reference_validation"],"all actual original24 reference subchecks")
  report.update(build=build,reference=reference,original_plan=plan)
  for name,raw in zip(REFERENCE_FILES,(observed,reference_raw,recipes_raw)):
   (out/name).write_bytes(raw);report["files"][name]=support.file_record(out/name)
  counts=collections.Counter()
  for row in rows:
   name="case-"+str(row["index"]).zfill(6);current=fw.native.CapturedRun(fw.wire,fw.observe,binary,out/name);report["native_executed"]=True
   final=fw.gate.execute_case(current,row);current.finish()
   census={str(p.relative_to(out)):support.file_record(p) for p in sorted((out/name).rglob("*")) if p.is_file()};report["files"].update(census)
   child=dict(name=name,path=name,geometry_index=row["index"],frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,files={n:census[name+"/"+n] for n in sorted(raw_reader.PRINCIPAL)},final=final)
   report["children"].append(child);counts.update(final["actual_counts"]);current=None
  complete_counts(counts,report["children"],plan)
  support.need(support.bind(a.repository,a.build_report,binary)==build,"all source/native tools/full ancestor builds unchanged")
  support.need(reference_binding.bind(a.reference)==reference,"entire actual fresh24 reference and custody unchanged")
  support.need(producer_inventory()==producer,"all unchanged original and current producers")
  support.need(raw_reader.E.file_census(out)==set(report["files"]),"all actual files including complete Owner CAS and copied references")
  for name,row in report["files"].items():support.need(support.file_record(out/name)==row,"final complete physical record reread")
  report.update(status="PASS_ORIGINAL24_COMMON1988_NATIVE_GATES",actual_counts=dict(counts),original_reference_cases=24,frames=324,owner_observations=1128,ordered_events=1452,original_snapshot_fields=4488,complete_original_gate_and_observers_unmodified=True,actual_new_opcodes_retained_in_raw_frames=True,complete_build_binding_before_and_after=True,all_original_Tensor_Storage_Version_geometry_and_reclamation_checks=True,all_full_Owner_rollback_checks=True,explicit_seeded_VJP_executed=True,raw_gradient_reference_only=True,native_allocator_failures_executed=False,raw_replay_required_separately=True,parent_native_acceptance_inherited=False)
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
 finally:support.dump(out/"report.json",report)
 print(json.dumps(dict(status=report["status"],actual_counts=report["actual_counts"],frames=324,owner_observations=1128,ordered_events=1452),sort_keys=True))
if __name__=="__main__":main()
