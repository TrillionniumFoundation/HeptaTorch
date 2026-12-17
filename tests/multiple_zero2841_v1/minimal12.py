"""Execute the entire frozen minimal12 observer unchanged on actual2841."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ORIGINAL=Path("/tmp/heptatorch-multi-zero2831-c10d-v1/double-zero-probe.py")
ROOT=Path("/tmp/heptatorch-multizero2831-c10d-v1")
REFERENCE=Path("/tmp/heptatorch-multi-zero2831-c10d-v1/reference12-v1/report.json")


def need(v,m):
    if not v:raise AssertionError(m)


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated actual observer")
    raw=ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest()=="79dcc040efa478719ff9ba01b684abf00ee994d746b8d660d200cb708707e31c",
         "whole frozen original doublezero12 source")
    parent=load(ORIGINAL,"multiple_zero2841_original_parent_binding")
    module=load(ORIGINAL,"multiple_zero2841_unchanged_original_observer")
    binding=load(HERE/"binding.py","multiple_zero2841_actual_complete_build_binding")
    self_before={str(p):parent.file_pin(p) for p in [Path(__file__),HERE/"binding.py",ORIGINAL,REFERENCE]}
    module.BUILD=ROOT/"cold-v1";module.SOURCE=binding.SOURCE;module.NATIVE=binding.NATIVE
    def complete():
        return dict(candidate=binding.bind(module.BUILD/"build.json",module.BUILD/"native/heptatorch"),
                    exact2831_parent_and_both_complete_parent_inverses=parent.bind_build())
    module.bind_build=complete
    output=ROOT/"minimal12-v1";output.mkdir(exist_ok=False)
    module.native(REFERENCE,output)
    actual=json.loads((output/"report.json").read_bytes())
    need(actual["status"]=="COMPLETE_ACTUAL_DOUBLE_ZERO12_DIAGNOSTIC"
         and actual["cases"]==12 and not actual["observer_failures"],"entire original12 observer completed")
    need(all(x["status"]=="OBSERVED_MATCHING_NATIVE_TWO_ZERO_GRADIENT"
             and x["backward_status"]==0 and x["all_gradient_bits_and_versions_match"] is True
             for x in actual["rows"]),"every original actual leaf/clone gradient bit and version")
    need(ORIGINAL.read_bytes()==raw and self_before=={p:parent.file_pin(p) for p in self_before},
         "entire original observer, reference and new adapter unchanged")
    source_inverse=dict(original_source=parent.pin(raw),entire_original_observer_executed_unchanged=True,
        substitutions=["actual candidate BUILD/SOURCE/NATIVE globals","complete independently locked child and full parent bind"],
        no_numeric_owner_version_error_or_release_assertions_changed=True,
        actual_adapter_sources=self_before)
    summary=dict(status="PASS_ACTUAL_MULTIPLE_ZERO2841_MINIMAL12",cases=12,backward_calls=12,
        native=actual["native"],source=actual["source"],source_inverse=source_inverse,
        owner_snapshots=actual["owner_snapshots"],owner_logical_bytes=actual["owner_logical_bytes"],
        exact_fresh_reference_report=parent.file_pin(REFERENCE),actual_native_report=parent.file_pin(output/"report.json"),
        complete_current_and_parent_artifact_binding_before_after=True,
        original_whole_Owner_and_eight_table_release_assertions=True,
        full_pytorch_rewrite_complete=False)
    (ROOT/"minimal12-summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ["status","cases","backward_calls","owner_snapshots","owner_logical_bytes"]}),flush=True)


if __name__=="__main__":main()

