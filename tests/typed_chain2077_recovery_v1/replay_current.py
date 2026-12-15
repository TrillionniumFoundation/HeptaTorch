#!/usr/bin/env python3
"""Replay all current native capture bytes through the original complete gate.

Only source/image/report selection changes. Every native comparison, event,
Owner, rollback, lifetime, table, and population predicate remains identical.
"""
from pathlib import Path
import argparse, ast, hashlib, json, resource, sys, traceback, types

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import archive_reference as archive

REPLAY_SHA="d230aee90d09f3e7058b5aaae45a54384a1c5f45d3870e1af9831b6b72234daa"
RUN_SHA="0c919cf3a280821b8727645601bde19f6d9bdd117e97e78d4714fd098ba54855"
ARCHIVE_SHA="bcdbc2289390eaf6a2aec7aa037149b74e3d3e3df14a2355c722df601ff210e1"

ADMISSION_BEFORE="""    binding,manifest,binary=admit.bind(binding_path,build,HERE.parent/'source-manifest.json',repository,inputs)
    for name in ('reference_actual','reference_root'):admit.whole(inputs,binding[name])
    original,reference_proof=reference_records.read_all(reference,repository,inputs)
"""
ADMISSION_AFTER="""    binding,manifest,binary=current_image_selection(binding_path,build,repository,inputs)
    original,reference_proof=current_historical_reference(reference,repository,inputs)
"""
REPORT_BEFORE="""    need(complete['schema']=='heptatorch.typed-chain218.native-qualification.v1'
         and complete['status']=='PASS_FINITE_STRICT_ORACLE_AND_OWNER'
         and complete['source']==admit.SOURCE and complete['elf']==binding['elf']
         and complete['functions']==2077 and complete['objects']==38 and complete['artifacts']==120
         and complete['reference_proof']==reference_proof
         and complete['source_manifest']==admit.identity(inputs.read(HERE.parent/'source-manifest.json'))
         and complete['actual_binding']==admit.identity(inputs.read(binding_path))
         and complete['supported_lifetimes']==26 and complete['independent_domain_observations']==4
         and complete['native_control_children']==14 and complete['child_count']==44
         and complete['native_domain_refusal_children']==4
         and complete['domain_refusals_are_not_Torch_rejections']is True
         and complete['general_autograd_qualified']is False and complete['Torch_executed']is False
         and complete['H_executed']is False,'whole own2077 Add-layout qualification report')
"""
REPORT_AFTER="""    need(complete['schema']=='heptatorch.typed-chain2077.fresh-native-recovery.v1'
         and complete['status']=='PASS_FRESH_NATIVE44_AGAINST_HISTORICAL_TORCH30'
         and complete['source']==binding['source'] and complete['elf']==binding['elf']
         and complete['functions']==binding['functions']
         and binding['objects']==38 and binding['artifacts']==120
         and complete['profile']==binding['profile']
         and complete['reference_proof']==reference_proof
         and complete['reference_binding']==binding['reference_binding']
         and complete['source_manifest']==admit.identity(inputs.read(HERE.parent/'source-manifest.json'))
         and complete['complete_current_build']==binding['complete_current_build']
         and complete['selected_source_binding_explicit']is True
         and complete['original_native_numerical_and_Owner_predicates_unchanged']is True
         and complete['original_qualify_execute_case_unchanged']is True
         and complete['original_population_and_order_unchanged']is True
         and complete['supported_lifetimes']==26 and complete['independent_domain_observations']==4
         and complete['native_control_children']==14 and complete['child_count']==44
         and complete['native_domain_refusal_children']==4
         and complete['domain_refusals_are_not_Torch_rejections']is True
         and complete['general_autograd_qualified']is False
         and complete['native_executed']is True and complete['fresh_Torch_execution']is False
         and complete['historical_native_qualification_transferred']is False
         and complete['original_full_CI_custody_repeated']is False
         and complete['full_pytorch_rewrite_complete']is False,
         'whole explicitly selected current image and complete actual native capture report')
"""
EDITS=(
    (ADMISSION_BEFORE,ADMISSION_AFTER),
    (REPORT_BEFORE,REPORT_AFTER),
    ("counts=counts,source=admit.SOURCE,elf=binding['elf'],",
     "counts=counts,source=binding['source'],elf=binding['elf'],"),
)

