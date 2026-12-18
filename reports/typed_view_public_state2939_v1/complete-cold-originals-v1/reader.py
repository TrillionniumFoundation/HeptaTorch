#!/usr/bin/env python3
"""Complete off-host XZ/TAR/member readback; never runs archived code."""
import argparse,gzip,hashlib,io,json,lzma,os,stat,tarfile,time,zlib
from pathlib import Path,PurePosixPath
PINS={
 'cold':dict(bytes=10698776,sha256='30900297d49a16a7cdc0d5ae42742b9ec80474ea593acdbb518155fff75422d0',files=352,raw_bytes=147128048,manifest_bytes=68196,manifest_sha256='f5b970e5f95cbbd3bc6cdb458de1809a6056173cd27797e448f51a96f03ae365'),
 'regression':dict(bytes=3651676,sha256='d247f8cd01ef7fba4587639affb9df9370597e0034d91f0412b9690326b0e501',files=7293,raw_bytes=48347346,manifest_bytes=1723707,manifest_sha256='6442581b564e90bf2d714b0baa7010bbfe08d237aab84ce539dcc0122974298f')}
def need(value,description):
 if not value:raise AssertionError(description)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def meta(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and path.resolve(strict=True)==path,'one canonical nonlinked archive')
 return {k:getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,required=True);p.add_argument('--kind',choices=tuple(PINS),required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--extract',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();expected=PINS[a.kind];before=meta(a.archive);raw=a.archive.read_bytes();need(pin(raw)=={k:expected[k]for k in('bytes','sha256')},'complete fixed archive identity')
 xz=lzma.LZMADecompressor();tar_raw=xz.decompress(raw);need(xz.eof and not xz.unused_data,'complete XZ checksum and exact EOF')
 found={};owner_files=owner_bytes=0;owner_rows={};last=0
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode='r:')as tar:
  members=tar.getmembers();names=[m.name for m in members];need(len(names)==len(set(names)),'every original member exactly once')
  need(names.count('archive-manifest.json')==1,'one complete original embedded manifest')
  manifest_raw=tar.extractfile('archive-manifest.json').read();need(pin(manifest_raw)==dict(bytes=expected['manifest_bytes'],sha256=expected['manifest_sha256']),'complete embedded manifest identity');manifest=json.loads(manifest_raw)
  need(manifest['mode']==a.kind and manifest['file_count']==len(manifest['files'])==expected['files']and manifest['total_bytes']==expected['raw_bytes'],'entire original manifest population')
  (a.output/'original-manifest.json').write_bytes(manifest_raw)
  for m in members:
   path=PurePosixPath(m.name);need(m.isfile()and not m.issym()and not m.islnk()and not path.is_absolute()and '..'not in path.parts and str(path)==m.name,'only canonical complete regular members')
   body=tar.extractfile(m).read();need(len(body)==m.size,'every complete member extent');last=max(last,m.offset_data+(m.size+511)//512*512)
   if m.name=='archive-manifest.json':continue
   row=dict(**pin(body),mode=m.mode);need(row==manifest['files'][m.name],'every original SHA, size and mode: '+m.name);found[m.name]=row
   if '/owners/'in m.name and m.name.endswith('.bin.gz'):
    decoder=zlib.decompressobj(31);owner=decoder.decompress(body);owner+=decoder.flush();need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'whole original Owner gzip CRC/EOF')
    digest=Path(m.name).name[:-len('.bin.gz')];need(hashlib.sha256(owner).hexdigest()==digest,'whole original Owner filename SHA');owner_files+=1;owner_bytes+=len(owner);owner_rows[m.name]=pin(owner)
   if a.extract:
    target=a.output/'files'/m.name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as stream:stream.write(body)
    os.chmod(target,m.mode);need(target.read_bytes()==body and stat.S_IMODE(target.stat().st_mode)==m.mode,'complete new physical copy')
 need(set(found)==set(manifest['files'])and sum(v['bytes']for v in found.values())==expected['raw_bytes'],'bidirectional complete original member population')
 trailer=tar_raw[last:];need(len(trailer)>=1024 and len(trailer)%512==0 and not any(trailer),'whole canonical TAR EOF padding')
 need(meta(a.archive)==before and pin(a.archive.read_bytes())==pin(raw),'complete archive physical and byte identity unchanged')
 if a.extract:
  copies={str(p.relative_to(a.output/'files'))for p in (a.output/'files').rglob('*')if p.is_file()};need(copies==set(found),'exact new physical restoration population')
 result=dict(schema='heptatorch.complete2939.offhost-readback.v1',status='PASS_COMPLETE_FIXED_ARCHIVE_ALL_MEMBERS_AND_OWNER_PAYLOADS',kind=a.kind,archive=dict(path=str(a.archive),**pin(raw),mode=stat.S_IMODE(before['st_mode'])),uncompressed_tar=pin(tar_raw),original_manifest=pin(manifest_raw),files=found,original_file_count=len(found),original_raw_bytes=sum(x['bytes']for x in found.values()),all_original_owner_payloads=owner_rows,owner_files=owner_files,owner_bytes=owner_bytes,all_CRC_EOF_SHA_modes_and_population_verified=True,archive_unchanged=True,extracted=a.extract,native_or_Torch_executed=False,elapsed_seconds=time.monotonic()-start)
 (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('files','all_original_owner_payloads')},sort_keys=True),flush=True)
if __name__=='__main__':main()
