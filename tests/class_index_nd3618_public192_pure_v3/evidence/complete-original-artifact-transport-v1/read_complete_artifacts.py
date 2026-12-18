import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
root=Path('/tmp/HeptaTorch-class-index-nd3618-public192-pure-H-v3')
names=['report.json','comparison-config.json','source-admission.json','source-process/terminal.json','source-process/runner.json','source-process/runner.stdout','source-process/runner.stderr','pure-process/terminal.json','pure-process/runner.json','pure-process/runner.stdout','pure-process/runner.stderr','observed/report.json','observed/control/resource-report.json','observed/control/terminal.json','observed/control/runner.json','observed/control/runner.stdout','observed/control/runner.stderr','observed/pure/report.json','observed/pure/report.json.gz','observed/pure/summary.json','observed/pure/actual-public-field-comparison.json','observed/pure/replayed-public-field-comparison.json','observed/pure/complete-public-traffic-replay.json','observed/pure/complete-native-admission.json','observed/pure/complete-fixed-reference-admission.json']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
known={'report.json':dict(bytes=1643,sha256='a8acb46dcc887c75fbdcce58af9fea02c3e3e0d824f15bd7cf94de18ce2a407b'),'observed/pure/report.json':dict(bytes=690027,sha256='f1ddfb988032725ed8c1be57f5b698e6607f4d6d52fcf504b52c2e59d3750522'),'observed/pure/report.json.gz':dict(bytes=82599,sha256='a11bebef36ad0b4c343f774fb42bede60c860693b67530ad17ef1b9cc4ab1e54')}
rows=[];total=0
for name in names:
 p=root/name;a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(b)==a.st_size
 if name in known:assert pin(b)==known[name]
 total+=len(b);assert total<=16777216
 rows.append(dict(name=name,mode=stat.S_IMODE(z.st_mode),**pin(b),content_base64=base64.b64encode(b).decode()))
raw=(json.dumps(dict(schema='heptatorch.ND3618.complete-actual-pure-artifacts.v1',source_root=str(root),files=rows,original_job='1a28b298033-774e-6676',original_request_replayed=False,native_executed=False,Torch_executed=False,process_memory_accessed=False),sort_keys=True,indent=2)+'\n').encode()
packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw
for row in rows:assert pin((root/row['name']).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
print(json.dumps(dict(schema='heptatorch.complete-artifact-stdout-transport.v1',payload=pin(raw),gzip=pin(packed),original_files=len(rows),complete_original_bytes=total,data_base64=base64.b64encode(packed).decode()),sort_keys=True),flush=True)
