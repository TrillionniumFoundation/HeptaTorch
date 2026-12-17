#!/usr/bin/env python3
"""One independent original Library ZIP read, with bounded transport resources."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,signal,subprocess,sys,time,zipfile
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('common2764_transport_profile',ROOT/'download-one.py')
profile=importlib.util.module_from_spec(spec);spec.loader.exec_module(profile)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--transfer',type=Path,required=True);a=p.parse_args()
 aid=a.artifact_id;tx=json.loads(a.transfer.read_bytes());source=ROOT/'data'/('artifact-%d.zip'%aid);target=ROOT/'library-independent'/source.name
 row=next(x for x in json.loads((ROOT/'official-artifacts.json').read_bytes())['structuredContent']['artifacts'] if x['id']==aid)
 directory=ROOT/'controls'/str(aid)/'library-read-v1';profile.need(not directory.exists() and not target.exists(),'fresh independent read')
 directory.mkdir();before=profile.guard();start=time.monotonic();samples=[];process=None
 save=json.loads((ROOT/'controls'/str(aid)/'Library-save.json').read_bytes())['results'][0]
 profile.need(save['status']=='succeeded' and save['local_metadata_applied'] is True and tx['file_id']==save['file_id'] and tx['library_file_id']==save['library_file_id'],'exact actual saved original object')
 profile.need(tx['workspace_path'] is None and tx['download_url'] and tx['file_name']==source.name,'complete signed materialization object')
 helper=ROOT/'private/library-helper'
 launch="import runpy,sys;sys.path.insert(0,"+repr(str(helper))+");sys.argv="+repr([str(helper/'library_file_transfer.py'),'materialize',str(target),'--expected-sha256',row['digest'].removeprefix('sha256:')])+";runpy.run_path(sys.argv[0],run_name='__main__')"
 argv=[sys.executable,'-I','-S','-B','-c',launch];(directory/'argv.json').write_bytes(profile.encoded(argv))
 try:
  with (directory/'stdout').open('xb') as stdout,(directory/'stderr').open('xb') as stderr:
   process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,start_new_session=True)
   process.stdin.write(profile.encoded(tx));process.stdin.close();last=0
   while process.poll() is None:
    if time.monotonic()-last>=2:
     samples.append(dict(elapsed_seconds=time.monotonic()-start,**profile.guard()));last=time.monotonic()
    profile.need(time.monotonic()-start<180,'bounded independent read deadline')
    time.sleep(.2)
  process_record=dict(exit_code=process.returncode,elapsed_seconds=time.monotonic()-start,stdout=profile.sha_file(directory/'stdout'),stderr=profile.sha_file(directory/'stderr'),stdout_EOF=True,stderr_EOF=True,samples=samples)
  (directory/'process.json').write_bytes(profile.encoded(process_record));profile.need(process.returncode==0,'actual official materializer completion')
  expected=dict(bytes=row['size_in_bytes'],sha256=row['digest'].removeprefix('sha256:'))
  provider=profile.sha_file(source);independent=profile.sha_file(target);profile.need(provider==independent==expected,'both entire ZIP identities')
  with source.open('rb') as left,target.open('rb') as right:
   while True:
    x=left.read(1024*1024);y=right.read(1024*1024);profile.need(x==y,'every original and independent Library byte')
    if not x:break
  for attr in tx['xattrs']:profile.need(os.getxattr(target,attr['name'])==attr['value'].encode(),'every actual Library attribute')
  profile.need(os.getxattr(target,'user.library-file-id').decode()==tx['library_file_id'],'exact Library identity attribute')
  with zipfile.ZipFile(target) as z:
   infos=z.infolist();profile.need(len(infos)==4 and all(i.external_attr>>16==0o100644 for i in infos),'all original member modes')
   profile.need(z.testzip() is None,'each independent member CRC consumed')
  result=dict(status='PASS_INDEPENDENT_COMPLETE_LIBRARY_ZIP_AND_ALL_FOUR_MEMBERS',artifact_id=aid,file_id=tx['file_id'],library_file_id=tx['library_file_id'],provider=provider,independent=independent,actual_full_byte_comparison=True,all_four_ZIP_member_CRCs_read=True,independent_xattrs={k:os.getxattr(target,k).hex() for k in os.listxattr(target)},provider_xattrs={k:os.getxattr(source,k).hex() for k in os.listxattr(source)},provider_path=str(source),independent_path=str(target),resource_after=profile.guard(),producer=profile.sha_file(Path(__file__)),native_executed=False,Torch_executed=False)
  (directory/'proof.json').write_bytes(profile.encoded(result));print(json.dumps(dict(status=result['status'],artifact_id=aid,elapsed_seconds=time.monotonic()-start,proof=profile.sha_file(directory/'proof.json'))))
 except BaseException as e:
  if process is not None and process.poll() is None:
   os.killpg(process.pid,signal.SIGTERM)
   try:process.wait(timeout=3)
   except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
  (directory/'failure.json').write_bytes(profile.encoded(dict(status='FAIL_INDEPENDENT_LIBRARY_TRANSPORT_PRESERVED',artifact_id=aid,error_type=type(e).__name__,elapsed_seconds=time.monotonic()-start,exit_code=None if process is None else process.returncode,all_partial_files_retained=True,samples=samples)));raise
if __name__=='__main__':main()
