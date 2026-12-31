"""Restore both complete published model stages without executing either model."""
from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,tarfile,zlib
ROOT=Path('/tmp/heptatorch-root-git-recovery-v1')
OUT=Path('/dev/shm/heptatorch-root-compact-model-inputs-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete restored bytes')
need(not OUT.exists(),'fresh restore');OUT.mkdir()
expectations=json.loads((ROOT/'COMPLETE_TRANSPORT_EXPECTATIONS.json').read_bytes())
need(len(expectations)==16,'all16 published transport components')
for row in expectations:
 b=Path(row['path']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['sha'],'complete frozen transport identity')
fixed={
 'zero-model':{'envelope':{'bytes':2761,'sha256':'f70495f5af0621c3563ff8d468f56c141c36cde23625ad6cd2384fe42d66f21e'},'proof_gzip':{'bytes':2061767,'sha256':'3e9d8b14d1556b93e039d076cc52d486959d651014098c26dab8248089e72058'},'proof':{'bytes':5168344,'sha256':'20314f37888624b0f9a58480309de53f6cdb29a21bfab9536faf3ff22d076bc3'}},
 'prior-model':{'envelope':{'bytes':2765,'sha256':'90431cc5af831ad0dd94f0d3e4081f161e3dc6da65a6f1f97d8e4707c3fc8b6b'},'proof_gzip':{'bytes':1946590,'sha256':'77d449878b7d4b1d88db96fa47d8128712004feb1a420a2d2f277f4971075694'},'proof':{'bytes':4499345,'sha256':'1adfa8d2bc42092713212ddfedac09621bf564a0454ae922f0a6e7d6eb101e87'}}}
def inflate(b):
 d=zlib.decompressobj(31);raw=d.decompress(b)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single gzip CRC and EOF');return raw
observed=[]
for label,pins in fixed.items():
 b=(ROOT/label/'COMPLETE_STAGE.envelope.json').read_bytes();need(pin(b)==pins['envelope'],'whole exact published envelope')
 env=json.loads(b);parts=[];offset=0
 for i,row in enumerate(env['parts']):
  name=PurePosixPath(row['name']);need(not name.is_absolute()and '..'not in name.parts and name.parts[-2]=='parts','ordinary original part path')
  b=(ROOT/label/'parts'/name.name).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole frozen part')
  part=json.loads(b);payload=base64.b64decode(part['data_base64'],validate=True);need(part['index']==i and part['offset']==offset and pin(payload)==part['raw'],'complete ordered raw part')
  parts.append(payload);offset+=len(payload)
 packed=b''.join(parts);need(pin(packed)==env['compressed'],'whole captured gzip')
 raw=inflate(packed);need(pin(raw)==env['decoded_tar'],'whole decoded tar')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  members=t.getmembers();need(len({m.name for m in members})==len(members)and all(m.isfile()and not m.sparse for m in members),'ordinary unique members')
  mb=t.extractfile('MANIFEST.json').read();need(pin(mb)==env['complete_manifest']and mb==(ROOT/label/'MANIFEST.json').read_bytes(),'whole original manifest')
  manifest=json.loads(mb);need(len(manifest['files'])==env['logical_files']==manifest['files_count']==2,'both complete original outputs')
  need({m.name for m in members}=={'MANIFEST.json',*(r['member']for r in manifest['files'])},'closed tar')
  for row in manifest['files']:
   name=PurePosixPath(row['logical']);need(not name.is_absolute()and '..'not in name.parts,'ordinary logical path')
   b=t.extractfile(row['member']).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole original output');put(OUT/label/name,b)
 packed=(OUT/label/'COMPLETE_PROOF.json.gz').read_bytes();need(pin(packed)==pins['proof_gzip'],'exact entire original model proof gzip')
 proof=inflate(packed);need(pin(proof)==pins['proof'],'exact entire original model proof');put(OUT/label/'COMPLETE_PROOF.json',proof)
 observed.append(dict(label=label,compressed=env['compressed'],decoded_tar=env['decoded_tar'],proof=pins['proof'],logical_files=env['logical_files']))
for row in expectations:
 b=Path(row['path']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['sha'],'every original transport byte unchanged')
result=dict(schema='heptatorch.compact-zero.complete-published-model-recovery.v1',status='PASS_COMPLETE_TWO_PUBLISHED_MODEL_STAGES_RECOVERED',models_executed=False,stages=observed,complete_original_transport=expectations)
put(OUT/'RECOVERY_REPORT.json',enc(result))
print(json.dumps(dict(status=result['status'],report=pin(enc(result)),stages=observed),sort_keys=True))
