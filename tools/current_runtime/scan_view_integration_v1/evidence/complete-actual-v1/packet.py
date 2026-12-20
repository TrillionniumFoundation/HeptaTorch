"""Prepare immutable Git transfer without updating any reference."""
from pathlib import Path
import base64,hashlib,json,os
ROOT=Path('/workspace/scratch/d5c0a953b5f8')
W=ROOT/'HeptaTorch-root-recovery-v1';S=W/'public-lifecycle-build-v1'
SOURCE=S/'complete-evidence-v1';OUT=S/'evidence-publication-v1'
PREFIX='tools/current_runtime/scan_view_integration_v1/evidence/complete-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return b
def main():
 report=json.loads((SOURCE/'readback-report.json').read_bytes())
 assert report['status']=='PASS'and report['complete_member_decode_readback']
 raw=(SOURCE/'complete-originals.tar.xz').read_bytes();assert pin(raw)==report['archive']
 assert not OUT.exists();OUT.mkdir();package=OUT/'package'/PREFIX;package.mkdir(parents=True)
 parts=[];size=180000
 for i,offset in enumerate(range(0,len(raw),size)):
  decoded=raw[offset:offset+size];encoded=base64.b64encode(decoded)
  name='parts/'+str(i).zfill(5)+'.b64';write(package/name,encoded)
  parts.append(dict(path=name,decoded=pin(decoded),encoded=pin(encoded),offset=offset))
 write(package/'transfer-index.json',dict(schema='heptatorch.complete-custody-git-transfer.v1',archive=report['archive'],index=report['index'],parts=parts,member_count=report['member_count'],original_bytes=report['original_bytes'],content_deduplication_only=True,native_replayed=False,historical_missing_originals_restored=False))
 for name in('custody-index.json','readback-report.json'):write(package/name,(SOURCE/name).read_bytes())
 for name,src in [('restore.py','compatibility776_restore_complete_lifecycle_v1.py'),('capture.py','compatibility776_complete_lifecycle_evidence_v1.py'),('packet.py',Path(__file__).name)]:write(package/name,(ROOT/src).read_bytes())
 public=Path('/run/heptatorch-public-lifecycle-v1/actual')
 extra={'public-report.json':public/'report.json','public-paired-readback.json':public/'paired-readback.json','public-source-report.json':public/'source/source-report.json','public-first-report.json':public/'native-first/report.json','public-second-report.json':public/'native-second/report.json','original22-report.json':ROOT/'compatibility776_lifecycle_revalidation_v1/native61ee-original22-v1/actual/report.json','f64-controls4-reconstructed-report.json':ROOT/'compatibility776_lifecycle_revalidation_v1/native61ee-f64controls4-v3/actual/report.json'}
 for name,path in extra.items():write(package/name,path.read_bytes())
 finish(report,package,parts)

def finish(report,package,parts):
 text='''# Complete public build and diagnostic lifecycle originals

The content archive preserves every public Make output, the separate diagnostic
source/build, the unchanged original 22 lifecycle cases, all four reconstructed
F64 controls, and all their executed sources and raw frames. Its index preserves
each member's original mode, source path, physical metadata, length and SHA-256.
Only identical byte contents are deduplicated. Execution observations stay separate.

Run `python3 -I -S -B restore.py --output /absolute/new/output` to restore all
members. The destination needs original_bytes plus distinct contents in free
space while restoration runs. Every decoded member and mode is checked.
Restoration does not reproduce original filesystem identities.

The public build completed two cold builds, 64 tools, 34 identical products and
two complete reconstructed link requests. Its qualification covers the build.
The 22+4 numerical executions used the separate frozen diagnostic physical image
with the same 61ee hash; their qualification is not transferred to the public
physical image. Four controls have an explicit new reconstructed source identity.
Earlier historical missing originals remain missing. The first capture's gzip
container remains local; this packet preserves all of its original members in
an independently checked xz content archive.
'''
 write(package/'README.md',text.encode());rows=[]
 for p in sorted((OUT/'package').rglob('*')):
  if p.is_file():
   b=p.read_bytes();b.decode('utf-8');rows.append(dict(path=p.relative_to(OUT/'package').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 manifest=dict(schema='heptatorch.complete-actual-publication.v1',members=[{k:r[k]for k in('path','bytes','sha256','git_blob','mode')}for r in rows],member_count=len(rows),refs_updated=False)
 b=write(package/'publication-manifest.json',manifest);p=package/'publication-manifest.json'
 rows.append(dict(path=p.relative_to(OUT/'package').as_posix(),source=str(p),mode='100644',git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 write(OUT/'prepared-rows.json',rows)
 print(json.dumps(dict(status='PASS_COMPLETE_GIT_TRANSFER_PREPARATION',files=len(rows),bytes=sum(r['bytes']for r in rows),parts=len(parts),archive=report['archive'],manifest=pin(b),package=str(package)),sort_keys=True))

if __name__=='__main__':main()
