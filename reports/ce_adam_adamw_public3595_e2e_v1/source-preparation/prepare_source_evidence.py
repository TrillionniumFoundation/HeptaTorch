#!/usr/bin/env python3
"""Preserve the original E2E12 source and the pending exact-image public binding."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path('/tmp/heptatorch-adam-e2e12-public3595-v1')
PUB=ROOT/'preparation-publication'
REPORT='reports/ce_adam_adamw_public3595_e2e_v1/source-preparation'
BASIS='tests/ce_adam_adamw_public3595_e2e_v1/basis/original-e2e12'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def obj(path):return json.loads(path.read_bytes())
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
source={'bytes':11610531,'sha256':'44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15'}
native={'bytes':13115392,'sha256':'877b59840454996307adf1cce9fcbdb04907398e8de589ecf6d633ab0f56c6c7'}
paired={'bytes':29560,'sha256':'00efcac44169c941d08043ba8c08dbc1116bf4dc75c00a9dcb6d0cdb4e1e3e66'}
proof={'bytes':28622,'sha256':'0c28556d49e5b60c019e4c1976143b34b6312b07e9c6f24c2a2dffbfff9ca2e2'}
build_root='/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1'
evidence=ROOT/'source-evidence-v1'
old=obj(evidence/'original/native-supervised-v1/config.json')
assert len(old['source_files'])==33
assert obj(evidence/'original/native-supervised-v1/terminal.json')['timeout_seconds']==1800
assert obj(evidence/'fixed-reference-outer.json')['process']['timeout_seconds']==1200
for name,want in old['source_files'].items():
    raw=(ROOT/'original-source'/name).read_bytes();assert pin(raw)==want
    dest=PUB/BASIS/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);dest.chmod(0o644)
actual=(evidence/'actual-original-source-proof.json').read_bytes()
assert actual==(evidence/'original/source-proof.json').read_bytes() and pin(actual)==old['source_proof']
assert pin((evidence/'actual-corrected-paired-report.json').read_bytes())==paired
assert pin((evidence/'actual-corrected-source-proof.json').read_bytes())==proof
p=obj(evidence/'actual-corrected-paired-report.json');q=obj(evidence/'actual-corrected-source-proof.json')
assert p['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and p['source']==source and p['native']==native
assert p['complete_products_identical'] and p['inputs_unchanged'] and p['units']==31 and p['functions']==3595
assert q['source']==source and q['functions']==3595 and q['all_inputs_unchanged']
assert q['proof']['saved_geometry_correction']['whole_previous3595_byte_inverse']
assert q['proof']['saved_geometry_correction']['unchanged_previous_functions']==3593
assert q['proof']['saved_geometry_correction']['changed_functions']==['classweight3471_nll','classweight3471_saved_weight']
for src in sorted(evidence.rglob('*')):
    if src.is_file():
        dest=PUB/REPORT/'original-evidence'/src.relative_to(evidence)
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
binding=dict(schema='heptatorch.ce-adam-adamw-public3595.pending-exact-binding.v1',
    source=dict(path=build_root+'/build/source/aggregate.hepta',pin=source),
    native=dict(path=build_root+'/build/native-first/heptatorch',pin=native),
    paired=dict(path=build_root+'/build/report.json',pin=paired,status=p['status']),
    source_proof=dict(path=build_root+'/build/source/source-admission.json',pin=proof),
    frozen_cases=old['source_files']['cases.json'],
    fixed_reference=dict(path='/tmp/HeptaTorch-ce-owned-optimizer-e2e12-fixed-reference-H-v2/actual/actual-provenance/ce-optimizer-report.json',
        pin=dict(bytes=753398,sha256='b14dd1d04c10c5aa5c031495421e31b9a2be342e9ec43234d33aaf1d6886c86b')),
    CE_prerequisite=dict(required=True,actual_report=None,actual_report_pin=None,
        expected_schema='heptatorch.class-index-ce.complete-physical-pure-join.v1',
        expected_status='PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE',
        source=source,native=native,pair=paired,cases=203,rejection_cases=12,snapshots=2667,compared_fields=37338,
        complete_original_ce_prerequisite_module_unchanged=old['source_files']['native/ce_prerequisite.py'],
        same_image_actual_gate_required=True,accepted=False),
    public_fields=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','retains_grad','logical_hex'],
    reference_only_fields=['is_view','storage_hex'],legacy14_field_and_physical_Owner_qualification_open=True,
    legacy_driver_execution_permitted=False,ready_for_native_launch=False,
    source_only=True,native_executed=False,Torch_executed=False,numerically_qualified=False)
save(PUB/REPORT/'pending-public-binding.json',binding)
review=dict(schema='heptatorch.ce-adam-adamw-public3595.source-preparation-review.v1',
    status='PASS_COMPLETE_ORIGINAL_SOURCE_AND_PENDING_EXACT_BINDING_SOURCE_ONLY',
    original_files=33,original_bytes=sum(v['bytes'] for v in old['source_files'].values()),
    original_source_proof=pin(actual),actual_source_proof_byte_identical_to_original=True,
    source_gate=dict(cases=12,cycles=96,backward=36,none=36,zero_grad=24,updates=60,snapshots=1044),
    staged_legacy_native_files=14,staging_job='1a289f7d161-774e-5d4c',staging_actual_exit_code=0,
    all_staged_legacy_native_source_bytes_equal_original=True,
    original_native_child_timeout_seconds=1800,original_reference_child_timeout_seconds=1200,
    original_supervisor=old['supervisor']['pin'],exact_bound_source=source,exact_bound_native=native,exact_bound_pair=paired,
    original_low_level_driver_execution_permitted=False,
    reason='The original observer reads complete child process memory and Owner pages. Its source is retained unchanged as evidence only. The new matrix must use public stdin/stdout and the twelve public fields.',
    original_fourteen_field_and_physical_Owner_gate='OPEN',
    independent_public_matrix_planned=True,public_matrix_executed=False,exact_CE_prerequisite='WAITING_FOR_ACTUAL_SAME_IMAGE_REPORT',
    parent_qualification_transferred=False,native_executed=False,Torch_executed=False,numerically_qualified=False,
    full_PyTorch_rewrite_complete=False)
save(PUB/REPORT/'source-review.json',review)
shutil.copyfile(__file__,PUB/REPORT/'prepare_source_evidence.py')
print(json.dumps(review,sort_keys=True))
