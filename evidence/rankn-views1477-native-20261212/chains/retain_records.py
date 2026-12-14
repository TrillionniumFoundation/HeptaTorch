from pathlib import Path
import hashlib,json,tarfile,gzip,io
root=Path('/tmp/heptatorch-d6378243294f/views-chain-local-v2')
output=Path('/tmp/heptatorch-d6378243294f/views-chain-package-v1')
output.mkdir(exist_ok=False)
files={}
for p in sorted(root.rglob('*')):
    if p.is_file() and 'cold' not in p.relative_to(root).parts:
        files['execution/'+p.relative_to(root).as_posix()]=p
durable=Path('/workspace/scratch/d6378243294f/recovery')
files['reference-original.tar.gz']=durable/'archives/views-chain-oracle-v1-records.tar.gz'
history=['chain-v2-launch.json','chain-v2-reconcile.json','chain-v2-last-status.json',
         'chain-v2-recovery-launch.json','chain-v2-recovery-absence-readonly.json',
         'chain-native-v1-outer-page1.json','chain-v1-smoke-replay-stderr.json',
         'public-node-complete-readonly-original-output.json']
for name in history:
    files['history/'+name]=durable/'qa-reviews'/name
files['history/views-chain-native-source-v1.tar.gz']=durable/'archives/views-chain-native-source-v1.tar.gz'
rows=[]
archive=output/'records.tar.gz'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
with archive.open('xb') as stream:
    with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,compresslevel=6,filename='') as z:
        with tarfile.open(fileobj=z,mode='w|') as t:
            for name,p in sorted(files.items()):
                before=p.stat();raw=p.read_bytes();after=p.stat()
                assert before.st_size==after.st_size==len(raw) and before.st_mtime_ns==after.st_mtime_ns and not p.is_symlink()
                row=dict(path=name,bytes=len(raw),sha256=sha(raw),mode=before.st_mode&0o777)
                rows.append(row);item=tarfile.TarInfo(name);item.size=len(raw);item.mode=row['mode']
                t.addfile(item,io.BytesIO(raw))
raw=archive.read_bytes();parts=[]
for at in range(0,len(raw),8*1024*1024-128):
    block=raw[at:at+8*1024*1024-128];name='records.tar.gz.part-%03d'%len(parts)
    (output/name).write_bytes(block)
    parts.append(dict(name=name,offset=at,bytes=len(block),sha256=sha(block)))
manifest=dict(schema='heptatorch.rankn-view-chain-retained-records.v1',files=rows,
              files_count=len(rows),total_file_bytes=sum(r['bytes'] for r in rows))
plain=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
compressed=gzip.compress(plain,mtime=0)
(output/'manifest.json.gz').write_bytes(compressed)
index=dict(schema='heptatorch.rankn-view-chain-archive.v1',archive_sha256=sha(raw),archive_bytes=len(raw),parts=parts,
           manifest_sha256=sha(plain),manifest_gzip_sha256=sha(compressed),files_count=len(rows),total_file_bytes=manifest['total_file_bytes'],
           shared_cold_archive_sha256='572bce1242ddccdd7e4e7942a16d5a507ee0912d655880755560359c38187b23',
           cold_build_report_sha256='8b8bf9f95f31e80ce5d04c9a005c97d1cdacc7e119d3f1ed877f6f10564e0fac',
           actual_reference_archive_sha256='1c5d81cf78b35f43b60708f6107eefac1bacf86eaccee0cd4e5aa8a915772541',
           native_report_sha256=sha((root/'full-native/report.json').read_bytes()),
           pure_report_sha256=sha((root/'full-replay.json').read_bytes()),full_pytorch_rewrite_complete=False)
(output/'archive.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')
print(json.dumps(index))
