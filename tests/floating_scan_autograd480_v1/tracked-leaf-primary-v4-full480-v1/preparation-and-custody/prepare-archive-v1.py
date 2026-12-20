"""Preserve every actual full480/pure25 record; never execute either producer."""
from pathlib import Path
import base64,hashlib,json
ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-scan3924-audit-tail480-desktop-layout-actual-v1/archive-prepared-v1/archive.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(p):return dict(path=str(p),**pin(p.read_bytes()))
def main():
 out=ROOT/'archive-prepared-v1';out.mkdir(exist_ok=False)
 old=BASIS.read_bytes();text=old.decode();changes=[]
 edits=[
  ("need(outer['status']==native['status']==pure['status']=='FAIL','preserve original failures')","need(outer['status']==native['status']==pure['status']=='PASS','preserve actual complete full480 and pure25 PASS')"),
  ("len(comparison['failures'])==8","len(comparison['failures'])==0"),
  ("all complete exact fields and8 actual audit failures","all complete exact fields and no actual audit failures"),
  ("'unchanged-original-controller'","'whole-executed-controller'"),
  ("schema='scan3924-desktop-audit-tail480-complete-records-v1',scope='DESKTOP_CURRENT_PAIRED_IMAGE'","schema='scan3924-tracked-leaf-primary480-complete-records-v4',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'"),
  ("numeric_status='FAIL',difference_fields=0,missing_snapshots=0,observation_failures=8","numeric_status='PASS',difference_fields=0,missing_snapshots=0,observation_failures=0"),
  ("schema='scan3924-desktop-audit-tail480-transport-v1'","schema='scan3924-tracked-leaf-primary480-transport-v4'"),
  ("schema='scan3924-desktop-audit-tail480-record-archive-v1',scope='DESKTOP_CURRENT_PAIRED_IMAGE',status='PASS_RECORD_ARCHIVE',native_status='FAIL'","schema='scan3924-tracked-leaf-primary480-record-archive-v4',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',status='PASS_RECORD_ARCHIVE',native_status='PASS'")]
 for before,after in edits:
  assert text.count(before)==1,(before,text.count(before));text=text.replace(before,after,1);changes.append(dict(before=before,after=after))
 derived=text.encode()
 for change in reversed(changes):
  assert text.count(change['after'])==1;text=text.replace(change['after'],change['before'],1)
 assert text.encode()==old
 (out/'basis-archive.py').write_bytes(old);(out/'archive.py').write_bytes(derived)
 (out/'archive-inverse.json').write_bytes(enc(dict(schema='scan3924.tracked-leaf.complete-record-archive-inverse.v4',basis=pin(old),derived=pin(derived),edits=changes,original_complete_read_census_crc_and_every_member_verification_preserved=True)))
 binding=json.loads((ROOT/'controller/binding.json').read_bytes())
 original=ROOT/'native-actual-v1';pure=ROOT/'pure-actual-v1/report.json'
 native_receipt=ROOT/'native-process-v1/terminal.json';pure_receipt=ROOT/'pure-process-v1/terminal.json'
 for receipt in(native_receipt,pure_receipt):
  r=json.loads(receipt.read_bytes());assert r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and r['stderr_bytes']==0 and not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup']
 supplement={}
 for f in [ROOT/'prepare.py',ROOT/'source-check-template.py',ROOT/'run-phases-v1.py',ROOT/'preparation.json',ROOT/'pure-request-v1.json',ROOT/'actual-phase-receipts-v1.json',ROOT/'primary-session-terminal.json',Path(__file__),out/'basis-archive.py',out/'archive.py',out/'archive-inverse.json']:
  b=f.read_bytes();supplement[f.name]=dict(base64=base64.b64encode(b).decode(),**pin(b))
 spec=dict(output=str(ROOT/'complete-record-archive-v1'),native_outer=row(original/'report.json'),native_report=row(original/'native/report.json'),pure=row(pure),
  reference=dict(path=binding['reference'],**binding['reference_pin']),image=row(Path(binding['current_pair_root'])/'native-first/heptatorch'),runner=row(ROOT/'controller/run.py'),
  native_job=dict(scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',session_id=50062,phase='native-process-v1',terminal=row(native_receipt)),pure_job=dict(scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',session_id=50062,phase='pure-process-v1',terminal=row(pure_receipt)),
  observer_root=str(ROOT/'observer'),pure_root=str(ROOT/'pure'),extra_roots={name:str(ROOT/path)for name,path in [('closed-controller','controller'),('native-process','native-process-v1'),('pure-process','pure-process-v1')]},supplemental=supplement)
 (out/'archive-request.json').write_bytes(enc(spec));print(json.dumps(dict(status='PASS_RECORD_REQUEST_ONLY',archive_source=pin(derived),request=pin(enc(spec))),sort_keys=True))
if __name__=='__main__':main()
