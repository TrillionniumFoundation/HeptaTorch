from pathlib import Path
import base64,hashlib,json,lzma,tarfile,io
R=Path('/run/heptatorch-fixed3924-postreset-v1');B=R/'publication';P=B/'portable-recovery-H'
A=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-fixed3924-basis-restore-v1/H-v2-postreset/complete-portable-proof.tar.xz')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b);p.chmod(0o644)
raw=A.read_bytes();assert pin(raw)==dict(bytes=195308,sha256='20efd3820dbf3dde74e8d64e972acf8666f2bdea5c435dd60716ee8797372eb7')
parts=[]
for i,off in enumerate(range(0,len(raw),49152)):
 b=raw[off:off+49152];payload=enc(dict(schema='heptatorch.fixed3924.complete-H-part.v1',kind='portable-recovery-H',index=i,offset=off,raw=pin(b),data_base64=base64.b64encode(b).decode()));name='parts/part-%04d.json'%i
 save(P/name,payload);parts.append(dict(path=name,encoded=pin(payload)))
save(P/'transport-index.json',enc(dict(schema='heptatorch.fixed3924.complete-H-transport.v1',kind='portable-recovery-H',archive=pin(raw),chunk_bytes=49152,parts=parts)))
with tarfile.open(A,'r:xz')as t:
 for dest,src in [('archive-manifest.json','manifest.json'),('report.json','portable-restoration/report.json'),('decoder-control/request.json','control/request.json'),('decoder-control/terminal.json','control/terminal.json'),('decoder-control/stdout','control/stdout'),('decoder-control/stderr','control/stderr')]:save(P/dest,t.extractfile(src).read())
tool=json.loads((P/'control/process-read.json').read_bytes());read=json.loads(tool['content'][0]['text'])
state=json.loads(json.loads((P/'control/authoritative-terminal.json').read_bytes())['content'][0]['text'])
assert read['job_id']==state['job_id']=='1a2927af845-774e-bc6e' and state['state']=='succeeded' and state['exit_code']==0 and not state['timed_out'] and not state['cancelled'] and not state['automatic_retry']
assert state['output_complete'] and state['output_durable'] and all(state['log_synced'].values()) and not any(state['log_truncated'].values())
for name in ('stdout','stderr'):
 row=read[name];b=bytes.fromhex(row['bytes_hex']);assert row['offset']==0 and row['size']==row['next_offset']==len(b) and row['eof'] and b.decode()==row['text'] and len(b)==state['log_bytes'][name]['stored']==state['log_bytes'][name]['seen']
 save(P/'control'/('driver.'+name),b)
result=json.loads((P/'control/driver.stdout').read_bytes());assert result['status']=='PASS_NEW_PORTABLE_RESTORATION_AND_COMPLETE_SEALED_PROOF' and result['proof']['archive']==pin(raw) and not result['native_or_Torch_executed'] and not result['original_native_363_replayed'] and result['failure']is None
save(P/'sealed-result-from-stdout.json',enc(result))
save(B/'reset-recovery/prepare-sealed-proof.py',Path(__file__).read_bytes())
print(json.dumps(dict(status='PASS_COMPLETE_SEALED_PROOF_TRANSPORT_AND_TERMINAL',archive=pin(raw),parts=len(parts),stdout=pin((P/'control/driver.stdout').read_bytes())),sort_keys=True))
