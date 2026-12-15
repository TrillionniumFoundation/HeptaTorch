#!/usr/bin/env python3
"""Create the final exact Git-entry handoff; this script never writes repository refs."""
from pathlib import Path
import hashlib,json

BASE=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/select_backward60003_reference_review_v1/'

def fact(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(path):return json.loads(path.read_text())
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')

plan=read(BASE/'upload-plan-v2.json')
pins=read(BASE/'evidence/prepared-contract-pins.json')
original=read(BASE/'evidence/original-production-inventory.json')
lookup={r['path']:r for r in original['files']}
actual_names={
    'cold_v2':'native_select_backward60003_v2/actual/own-cold-v2/report.json',
    'cold_v2a':'native_select_backward60003_v2a/actual/own-cold-v2a/report.json',
    'native_finite_v2a':'native_select_backward60003_v2a/actual/native-finite-v2a/report.json',
    'native_rows_v2a':'native_select_backward60003_v2a/actual/native-finite-v2a/cases.jsonl',
    'native_census_v2a':'native_select_backward60003_v2a/actual/native-finite-v2a/records.json',
    'pure_v2a':'native_select_backward60003_v2a/evidence/native-finite-v2a-pure.json',
    'public_noad_v2a':'native_select_backward60003_v2a/actual/noad-boundary-v2a/report.json',
    'public_noad_census_v2a':'native_select_backward60003_v2a/actual/noad-boundary-v2a/records.json',
}
actual={key:{k:lookup[name][k] for k in ('path','bytes','sha256','git_blob_sha1')} for key,name in actual_names.items()}
report_names=['evidence/source-only/review.json','evidence/source-only/production-restore.json','evidence/v2-v2a-byte-comparison.json','evidence/push-successor-v2.json','evidence/push-yaml-review-v2.json','github-blob-receipts-v2.json','evidence/manual-v1/github-blob-receipts.json']
master=dict(schema='heptatorch.select60003.public-reference-review-master.v2',
    status='READY_FOR_NEW_OFFICIAL_REFERENCE_RUN',repository=plan['repository'],branch='codex/hia-native-20261210-closure',
    root_owns_commit_and_ref=True,ref_writes_by_this_task=False,
    preserved_production=dict(files=2598,bytes=197359288,
      whole_source=dict(bytes=7221013,sha256='2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a',git_blob_sha1='38a7e59f7a75c5156671cbfaf83975263ad55078'),
      own42_native=dict(bytes=8818688,sha256='1ddde164ac2c28ee65739310c8998741b03655017c8e98c5df2f744cbfcc397f',git_blob_sha1='d923f481c6f7a6b90714442b8a15060964e07e86'),
      original_reports=actual,archive=read(BASE/'evidence/original-production-xz-pin.json'),
      original_files_preserved_by_carriers=True,excluded_paths_never_opened=True,
      source_delta=dict(compared_files=52,identical_files=47,reader_identity_files_only=5,all_HIA_identical=True),
      original_native_counts=dict(recipes=72,lifecycles=144,frames=3288,owners=5424,snapshots=1152,fields=19584,output_files=2012),
      original_public_noad_counts=dict(cases=2,frames=16,owners=18),original_processes_rerun=False),
    prepared_reference=dict(package_path='tests/rankn_select_backward60003_v2_reference',
      ci_path='tools/ci/select_backward60003_reference_v1',workflow_path='.github/workflows/select-backward60003-reference.yml',
      whole_contract_pins=pins,operator='torch.ops.aten.select_backward.default',
      counts=dict(recipes=72,lifecycles=144,full17_snapshots=1152,full17_fields=19584,public_argument_observations=1272,shared_public_errors=1128,rank65_domain_observations=144,retained_protocol_only_refusals=576),
      official_reference=None,strict_reference_comparison=None,
      push=dict(branches=['codex/hia-native-20261210-closure'],paths=['tests/rankn_select_backward60003_v2_reference/**','tools/ci/select_backward60003_reference_v1/**']),
      manual_entry_preserved=True,actual_workflow_dispatch_performed=False,
      numeric_zero_tolerance=True,Version_exceptions=0,byte_normalization=False),
    completed_source_only_statuses=['PASS_PREPARED_SOURCES_AND_RETAINED_BYTES_ONLY','PASS_COMPLETE_ENTRY_SUCCESSOR_SOURCE_ONLY','PASS_EXACT_NARROW_PUSH_YAML_ONLY'],
    source_only_reports={name:fact((BASE/name).read_bytes()) for name in report_names},
    original_manual_version_retained=True,complete_entry_forward_and_reverse_retained=True,
    unchanged_template_dependency_count=13,confirmed_source_and_history_Git_objects=74,active_pre_master_entries=len(plan['entries']),
    active_files=[{k:e[k] for k in ('path','bytes','sha256','sha','mode','type','disposition')} for e in plan['entries']],
    limitations=dict(official_reference_executed_by_this_task=False,native_executed_by_this_task=False,
      automatic_AD_qualified=False,whole_declaration_qualified=False,combined2352_qualified=False),
    next_action='Publishing root integrates these exact entries and moves only its authorized work-branch ref; the narrow push starts a new official observation and a new pure original-data comparison.',
    design_sources=read(BASE/'evidence/official-design-sources.json'))
dump(BASE/'master.json',master)
print(json.dumps({'status':master['status'],'master':fact((BASE/'master.json').read_bytes()),'entries':len(plan['entries']),'workflow':pins['workflow'],'ci_lock':pins['ci_source_lock']},sort_keys=True))
