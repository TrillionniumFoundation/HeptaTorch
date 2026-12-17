from pathlib import Path
import ast
import copy
import gzip
import hashlib
import json
import shutil
import sys
import types

ROOT=Path('/tmp/heptatorch-resource7-source-v6')
REPO=ROOT/'repository'
HERE=REPO/'tools/current_runtime/successor_image16_v1'
OUT=Path(sys.argv[1])
assert not OUT.exists()
OUT.mkdir()

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()
def bind(path,expected=None):
    path=Path(path);assert path.resolve(strict=True)==path and not path.is_symlink()
    raw=path.read_bytes();assert expected is None or sha(raw)==expected
    return raw
def load(path,label):
    module=types.ModuleType(label);module.__file__=str(path);sys.modules[label]=module
    exec(compile(bind(path),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module

binding=load(HERE/'resource_owner_binding.py','tested_complete_owner_extension')
all_inputs={str(p):bind(p) for p in (HERE/'resource_extended_owner_domain.py',HERE/'resource_owner_binding.py',
    HERE/'resource_owner_domain.py',HERE/'resource_r4_lookup_domain.py',HERE/'resource_record_domain.py',
    HERE/'bounded_guard.py',HERE/'fe_partition.py',Path(__file__).resolve())}
positives={}
for group in ('r4','r3'):
    if group=='r3':
        original=REPO/'tests/differentiable_view_preserve_resource_review/owner_view05.py'
        source,image='3c2c0a125bcac6d47075bf58fc3f78c0e7b9a0b1370757981b99dcd3793b21c6','7841b19051960b6fa13cb98841dbb8e4d6ead97f03e2ad65af415e1a35b03221'
        profile,state,backing='differentiable-view-r3-627','HTVAD003','HTOVAD03'
    else:
        original=REPO/'tests/wrapped_scalar_resource_review/portable07b/owner_view05.py'
        source,image='c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a','0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74'
        profile,state,backing='wrapped-scalar07b-658','HTVSHP02','HTOVSHP2'
    original_raw=bind(original);all_inputs[str(original)]=original_raw
    derived=original_raw;edits=[]
    for label,old,new in [('source identity',source,binding.SOURCE),('native identity',image,binding.IMAGE),
        ('profile name',profile,'current800-resource7-'+group),('state tag',state,'HTSINT02'),('backing tag',backing,'HTOSIN02')]:
        old,new=old.encode(),new.encode();count=derived.count(old);assert count>0
        derived=derived.replace(old,new);edits.append(dict(label=label,before_hex=old.hex(),after_hex=new.hex(),count=count))
    restored=derived
    for row in reversed(edits):
        a,b=bytes.fromhex(row['before_hex']),bytes.fromhex(row['after_hex'])
        assert restored.count(b)==row['count'];restored=restored.replace(b,a,row['count'])
    assert restored==original_raw
    def definitions(raw):
        text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    before,after=definitions(original_raw),definitions(derived)
    assert set(before)==set(after)
    changed=sorted(n for n in before if before[n]!=after[n]);assert changed==['decode_owner','pin_profile']
    target=OUT/group;target.mkdir();path=target/'owner_view05.py';path.write_bytes(derived)
    proof=dict(original_path=str(original),original_sha256=sha(original_raw),derived_path=path.name,derived_sha256=sha(derived),
        edits=edits,whole_byte_inverse_exact=True,changed_definitions=changed)
    owner=load(path,'real_original_empty_owner_'+group)
    original_decode,original_verify=owner.decode_owner,owner.verify_snapshot
    expected=original_decode(b'',0);verified=original_verify(expected)
    capture=binding.install(owner,REPO,target,group,proof,bind)
    observed=owner.decode_owner(b'',0);assert observed==expected
    assert original_verify(observed)==verified
    one=capture.finish();two=binding.readback(target/'actual-owner-domains',bind)
    assert one==two and one['observations']==1
    manifest=json.loads((target/'actual-owner-domains/manifest.json').read_bytes())
    row=json.loads(gzip.decompress((target/'actual-owner-domains'/manifest['observations'][0]['path']).read_bytes()))
    cert=row['added_source_domain']
    assert cert['actual_r4_lookup_domain']['live_descriptors_examined']==0
    assert cert['actual_complete_hold_domain']['rows_examined']==0
    base=load(HERE/'resource_owner_domain.py','unchanged_original_cert_'+group).certify_owner_domain(observed)
    assert {k:v for k,v in cert.items() if k not in ('actual_r4_lookup_domain','actual_complete_hold_domain')}==base
    positives[group]=dict(complete_original_empty_owner_verifier=verified,complete_capture_readback=two,
                         complete_original_certificate_fields_unchanged=True)

rejected=[]
def reject(name,action):
    try:action()
    except (ValueError,AssertionError,KeyError,TypeError) as error:
        rejected.append(dict(name=name,error=str(error)));return
    raise AssertionError('unexpected acceptance: '+name)
extended,_=binding.source_domain(bind)
node=[0]*84;node[1]=1;node[5]=3;node[25]=1;node[38]=1
snapshot=dict(source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,length=512,full_sha256='1'*64,
    pointer=1<<63,header=dict(slots=2,pool=8,next=2),nodes={'1':node},tables={str(k):[[1,0,0,0,0,0,0,0] for _ in range(2)] for k in range(1,9)})
snapshot['tables']['6'][0]=[1,1,0x102000001,0,3,0,0,0]
synthetic=extended.certify_owner_domain(snapshot)
assert synthetic['actual_r4_lookup_domain']['complete_live_graph_operations']==[{'node':1,'graph_operation':3}]
assert len(synthetic['actual_complete_hold_domain']['live_hold_rows'])==1
for name,mutate in [
    ('new_saved_result_graph20',lambda s:s['nodes']['1'].__setitem__(5,20)),
    ('new_saved_result_graph84',lambda s:s['nodes']['1'].__setitem__(5,84)),
    ('new_geometry_Hold_tag4',lambda s:s['tables']['6'][0].__setitem__(4,4)),
    ('private_Hold_nonzero_dtype',lambda s:s['tables']['6'][0].__setitem__(3,1)),
    ('complete_Hold_trailing_payload',lambda s:s['tables']['6'][0].__setitem__(7,1)),
    ('unchanged_old_graph81_refusal',lambda s:s['nodes']['1'].__setitem__(5,81)),
    ('unchanged_old_offset_refusal',lambda s:s['tables']['1'].__setitem__(0,[1,1,1,1,(1<<30)+1,0,0,0])),
]:
    changed=copy.deepcopy(snapshot);mutate(changed);reject(name,lambda changed=changed:extended.certify_owner_domain(changed))

for name,mutate in [
    ('missing_complete_extra_lookup_certificate',lambda r:r['added_source_domain'].pop('actual_r4_lookup_domain')),
    ('missing_complete_extra_Hold_certificate',lambda r:r['added_source_domain'].pop('actual_complete_hold_domain')),
    ('changed_original_certificate_field',lambda r:r['added_source_domain'].__setitem__('observed_graph81',True)),
    ('changed_new_lookup_certificate_field',lambda r:r['added_source_domain']['actual_r4_lookup_domain'].__setitem__('live_descriptors_examined',1)),
    ('changed_new_Hold_certificate_field',lambda r:r['added_source_domain']['actual_complete_hold_domain'].__setitem__('dead_rows',1)),
]:
    directory=OUT/('negative-'+name);shutil.copytree(OUT/'r4',directory)
    evidence=directory/'actual-owner-domains';manifest=json.loads((evidence/'manifest.json').read_bytes())
    pin=manifest['observations'][0];path=evidence/pin['path'];row=json.loads(gzip.decompress(path.read_bytes()))
    mutate(row);raw=enc(row);compressed=gzip.compress(raw,mtime=0);path.write_bytes(compressed)
    pin.update(json_bytes=len(raw),json_sha256=sha(raw),gzip_bytes=len(compressed),gzip_sha256=sha(compressed))
    (evidence/'manifest.json').write_bytes(enc(manifest))
    reject(name,lambda evidence=evidence:binding.readback(evidence,bind))
assert all(bind(Path(p))==raw for p,raw in all_inputs.items())
assert len(rejected)==12
report=dict(schema='heptatorch.original7.complete-owner-extra-domain-integration-controls.v1',status='PASS',
    original_empty_owner_capture_readbacks=positives,synthetic_nonempty_domain_certificate=synthetic,
    synthetic_nonempty_is_not_an_original_validated_Owner=True,rejected=rejected,negative_count=len(rejected),
    certificate_tampering_controls_refresh_outer_gzip_hashes=True,
    all_inputs={p:dict(bytes=len(b),sha256=sha(b)) for p,b in all_inputs.items()},all_inputs_rechecked=True,
    native_executed=False,Torch_executed=False,actual_original7_executed=False,actual7_qualified=False)
(OUT/'report.json').write_bytes(enc(report))
print(json.dumps(dict(status='PASS',original_empty_owner_domains=2,negative_count=12,native_executed=False),sort_keys=True))
