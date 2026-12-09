#!/usr/bin/env python3
"""Execute all original9680/158 with the explicit two-slot empty-view and exact descriptor-page cleanup successor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL=HERE.parent/"parameterized_threshold_f32/qualify.py"
ORIGINAL_SHA256="22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"
SUCCESSOR=HERE.parent/"empty_saved_view_lifetime/validation/threshold_successor_v2.py"
SUCCESSOR_SHA256="2aa17b74d05c9f829b71dd1e629ff962b5b5592cd5834a113484eb654b91f619"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def original_bytes():
 raw=ORIGINAL.read_bytes()
 need(sha(raw)==ORIGINAL_SHA256,"complete original9680 observer unchanged")
 return raw
def load(path,name,pin=None):
 raw=path.read_bytes();need(pin is None or sha(raw)==pin,"exact source helper identity")
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("repository","build","second-build","parent-source","predecessor-build","install-report","output"):
  p.add_argument("--"+name,required=True,type=lambda x:Path(x).absolute())
 args=p.parse_args()
 need(not sys.flags.optimize and sys.flags.isolated and args.repository==ROOT,"isolated exact repository and enabled assertions")
 args.output.mkdir(parents=True,exist_ok=False);args.phase="full"
 project=load(HERE/"project.py","canonical1009_threshold_complete_source")
 watched=project.input_inventory();before=original_bytes()
 snapshots=project.snapshot_inputs(args.output,watched)
 try:
  bridge=load(HERE/"threshold_source_admission.py","successor_extensions_threshold_source")
  successor=bridge.module(args.output)
  summary=successor.run(args,source_admission=project.verify)
  result=json.loads((args.output/"report.json").read_bytes())
  need(summary["status"]=="PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR"
       and summary["whole_file_inverse_exact"] and summary["original_matrix_and_other_assertions_preserved"]
       and summary["tail_whole_file_inverse_exact"]
       and summary["cleanup_sha256"]=="6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3",
       "complete frozen original matrix and explicit tail successor")
  need(result["status"]=="PASS" and result["cases"]==9680
       and sum(result["control_counts"].values())==158 and result["resource_controls"]==8
       and result["predecessor_refusals"]==16 and result["source_sha256"]==project.SOURCE
       and result["native_sha256"]==project.IMAGE,"complete actual1009 original9680/158 scope")
  need(original_bytes()==before and all(project.sha(project.read(Path(path)))==digest for path,digest in watched.items()),
       "all original and complete actual1009 inputs unchanged")
  receipt=dict(schema="heptatorch.canonical1009.threshold-explicit-successor.v1",
   status="PASS_ORIGINAL9680_WITH_TWO_EXPLICIT_TAIL_CONTROLS",original_qualifier_sha256=ORIGINAL_SHA256,
   original_qualifier_physical_bytes_unchanged=True,executed_observer_sha256=summary["observer_derived_sha256"],
   explicit_successor_sha256=SUCCESSOR_SHA256,source_admission="successor_extensions.project.verify",
   tail_whole_file_inverse_exact=True,descriptor_page_cleanup_sha256=summary["cleanup_sha256"],
   old_failed3508_full_matrix_not_reclassified=True,
   expected_original_cases=9680,expected_original_backwards=6952,expected_original_runtime_controls=158,
   original8_resource_controls_preserved=True,original16_predecessor_refusals_preserved=True,
   source_sha256=project.SOURCE,native_sha256=project.IMAGE,
   full_actual1009_source_closure=watched,source_snapshot=snapshots,
   inner3508_input_scope_not_claimed_complete1009=True,
   old_formal_failure_reclassified=False,full_pytorch_rewrite_complete=False)
  (args.output/"source-admission-overlay.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
  print(json.dumps({k:receipt[k] for k in ("status","source_sha256","native_sha256")}),flush=True)
 except BaseException:
  (args.output/"integration-failure.json").write_text(json.dumps(dict(status="FAIL",traceback=traceback.format_exc(),full_candidate_qualified=False),sort_keys=True,indent=2)+"\n")
  raise
if __name__=="__main__":main()