def derive(path,inputs):
    raw=inputs.read(path,dict(sha256=REPLAY_SHA));text=raw.decode();derived=text
    for before,after in EDITS:
        archive.need(derived.count(before)==1,"single complete declared admission/report scope edit")
        derived=derived.replace(before,after,1)
    inverse=derived
    for before,after in reversed(EDITS):
        archive.need(inverse.count(after)==1,"single complete inverse edit")
        inverse=inverse.replace(after,before,1)
    archive.need(inverse==text,"whole original replay.py source inverse")
    # Every top-level function/class except the explicit admission wrapper is
    # byte-identical. The complete body from fixed case selection to return is
    # also identical, including all full-record and physical-table predicates.
    original_ast=ast.parse(text);derived_ast=ast.parse(derived)
    left={n.name:ast.get_source_segment(text,n) for n in original_ast.body
          if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    right={n.name:ast.get_source_segment(derived,n) for n in derived_ast.body
           if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    archive.need(set(left)==set(right),"same complete replay declarations")
    unchanged=[n for n in left if left[n]==right[n]]
    archive.need(set(left)-set(unchanged)=={"read_all"},"only explicit read_all selection changes")
    start="    need([(r['recipe'],r['kind'])for r in complete['cases']]==selected,"
    end="    return dict(schema='heptatorch.typed-chain218.pure-replay.v1'"
    a=text[text.index(start):text.index(end)]
    b=derived[derived.index(start):derived.index(end)]
    archive.need(a==b,"entire case loop and raw population/Owner predicates byte-identical")
    proof=dict(schema="heptatorch.typed-chain2077.current-replay-inverse.v1",
        original=archive.identity(raw),derived=archive.identity(derived.encode()),
        whole_original_source_inverse=True,changed_function="read_all",
        unchanged_declarations=unchanged,complete_case_loop_and_population_byte_identical=True,
        edits=[dict(before=a,after=b,count=1) for a,b in EDITS],
        numeric_Owner_lifetime_event_and_raw_population_predicates_unchanged=True)
    return derived,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile",choices=("recovered2077","layout2096"),required=True)
    for name in ("build","native","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--native-report-sha256",required=True)
    args=p.parse_args()
    archive.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated pure reader with all assertions enabled")
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900))
    resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    repository=HERE.parents[1];current=archive.WholeInputs()
    current.read(Path(__file__).resolve())
    current.read(HERE/"archive_reference.py",dict(sha256=ARCHIVE_SHA))
    current.read(HERE/"run.py",dict(sha256=RUN_SHA))
    manifest=archive.verify_upstream(repository,current)
    coordinator=archive.load_module("typed_chain2077_current_coordinator",HERE/"run.py")
    build=args.build.resolve(strict=True);root=args.native.resolve(strict=True)
    report_path=root/"report.json"
    raw=current.read(report_path,dict(sha256=args.native_report_sha256))
    captured=json.loads(raw)
    archive.need(captured["status"]=="PASS_FRESH_NATIVE44_AGAINST_HISTORICAL_TORCH30"
                 and captured["profile"]==args.profile,"complete selected current native result")
    # The original native run froze all 180 source/artifact/reference inputs.
    # Verify those whole bodies and their current physical identities again.
    for path,fact in captured["complete_current_inputs"].items():
        current.read(path,fact["identity"])
        archive.need(current.records[str(Path(path).resolve(strict=True))]==fact,
                     "every complete native input and physical identity remains unchanged")
    build_proof,artifact_inverse,binary=coordinator.bind_build(repository,build,args.profile,current)
    rows,reference_proof,reference_binding=archive.read_reference(repository,current)
    binding=dict(profile=args.profile,source=archive.identity(current.read(build/"runtime.hepta")),
        elf=archive.identity(current.read(binary)),functions=coordinator.PROFILES[args.profile]["functions"],
        objects=38,artifacts=120,complete_current_build=build_proof,reference_binding=reference_binding)
    replay_path=repository/archive.PACKAGE/"native/replay.py"
    derived,inverse=derive(replay_path,current)
    module=types.ModuleType("typed_chain2077_current_full_capture_replay")
    module.__file__=str(replay_path)
    exec(compile(derived,str(replay_path)+":explicit-current-selection","exec",
                 dont_inherit=True,optimize=0),module.__dict__)
    def selected_image(binding_path,selected_build,selected_repository,inputs):
        archive.need(Path(binding_path)==report_path and Path(selected_build)==build and
                     Path(selected_repository)==repository,"exact declared current selector inputs")
        archive.need(archive.identity(inputs.read(binding_path))==archive.identity(raw),
                     "whole exact externally pinned native report")
        return binding,manifest,binary
    def selected_reference(reference,selected_repository,inputs):
        archive.need(Path(reference)==HERE/"historical-reference" and
                     Path(selected_repository)==repository,"exact independently verified historical records")
        return rows,reference_proof
    module.current_image_selection=selected_image
    module.current_historical_reference=selected_reference
    output=args.output.resolve()
    archive.need(not output.exists(),"new exclusive pure replay output directory")
    output.mkdir(parents=True,exist_ok=False)
    inputs=module.Inputs()
    try:
        result=module.read_all(root,report_path,build,HERE/"historical-reference",repository,inputs)
        facts=inputs.recheck()
        archive.need(coordinator.bind_build(repository,build,args.profile,current)[0]==build_proof,
                     "entire selected current build remains unchanged after replay")
        result.update(schema="heptatorch.typed-chain2077.current-full-capture-replay.v1",
            status="PASS_CURRENT_FULL44_RAW_CAPTURE_REPLAY",profile=args.profile,
            functions=binding["functions"],original_replay_status="PASS_FULL_RECORD_REPLAY",
            source_scope_explicit=True,complete_original_replay_source_inverse=inverse,
            native_capture_report=dict(path=str(report_path),identity=archive.identity(raw)),
            selected_current_build=build_proof,artifact_reader_inverse=artifact_inverse,
            reference_binding=reference_binding,reference_counts=reference_proof["counts"],
            pure_capture_replay_executed=True,
            native_executed_by_replay=False,fresh_Torch_execution=False,
            original_full_CI_custody_repeated=False,
            historical_native_qualification_transferred=False,
            general_autograd_qualified=False,full_pytorch_rewrite_complete=False,
            complete_capture_inputs=facts,complete_current_inputs=current.recheck())
        archive.need(result["counts"]["children"]==result["counts"]["complete_gate_replays"]==44
                     and result["counts"]["frames"]==736 and result["counts"]["owners"]==2554
                     and result["counts"]["snapshots"]==688,"all fixed current capture counts")
        coordinator.dump(output/"report.json",result)
        print(json.dumps(dict(status=result["status"],profile=args.profile,counts=result["counts"],
             complete_capture_inputs=len(facts),pure_capture_replay_executed=True),sort_keys=True),flush=True)
    except BaseException:
        coordinator.dump(output/"failure.json",dict(
            status="FAIL_CURRENT_FULL44_RAW_CAPTURE_REPLAY",profile=args.profile,
            native_capture_report=archive.identity(raw),traceback=traceback.format_exc(),
            original_capture_modified=False,automatic_retry=False))
        raise

if __name__=="__main__":main()
