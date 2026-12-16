import base64,concurrent.futures,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-root-vml2475-git-readback-v1')
ROOT.mkdir(exist_ok=False)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blobsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
gh=shutil.which('gh');assert gh
def get(sha):
 p=subprocess.run([gh,'api','repos/TrillionniumFoundation/HeptaTorch/git/blobs/'+sha],capture_output=True,timeout=120)
 assert p.returncode==0,(p.returncode,p.stderr.decode(errors='replace')[:1500])
 v=json.loads(p.stdout);assert v['sha']==sha and v['encoding']=='base64'
 b=base64.b64decode(v['content']);assert len(b)==v['size'] and blobsha(b)==sha
 return b
raw=get('6b496222c113d2e57a26d6beb8b6feaf85b0fcbf');(ROOT/'publication-map.json').write_bytes(raw);m=json.loads(raw)
assert m['complete_original_reports']==20 and len(m['files'])==40
def one(row):
 b=get(row['blob_sha']);assert ident(b)=={k:row[k] for k in ('bytes','sha256')}
 name=Path(row['path']).name;assert name not in ('publication-map.json','root-readback.json')
 path=ROOT/name
 with path.open('xb') as f:f.write(b)
 return dict(path=row['path'],desktop_path=str(path),blob_sha=row['blob_sha'],**ident(b),whole_Git_readback_equal=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(one,m['files']))
assert len({r['desktop_path'] for r in rows})==40
p=subprocess.run(['/usr/bin/python3','-I','-S','-B',str(ROOT/'restore.py'),'--output',str(ROOT/'restored')],capture_output=True,timeout=600)
(ROOT/'restore-stdout.bin').write_bytes(p.stdout);(ROOT/'restore-stderr.bin').write_bytes(p.stderr)
assert p.returncode==0,(p.returncode,p.stderr.decode(errors='replace')[:2000])
result=json.loads((ROOT/'restored/restoration.json').read_bytes())
assert result['status']=='PASS_COMPLETE_20_REPORT_AND_47_PRODUCER_RESTORATION' and result['reports']==20 and result['original_report_bytes']==686812736 and result['producer_files']==47
receipt=dict(status='PASS_ROOT_COMPLETE_GIT_READBACK_AND_ORIGINAL_RESTORATION',files=rows,source_map=ident(raw),restoration=result,native_executed=False,Torch_executed=False,raw_native_directories_included=False)
out=(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode();(ROOT/'root-readback.json').write_bytes(out)
print(json.dumps(dict(status=receipt['status'],files=40,reports=20,original_report_bytes=686812736,producer_files=47,root_readback=dict(path=str(ROOT/'root-readback.json'),**ident(out))),sort_keys=True),flush=True)
