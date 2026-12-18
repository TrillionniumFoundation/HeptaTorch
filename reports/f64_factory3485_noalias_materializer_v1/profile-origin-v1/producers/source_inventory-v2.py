import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=ROOT/'repository'
basis_raw=(ROOT/'basis/source-files.json').read_bytes()
if len(basis_raw)!=221638 or hashlib.sha256(basis_raw).hexdigest()!='531c196e2b7a5ad6e7767dd7fd85109a9ea7197c765dd5adc607e482d680d45d':raise ValueError('complete fixed c1ec manifest')
before=json.loads(basis_raw)
def pin(path,relative):
    b=path.read_bytes()
    return dict(path=relative,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode=0o644)
changed=[
 'tools/current_runtime/f64_factory3485_noalias_materializer_v1/prepare_execution.py',
 'tools/current_runtime/f64_factory3485_noalias_materializer_v1/derive.py',
]
added=[
 'tools/current_runtime/f64_factory3485_noalias_materializer_v1/profile_origin.py',
 'tools/current_runtime/f64_factory3485_noalias_materializer_v1/basis/profile-origin-c1ec/prepare_execution.py',
 'tools/current_runtime/f64_factory3485_noalias_materializer_v1/basis/profile-origin-c1ec/derive.py',
 'tests/f64_factory3485_profile_origin_v1/controls.py',
]
original={r['path']:r for r in before}
if len(original)!=len(before) or len(before)!=496:raise ValueError('original complete c1ec source manifest')
if not set(changed)<=set(original) or set(added)&set(original):raise ValueError('exact declared path changes')
current=dict(original)
for name in changed+added:current[name]=pin(P/name,name)
preserved=[name for name in original if name not in changed]
if len(current)!=500 or len(preserved)!=494 or any(current[n]!=original[n] for n in preserved):raise ValueError('entire unmodified c1ec rows retained')
report=ROOT/'publication-v2'
report.mkdir()
raw=(json.dumps([current[n] for n in sorted(current)],sort_keys=True,indent=2)+'\n').encode()
(report/'source-files.json').write_bytes(raw)
difference=dict(schema='heptatorch.E48.materializer.profile-origin.complete-source-manifest.v1',
  basis_ref='c1ec40b2828facded0424b8eec0593437858cf50',
  basis_manifest=dict(bytes=len((ROOT/'basis/source-files.json').read_bytes()),
                      sha256=hashlib.sha256((ROOT/'basis/source-files.json').read_bytes()).hexdigest()),
  current_manifest=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
  original_files=496,current_files=500,unchanged_original_rows=494,
  changed=[dict(before=original[n],after=current[n]) for n in changed],
  added=[current[n] for n in added],
  all_original_rows_preserved_from_fixed_manifest=True,
  current_full500_physical_deployment_executed=False,
  inherited475_fixed_inputs_unchanged=True,
  original206_materialized=False,original221_inputs_materialized=False,
  original33_source_gates_passed=False,native_executed=False,Torch_executed=False,
  full_original35_qualified=False)
(report/'source-files-inverse.json').write_bytes((json.dumps(difference,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({'status':'PASS_COMPLETE_C1EC_MANIFEST_ROW_TRANSITION_ONLY',
                  'source_files':500,'preserved_rows':494,'manifest':difference['current_manifest']},sort_keys=True))
