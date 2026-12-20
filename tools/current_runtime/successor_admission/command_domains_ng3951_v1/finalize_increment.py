"""Freeze readable evidence, complete recheck report and packet inventory."""
from pathlib import Path
import base64,gzip,hashlib,json,shutil
Q=Path(__file__).resolve().parent;B=Path('/run/heptatorch-ng3951-command-domain-v1');NS='tools/current_runtime/successor_admission/command_domains_ng3951_v1';OUT=B/'publication-v1/repository'/NS
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
for name in('reader.json','source-recheck-receipt.json','source-recheck.stdout','source-recheck.stderr'):
 shutil.copyfile(B/'independent-restored-v1'/name,OUT/('independent-'+name))
raw=(B/'independent-restored-v1/independent-source-recheck/report.json').read_bytes();compressed=gzip.compress(raw,mtime=0);encoded=base64.b64encode(compressed)+b'\n'
(OUT/'independent-source-recheck.json.gz.b64').write_bytes(encoded)
dump(OUT/'independent-source-recheck-index.json',dict(raw=dict(bytes=len(raw),sha256=sha(raw)),gzip=dict(bytes=len(compressed),sha256=sha(compressed)),base64=dict(bytes=len(encoded),sha256=sha(encoded))))
shutil.copyfile(Q/'actual-v1-sdk.json',OUT/'actual-v1-sdk.json');shutil.copyfile(Q/'finalize_increment.py',OUT/'finalize_increment.py')
rows=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file():
  b=p.read_bytes();rows.append(dict(path=str(p.relative_to(OUT)),bytes=len(b),sha256=sha(b),git_blob=blob(b),mode='100644'))
manifest=dict(schema='heptatorch.ng3951.command-source-publication.v1',namespace=NS,files=rows,file_count=len(rows),status='INDEPENDENT_SOURCE_INCREMENT_WITH_POPULATION_HOLD',archive_members=111,archive_member_bytes=32277992,archive_sha256='bb10eaf784d7d17b898943ebd77911aabe00764f740032541e6c7062a1ac1ed3',actual_report_sha256='f5e807ab48134d4a3d28e1a73ad249fab5db88508fd8caa23293f792d2539df9',complete_independent_read_and_source_recheck=True,full_source33_admission='HOLD',native_executed=False,original_numeric_assertions_modified=False,original_population_modified=False,main_ref_updated=False)
dump(OUT/'publication-manifest.json',manifest);p=OUT/'publication-manifest.json';b=p.read_bytes();rows.append(dict(path=p.name,bytes=len(b),sha256=sha(b),git_blob=blob(b),mode='100644'))
publication=[]
for row in rows:publication.append(dict(row,path=NS+'/'+row['path'],source=str(OUT/row['path'])))
dump(B/'publication-v1/publish-rows.json',publication);shutil.copyfile(OUT/'publication-manifest.json',Q/'publication-manifest-v1.json')
print(json.dumps(dict(files=len(publication),bytes=sum(x['bytes']for x in publication),manifest_bytes=len(b),manifest_sha256=sha(b),manifest_blob=blob(b)),sort_keys=True))
