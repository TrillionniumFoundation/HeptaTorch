"""Publish complete recovered source and exact SDK receipts without lost originals."""
from pathlib import Path
import base64,hashlib,io,json,lzma,stat,tarfile
ROOT=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/f32_scan_generic_vjp_v1/recovered-lifecycle-source-v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def put(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
def json_bytes(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
    out=ROOT/'publication';out.mkdir(exist_ok=False)
    package=out/'package';package.mkdir()
    archive=out/'complete-source-pair.tar.xz'
    sources=[(Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1/scan-view-integration-v1/prepared-v2/runtime.hepta'),'baseline.runtime.hepta','5d20dc25564dd08ccd9dd12d3e05d5ebc98b8c9bf93abbe16e991fbb483c79c8'),(ROOT/'source-actual-v1/runtime.hepta','candidate.runtime.hepta','bf616172c30ed600ea310ce28f785463b2b0c3f966390f17701edc224b594f33')]
    members=[]
    with lzma.open(archive,'xb',preset=3,check=lzma.CHECK_CRC64) as compressed:
        with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as tar:
            for p,name,sha in sources:
                raw=p.read_bytes();assert pin(raw)['sha256']==sha
                mode=stat.S_IMODE(p.stat().st_mode);row=dict(path=name,source=str(p),mode=mode,**pin(raw));members.append(row)
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0;tar.addfile(info,io.BytesIO(raw))
    expected={m['path']:m for m in members};seen=[]
    with tarfile.open(archive,'r:xz') as tar:
        for info in tar:
            row=expected[info.name];raw=tar.extractfile(info).read();assert pin(raw)=={k:row[k] for k in ['bytes','sha256']} and stat.S_IMODE(info.mode)==row['mode'];seen.append(info.name)
    assert sorted(seen)==sorted(expected)
    for row in members:assert pin(Path(row['source']).read_bytes())=={k:row[k] for k in ['bytes','sha256']}
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file() or out in p.parents or '__pycache__' in p.parts or p==ROOT/'source-actual-v1/runtime.hepta':continue
        put(package/p.relative_to(ROOT),p.read_bytes())
    archive_pin=pin(archive.read_bytes());parts=[]
    with archive.open('rb') as f:
        i=0
        while True:
            raw=f.read(192000)
            if not raw:break
            encoded=base64.b64encode(raw);path=f'complete-source-pair/part-{i:04d}.b64';put(package/path,encoded)
            parts.append(dict(path=path,raw=pin(raw),encoded=pin(encoded),offset=i*192000));i+=1
    put(package/'complete-source-pair/index.json',json_bytes(dict(schema='heptatorch.complete-source-pair.v1',archive=archive_pin,members=members,parts=parts,full_member_byte_mode_readback=True,all_sources_unchanged=True)))
    put(package/'README.md',b'''# Recovered retained-scan source\n\nThis package preserves exact source recovered after the execution environment restarted and cleared /run. It does not restore missing native or model originals and does not transfer historical native qualification.\n\nThe complete original scanad3845_basic (10882 bytes, 7ba9d654...) is preserved alongside the completed-generic-epoch successor (12696 bytes, c949c400...) and the live view-root census successor (19829 bytes, 14d2aa71...). Both full function inverses match the hashes recorded before restart. The view600 source-change file is also byte-identical to its pre-restart file.\n\nThe epoch adaptation admits F32 rank0..4 tracked scan nodes only when their nonzero node168 is no later than the current global epoch and generic workspace/error state is idle and clean. The view-root adaptation preserves zero600 behavior and admits nonzero600 only after a full census verifies exact count, live owner/view flags, requires-grad, dtype, base generation, generation ordering, shared storage/version and nonfuture Saved version. No functions, state writes, allocation, error clearing, fill changes or resource-limit changes are added. The two speculative scangrad helpers remain removed.\n\napply_recovered_delta.py requires an explicit full input SHA and checks original binding/getter identities, all other complete functions unchanged, whole-source inverse, static HIA and the full read-only call closure. A new source-only run applied both changes to the preserved 5d20 baseline with 3736 functions, producing bf616172...; both complete source files are in the verified chunked archive. This source identity is distinct from the lost integrated native candidates.\n\nCached SDK outputs preserve earlier terminal observations, including the finite model receipt. They are receipts, not substitutes for the missing complete frames, physical native state or large model reports. recovery-report.json lists these gaps explicitly. Native compilation and unchanged original22 validation must occur under a new candidate identity.\n\nThe original PyTorch rewrite objective, original35 and old large custody transfers remain open. This commit is an unreferenced source handoff; the parent owns main.\n''')
    files=[]
    for p in sorted(package.rglob('*')):
        if p.is_file():
            raw=p.read_bytes();raw.decode();files.append(dict(path=p.relative_to(package).as_posix(),mode='100644',**pin(raw),git_blob=git_blob(raw)))
    put(package/'publication-manifest.json',json_bytes(dict(schema='heptatorch.recovered-source-publication.v1',prefix=PREFIX,members=files,count=len(files),bytes=sum(r['bytes'] for r in files),native_qualification_transferred=False,missing_historical_originals=True)))
    prepared=[]
    for p in sorted(package.rglob('*')):
        if p.is_file():
            raw=p.read_bytes();prepared.append(dict(source=str(p),path=PREFIX+'/'+p.relative_to(package).as_posix(),mode='100644',**pin(raw),git_blob=git_blob(raw)))
    put(out/'prepared-rows.json',json_bytes(prepared))
    print(json.dumps(dict(files=len(prepared),bytes=sum(r['bytes'] for r in prepared),source_archive=archive_pin,source_parts=len(parts),prepared=str(out/'prepared-rows.json'))))
if __name__=='__main__':main()
