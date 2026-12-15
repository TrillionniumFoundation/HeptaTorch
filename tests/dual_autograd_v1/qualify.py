#!/usr/bin/env python3
"""Bind complete current cold-build and independently executed dual2154 gates."""
import argparse, hashlib, importlib.util, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding
sys.path.insert(0,str(ROOT/"tests/typed_chain2077_recovery_v1"))
import archive_reference as archive


def dump(path,value):
    with path.open("x")as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile",choices=tuple(binding.PROFILES),required=True)
    for name in ("build","chain44","branch12","ieee52","mixed12","shared8","replay","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated full receipt binding with all assertions")
    inputs=archive.WholeInputs();inputs.read(Path(__file__).resolve())
    build=a.build.resolve(strict=True)
    proof,inverse,binary=binding.bind_build(ROOT,build,a.profile,inputs)
    selected=binding.PROFILES[a.profile]
    candidate=inputs.json(build.parent/"candidate.json")
    binding.need(candidate["status"]=="PASS_NATIVE_BUILD_ONLY" and candidate["source_sha256"]==proof["source_sha256"]
        and candidate["native_sha256"]==proof["native_sha256"] and candidate["functions"]==2154
        and candidate["units"]==39 and candidate["application_limit_unchanged"] is True,"whole current cold-build receipt")
    for path,pin in candidate["inputs"].items():inputs.read(path,pin)
    for name,key in (("composed/source-admission.json","source_admission"),("donor/report.json","donor_reconstruction")):
        inputs.read(build.parent/name,candidate[key])
    admission=inputs.json(build.parent/"composed/source-admission.json")
    donor=inputs.json(build.parent/"donor/report.json")
    for path,pin in donor["inputs"].items():inputs.read(path,pin)
    for path,pin in admission["inputs"].items():inputs.read(path,pin)
    composer_path=ROOT/"tools/current_runtime/dual_autograd_v1/compose.py"
    composer=archive.load_module("qualified_dual_source_composer",composer_path)
    def source_path(pin):
        paths=[Path(k)for k,v in admission["inputs"].items()if v==pin]
        binding.need(len(paths)==1,"one exact complete source identity")
        return paths[0]
    parent,common,source_donor=[source_path(admission[k])for k in ("parent","common","donor")]
    source,recomposed=composer.compose(parent,common,source_donor)
    binding.need(source==inputs.read(build/"runtime.hepta") and recomposed==admission,
                 "whole source and every existing parent/donor admission predicate reproduced")
    c=composer.functions(inputs.read(common));now=composer.functions(source)
    changed={n for n in c if now[n]!=c[n]}
    binding.need(changed==composer.PARENT_CHANGES|composer.DONOR_CHANGES and len(changed)==15,
                 "all fifteen and only fifteen combined common-body changes")
    restored=composer.HEADER+b"".join(c[n]if n in changed else now[n]for n in c)
    binding.need(restored==inputs.read(common),"complete common2019 source inverse in original order")
    source_review=dict(complete_parent_inverse=True,complete_donor_inverse=True,complete_common2019_inverse=True,
        common_inverse=binding.identity(restored),common_changed_functions=sorted(changed),
        complete_source_and_admission_reproduced=True,native_rebuilt_by_review=False)
    reports={};capture_manifests={};summaries={}
    for name in ("chain44","branch12","ieee52","mixed12","shared8","replay"):
        directory=getattr(a,name).resolve(strict=True);path=directory/"report.json"
        raw=inputs.read(path);value=json.loads(raw);reports[name]=value
        if "complete_current_inputs"in value:
            for filename,fact in value["complete_current_inputs"].items():
                inputs.read(filename,fact["identity"])
                binding.need(inputs.records[str(Path(filename).resolve(strict=True))]==fact,
                             "unchanged native gate source, artifact and physical input identity")
        if "complete_current_build"in value:
            binding.need(value["complete_current_build"]==proof,"same complete selected current native build")
        if "binary"in value:
            binding.need(value["binary"]["sha256"]==selected["elf_sha256"] and value["binary"]["bytes"]==selected["elf_bytes"],
                         "same entire ELF in every independently executed gate")
        manifest={str(f.relative_to(directory)):binding.identity(inputs.read(f))
                  for f in sorted(directory.rglob("*"))if f.is_file()}
        capture_manifests[name]=manifest
        summaries[name]=dict(directory=str(directory),report=archive.identity(raw),status=value["status"],
            captured_files=len(manifest),captured_bytes=sum(v["bytes"]for v in manifest.values()),
            complete_capture_manifest=binding.identity((json.dumps(manifest,sort_keys=True,separators=(",",":"))+"\n").encode()))
    chain,branch,ieee,mixed,shared,replay=[reports[n]for n in ("chain44","branch12","ieee52","mixed12","shared8","replay")]
    binding.need(chain["status"]=="PASS_FRESH_NATIVE44_AGAINST_HISTORICAL_TORCH30"
        and (chain["child_count"],chain["frames"],chain["owners"],chain["snapshots"])==(44,736,2554,688)
        and chain["fresh_Torch_execution"] is False,"complete unchanged native44 matrix")
    binding.need(branch["status"] in ("PASS_NATIVE_EXACT_BRANCHING_REGRESSION","PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION")
        and (branch["case_count"],branch["backward_calls"],branch["transaction_rollbacks"])==(12,84,108)
        and sum(r["frames"]for r in branch["cases"])==798,"all twelve original branching lifetimes")
    binding.need(ieee["status"] in ("PASS_NATIVE_IEEE_MATH_REGRESSION","PASS_TORCH_AND_NATIVE_IEEE_REGRESSION")
        and (ieee["case_count"],ieee["backward_calls"])==(52,208)
        and ieee["all65536_patterns_each_opcode_dtype"] is True
        and sum(r["frames"]for r in ieee["cases"])==952,"all fifty-two original raw16 IEEE cases")
    binding.need(mixed["status"]=="PASS_NATIVE_MIXED12_OWNER_LIFETIMES"
        and (mixed["case_count"],mixed["frames"],mixed["owners"],mixed["mixed_owner_audits"],mixed["mixed_transaction_rollbacks"])==(12,404,1336,338,12),
        "complete mixed independent-leaf and retained-gradient ownership population")
    binding.need(shared["status"]=="PASS_NATIVE_SHARED8_GRADIENT_BOUNDARIES"
        and (shared["case_count"],shared["frames"],shared["owners"],shared["owner_audits"],shared["complete_owner_rollbacks"],shared["successful_backwards"])==(8,356,1012,196,36,48),
        "complete shared-leaf interoperability and finite/IEEE boundary population")
    binding.need(replay["status"]=="PASS_CURRENT_FULL44_RAW_CAPTURE_REPLAY"
        and replay["pure_capture_replay_executed"] is True and replay["selected_current_build"]==proof
        and replay["native_capture_report"]["identity"]==summaries["chain44"]["report"]
        and replay["counts"]==dict(children=44,complete_gate_replays=44,frames=736,owner_unique=734,
            owners=2554,readonly_bytes=0,rollback_bytes=32155104,snapshots=688),"full original raw replay bound to this capture")
    for pin in list(branch["producer_files"].values())+list(branch["dependencies"].values()):
        inputs.read(pin["path"],dict(bytes=pin["bytes"],sha256=pin["sha256"]))
    for name,pin in ieee["producers"].items():inputs.read(ROOT/"tests/typed_backward_ieee_v1"/name,pin)
    inputs.read(ROOT/"tests/typed_view_vjp_common_v1/original/wire/protocol.py",ieee["wire"])
    binding.need(binding.bind_build(ROOT,build,a.profile,inputs)[0]==proof,"complete build unchanged after all evidence checks")
    current=inputs.recheck()
    for name,manifest in capture_manifests.items():
        directory=getattr(a,name).resolve(strict=True)
        binding.need({str(f.relative_to(directory))for f in directory.rglob("*")if f.is_file()}==set(manifest),
                     "whole actual capture file population unchanged")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    dump(output/"capture-manifests.json",capture_manifests)
    result=dict(schema="heptatorch.dual-autograd.current-qualification.v1",status="PASS_CURRENT_NATIVE_AD_GATES_AND_RAW_REPLAY",
        profile=a.profile,functions=2154,units=39,native_bytes=selected["elf_bytes"],
        source_sha256=selected["source_sha256"],native_sha256=selected["elf_sha256"],
        application_maximum_bytes=8<<20,application_headroom_bytes=(8<<20)-selected["elf_bytes"],
        source_review=source_review,complete_current_build=proof,artifact_reader_inverse=inverse,
        reports=summaries,capture_manifests=binding.identity(binding.read(output/"capture-manifests.json")),
        actual_native_children=128,native_frames=3246,native44_raw_replay_children=44,
        all65536_IEEE_patterns_each_B_opcode_dtype=True,same_Owner_separate_leaf_cases=12,shared_leaf_cases=8,
        historical_Torch30_reference_replayed=True,new_actual_Torch_branching=branch["actual_torch_executed"],
        new_actual_Torch_IEEE=ieee["actual_torch_executed"],
        qualifier_started_native_children=False,original_frozen_gates_modified=False,
        inherited_A_getter_acquires_public_retain=True,inherited_B_getter_idempotent=True,
        tagged221_root_does_not_become_an_A218_root=True,finite218_still_refuses_bound_IEEE_gradient=True,
        original_parent_native_qualification_transferred=False,full_original_CI_custody_repeated=False,
        broad_cross_family_interoperability_qualified=False,full_pytorch_rewrite_complete=False,
        complete_current_inputs=current)
    binding.need(result["actual_native_children"]==44+12+52+12+8 and result["native_frames"]==736+798+952+404+356,
                 "explicit complete native child and frame denominators")
    dump(output/"report.json",result)
    compact={k:v for k,v in result.items()if k not in ("complete_current_inputs","complete_current_build","artifact_reader_inverse")}
    compact["qualification_report"]=dict(path=str(output/"report.json"),**binding.identity(binding.read(output/"report.json")))
    compact["verified_current_files"]=len(current)
    dump(output/"summary.json",compact)
    print(json.dumps({k:result[k]for k in ("status","profile","actual_native_children","native_frames","native44_raw_replay_children")},sort_keys=True))


if __name__=="__main__":main()
