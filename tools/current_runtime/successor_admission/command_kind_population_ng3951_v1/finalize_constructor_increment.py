"""Finalize reviewable publication after a whole-member independent reader."""
import hashlib,json,shutil,stat
from pathlib import Path
Q=Path(__file__).resolve().parent;B=Path('/run/heptatorch-ng3951-command-domain-v1');N='tools/current_runtime/successor_admission/command_kind_population_ng3951_v1';R=B/'constructor-publication-v1/repository'/N;V=B/'constructor-independent-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 report=json.loads((V/'report.json').read_bytes());assert report['status']=='PASS_COMPLETE_RESTORE_AND_INDEPENDENT_SOURCE_PROOFS'and report['execution']['exit_code']==0 and report['execution']['stderr_bytes']==0
 destination=R/'independent';destination.mkdir(exist_ok=False)
 for name in ['report.json','independent-execution.json','independent.stdout','independent.stderr']:shutil.copyfile(V/name,destination/name)
 shutil.copyfile(V/'independent-run/report.json',destination/'complete-run-report.json')
 aliases=[]
 for row in report['compared_complete_proof_objects']:
  raw=(V/'independent-run'/row['file']).read_bytes();original=(V/'restored/actual'/row['file']).read_bytes();assert raw==original and len(raw)==row['bytes']and sha(raw)==row['sha256']
  aliases.append(dict(independent_path='independent-run/'+row['file'],exact_archive_member='actual/'+row['file'],bytes=len(raw),sha256=sha(raw),whole_byte_equality_executed=True))
 dump(destination/'complete-proof-byte-aliases.json',dict(schema='heptatorch.lossless-identical-proof-object-reuse.v1',reason='Every independent proof is fully available as the exact same whole-byte archive member; the independent execution, stdout, stderr and complete run report are separately preserved.',files=aliases))
 shutil.copyfile(Q/'finalize_constructor_increment.py',R/'finalize_constructor_increment.py')
 rows=[]
 for p in sorted(R.rglob('*')):
  if not p.is_file()or p.name=='publication-manifest.json':continue
  raw=p.read_bytes();rows.append(dict(path=str(p.relative_to(R)),bytes=len(raw),sha256=sha(raw),git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),mode=stat.S_IMODE(p.stat().st_mode)))
 index=json.loads((R/'complete-source-evidence-index.json').read_bytes());manifest=dict(schema='heptatorch.unreferenced-publication-packet.v1',namespace=N,files=rows,file_count=len(rows),bytes=sum(x['bytes']for x in rows),complete_archive=dict(bytes=index['archive_bytes'],sha256=index['archive_sha256'],raw_tar_bytes=index['raw_tar_bytes'],raw_tar_sha256=index['raw_tar_sha256'],members=len(index['members']),member_bytes=sum(x['bytes']for x in index['members'])),status='PASS_CONDITIONAL_CONSTRUCTOR_LINKAGE_AND_ORIGINAL_REQUEST_INCREMENT',independent_reader='PASS_COMPLETE_RESTORE_AND_INDEPENDENT_SOURCE_PROOFS',full_source33_admission='HOLD',native_executed=False,original_assertions_changed=False,main_ref_updated=False)
 dump(R/'publication-manifest.json',manifest);dump(Q/'constructor-publication-manifest-v1.json',manifest)
 print(json.dumps(dict(namespace=N,files=len(rows)+1,manifest_bytes=(R/'publication-manifest.json').stat().st_size,manifest_sha256=sha((R/'publication-manifest.json').read_bytes()),archive_bytes=index['archive_bytes'],archive_sha256=index['archive_sha256'])));return 0
if __name__=='__main__':raise SystemExit(main())
