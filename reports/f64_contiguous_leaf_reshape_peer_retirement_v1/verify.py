import argparse,base64,hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path
N=Path(__file__).resolve().parent
def h(b):return hashlib.sha256(b).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--output',type=Path);args=a.parse_args()
c=json.loads((N/'container.json').read_text());chunks=[]
for r in c['parts']:
 p=Path(r['path']);assert not p.is_absolute() and '..' not in p.parts
 e=(N/p).read_bytes();assert len(e)==r['encoded_bytes'] and h(e)==r['encoded_sha256']
 b=base64.b64decode(e[:-1],validate=True);assert base64.b64encode(b)+b'\n'==e and len(b)==r['bytes'] and h(b)==r['sha256'];chunks.append(b)
blob=b''.join(chunks);assert len(blob)==c['compressed_bytes'] and h(blob)==c['compressed_sha256']
d=zlib.decompressobj(31);raw=d.decompress(blob)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
assert len(raw)==c['tar_bytes'] and h(raw)==c['tar_sha256']
ib=(N/'index.json').read_bytes();assert len(ib)==c['index_bytes'] and h(ib)==c['index_sha256'];index=json.loads(ib)
assert index['members']==c['members']==18 and len(index['files'])==18
originals={}
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
 ms=t.getmembers();assert len(ms)==19 and all(x.isfile() for x in ms) and len({x.name for x in ms})==19
 assert t.extractfile('index.json').read()==ib
 for r in index['files']:
  p=Path(r['path']);assert not p.is_absolute() and '..' not in p.parts and r['path'] not in originals
  m=t.getmember('originals/'+r['path']);b=t.extractfile(m).read()
  assert len(b)==r['bytes'] and h(b)==r['sha256'] and m.mode==r['mode'];originals[r['path']]=b
assert sum(len(x) for x in originals.values())==index['logical_bytes']==c['logical_bytes']
ad=json.loads(originals['admission.json']);result=json.loads(originals['result.json'])
assert (N/'result.json').read_bytes()==originals['result.json']
assert len(ad['targets'])==1205 and sum(x['bytes'] for x in ad['targets'])==188273116
assert ad['status']=='PASS_BEFORE_RETIREMENT' and not ad['process_observation']['observed_holders']
assert result['status']=='PASS_ONLY_PUBLISHED_UPSTREAM_DUPLICATE_RETIRED' and result['deleted_files']==1205 and result['deleted_logical_bytes']==188273116
assert not result['native_executed'] and not result['source33_qualified'] and not result['original35_qualified']
journal=[json.loads(x) for x in originals['retirement-journal.jsonl'].splitlines()]
assert len(journal)==2410
for n,target in enumerate(ad['targets']):
 b,e=journal[2*n:2*n+2]
 assert b['event']=='verified_before_unlink' and b['file']==target
 assert e==dict(event='unlinked_and_absence_observed',path=target['path'],bytes=target['bytes'],sha256=target['sha256'])
post=json.loads(originals['preserved-after.json'])
assert {r['group'] for r in post}=={'extras_preserved','retained_independent_originals','public_files','complete_backups'}
for r in post:assert r['files']==ad[r['group']]
assert len(ad['extras_preserved'])==1 and len(ad['retained_independent_originals'])==1084 and len(ad['public_files'])==630 and len(ad['complete_backups'])==2
for phase in ['admit','retire']:
 terminal=json.loads(originals[phase+'-process/terminal.json'])
 assert terminal['exit_code']==0 and not terminal['timed_out'] and terminal['natural_eof'] and terminal['all_inputs_unchanged']
 for stream in ['stdout','stderr']:
  b=originals[phase+'-process/'+stream+'.bin'];assert len(b)==terminal[stream]['bytes'] and h(b)==terminal[stream]['sha256']
 assert not originals[phase+'-process/stderr.bin']
assert json.loads(originals['retire-process/stdout.bin'])==result
for name in ['retire.py','controller.py']:assert (N/'source'/name).read_bytes()==originals[name]
u=json.loads(originals['upstream-cd13-manifest-sdk.json'])['structuredContent'];v=json.loads(originals['upstream-main-manifest-sdk.json'])['structuredContent']
assert u['content']==v['content'] and u['sha']==v['sha']=='1ab2aee3717b80f9c5e2bd7829ef33e5b0016e81'
assert h(u['content'].encode())=='2a3532574571d6dc37f1656970df59218a2f27d87a8b3816794c3a2b42edf51b'
if args.output:
 args.output.mkdir(parents=True,exist_ok=False)
 for r in index['files']:
  p=args.output/r['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(originals[r['path']]);p.chmod(r['mode'])
  assert p.read_bytes()==originals[r['path']] and stat.S_IMODE(p.stat().st_mode)==r['mode']
print(json.dumps(dict(status='PASS_COMPLETE_RECEIPTS_AND_EXACT_RETIREMENT_JOURNAL',members=18,original_bytes=c['logical_bytes'],retired_files=1205,retired_logical_bytes=188273116,retained_independent_originals=1084,public_files=630,complete_xz_containers=2,native_executed=False,retirement_reexecuted=False,source33_qualified=False,original35_qualified=False)))
