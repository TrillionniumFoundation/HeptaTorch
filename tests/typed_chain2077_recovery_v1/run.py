#!/usr/bin/env python3
"""Execute the unchanged original 44-child native gate on an explicit fresh image."""
from pathlib import Path
import argparse, json, resource, sys, traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from archive_reference import WholeInputs, identity, need, read_reference, verify_upstream, PACKAGE

PROFILES={
    "recovered2077":dict(functions=2077,prefix="typed_chain2077_add_layout_v1",
        source_sha256="faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8",
        elf_sha256="93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56"),
    "layout2096":dict(functions=2096,prefix="hiarepeat",
        source_sha256="b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54",
        elf_sha256="d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4"),
}

def dump(path,value):
    with path.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

def bind_build(repository,build,profile,inputs):
    import artifacts38
    selected=PROFILES[profile]
    # Use the unchanged 38-unit artifact predicate with explicitly selected
    # functions/prefix. Do not invoke the old 2077-only qualification binding.
    reader=artifacts38.module(repository)
    proof=reader.bind(build,selected["functions"],selected["prefix"])
    need(proof["units"]==38 and len(proof["artifacts"])==120,
         "all 120 complete current artifacts and 39 actual process streams")
    need(proof["source_sha256"]==selected["source_sha256"] and
         proof["native_sha256"]==selected["elf_sha256"],"exact explicitly selected complete image")
    inputs.read(repository/"tests/native_extensions_v3/cold_pair.py",
                dict(sha256=artifacts38.ORIGINAL_SHA))
    inputs.read(build/"build.json",proof["build_report"])
    inputs.read(build/"manifest.json",proof["manifest"])
    for name,pin in proof["artifacts"].items():inputs.read(build/name,pin)
    return proof,artifacts38.proof(repository),build/"heptatorch"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=tuple(PROFILES),required=True)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated native coordinator with all assertions enabled")
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    repository=HERE.parents[1]
    inputs=WholeInputs()
    inputs.read(Path(__file__).resolve());inputs.read(HERE/"archive_reference.py")
    manifest=verify_upstream(repository,inputs)
    import native_core as core
    import native_controls as controls
    import qualify
    build=a.build.resolve(strict=True)
    build_proof,artifact_inverse,binary=bind_build(repository,build,a.profile,inputs)
    original,reference_proof,reference_binding=read_reference(repository,inputs)
    plan=inputs.json(repository/PACKAGE/"reference/fixed-inputs.json")
    selected=qualify.expected_cases(plan,controls)
    refs={r["case_id"]:r for r in original}
    need(len(refs)==30 and len(selected)==44 and
         all(refs[r["case_id"]]["status"]=="ok" for r,k in selected if k=="supported"),
         "all 26 observed complete supported lifetimes and 18 original controls")
    output=a.output.resolve()
    need(not output.exists(),"new exclusive native evidence directory")
    output.mkdir(parents=True,exist_ok=False)
    parts=core.framework();results=[];current=None
    try:
        for row,kind in selected:
            current=dict(case_id=row["case_id"],kind=kind)
            case,value=qualify.execute_case(core,controls,parts,binary,
                output/row["case_id"],row,kind,refs.get(row["case_id"]))
            dump(case.run.path/"case-report.json",value)
            results.append(dict(case_id=row["case_id"],kind=kind,recipe=row,result=value))
            print(json.dumps(dict(case_id=row["case_id"],kind=kind,status=value["status"],
                frames=value["frames"],owners=value["owners"],child_exit=value["child_exit"]),
                sort_keys=True),flush=True)
        need(len(results)==44 and all(r["result"]["child_exit"]==0 for r in results),
             "all fixed actual native children completed")
        need(bind_build(repository,build,a.profile,inputs)[0]==build_proof,
             "whole selected build remains unchanged after actual native execution")
        final=dict(schema="heptatorch.typed-chain2077.fresh-native-recovery.v1",
            status="PASS_FRESH_NATIVE44_AGAINST_HISTORICAL_TORCH30",
            profile=a.profile,functions=PROFILES[a.profile]["functions"],
            source=identity(inputs.read(build/"runtime.hepta")),
            elf=identity(inputs.read(binary)),build_directory=str(build),
            complete_current_build=build_proof,artifact_reader_inverse=artifact_inverse,
            selected_source_binding_explicit=True,
            original_native_numerical_and_Owner_predicates_unchanged=True,
            original_qualify_execute_case_unchanged=True,
            original_population_and_order_unchanged=True,
            supported_lifetimes=26,independent_domain_observations=4,
            native_control_children=14,native_domain_refusal_children=4,
            domain_refusals_are_not_Torch_rejections=True,child_count=44,cases=results,
            reference_proof=reference_proof,reference_binding=reference_binding,
            snapshots=sum(len(r["result"]["snapshots"]) for r in results),
            frames=sum(r["result"]["frames"] for r in results),
            owners=sum(r["result"]["owners"] for r in results),
            native_only_rollback_conditions=sum(len(r["result"].get("controls",
                r["result"].get("native_controls",[]))) for r in results),
            native_executed=True,fresh_Torch_execution=False,pure_capture_replay_executed=False,
            historical_native_qualification_transferred=False,
            original_full_CI_custody_repeated=False,full_pytorch_rewrite_complete=False,
            general_autograd_qualified=False,
            source_manifest=identity(inputs.read(repository/PACKAGE/"source-manifest.json")),
            complete_current_inputs=inputs.recheck())
        need((final["frames"],final["owners"],final["snapshots"])==(736,2554,688),
             "entire fixed native matrix frame, Owner and checkpoint census")
        dump(output/"report.json",final)
        print(json.dumps({k:final[k] for k in ("status","profile","child_count",
             "supported_lifetimes","frames","owners","snapshots")},sort_keys=True),flush=True)
    except BaseException:
        dump(output/"failure.json",dict(schema="heptatorch.typed-chain2077.fresh-native-failure.v1",
             profile=a.profile,current=current,completed_cases=len(results),
             traceback=traceback.format_exc(),partial_captures_preserved=True,
             automatic_retry=False,selected_build=build_proof))
        raise

if __name__=="__main__":main()
