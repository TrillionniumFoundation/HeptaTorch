#!/usr/bin/env python3
"""Run four accepted leaf endpoints and two exact whole-Owner rejections."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

BINDING_SHA="743b8eb6b957260c0b69a89d283c15fe26779c22316483c3f389b144cf01689e"
BUILDER_SHA="b53243c62281e493ac803ad7451f287d3bcd695e42be0590887d325ae8d1ee98"
ACCEPTED_SHA="54fe312273b00f346ba6abe84e0e102b7e65a97d0b2aaccc67e106ac80001bac"
REJECTED_SHA="1a0a52f2917589f7bd3fefc7e1a419d3a8cc984cf405b09d4db195475ba9f70a"
ORIGINAL96_SHA="c7df168c0b22b84ead1bca69c2a49ebfdfd2994a838ca32d190c8d73ca496c57"
ORIGINAL_LIMIT_SHA="3e12f869be94cec0649ec31459bcc577d0bfe33637586b32a6780f50518b6308"
BINARY_SHA="a023fb12f4efea9bcaa8902c8bc2eb3c6f81b3b6741a8293d946c77c92df35aa"

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(path):
    path=Path(path)
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,"sha256").hexdigest())

def save(path,data):
    path.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")

def load(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"whole imported source unchanged")
    return module

def census(root):
    return {str(p.relative_to(root)):dict(**pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(root.rglob("*")) if p.is_file()}

def inverse(fixture,derived,basis,proof_name):
    proof=json.loads((fixture/proof_name).read_bytes())
    original=(fixture/basis).read_bytes()
    source=(fixture/derived).read_text()
    for change in reversed(proof["substitutions"]):
        need(source.count(change["after"])==change["count"],"every exact inverse occurrence")
        source=source.replace(change["after"],change["before"])
    need(source.encode()==original,"whole original observer source reconstructed")
    need(pin(fixture/derived)=={k:proof["derived"][k]for k in ("bytes","sha256")}
         and pin(fixture/basis)=={k:proof["original"][k]for k in ("bytes","sha256")},
         "complete admitted observer and parent identities")
    return proof

def owner_readback(output):
    snapshots=json.loads((output/"owner-snapshots.json").read_bytes());identities={}
    for path in sorted((output/"owners").glob("*.bin.gz")):
        digest=hashlib.sha256();size=0
        with gzip.open(path,"rb") as stream:
            while True:
                chunk=stream.read(1024*1024)
                if not chunk:break
                digest.update(chunk);size+=len(chunk)
        need(digest.hexdigest()==path.name[:-7],"whole unique original Owner SHA256 and gzip CRC/EOF")
        identities[digest.hexdigest()]=size
    need(set(identities)=={row["sha256"]for row in snapshots}
         and all(identities[row["sha256"]]==row["bytes"]for row in snapshots),
         "complete original Owner observation census")
    return dict(status="PASS_ALL_COMPLETE_UNIQUE_OWNER_SHA256_GZIP_CRC_EOF",
        observations=len(snapshots),logical_bytes=sum(row["bytes"]for row in snapshots),
        unique_files=len(identities),unique_uncompressed_bytes=sum(identities.values()))

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("build","binding","artifact-reader","fixture","reference-python","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "complete original assertions under isolated Python")
    need(shutil.disk_usage(a.build).free>=25*1024**3,"coordinated desktop free-disk floor")
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    os.environ["ATEN_CPU_CAPABILITY"]="avx2"
    os.environ["OMP_NUM_THREADS"]="1"
    os.environ["MKL_NUM_THREADS"]="1"
    a.output.mkdir(parents=True,exist_ok=False)
    cold=json.loads((a.build/"build.json").read_bytes())
    builder_path=Path(cold["builder"]["path"]);binary=a.build/"native/heptatorch"
    need(pin(builder_path)["sha256"]==BUILDER_SHA and pin(a.binding)["sha256"]==BINDING_SHA
         and pin(binary)["sha256"]==BINARY_SHA,"complete fixed actual2849 producers and ELF")
    need(pin(a.fixture/"leaf-capacity-accepted4.py")["sha256"]==ACCEPTED_SHA
         and pin(a.fixture/"leaf-capacity-rejected2.py")["sha256"]==REJECTED_SHA
         and pin(a.fixture/"basis-zero-positive-overlap96.py")["sha256"]==ORIGINAL96_SHA
         and pin(a.fixture/"basis-capacity-limit4.py")["sha256"]==ORIGINAL_LIMIT_SHA,
         "exact independent endpoint fixtures and whole original observers")
    for f in sorted(a.fixture.rglob("*.py")):ast.parse(f.read_bytes(),filename=str(f))
    proofs=[inverse(a.fixture,"leaf-capacity-accepted4.py","basis-zero-positive-overlap96.py","accepted4-source-inverse.json"),
            inverse(a.fixture,"leaf-capacity-rejected2.py","basis-capacity-limit4.py","rejected2-source-inverse.json")]
    save(a.output/"complete-source-inverses.json",proofs)
    # The full binder has its own whole-source inverse and exact cold proof.
    binding_proof=json.loads((a.binding.parent/"binding-inverse.json").read_bytes())
    restored=a.binding.read_text()
    for change in reversed(binding_proof["substitutions"]):
        need(restored.count(change["after"])==change["count"],"every complete binding inverse occurrence")
        restored=restored.replace(change["after"],change["before"])
    need(restored.encode()==(a.binding.parent/"basis-binding2848.py").read_bytes(),
         "entire prior complete build reader retained")
    fixed=[Path(__file__).resolve(),a.binding,a.binding.parent/"binding-inverse.json",
           a.binding.parent/"basis-binding2848.py",builder_path,a.artifact_reader,a.reference_python]
    before_inputs={str(x):pin(x)for x in fixed};before_fixture=census(a.fixture)
    save(a.output/"inputs-before.json",before_inputs);save(a.output/"fixture-before.json",before_fixture)
    builder=load(builder_path,"leaf2849_frozen_complete_process_supervisor")
    binder=load(a.binding,"leaf2849_frozen_full_build_reader")
    before=binder.bind(a.build/"build.json",binary,artifact_reader=a.artifact_reader)
    save(a.output/"build-binding-before.json",before)
    terminals={};failures=[];reports={}
    specifications=[
        ("reference", [str(a.reference_python),"-I","-B",str(a.fixture/"leaf-capacity-accepted4.py"),
                       "--mode","reference","--output",str(a.output/"reference-v1")]),
        ("accepted4",[sys.executable,"-I","-S","-B",str(a.fixture/"leaf-capacity-accepted4.py"),
                     "--mode","native","--binary",str(binary),
                     "--reference",str(a.output/"reference-v1/report.json"),
                     "--output",str(a.output/"accepted4-v1")]),
        ("rejected2",[sys.executable,"-I","-S","-B",str(a.fixture/"leaf-capacity-rejected2.py"),
                     "--binary",str(binary),"--support",str(a.fixture/"reject-support"),
                     "--output",str(a.output/"rejected2-v1")])]
    try:
        for label,argv in specifications:
            try:
                terminal=builder.run(argv,a.output/(label+"-process-v1"),2400)
                need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
                     and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0,
                     "actual complete original process terminal")
                for stream in ("stdout","stderr"):
                    need(pin(a.output/(label+"-process-v1")/stream)==terminal[stream],
                         "complete actual process streams")
                terminals[label]=terminal
            except BaseException:
                failure=dict(stage=label,traceback=traceback.format_exc())
                save(a.output/(label+"-child-failure.json"),failure);failures.append(failure)
                saved_terminal=a.output/(label+"-process-v1")/"terminal.json"
                if saved_terminal.exists():
                    terminals[label]=json.loads(saved_terminal.read_bytes())
                    for stream in ("stdout","stderr"):
                        need(pin(saved_terminal.parent/stream)==terminals[label][stream],
                             "complete failed process streams preserved")
                break
    finally:
        after=binder.bind(a.build/"build.json",binary,artifact_reader=a.artifact_reader)
        save(a.output/"build-binding-after.json",after)
        need(after==before,"full actual source, build, all native objects and all inputs unchanged")
        after_inputs={str(x):pin(x)for x in fixed};after_fixture=census(a.fixture)
        save(a.output/"inputs-after.json",after_inputs);save(a.output/"fixture-after.json",after_fixture)
        need(after_inputs==before_inputs and after_fixture==before_fixture,
             "every complete original observer and supporting source unchanged")
    owner_checks={}
    for label,directory in [("reference","reference-v1"),("accepted4","accepted4-v1"),("rejected2","rejected2-v1")]:
        report=a.output/directory/"report.json"
        if report.exists():
            reports[label]=json.loads(report.read_bytes())
        if (a.output/directory/"owner-snapshots.json").exists():
            owner_checks[label]=owner_readback(a.output/directory)
            save(a.output/(label+"-complete-owner-readback.json"),owner_checks[label])
    ref=reports.get("reference",{});accepted=reports.get("accepted4",{});rejected=reports.get("rejected2",{})
    passed=(not failures and set(terminals)=={"reference","accepted4","rejected2"}
        and ref.get("status")=="PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_CAPACITY_ACCEPTED4_REFERENCE"
        and ref.get("cases")==4 and ref.get("backward_calls")==12
        and ref.get("loaded_members_before")==ref.get("loaded_members_after")
        and accepted.get("status")=="PASS_FINITE_TYPED_LEAF_CAPACITY_ACCEPTED4_NATIVE"
        and accepted.get("cases")==accepted.get("planned_cases")==4 and not accepted.get("failures")
        and rejected.get("status")=="PASS_EXACT_TYPED_LEAF_OVERLIMIT_ROLLBACK2"
        and rejected.get("cases")==rejected.get("planned_cases")==2 and not rejected.get("failures")
        and all(row["observation"]["full_before_after_owner_equal"] is True
                and row["observation"]["original_error_helper_succeeded"] is True
                and row["observation"]["expected_status"]==7
                and row["cleanup"]["all_public_and_autograd_objects_released"] is True
                for row in rejected.get("rows",[]))
        and set(owner_checks)=={"accepted4","rejected2"})
    summary=dict(status="PASS_ACTUAL_TYPED_LEAF2849_ENDPOINTS_AND_OVERLIMIT6" if passed
                      else "FAIL_ACTUAL_TYPED_LEAF2849_ENDPOINTS_AND_OVERLIMIT6",
        accepted_cases=accepted.get("cases",0),rejected_cases=rejected.get("cases",0),
        accepted_leaf_elements=[262143,262144],rejected_leaf_elements=[262145],
        fresh_reference_cases=ref.get("cases",0),fresh_backward_calls=ref.get("backward_calls",0),
        source=before["source_sha256"],native=before["native_sha256"],
        complete_actual_build_binding_before_after=True,
        complete_original_observer_source_inverses=True,
        every_original_numeric_version_held_owner_release_assertion_retained=True,
        full_owner_overlimit_atomicity_tested=passed,owner_readback=owner_checks,
        reports={k:pin(a.output/d/"report.json")for k,d in [("reference","reference-v1"),
            ("accepted4","accepted4-v1"),("rejected2","rejected2-v1")]if(a.output/d/"report.json").exists()},
        terminals=terminals,failures=failures,actual_native_executed=any(k in terminals for k in ("accepted4","rejected2")),
        actual_Torch_executed="reference"in terminals,complete_private_environment_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    save(a.output/"qualification.json",summary)
    print(json.dumps({k:summary[k]for k in ("status","accepted_cases","rejected_cases","owner_readback","failures")},
                     sort_keys=True),flush=True)
    need(passed,"all four accepted exact leaf endpoints and both full-Owner overlimit rejections")

if __name__=="__main__":main()
