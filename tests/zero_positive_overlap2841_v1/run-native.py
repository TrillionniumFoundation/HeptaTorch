#!/usr/bin/env python3
"""Run the unchanged complete original lifecycle observer on four legal views."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BASIS_SHA="79dcc040efa478719ff9ba01b684abf00ee994d746b8d660d200cb708707e31c"
BINDING_SHA="16df97331226f3bbef1a4e5c31bbbcf3de206ddb51579c17fa29be284c3ff03c"

def need(value,message):
    if not value:raise AssertionError(message)

def pin(path):
    p=Path(path)
    with p.open("rb") as stream:
        return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(stream,"sha256").hexdigest())

def load(path,name):
    before=pin(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(before==pin(path),"complete imported module unchanged")
    return module

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--build",type=Path,required=True)
    p.add_argument("--artifact-reader",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete original native observer")
    fixture=HERE/"zero-positive-overlap4.py"
    basis=HERE/"basis-double-zero12.py"
    proof_path=HERE/"source-inverse.json"
    proof=json.loads(proof_path.read_bytes())
    need(pin(basis)["sha256"]==BASIS_SHA and proof["basis"]==pin(basis)
         and proof["candidate"]==pin(fixture),"complete exact original and derived fixture")
    reconstructed=fixture.read_text()
    for replacement in reversed(proof["replacements"]):
        need(reconstructed.count(replacement["new"])==replacement["count"],
             "every inverse replacement count")
        reconstructed=reconstructed.replace(replacement["new"],replacement["old"])
    need(reconstructed.encode()==basis.read_bytes(),"entire original fixture byte inverse")
    paths=[Path(__file__),fixture,basis,proof_path,HERE/"binding.py",
           HERE/"original-capacity-observer.py",*sorted((HERE/"support").glob("*.py")),a.reference]
    before={str(x):pin(x) for x in paths}
    need(pin(HERE/"binding.py")["sha256"]==BINDING_SHA,"exact complete published2841 binder")
    native=load(fixture,"zero_positive_overlap4_original_complete_observer")
    binding=load(HERE/"binding.py","zero_positive_overlap4_complete_2841_binding")
    native.BUILD=a.build.resolve(strict=True)
    native.NATIVE=binding.NATIVE;native.SOURCE=binding.SOURCE
    native.bind_build=lambda:binding.bind(native.BUILD/"build.json",
        native.BUILD/"native/heptatorch",artifact_reader=a.artifact_reader)
    a.output.mkdir(parents=True,exist_ok=False)
    native.native(a.reference,a.output)
    report=json.loads((a.output/"report.json").read_bytes())
    need(report["status"]=="COMPLETE_ACTUAL_ZERO_POSITIVE_OVERLAP4_DIAGNOSTIC"
         and report["cases"]==4 and report["planned_cases"]==4
         and not report["observer_failures"],"all four complete original lifecycles")
    need({str(x):pin(x) for x in paths}==before,"all complete observer/reference inputs unchanged")
    rows=[]
    for row in report["rows"]:
        case=row["case"]
        rows.append(dict(id=case["id"],dtype=case["dtype"],
            view_shape=case["view_shape"],view_strides=case["view_strides"],
            base_count=len(bytes.fromhex(row["reference"]["leaf"]["hex"]))//2,
            positive_creation_and_clone_prefix_succeeded=row["positive_creation_and_clone_prefix_succeeded"],
            backward_status=row["backward_status"],
            all_gradient_bits_and_versions_match=row.get("all_gradient_bits_and_versions_match"),
            complete_error_Owner_rollback_verified=row.get("complete_error_Owner_rollback_verified"),
            actual_Torch_leaf_gradient_hex=row["reference"]["leaf_gradient"]["hex"]))
    failed=[x for x in rows if x["backward_status"]!=0 or x["all_gradient_bits_and_versions_match"] is not True]
    summary=dict(status="OBSERVED_LEGAL_ZERO_POSITIVE_OVERLAP4_BLOCKER" if failed
                 else "PASS_ACTUAL_ZERO_POSITIVE_OVERLAP4",
        cases=4,failed_cases=len(failed),rows=rows,
        source=binding.SOURCE,native=binding.NATIVE,
        whole_original_numerical_Version_held_release_and_Owner_assertions_unchanged=True,
        whole_original_fixture_source_inverse=True,
        complete_build_binding_before_after=True,
        owner_snapshots=report["owner_snapshots"],owner_logical_bytes=report["owner_logical_bytes"],
        report=pin(a.output/"report.json"),inputs_before=before,inputs_after=before,
        complete_fixed_private_environment_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    (a.output.parent/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ["status","cases","failed_cases","owner_snapshots","owner_logical_bytes"]}),flush=True)

if __name__=="__main__":main()
