"""Read every fixed Git part and both complete original gzip byte streams."""
from pathlib import Path
import base64,gzip,hashlib,json,os,stat,time
ROOT=Path('/tmp/heptatorch-final3485-ordered-source-git-readback-local-c10d-v1')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
index=json.loads((ROOT/'index.json').read_bytes())
assert len(index['reports'])==2 and index['original_bytes']==204944113
rows=[];started=time.monotonic()
for spec in index['reports']:
    target=ROOT/(spec['name']+'.gz')
    gz_hash=hashlib.sha256();part_rows=[];offset=0
    with target.open('xb') as output:
        for i,part in enumerate(spec['parts']):
            encoded=(ROOT/(spec['name']+'.part-%03d.b64'%i)).read_bytes()
            raw=base64.b64decode(encoded.strip(),validate=True)
            assert part['offset']==offset and pin(raw)=={k:part[k] for k in ('bytes','sha256')}
            output.write(raw);gz_hash.update(raw);offset+=len(raw)
            part_rows.append(dict(path=part['path'],offset=part['offset'],**pin(raw),git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
    target.chmod(0o644)
    assert {'bytes':offset,'sha256':gz_hash.hexdigest()}==spec['gzip']
    before=target.stat();h=hashlib.sha256();size=0
    with gzip.open(target,'rb') as source:
        while True:
            block=source.read(1<<20)
            if not block:break
            h.update(block);size+=len(block)
        assert source.read(1)==b''
    after=target.stat()
    identity=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    assert identity(before)==identity(after) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
    assert {'bytes':size,'sha256':h.hexdigest()}==spec['raw']
    rows.append(dict(name=spec['name'],parts=part_rows,gzip=spec['gzip'],raw=spec['raw'],complete_gzip_CRC_and_EOF=True,complete_decoded_bytes_SHA256=True,restored_file_identity=identity(after)))
report=dict(schema='heptatorch.ordered-source.complete-git-roundtrip-readback.v1',status='PASS_BOTH_COMPLETE_ORIGINAL_SOURCE_REPORTS_FROM_IMMUTABLE_GIT',original_commit='ed010dc4c10730fcab477a703aef15131b9d8c1a',reports=rows,complete_original_raw_bytes=sum(x['raw']['bytes'] for x in rows),elapsed_seconds=time.monotonic()-started,source_readers_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,restored_file_identity_not_historical_identity=True)
(ROOT/'readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':report['status'],'reports':2,'raw_bytes':report['complete_original_raw_bytes']},sort_keys=True))
