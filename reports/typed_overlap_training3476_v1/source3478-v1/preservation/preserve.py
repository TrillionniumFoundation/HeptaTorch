#!/usr/bin/env python3
"""Preserve complete source3478 originals and transport fixed chunks through ordinary Git blobs."""
import argparse,base64,gzip,hashlib,io,json,lzma,os,shutil,stat,subprocess,sys,tarfile,traceback
from pathlib import Path
REPO='TrillionniumFoundation/HeptaTorch'
NAME='HeptaTorch_Training3476_EmptyOverlap2962_Source3478_CompleteOriginals_v1.tar.xz'
EXPECTED_SOURCE=dict(bytes=11522765,sha256='a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1')
STATUS='PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY'
def need(x,m):
 if not x:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,value):
 raw=encoded(value);tmp=path.with_name(path.name+'.tmp')
 with tmp.open('wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)
 fd=os.open(path.parent,os.O_RDONLY)
 try:os.fsync(fd)
 finally:os.close(fd)
def identity(s):
 return {k:getattr(s,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')}
def read(path):
 need(path.is_absolute() and path.resolve(strict=True)==path,'canonical whole input')
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary independent original')
 raw=path.read_bytes();need(identity(before)==identity(path.lstat()),'whole unchanged read')
 return raw,dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=identity(before))
def api(gh,method,endpoint,body,output,label):
 command=[gh,'api','--method',method,endpoint]
 payload=None
 if body is not None:command+=['--input','-'];payload=json.dumps(body,separators=(',',':')).encode()
 result=subprocess.run(command,input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
 (output/(label+'.stdout')).write_bytes(result.stdout);(output/(label+'.stderr')).write_bytes(result.stderr)
 need(result.returncode==0,'ordinary authenticated Git API failed: '+label)
 return json.loads(result.stdout)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--source-root',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
 args=a.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source preservation')
 root=args.source_root.absolute();out=args.output.absolute()
 need(root.resolve(strict=True)==root and out.resolve()==out and not out.exists(),'independent fresh preservation output')
 need(shutil.disk_usage(out.parent).free>=20*(1<<30)+100*(1<<20),'original20GiB floor plus work reserve')
 out.mkdir()
 report_raw,report_identity=read(root/'source-v1/report.json');report=json.loads(report_raw)
 need(report['status']==STATUS and report['source']==EXPECTED_SOURCE and report['functions']==3478,'complete actual source result')
 need(all(report[k] is True for k in ('complete3476_byte_inverse','complete2962_byte_inverse','complete3392_byte_inverse','complete_call_graph_acyclic')),'all full source predicates')
 need(all(report[k] is False for k in ('native_executed','Torch_executed','build_executed','runtime_qualified','parent_numerical_qualification_transferred','default_profile_changed')),'source-only scope')
 files={}
 for path in sorted(root.rglob('*')):
  need(not path.is_symlink(),'no source symlink')
  if path.is_file():files['execution/'+path.relative_to(root).as_posix()]=path
 for index,(name,expected) in enumerate(sorted(report['source_inputs'].items())):
  path=Path(name);raw,row=read(path)
  need(row==expected,'every original source input and full physical identity unchanged')
  if not path.is_relative_to(root):files['inputs/%02d/'%index+path.name]=path
 for path in sorted((Path(__file__).parent/'custody').rglob('*')):
  need(not path.is_symlink(),'no custody symlink')
  if path.is_file():files['custody/'+path.relative_to(Path(__file__).parent/'custody').as_posix()]=path
 files['preservation/preserve.py']=Path(__file__).absolute()
 files['preservation/request.json']=Path(__file__).parent/'preservation-request.json'
 before={name:dict(origin=str(path),**read(path)[1]) for name,path in files.items()}
 manifest=dict(schema='heptatorch.source3478.complete-originals.v1',files=before,
  original_files=len(files),original_bytes=sum(x['bytes'] for x in before.values()),
  native_executed=False,Torch_executed=False,qualification_transferred=False)
 manifest_raw=encoded(manifest);(out/'complete-manifest.json').write_bytes(manifest_raw)
 archive=out/NAME
 with lzma.open(archive,'wb',preset=9,check=lzma.CHECK_CRC64) as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as tar:
   for name,path in files.items():
    row=before[name];info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=row['mode']
    info.mtime=row['physical_identity']['st_mtime_ns']//1000000000
    with path.open('rb') as stream:tar.addfile(info,stream)
   info=tarfile.TarInfo('complete-manifest.json');info.size=len(manifest_raw);info.mode=0o644
   tar.addfile(info,io.BytesIO(manifest_raw))
 need(before=={name:dict(origin=str(path),**read(path)[1]) for name,path in files.items()},'every archived input unchanged')
 archive_raw,archive_identity=read(archive)
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);full=decoder.decompress(archive_raw,max_length=256*(1<<20))
 need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,'whole XZ CRC64 and exact EOF')
 with tarfile.open(fileobj=io.BytesIO(full),mode='r:') as tar:
  members=tar.getmembers();need(len(members)==len(files)+1 and len({m.name for m in members})==len(members),'whole TAR population')
  for member in members:
   need(member.isfile() and not member.issym() and not member.islnk(),'only exact original regular files')
   data=tar.extractfile(member).read()
   if member.name=='complete-manifest.json':need(data==manifest_raw and member.mode==0o644,'whole embedded manifest');continue
   row=before[member.name]
   need(pin(data)==dict(bytes=row['bytes'],sha256=row['sha256']) and member.mode==row['mode']
        and data==files[member.name].read_bytes(),'whole member SHA, mode and actual original bytes')
 preservation=dict(status='PASS_COMPLETE_SOURCE3478_ORIGINALS_ARCHIVE',
  archive=dict(path=str(archive),**pin(archive_raw)),full_tar=pin(full),manifest=pin(manifest_raw),
  members=len(files)+1,original_files=len(files),original_bytes=manifest['original_bytes'],
  all_original_inputs_unchanged=True,all_member_SHA_modes_EOF_verified=True,full_XZ_CRC64_EOF_verified=True,
  numerical_qualification_added=False)
 save(out/'complete-readback.json',preservation)
 report_gz=gzip.compress(report_raw,mtime=0);need(gzip.decompress(report_gz)==report_raw,'complete source report gzip CRC and bytes')
 (out/'source-admission.json.gz').write_bytes(report_gz)
 keys=('status','source','functions','left3476','right2962','common2960','original3392','unchanged_join3470_source',
       'complete3476_byte_inverse','complete2962_byte_inverse','complete3392_byte_inverse',
       'preserves_both_complete_parent_function_orders','preserves_both_complete_parent_top_level_bytes',
       'whole_existing3476_unchanged_bodies','whole_existing2962_unchanged_bodies','whole_existing3392_unchanged_bodies',
       'whole_training_changed_bodies_preserved','whole_training_added_bodies_preserved','all_functions_ssa_checked',
       'complete_call_arity_checks','complete_call_graph_acyclic','unchanged_external_native_dependencies',
       'overlap_five_closure_training_changed','entire2962_delta_closure_training_changed',
       'all_typed_added_and_changed_closure_training_changed','shared_training_bodies','source_inputs',
       'native_executed','Torch_executed','build_executed','runtime_qualified',
       'parent_numerical_qualification_transferred','all_old_runtime_success_paths_claimed',
       'full_pytorch_rewrite_complete','default_profile_changed')
 summary={k:report[k] for k in keys}
 summary.update(complete_source_report=pin(report_raw),complete_source_report_gzip=pin(report_gz),
  entire_original_report_retained=True,join_counts={k:len(report['join'][k]) for k in ('left_added','right_added','left_changed','right_changed')},
  new2962_changed=report['join']['right_changed'],new2962_added=report['join']['right_added'],
  preserved_training_changed=report['join']['left_changed'],archive=preservation)
 save(out/'source-summary.json',summary)
 transport=dict(status='RUNNING_ORDINARY_BOUNDED_GIT_BLOB_TRANSPORT',archive=preservation['archive'],items=[],
                ref_changed=False,numerical_qualification_added=False)
 save(out/'transport.json',transport)
 artifacts=[('complete.tar.xz',archive_raw),('source-admission.json.gz',report_gz),
            ('complete-manifest.json',manifest_raw),('complete-readback.json',(out/'complete-readback.json').read_bytes()),
            ('source-summary.json',(out/'source-summary.json').read_bytes())]
 gh=shutil.which('gh');need(gh is not None,'existing ordinary GitHub CLI')
 for name,raw in artifacts:
  for index,offset in enumerate(range(0,len(raw),1<<20)):
   part=raw[offset:offset+(1<<20)];expected=git(part)
   label=name+'.part-%03d'%index;part_path=out/label;part_path.write_bytes(part)
   row=dict(name=name,index=index,offset=offset,**pin(part),git_sha1=expected,state='NOT_UPLOADED')
   transport['items'].append(row);save(out/'transport.json',transport)
   post=api(gh,'POST','repos/'+REPO+'/git/blobs',dict(encoding='base64',content=base64.b64encode(part).decode()),out,label+'-post')
   need(post['sha']==expected,'complete created Git blob SHA')
   row.update(state='UPLOADED_NOT_READ',returned_git_sha1=post['sha']);save(out/'transport.json',transport)
   get=api(gh,'GET','repos/'+REPO+'/git/blobs/'+expected,None,out,label+'-get')
   back=base64.b64decode(''.join(get['content'].split()),validate=True)
   need(get['sha']==expected and back==part and pin(back)==pin(part) and git(back)==expected,'complete ordinary Git API GET readback')
   row['state']='PASS_COMPLETE_POST_AND_GET';save(out/'transport.json',transport)
 transport['status']='PASS_COMPLETE_SOURCE3478_ARCHIVE_AND_BOUNDED_GIT_BLOBS';save(out/'transport.json',transport)
 print(json.dumps(dict(status=transport['status'],source=EXPECTED_SOURCE,archive=preservation,
                      source_report=pin(report_raw),source_report_gzip=pin(report_gz),items=transport['items'],
                      ref_changed=False,numerical_qualification_added=False),sort_keys=True),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  print(traceback.format_exc(),file=sys.stderr,flush=True)
  raise
