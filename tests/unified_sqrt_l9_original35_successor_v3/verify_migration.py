"""Recover all eleven original2019 gate files before admitting this explicit successor."""
import base64
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PREDECESSOR=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository/tests/common2019_original35_v1')
ARCHIVE_SHA='9d4cb7685639b38d437c0978598faede8cc39429fbd2c5db593fc4b68eb93452'
def need(ok,rule):
    if not ok:raise AssertionError(rule)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify():
    raw=(HERE/'basis-complete-source.json.gz').read_bytes()
    need(pin(raw)['sha256']==ARCHIVE_SHA,'complete pinned eleven-file original source archive')
    original=json.loads(gzip.decompress(raw));plan_raw=(HERE/'successor-inverse.json').read_bytes();plan=json.loads(plan_raw)
    need(len(original)==11 and set(original)==set(plan['original_files']),'complete original eleven-file census')
    changed={name:(HERE/name).read_bytes() for name in original}
    current={name:pin(raw) for name,raw in changed.items()}
    need(current==plan['derived_files'],'every complete derived predecessor file')
    inverse=dict(changed)
    for edit in reversed(plan['edits']):
        before,after=edit['before'].encode(),edit['after'].encode();raw=inverse[edit['file']]
        need(raw.count(after)==edit['count'],'unique full-source reverse edit')
        inverse[edit['file']]=raw.replace(after,before)
    predecessor_inputs={}
    for name,record in original.items():
        raw=base64.b64decode(record['base64']);expected=plan['original_files'][name]
        need(pin(raw)==expected and inverse[name]==raw,'whole predecessor file recovered byte for byte')
        path=PREDECESSOR/name;need(path.is_file() and not path.is_symlink() and path.read_bytes()==raw,'original predecessor remains unmodified')
        predecessor_inputs[str(path)]=expected
    need({p.name for p in PREDECESSOR.iterdir()}==set(original),'whole predecessor directory census')
    extra={'basis-complete-source.json.gz','successor-inverse.json','basis-source-contract.json','shared_image.py','complete_build_reader.py','isolated_build.py'}
    need({p.name for p in HERE.iterdir()}==set(original)|extra,'complete current seventeen-file census')
    for name,row in plan['added_source_pins'].items():need(pin((HERE/name).read_bytes())==row,'whole fixed source-admission addition')
    need((HERE/'constructor_transition.py').read_bytes()==(PREDECESSOR/'constructor_transition.py').read_bytes(),
        'all original constructor inverses and real workload observations unchanged')
    for name in ('admission.py','worker.py'):
        need((HERE/name).read_bytes()==(PREDECESSOR/name).read_bytes(),'all original numerical, Owner, process and control predicates unchanged')
    spec=importlib.util.spec_from_file_location('frozen_original2019_complete_gate_migration',PREDECESSOR/'verify_migration.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    old_proof=old.verify();need(old_proof['status']=='PASS_COMPLETE_GATE_SOURCE_INVERSES','complete original migration still executes')
    inputs={p.name:pin(p.read_bytes()) for p in sorted(HERE.iterdir())}
    need((HERE/'successor-inverse.json').read_bytes()==plan_raw,'source plan unchanged during complete inverse')
    return dict(status='PASS_COMPLETE_ORIGINAL11_SOURCE_INVERSE_AND_CURRENT17_SOURCE_CENSUS',
        complete_predecessor_files=11,complete_current_files=17,complete_predecessor_inverse=True,
        current_inputs=inputs,predecessor_inputs=predecessor_inputs,original_migration=old_proof,
        numerical_Owner_and_control_predicates_modified=False,original35_qualified=False,
        historical2019_runtime_PASS_transferred=False,full_pytorch_rewrite_complete=False)
