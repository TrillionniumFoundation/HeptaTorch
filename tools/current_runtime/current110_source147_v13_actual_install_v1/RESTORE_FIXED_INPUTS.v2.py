"""Restore fixed local checker inputs and reconstruct the original pure install specification."""
from pathlib import Path
import base64,hashlib,json,os
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
inventory=json.loads((ROOT/'RESTORED_GIT_INPUTS.json').read_bytes())['files']
assert len(inventory)==17 and len({r['path']for r in inventory})==17
for r in inventory:assert gitsha(Path(r['path']).read_bytes())==r['sha']
qraw=(ROOT/'prepared/MATERIALIZATION_REQUEST.v13.json').read_bytes();q=json.loads(qraw)
code=(ROOT/'prepared/MATERIALIZE_SOURCE147.v13.py').read_bytes();assert pin(code)=={k:q['controller'][k]for k in('bytes','sha256')}
rows=[];parts=[]
for i,expected in enumerate(q['bundle_parts']):
 original=(ROOT/'original-envelopes'/('BUNDLE.part%03d.json'%i)).read_bytes()
 envelope=json.loads(original);b=base64.b64decode(envelope['data_base64'],validate=True)
 assert pin(b)=={k:expected[k]for k in('bytes','sha256')}
 path=Path('/tmp/heptatorch-source147-stage-repair-v2/transport')/('BUNDLE.part%03d.bin'%i);put(path,b);parts.append(b)
 rows.append(dict(index=i,original_envelope=pin(original),original_envelope_git_blob_sha=gitsha(original),binary=pin(b),checker_path=str(path),complete_new_readback_equal=True))
ns={'__name__':'_fixed_original_local_recovery_only','__file__':q['controller']['path']}
exec(compile(code,ns['__file__'],'exec'),ns)
original=ns['decode_bundle'](parts,q);assert len(original)==88
values,retry=ns['derive_source147_retry'](original,q);assert len(values)==90 and pin(ns['enc'](retry))==q['retry_derivation']
spec,review=ns['preflight'](values,q)
assert len(spec['fixed_inputs'])==2510 and len(spec['closed_directories'])==52
assert review['source_stage_files']==27 and len(review['AST'])==16
source=[(n,b)for n,b in values.items()if n=='stage/SOURCE_CURRENT.py']
assert len(source)==1 and pin(source[0][1])==dict(bytes=57619,sha256='68c9bd073a99b46c05d75f6c6d4e1a6549a1d4f0b8d8d437a02870f1a0167ddd')
put(ROOT/'derived-values/metadata/INSTALL_SPEC.json',values['metadata/INSTALL_SPEC.json'])
put(ROOT/'derived-values/COMPLETE_RETRY_DERIVATION.json',ns['enc'](retry))
put(ROOT/'derived-values/COMPLETE_PREFLIGHT.json',ns['enc'](review))
result=dict(schema='heptatorch.source147.v13.complete-fixed-input-restoration.v1',status='PASS_ALL13_FIXED_GIT_ENVELOPES_AND_ORIGINAL88_TO_DERIVED90',
 restored_git_objects=inventory,parts=rows,all_binary_bytes=sum(x['binary']['bytes']for x in rows),original_members=len(original),derived_members=len(values),
 install_spec=pin(values['metadata/INSTALL_SPEC.json']),retry_derivation=pin(ns['enc'](retry)),complete_preflight=pin(ns['enc'](review)),source=pin(source[0][1]),
 fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),source_stage_files=review['source_stage_files'],AST=len(review['AST']),
 current_local_restoration=True,remote_inputs_modified=False,source_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
put(ROOT/'COMPLETE_INPUT_RESTORATION.json',enc(result))
print(json.dumps(dict(status=result['status'],original_members=len(original),derived_members=len(values),binary_bytes=result['all_binary_bytes'],source=result['source'])))
