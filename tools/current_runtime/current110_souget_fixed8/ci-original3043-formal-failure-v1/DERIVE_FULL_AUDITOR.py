"""Derive the original full-byte auditor for this exact observed formal run."""
from pathlib import Path
import hashlib,json,ast
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    p=Path('/workspace/heptatorch-v11-failure-audit-v1/AUDIT_COMPLETE_V11.py');before=p.read_bytes();value=before.decode();steps=[]
    def edit(a,b,count=1):
        nonlocal value
        assert value.count(a)==count,(a,value.count(a))
        for _ in range(count):
            old=value;at=old.index(a);value=old[:at]+b+old[at+len(a):];assert value[:at]+a+value[at+len(b):]==old
            steps.append(dict(offset=at,before=pin(old.encode()),after=pin(value.encode()),old_utf8=a,new_utf8=b))
    edit("/dev/shm/heptatorch-v11-failure-52920443069/complete.zip","/dev/shm/heptatorch-souget-formal-failure-52931074957/complete.zip")
    edit("/tmp/heptatorch-v11-failure-audit-v1","/dev/shm/heptatorch-souget-formal-failure-audit-v1")
    edit("EXPECTED={'bytes':184901988,'sha256':'4ce7bb3a4f130070750bf288b53036455c5b28491d53c3945970268687feb3a6'}","EXPECTED={'bytes':150175380,'sha256':'05b9edf8a44bb70f700be7d747a486ecfcb00130085a3815779da4d3c80f90c3'}")
    edit("len(members)==11627","len(members)==9031");edit("all11627 unique archive names","all9031 unique archive names")
    edit("                    or '/batches/0002/'in m.filename and '/owners/'not in m.filename)","                    or '/batches/'in m.filename and m.filename.endswith(('/requests.frames.bin','/responses.frames.bin','/frames.jsonl'))\n                    or '/owners/census-'in m.filename and m.filename.endswith('.json')\n                    or m.filename=='native/result/cold/heptatorch')")
    edit("sum(r['bytes']for r in census)==992654925","sum(r['bytes']for r in census)==789195158");edit("entire992,654,925 decompressed original bytes","entire789,195,158 decompressed original bytes")
    edit("len(progress)==2 and [j['matched']for j in progress]==[128,256]","len(progress)==1 and [j['matched']for j in progress]==[128]")
    edit("all original completed256 progress","all original completed128 progress")
    edit('for batch in range(2):','for batch in range(1):')
    edit("'heptatorch.v11.full-failed-run-audit.v1'","'heptatorch.souget-formal.full-failed-run-audit.v1'")
    edit("'run_id':52920443069,'job_id':163838980367,'artifact_id':18314946423,'head':'39bc72673a2d067a3f1fd392942afb94046ee6e1'","'run_id':52931074957,'job_id':163873770084,'artifact_id':18319501950,'head':'6ae9b172cc773d1ff976ec318d8083fd249adb15'")
    edit("'per_frame_timing_or_child_cpu_in_original_archive':False,", "'all_wire_events_and_all_original_Owner_censuses_retained':True,\n             'actual_CI_native':{k:byname['native/result/cold/heptatorch'][k]for k in('bytes','sha256')},\n             'matches_previously_tested_local_so_uget_native':{k:byname['native/result/cold/heptatorch'][k]for k in('bytes','sha256')}==dict(bytes=16773120,sha256='468042756c234a541476062fc3240a458b546f17b412099fd20e9cf200b3d7d2'),\n             'per_frame_timing_or_child_cpu_in_original_archive':False,")
    after=value.encode();ast.parse(after);compile(after,'AUDIT_COMPLETE_SOUGET.py','exec');reverse=after
    for x in reversed(steps):
        a,b=x['old_utf8'].encode(),x['new_utf8'].encode();at=x['offset'];assert pin(reverse)==x['after']and reverse[at:at+len(b)]==b;reverse=reverse[:at]+a+reverse[at+len(b):];assert pin(reverse)==x['before']
    assert reverse==before
    with(ROOT/'AUDIT_COMPLETE_SOUGET.py').open('xb')as f:f.write(after)
    doc=dict(schema='heptatorch.souget-formal.complete-auditor-derivation.v1',before=dict(path=str(p),**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=steps,whole_original_restored=True)
    with(ROOT/'COMPLETE_AUDITOR_DERIVATION.json').open('xb')as f:f.write(enc(doc))
    print(json.dumps({'auditor':pin(after),'whole_inverse':pin(enc(doc))},sort_keys=True))
if __name__=='__main__':main()
