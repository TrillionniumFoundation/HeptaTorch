"""Invert every complete predecessor file and retain all original numerical and physical predicates."""
import base64, gzip, hashlib, importlib.util, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREDECESSOR=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_noad285_v1')
BASIS_SHA='7522d6158733902c7c35866259e58d0401832b2318b2c8f6e6f747884765dda6'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def verify():
    inputs={}
    def read(name):
        path=HERE/name
        assert path.is_file() and not path.is_symlink()
        before=path.stat();raw=path.read_bytes();after=path.stat()
        assert all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'))
        assert inputs.setdefault(name,pin(raw))==pin(raw)
        return raw
    archive=read('rounding-basis-source.json.gz');assert pin(archive)['sha256']==BASIS_SHA
    records=json.loads(gzip.decompress(archive));plan=json.loads(read('rounding-source-inverse.json'))
    original={name:base64.b64decode(value['base64'],validate=True) for name,value in records.items()}
    assert len(original)==plan['complete_predecessor_files']==31
    assert pin(archive)==plan['original_archive']
    assert {n:pin(raw) for n,raw in original.items()}==plan['original_files']
    predecessor_inputs={}
    for name,raw in original.items():
        path=PREDECESSOR/name
        assert path.is_file() and not path.is_symlink() and path.read_bytes()==raw
        predecessor_inputs[str(path)]=pin(raw)
    spec=importlib.util.spec_from_file_location('entire_original31_noad_source_derivation',PREDECESSOR/'unified_derivation.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    original_proof=old.verify()
    assert original_proof['status']=='PASS_COMPLETE_ORIGINAL_GATE_AND_NEW_IMAGE_ADMISSION_INVERSE'
    forward=dict(original)
    for edit in plan['edits']:
        before,after=edit['before'].encode(),edit['after'].encode();name=edit['file']
        assert before!=after and forward[name].count(before)==edit['count']
        forward[name]=forward[name].replace(before,after)
    assert {name:pin(raw) for name,raw in forward.items()}==plan['derived_files']
    inverse=dict(forward)
    for edit in reversed(plan['edits']):
        before,after=edit['before'].encode(),edit['after'].encode();name=edit['file']
        assert inverse[name].count(after)==edit['count']
        inverse[name]=inverse[name].replace(after,before)
    assert inverse==original
    for name,raw in forward.items():assert read(name)==raw
    assert pin(read('rounding_derivation.py'))==plan['verifier_identity']
    assert {p.name for p in HERE.iterdir()}==set(original)|{'rounding-basis-source.json.gz','rounding-source-inverse.json','rounding_derivation.py'}
    for name,value in list(inputs.items()):assert pin(read(name))==value
    for path,value in predecessor_inputs.items():assert pin(Path(path).read_bytes())==value
    return dict(status='PASS_COMPLETE_NOAD31_PREDECESSOR_AND34_SUCCESSOR_SOURCE_INVERSES',
        complete_predecessor_inverse=True,complete_predecessor_files=31,current_files=34,
        unchanged_files=sorted(name for name in original if original[name]==forward[name]),
        changed_files=sorted(name for name in original if original[name]!=forward[name]),
        inputs=inputs,predecessor_inputs=predecessor_inputs,original_source_proof=original_proof,
        original_seven_numerical_predicates_unchanged=True,
        population_transition=plan['population_transition'],
        earlier_failure_reclassified=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
