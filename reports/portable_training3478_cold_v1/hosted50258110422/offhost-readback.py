#!/usr/bin/env python3
"""Stream every official ZIP/TAR original and independently compare both cold artifact sets.

This reader does not execute HIA, Torch, or the original physical binder. Original
runner identities remain recorded evidence; freshly extracted files are new copies.
"""
import argparse,gzip,hashlib,json,os,stat,tarfile,traceback,zipfile
from pathlib import Path,PurePosixPath
RUN=50258110422
HEAD='f7797bf6aede98e5e3ee6067277a278a5300d0c7'
LOCK='9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76'
SOURCE={'bytes':11522765,'sha256':'a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1'}
DEADLINES={'source-materialization':1200,'cold-a':7200,'bind-a':1200,'cold-b':7200,'bind-b':1200,'pair':1800}
def need(v,m):
 if not v:raise AssertionError(m)
def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def parse(raw):
 def pairs(rows):
  v={}
  for key,item in rows:need(key not in v,'unique JSON keys');v[key]=item
  return v
 def bad(value):raise AssertionError('nonfinite JSON')
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def digest(p):
 h=hashlib.sha256();n=0
 with Path(p).open('rb')as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def save(p,value):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 raw=value if type(value)is bytes else(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644)
def relative(name,root=False):
 need(type(name)is str and name and '\\'not in name and '\0'not in name,'relative ordinary name')
 if root and name=='.':return name
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and '..'not in p.parts and '.'not in p.parts,'canonical relative name')
 return name
def files_equal(a,b):
 with a.open('rb')as left,b.open('rb')as right:
  while True:
   x,y=left.read(1<<20),right.read(1<<20)
   need(x==y,'every actual cold artifact byte equal')
   if not x:break
