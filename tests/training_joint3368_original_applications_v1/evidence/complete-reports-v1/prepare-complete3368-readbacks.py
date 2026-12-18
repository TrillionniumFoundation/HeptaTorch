import hashlib,json
from pathlib import Path
R=Path('/tmp/heptatorch-root-empty48-primary-v1/recovery')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(name,v):(R/name).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
tasks=[('applications','applications3271-full-readback-request.json',[
 ('/tmp/HeptaTorch-training-rankn3271-','/tmp/HeptaTorch-training-joint3368-'),
 ("dict(bytes=10787059,sha256='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55')","dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c')"),
 ("dict(bytes=12210176,sha256='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571')","dict(bytes=12451840,sha256='8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee')"),
 ('TRAINING_RANKN3271','TRAINING_JOINT3368'),
 ('heptatorch.training3271.','heptatorch.training3368.')]),
 ('empty48','empty3271-complete-readback-request.json',[
 ('/tmp/HeptaTorch-training-rankn3271-empty48-native-v1','/tmp/HeptaTorch-training-joint3368-empty48-native-v1'),
 ('/tmp/HeptaTorch-training-rankn3271-empty48-pure-v2','/tmp/HeptaTorch-training-joint3368-empty48-pure-v1'),
 ('/tmp/HeptaTorch-training-rankn3271-empty48-complete-readback-v1','/tmp/HeptaTorch-training-joint3368-empty48-complete-readback-v1'),
 ("dict(bytes=1174273,sha256='e36267821e0490cf205519412dc024de1ba2d689d33fe2fabe8eff231a3bd24f')","dict(bytes=749246,sha256='8904a20a1d738283d2d0a0ac617518f2b95ffa694e62e5d44ba16d29656b626b')"),
 ("dict(bytes=1174290,sha256='13766efa53796102115958017d1b18b04e7b92c18257450e754664b5b5a3b5c9')","dict(bytes=749263,sha256='6106d5e29096dce0ae9a8dd0c4ed54b2fcc9f3f6acd1266b3c4cc96ba34839c4')"),
 ('heptatorch.empty3271.complete-raw-archive.v1','heptatorch.empty3368.complete-raw-archive.v1')])]
for kind,name,changes in tasks:
 old=json.loads((R/name).read_bytes());raw=old['args'][-1];text=raw;edits=[]
 for before,after in changes:
  n=text.count(before);assert n>0 and after not in text;edits.append(dict(before=before,after=after,count=n));text=text.replace(before,after)
 inverse=text
 for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==raw
 q=dict(old);q['args']=[*old['args'][:-1],text];q['idempotency_key']='heptatorch-training-joint3368-'+kind+'-complete-readback-v1-'+hashlib.sha256(text.encode()).hexdigest()[:18]
 assert {k:v for k,v in old.items() if k not in ('args','idempotency_key')}=={k:v for k,v in q.items() if k not in ('args','idempotency_key')}
 dump(kind+'3368-complete-readback-request.json',q);dump(kind+'3368-complete-readback-inverse.json',dict(original=pin(raw.encode()),derived=pin(text.encode()),edits=edits,whole_original_archive_producer_inverse=True,all_original_file_result_process_reference_and_resource_predicates_preserved=True,native_executed=False,Torch_executed=False))
 print(json.dumps(dict(kind=kind,idempotency_key=q['idempotency_key'],edits=len(edits),complete_original_source_inverse=True)))
