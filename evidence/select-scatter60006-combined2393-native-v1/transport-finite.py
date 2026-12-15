from pathlib import Path
import argparse,hashlib,json,base64,os,stat
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def sig(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();assert sig(p.lstat())==sig(a) and len(b)==a.st_size
 return b
def put(p,b):
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 source=Path(a.stage).resolve(strict=True);out=Path(a.output).absolute();assert out.parent.resolve(strict=True)==out.parent and not out.exists()
 manifest_raw=read(source/'complete-manifest.json');manifest=json.loads(manifest_raw)
 process=json.loads(read(source/'process/runner.json'));assert process==manifest['original_process']
 assert process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and not process['forced_cleanup'] and not process['cleanup_errors'] and not process['running_descendants_after_cleanup']
 for key in ('stdout','stderr'):
  b=read(source/('process/runner.'+key));assert len(b)==process[key+'_bytes'] and pin(b)['sha256']==process[key+'_sha256']
 archive=read(source/'complete.tar.xz');ap=pin(archive);assert all(ap[k]==manifest['archive'][k] for k in ap)
 assert manifest['whole_archive_member_reread'] and manifest['original_files_unchanged']
 out.mkdir();parts=[];rebuilt=bytearray()
 for index,at in enumerate(range(0,len(archive),375000)):
  b=archive[at:at+375000];text=base64.b64encode(b);name=f'part-{index:03d}.txt'
  put(out/name,text);assert base64.b64decode(read(out/name),validate=True)==b
  rebuilt.extend(base64.b64decode(text,validate=True))
  parts.append(dict(index=index,name=name,offset=at,end=at+len(b),raw=pin(b),text=pin(text)))
 assert bytes(rebuilt)==archive
 files={}
 for rel in ('complete-manifest.json','process/runner.json','process/runner.stdout','process/runner.stderr','native/report.json','native/inputs.json','native/cases.jsonl','native/records.json'):
  q=source/rel
  if q.exists():files[rel]=dict(original_path=str(q),**pin(read(q)))
 transport=dict(schema='heptatorch.immutable-whole-archive-base64-parts.v1',original_stage=str(source),archive=ap,parts=parts,complete_reassembly_equal=True,original_member_manifest=pin(manifest_raw),original_files=files,original_member_count=manifest['files'],original_member_bytes=manifest['bytes'],source_or_product_executed=False)
 tb=(json.dumps(transport,sort_keys=True,indent=2)+'\n').encode();put(out/'transport.json',tb)
 print(json.dumps(dict(transport=pin(tb),parts=len(parts),archive=ap,original_files=files,files=manifest['files'],bytes=manifest['bytes']),sort_keys=True))
if __name__=='__main__':main()
