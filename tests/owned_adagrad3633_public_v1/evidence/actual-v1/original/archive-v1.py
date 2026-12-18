#!/usr/bin/env python3
"""Archive only completed ordinary source, build and public numeric observations."""
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path
import shutil
import stat
import tarfile

ROOT=Path('/tmp/HeptaTorch-adagrad3633-public48-H-v1')
BUILD=Path('/tmp/HeptaTorch-adagrad3633-H-v2/native-sampled-v3')
OUT=Path('/tmp/HeptaTorch-adagrad3633-public48-evidence-H-v1')
COMPARISON=dict(bytes=198953,sha256='1e75a49506b7cec4c03bdf02a1a3c92be84ecc3217d4db2078e40a1e095536ae')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def file_pin(path):
    digest=hashlib.sha256();size=0
    with path.open('rb') as stream:
        while True:
            raw=stream.read(1<<20)
            if not raw:break
            size+=len(raw);digest.update(raw)
    return dict(bytes=size,sha256=digest.hexdigest())
def stable(path,want=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary complete archived input '+str(path))
    raw=path.read_bytes();after=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'stable complete archived input')
    value=pin(raw)
    if want is not None:need(value=={k:want[k] for k in ('bytes','sha256')},'whole expected archived input '+str(path))
    return raw,dict(**value,mode=stat.S_IMODE(before.st_mode),original_identity=[getattr(before,k) for k in fields])
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    comparison_raw,_=stable(ROOT/'comparison-v1/report.json',COMPARISON);comparison=json.loads(comparison_raw)
    need(comparison['status']=='PASS_ADAGRAD48_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC' and comparison['difference_count']==0 and
         comparison['cases']==48 and comparison['cycles']==384 and comparison['counters']['replayed_frames']==14723,'complete successful original pure join')
    need(not OUT.exists(),'fresh evidence archive directory');OUT.mkdir(parents=True)
    blobs=OUT/'blobs';blobs.mkdir()
    roots=[ROOT/'application-source-v1',ROOT/'native-observed-v1',ROOT/'reference-observed-v1',BUILD]
    paths={Path(path) for path in comparison['inputs']};root_counts={}
    for root in roots:
        found={p for p in root.rglob('*') if p.is_file()};root_counts[str(root)]=len(found);paths.update(found)
    paths.update([ROOT/'comparison-v1/report.json',ROOT/'application-source-admission-v1.json',ROOT/'reference-source-admission.json',
        ROOT/'application-stage-bootstrap-v1.py',ROOT/'native-v1-bootstrap.py',Path('/tmp/HeptaTorch-adagrad3633-H-v2/stage-source-proof.json'),
        Path('/tmp/HeptaTorch-adagrad3633-H-v2/paired-v3-bootstrap.py'),Path(__file__).resolve()])
    entries={};unique={}
    for path in sorted(paths,key=str):
        raw,metadata=stable(path,comparison['inputs'].get(str(path)))
        sha=metadata['sha256'];name='blobs/'+sha
        if sha not in unique:
            target=OUT/name
            with target.open('xb') as stream:stream.write(raw)
            target.chmod(0o444);need(file_pin(target)==pin(raw),'complete deduplicated blob')
            unique[sha]=dict(bytes=len(raw),sha256=sha,path=name)
        else:need(unique[sha]['bytes']==len(raw),'one whole blob identity')
        entries[str(path)]=dict(**metadata,blob=name,admitted_comparison_input=str(path) in comparison['inputs'])
    need(set(comparison['inputs']).issubset(entries) and sum(row['admitted_comparison_input'] for row in entries.values())==730,
         'every whole original comparison input archived')
    index=dict(schema='heptatorch.adagrad3633.complete-original-deduplicated-archive.v1',files=entries,blobs=unique,
        comparison=COMPARISON,comparison_path=str(ROOT/'comparison-v1/report.json'),comparison_inputs=730,complete_roots=root_counts,
        source_root=str(ROOT/'application-source-v1'),native_root=str(ROOT/'native-observed-v1'),reference_root=str(ROOT/'reference-observed-v1'),
        source_manifest=comparison['inputs'][str(ROOT/'application-source-v1/source-manifest.json')],
        source=comparison['source'],native=comparison['native'],status='COMPLETE_ORIGINAL_FILES_NO_RUNTIME_EXECUTED',
        native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False)
    save(OUT/'archive-index.json',index)
    tarpath=OUT/'observations.tar'
    with tarfile.open(tarpath,'x',format=tarfile.USTAR_FORMAT) as archive:
        for relative in ['archive-index.json']+[row['path'] for _,row in sorted(unique.items())]:
            path=OUT/relative;raw=path.read_bytes();entry=tarfile.TarInfo(relative);entry.size=len(raw);entry.mode=0o444
            entry.uid=entry.gid=0;entry.mtime=0;archive.addfile(entry,io.BytesIO(raw))
    tar_pin=file_pin(tarpath);xzpath=OUT/'observations.tar.xz'
    with tarpath.open('rb') as source,lzma.open(xzpath,'xb',preset=6) as output:shutil.copyfileobj(source,output,1<<20)
    # The full compressed stream is decoded once; the whole original tar must match.
    decoded=hashlib.sha256();decoded_bytes=0
    with lzma.open(xzpath,'rb') as stream:
        while True:
            raw=stream.read(1<<20)
            if not raw:break
            decoded_bytes+=len(raw);decoded.update(raw)
    need(dict(bytes=decoded_bytes,sha256=decoded.hexdigest())==tar_pin,'complete XZ EOF, CRC and decoded tar identity')
    for path,metadata in entries.items():
        raw,current=stable(path,metadata);need(current=={k:metadata[k] for k in current},'all original archived inputs remain unchanged')
    parts=[];offset=0
    with xzpath.open('rb') as stream:
        for index_number in range(100000):
            raw=stream.read(48000)
            if not raw:break
            name=f'part-{index_number:04d}.base64';text=base64.b64encode(raw)+b'\n'
            with (OUT/name).open('xb') as part:part.write(text)
            parts.append(dict(path=name,offset=offset,decoded=pin(raw),encoded=pin(text)));offset+=len(raw)
    xz_pin=file_pin(xzpath);need(offset==xz_pin['bytes'],'entire XZ part population')
    transport=dict(schema='heptatorch.adagrad3633.complete-original-archive-transport.v1',status='PASS_COMPLETE_ORIGINAL_ARCHIVE_ONLY',
        files=len(entries),unique_blobs=len(unique),original_bytes=sum(row['bytes'] for row in entries.values()),
        unique_blob_bytes=sum(row['bytes'] for row in unique.values()),comparison_inputs=730,complete_roots=root_counts,
        archive_index=file_pin(OUT/'archive-index.json'),tar=tar_pin,xz=xz_pin,parts=parts,part_count=len(parts),
        all_original_files_unchanged=True,whole_XZ_EOF_CRC_and_tar_checked=True,comparison=COMPARISON,
        counters=comparison['counters'],difference_count=0,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False)
    save(OUT/'transport.json',transport)
    summary={k:transport[k] for k in ('status','files','unique_blobs','original_bytes','unique_blob_bytes','comparison_inputs','archive_index','tar','xz','part_count','all_original_files_unchanged')}
    summary['transport']=file_pin(OUT/'transport.json');save(OUT/'report.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
