"""Prepare the exact full48 source/configuration and complete current paired-build inputs."""
import json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,derive,admission
need,identity,encoded=derive.need,derive.identity,derive.encoded
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
def save(path,raw):
    with path.open('xb') as f:f.write(raw)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated source predicates')
    out=entry.ROOT/'preflight';out.mkdir(exist_ok=False);(entry.ROOT/'scratch-source-replay').mkdir(mode=0o700,exist_ok=False);entry.configure_scratch()
    paired=CANDIDATE/'paired-v1/report.json';source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
    complete=admission.recheck(paired,source)
    need(complete['status']==admission.STATUS and complete['source_sha256']==admission.SOURCE and complete['native_sha256']==admission.IMAGE
        and complete['complete_files_rechecked']==1891 and complete['complete_reports_rechecked']==9 and complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),'complete exact20-stage paired2662 build')
    entry.view_parent.replay_source(HERE);entry.arithmetic_parent.replay_predecessor(HERE);entry.wide_parent.replay_predecessor(HERE);entry.v4_source.replay_predecessor(HERE)
    before=out/'complete-build-before.json';save(before,encoded(complete));cooked,proof=derive.derive();derived=out/'derived';derived.mkdir();retained={}
    for name,raw in [(key+'.py',raw) for key,raw in cooked.items()]+[('whole-source-inverse.json',encoded(proof))]:
        target=derived/name;save(target,raw);retained[name]=dict(path=str(target),**identity(raw))
    references={}
    for name,root,pin in (
        ('original33',Path('/data/heptatorch-26f138-f6448-original33-fresh-reference-v1'),derive.REFERENCE),
        ('new3',Path('/data/heptatorch-26f138-f6448-original87new3-fresh-reference-v1'),'a627efba8ffd061bd7234720b7109242938de3c0acdf8db4318d199ec5a48ac7')):
        actual=root/'actual-v1';rows={}
        for path in sorted(actual.rglob('*')):
            if path.is_dir():continue
            raw=entry.stable(path);need(path.lstat().st_nlink==1,'ordinary exact new reference file');rows[path.relative_to(actual).as_posix()]=dict(**identity(raw),mode=stat.S_IMODE(path.stat().st_mode))
        need(rows['reference/report.json']['sha256']==pin,'complete new explicitly selected reference report')
        references[name]=dict(root=str(root),report_sha256=pin,inventory=rows)
    producers={str(p):identity(entry.stable(p)) for p in sorted(HERE.rglob('*')) if p.is_file() and '__pycache__' not in str(p)}
    producers.update({row['path']:{k:row[k] for k in ('bytes','sha256')} for row in retained.values()})
    cfg=dict(schema=admission.CONFIG_SCHEMA,family='f64_48',cases=48,numeric_groups=33,boundary_cases=12,original_entry_requests=87,allocation_controls=2,input_values=1798174,
        repository=str(entry.REPOSITORY),actual_runtime_source_root=str(CANDIDATE),build_directory=str(CANDIDATE/'paired-v1/native-first'),paired_build_report=str(paired),source_package=str(source),
        complete_build_before=dict(path=str(before),**identity(before.read_bytes())),derivations_directory=str(derived),executed_derivations=retained,producers=producers,references=references,
        shared_references=dict(wide_neg=dict(root=str(entry.wide_parent.REFERENCE),execution=str(entry.wide_parent.EXECUTION),report_sha256=entry.wide_parent.REFERENCE_SHA),
            arithmetic=dict(root=str(entry.arithmetic_parent.REFERENCE),execution=str(entry.arithmetic_parent.EXECUTION),report_sha256=entry.arithmetic_parent.REFERENCE_SHA),
            view=dict(root=str(entry.view_parent.REFERENCE),execution=str(entry.view_parent.EXECUTION),actual_parent_config=str(entry.view_parent.PARENT_CONFIG),actual_parent_config_sha256=entry.view_parent.PARENT_CONFIG_SHA)),
        execution_directory=str(entry.ROOT/'execution-v1'),pure_directory=str(entry.ROOT/'pure-v1'),scratch_directory=str(entry.ROOT/'scratch-source-replay'),
        native_outer_budget_seconds=10800,pure_outer_budget_seconds=10800,predecessor2019_native_outer_budget_seconds=1200,
        expanded_outer_budget_is_explicit_current_fullsource_and_reference_custody_scope=True,original_per_frame_and_child_finalization_budgets_unchanged=True,
        original_results_reclassified=False,previous_image_qualification_transferred=False,AD_factory_Torch_compatibility_claimed=False)
    save(entry.CONFIG,encoded(cfg));save(out/'source-preflight.json',encoded(dict(status='PASS_COMPLETE_CURRENT_SOURCE_AND_PAIRED_BUILD_ONLY',source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
        config=str(entry.CONFIG),source_files=len(producers),reference_files={k:len(v['inventory']) for k,v in references.items()},whole_source_inverse=proof,
        complete_build_files=1891,native_executed=False,Torch_executed=False,numerical_qualification=False)))
    print(json.dumps(dict(status='PASS_COMPLETE_CURRENT_SOURCE_AND_PAIRED_BUILD_ONLY',config=str(entry.CONFIG),source_files=len(producers),reference_files={k:len(v['inventory']) for k,v in references.items()})),flush=True)
if __name__=='__main__':main()