def main():
 p=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
 p.add_argument('--zip',type=Path,required=True);p.add_argument('--expected-zip-sha256',required=True)
 p.add_argument('--run-authority',type=Path,required=True);p.add_argument('--artifact-authority',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();need(a.zip.resolve(strict=True)==a.zip and a.zip.is_file(),'canonical original official ZIP')
 need(a.output.is_absolute()and a.output.parent.resolve(strict=True)==a.output.parent and not a.output.exists(),'fresh offhost directory')
 a.output.mkdir();out=a.output
 try:
  run=parse(a.run_authority.read_bytes());artifact=parse(a.artifact_authority.read_bytes())
  need(type(run['id'])is int and run['id']==RUN and run['head_sha']==HEAD and run['run_attempt']==1 and run['event']=='push','exact single official execution')
  need(run['status']=='completed'and run['conclusion']=='success','observed complete official successful run')
  need(artifact['workflow_run']['id']==RUN and artifact['workflow_run']['head_sha']==HEAD and artifact['expired']is False,'exact original official artifact identity')
  zp=digest(a.zip);need(zp['sha256']==a.expected_zip_sha256 and artifact['digest']=='sha256:'+zp['sha256'],'whole official artifact digest')
  names={};zout=out/'zip-files';zout.mkdir()
  with zipfile.ZipFile(a.zip)as z:
   for info in z.infolist():
    need(not info.is_dir()and info.filename not in names,'exact unique ZIP file population')
    relative(info.filename);need('/'not in info.filename,'flat original packager artifact')
    need(not(info.flag_bits&1),'not encrypted')
    mode=(info.external_attr>>16)&0xffff;need(not stat.S_ISLNK(mode),'ordinary ZIP entries')
    dst=zout/info.filename;h=hashlib.sha256();n=0
    with z.open(info)as f,dst.open('xb')as g:
     while b:=f.read(1<<20):h.update(b);n+=len(b);g.write(b)
    need(n==info.file_size,'complete ZIP member size/CRC')
    names[info.filename]={'bytes':n,'sha256':h.hexdigest(),'zip_crc32':info.CRC,'zip_external_attr':info.external_attr}
  base='complete-originals.tar.gz'
  need(set(names)=={base,base+'.manifest.jsonl.gz',base+'.verification.json'},'complete original packager three-file set')
  verification=parse((zout/(base+'.verification.json')).read_bytes())
  need(verification['schema']=='heptatorch.complete-evidence-tar.v1'and verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and verification['exclusions']==[],'unchanged complete packager admission')
  for flag in('all_original_paths_bytes_modes_and_links_retained','full_gzip_crc_read','original_inputs_unchanged'):need(verification[flag]is True,'original packaging flag')
  need(verification['numerical_qualification_added_by_packaging']is False,'archive adds no numerical qualification')
  for key,name in(('archive',base),('manifest',base+'.manifest.jsonl.gz')):
   need(same({k:verification[key][k]for k in('bytes','sha256')},{k:names[name][k]for k in('bytes','sha256')}),'whole archive and manifest match original receipt')
  manifest={}
  with gzip.open(zout/(base+'.manifest.jsonl.gz'),'rb')as f:
   for line in f:
    row=parse(line);name=relative(row.pop('path'),True);need(name not in manifest,'unique complete original manifest')
    need(row['type']in('file','directory','symlink')and type(row['mode'])is int and 0<=row['mode']<=0o7777,'complete original file type and mode')
    manifest[name]=row
  need(len(manifest)==verification['entries']and sum(r['type']=='file'for r in manifest.values())==verification['files']and sum(r.get('bytes',0)for r in manifest.values())==verification['original_bytes'],'complete manifest population and byte totals')
  selected=out/'selected';selected.mkdir();observed={};selected_names=[]
  with gzip.open(zout/base,'rb')as stream:
   with tarfile.open(fileobj=stream,mode='r|')as tar:
    for member in tar:
     name=relative(member.name,True);need(name in manifest and name not in observed,'complete unique TAR member')
     want=manifest[name];row={'mode':member.mode};need(member.mode==want['mode'],'every original mode')
     if member.isdir():row['type']='directory'
     elif member.issym():row.update(type='symlink',target=member.linkname)
     elif member.isfile()and not member.islnk():
      h=hashlib.sha256();n=0
      keep=(name in('execution-marker.json','hosted-selection.json','hosted-disk-admission.json')or name.startswith('attempt/')and('/native/'in name or name.endswith('.json')or name.endswith('/stdout')or name.endswith('/stderr')))
      dst=selected/name if keep else None
      if dst:dst.parent.mkdir(parents=True,exist_ok=True);g=dst.open('xb')
      else:g=None
      try:
       with tar.extractfile(member)as f:
        while b:=f.read(1<<20):h.update(b);n+=len(b);g.write(b)if g else None
      finally:
       if g:g.close();dst.chmod(member.mode);selected_names.append(name)
      row.update(type='file',bytes=n,sha256=h.hexdigest())
      need(n==member.size,'complete TAR entry bytes')
     else:raise AssertionError('unsupported TAR type')
     need(same(row,want),'every original complete member identity: '+name);observed[name]=row
   need(not any(stream.read()),'whole gzip CRC/EOF and TAR zero tail')
  need(same(observed,manifest),'bidirectional whole original archive population')
  def json_file(name):return parse((selected/name).read_bytes())
  marker=json_file('execution-marker.json');need(marker['launch_id']=='portable3478-source-derived-double-cold-v2'and marker['controller_inputs_sha256']==LOCK,'exact v2 marker retained')
  selection=json_file('hosted-selection.json');need(selection['head_sha']==HEAD and selection['run_id']==str(RUN)and selection['run_attempt']=='1','actual hosted source selection')
  result=json_file('attempt/report.json');need(result['status']=='PASS_COMPLETE_SOURCE_DERIVED3478_DOUBLE_COLD_ONLY'and result['profile']=='SOURCE_DERIVED_FRESH_COLD_3478'and result['controller_lock_sha256']==LOCK,'original new-profile terminal result')
  for key in('historical2962_physical_binding_executed','historical_parent_receipts_transferred','runtime_qualified','original876_35_F64_qualified','Torch_executed'):need(result[key]is False,'original qualification boundaries preserved')
  for key,n in(('actual_functions',3478),('actual_units_per_cold',30),('actual_native_compile_link_processes',62),('actual_native_application_processes',0)):need(type(result[key])is int and result[key]==n,'actual result integer population')
  need(set(result['stages'])==set(DEADLINES),'all six complete original stages')
  outer=[]
  for name,timeout in DEADLINES.items():
   prefix='attempt/processes/'+name;request=json_file(prefix+'/request.json');terminal=json_file(prefix+'/terminal.json')
   need(same(terminal,result['stages'][name])and request['timeout_seconds']==timeout and type(request['timeout_seconds'])is int and same(request['argv'],terminal['argv']),'whole actual outer request and terminal')
   need(type(terminal['exit_code'])is int and terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['complete_terminal']is True and terminal['timed_out']is False,'complete actual outer exit and dual EOF')
   for field in('stdout','stderr'):need(same(terminal[field],{k:manifest[prefix+'/'+field][k]for k in('bytes','sha256')}),'whole outer stream')
   need(terminal['stderr']['bytes']==0,'original empty stderr');outer.append({'stage':name,'deadline':timeout,'pid':terminal['pid'],'actual_exit':terminal['exit_code']})
  left=json_file('attempt/bindings/cold-a.json');right=json_file('attempt/bindings/cold-b.json');pair=json_file('attempt/bindings/pair.json')
  need(same(left,pair['first'])and same(right,pair['second'])and same(result['original96_artifact_pair'],pair['complete_original_pair_result']),'whole separately observed and final original binding results equal')
  need(same(result['source'],SOURCE)and same(pair['source'],SOURCE),'frozen a7d3478 source, not later e891 successor')
  aa=left['complete_native_artifact_binding']['complete_original_artifact_binding']['artifacts'];bb=right['complete_native_artifact_binding']['complete_original_artifact_binding']['artifacts']
  need(len(aa)==96 and set(aa)==set(bb),'all96 original independently specified artifacts')
  compared=[]
  for name in sorted(aa):
   relative(name);pa='attempt/cold-a/native/'+name;pb='attempt/cold-b/native/'+name
   need(pa in manifest and pb in manifest,'both complete actual artifacts present')
   need(same(manifest[pa],manifest[pb]),'all pair bytes/modes equal')
   files_equal(selected/pa,selected/pb)
   compared.append({'path':name,**manifest[pa]})
  for label,bound in(('a',left),('b',right)):
   prefix='attempt/cold-'+label+'/native/';receipt=json_file(prefix+'build.json')
   need(len(receipt['units'])==30 and len(receipt['processes'])==31 and receipt['functions']==3478 and receipt['objects_reused']is False,'whole original native process populations')
   for process in receipt['processes']:
    need(process['started']is True and type(process['exit_code'])is int and process['exit_code']==0 and process['stdout_EOF']is True and process['stderr_EOF']is True and process.get('timed_out',False)is False and not process.get('execution_error')and process['stderr_bytes']==0,'every original actual compile/link terminal')
   need(bound['runtime_qualified']is False and bound['historical_parent_binding_executed']is False,'no historical physical or numerical transfer')
  need(manifest['attempt/cold-a/native/heptatorch']['sha256']==result['native_sha256']==manifest['attempt/cold-b/native/heptatorch']['sha256'],'both actual new native whole images')
  report={'schema':'heptatorch.portable3478.offhost-originals-readback.v1','status':'PASS_COMPLETE_OFFHOST_ORIGINALS_AND_96_BYTE_COMPARISONS_ONLY','run_id':RUN,'head_sha':HEAD,'artifact_id':artifact['id'],'official_zip':zp,'zip_members':names,'original_entries':len(manifest),'original_files':verification['files'],'original_bytes':verification['original_bytes'],'whole_zip_crc_read':True,'whole_tar_gzip_crc_eof_read':True,'all_original_names_types_modes_bytes_and_links_equal':True,'six_outer_stages':outer,'all62_original_native_compile_link_terminals_checked':True,'all96_original_artifacts_compared_byte_for_byte':compared,'native_sha256':result['native_sha256'],'selected_files':selected_names,'original_on_runner_result':result,'original_physical_binder_executed_offhost':False,'restored_inodes_are_new':True,'historical_physical_identities_transferred':False,'native_application_or_Torch_reexecuted':False,'numerical_qualification_added':False}
  save(out/'report.json',report);print(json.dumps({k:report[k]for k in('status','run_id','original_entries','original_files','original_bytes','native_sha256')}))
 except BaseException:
  save(out/'failure.json',{'status':'FAIL_OFFHOST_ORIGINALS_READBACK','traceback':traceback.format_exc(),'original_zip_preserved':True,'native_or_Torch_executed':False});raise
if __name__=='__main__':main()

