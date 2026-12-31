#!/usr/bin/env python3
"""Recover the exact failed 64-object link request from three existing frozen byte archives.
This reads existing results only. It neither compiles nor links and does not recreate old inode identities.
"""
import argparse,base64,gzip,hashlib,io,json,os,resource,signal,stat,struct,tarfile,time,traceback,zipfile,zlib
from pathlib import Path,PurePosixPath
LOCK=(25058,'30c24e11f0fcfb99369abb2a59d0b04e9006b0bdd937523e3225fa670c5e67c1','8da4965dfcf06efcf4d62bb0f807fd3eb727708e')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular admitted file');return{k:getattr(s,k)for k in FIELDS}
def exact(raw,row,label):
 need(len(raw)==row['bytes']and('sha256'not in row or pin(raw)['sha256']==row['sha256'])and('git_blob_sha'not in row or git(raw)==row['git_blob_sha']),label)
def decompress(packed,expected,wbits):
 d=zlib.decompressobj(wbits);out=d.decompress(packed,expected['bytes']+1)
 need(len(out)==expected['bytes']and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''and pin(out)==expected,'single complete bounded compressed stream')
 return out
def alarm(_a,_b):raise TimeoutError('120second exact-byte recovery wall bound')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--lock',type=Path,required=True);ap.add_argument('--failed-build',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(19)
 need(not a.output.exists(),'fresh recovery output');a.output.mkdir(parents=True);start=time.monotonic();watched={};readrows=[];recovered={};origins={};archive_rows={};failure=None
 report=dict(schema='heptatorch.scalar-bulk.failed-fresh65.exact64-existing-byte-recovery.v1',status='FAIL_EXACT_CONTENT_RECOVERY',native_executed=False,original_fresh65_repeated=False,original_native_failure_changed=False,original_physical_versions_recreated=False,original_unfrozen328_file_capsule_recovered=False,qualification=None,resources=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1<<30))
 def read(path,row,label):
  path=path.absolute();before=version(path);raw=path.read_bytes();need(version(path)==before,'complete read stability '+label);exact(raw,row,'entire exact '+label);watched[str(path)]=(before,pin(raw));readrows.append(dict(path=str(path),**pin(raw),git_blob_sha=git(raw),version=before));return raw
 def repo_path(name):
  p=PurePosixPath(name);need(str(p)==name and not p.is_absolute()and'..'not in p.parts and'\\'not in name,'canonical fixed input path')
  return a.repo.joinpath(*p.parts)
 def readpartset(kind,definition,expected):
  chunks=[];offset=0
  for i,row in enumerate(definition['parts']):
   relative=(definition['prefix']+'/'if'prefix'in definition else'')+row['path'];raw=read(repo_path(relative),row,kind+' transport '+str(i));j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);part=j['raw']if kind=='u8'else{k:j[k]for k in('bytes','sha256')}
   need(j['offset']==offset and('index'not in j or j['index']==i)and pin(b)==part and 0<len(b)<=524288,'exact ordered decoded transport')
   if kind=='scalar':need(j['archive']==expected,'original Scalar ZIP identity in every part')
   if kind=='owner':need(pin(b)==row['decoded'],'original Owner raw part pin')
   chunks.append(b);offset+=len(b)
  result=b''.join(chunks);need(pin(result)==expected,'whole original '+kind+' archive')
  return result
 try:
  lr=read(a.lock,dict(bytes=LOCK[0],sha256=LOCK[1],git_blob_sha=LOCK[2]),'recovery lock');lock=json.loads(lr)
  rawbuild=read(a.failed_build,lock['original_failed_build'],'original failed fresh65 report');build=json.loads(rawbuild)
  need(build['status']=='FAIL'and len(build['processes'])==65 and len(build['units'])==64 and build['processes'][-1]['exit_code']==2,'actual original complete fresh65 failure')
  wanted={u['object_sha256']:dict(name=u['name'],bytes=u['object_bytes'],sha256=u['object_sha256'])for u in build['units']}
  need(len(wanted)==64,'unique complete64 actual object identities')
  def retain(raw,parent,member):
   s=pin(raw)['sha256']
   if s in wanted:
    exact(raw,wanted[s],'whole recovered actual object')
    if s in recovered:need(recovered[s]==raw,'identical repeated exact object')
    else:recovered[s]=raw;origins[s]=dict(parent=parent,member=member)
  p=lock['parents']['u8'];mr=read(repo_path(p['prefix']+'/'+p['manifest']['path']),p['manifest'],'u8 whole manifest');m=json.loads(mr);er=read(repo_path(p['prefix']+'/'+p['envelope']['path']),p['envelope'],'u8 whole envelope');e=json.loads(er)
  need(pin(mr)==e['complete_manifest']and m['files_count']==74 and len(m['files'])==74 and e['unique_payloads']==71,'entire fixed u8 inventory')
  packed=readpartset('u8',p,e['compressed']);body=decompress(packed,e['decoded_tar'],31);members={};expect={r['member']:{k:r[k]for k in('bytes','sha256')}for r in m['files']}
  with tarfile.open(fileobj=io.BytesIO(body),mode='r:')as tar:
   ti=tar.getmembers();need(len(ti)==len(expect)+1 and len({x.name for x in ti})==len(ti),'complete unique original u8 tar population')
   for info in ti:
    need(info.isfile(),'original ordinary u8 tar member');raw=tar.extractfile(info).read();need(len(raw)==info.size,'complete u8 member EOF')
    if info.name=='MANIFEST.json':need(raw==mr,'whole embedded original u8 manifest')
    else:need(info.name in expect,'declared original u8 member');exact(raw,expect[info.name],'whole original u8 content');members[info.name]=pin(raw);retain(raw,'u8',info.name)
  need(set(members)==set(expect),'all71 original u8 unique bodies')
  archive_rows['u8']=dict(compressed=pin(packed),decoded=pin(body),logical_files=74,unique_payloads=71,all_payloads_read=True,objects_retained=len(recovered))
  del packed,body
  p=lock['parents']['scalar'];cr=read(repo_path(p['census']['path']),p['census'],'whole Scalar207 census');c=json.loads(cr);packed=readpartset('scalar',p,c['archive']);expected={r['path']:r for r in c['members']}
  need(len(expected)==c['member_count']==207,'whole original Scalar census population');selected=[];missing=set(wanted)-set(recovered)
  with zipfile.ZipFile(io.BytesIO(packed))as archive:
   infos=archive.infolist();need(len(infos)==207 and len({x.filename for x in infos})==207 and{x.filename for x in infos}==set(expected),'whole original Scalar ZIP central namespace')
   for info in infos:
    row=expected[info.filename];need(info.file_size==row['bytes'],'all Scalar central member sizes')
    if row['sha256']in missing:
     raw=archive.read(info);exact(raw,row,'selected complete Scalar member CRC SHA and Git');retain(raw,'scalar',info.filename);selected.append(dict(path=info.filename,**pin(raw),git_blob_sha=git(raw)))
  archive_rows['scalar']=dict(archive=pin(packed),central_members=207,selected_complete_CRC_SHA_read=selected,unselected_payloads_redecoded=False)
  del packed
  p=lock['parents']['owner'];mr=read(repo_path(p['prefix']+'/'+p['manifest']['path']),p['manifest'],'whole Owner manifest');m=json.loads(mr);packed=readpartset('owner',p,m['packed']);body=decompress(packed,m['container'],15)
  need(body[:8]==b'HTBULK01'and struct.unpack_from('<Q',body,8)[0]==m['unique_count']==9,'whole original Owner container header');at=16;payloads={};previous=''
  for i in range(9):
   need(at+40<=len(body),'whole Owner content record header');size=struct.unpack_from('<Q',body,at)[0];s=body[at+8:at+40].hex();at+=40;need(s>previous and at+size<=len(body),'ordered original Owner payload')
   raw=body[at:at+size];at+=size;exact(raw,dict(bytes=size,sha256=s),'complete Owner content');payloads[s]=(pin(raw),git(raw));retain(raw,'owner','content/'+s);previous=s
  need(at==len(body),'whole original Owner container EOF')
  used=set();names=set();total=0
  for row in m['members']:
   need(row['name']not in names,'unique original Owner logical path');names.add(row['name']);used.add(row['sha256']);content,gitsha=payloads[row['sha256']];need(content=={k:row[k]for k in('bytes','sha256')}and gitsha==row['git_blob_sha1'],'all complete original Owner members');total+=row['bytes']
  need(len(names)==m['members_count']==11 and total==m['member_bytes']and used==set(payloads),'entire original Owner aliases and bytes')
  archive_rows['owner']=dict(compressed=pin(packed),decoded=pin(body),unique_payloads=9,logical_files=11,all_payloads_read=True)
  del packed,body
  need(set(recovered)==set(wanted),'all64 original actual object byte bodies recovered')
  request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step';objects=[];rows=[];target=a.output/'objects';target.mkdir()
  for i,u in enumerate(build['units']):
   raw=recovered[u['object_sha256']];objects.append(raw);path=target/(u['name']+'.o');path.write_bytes(raw);need(path.read_bytes()==raw,'whole restored object readback');rows.append(dict(index=i,name=u['name'],**pin(raw),git_blob_sha=git(raw),restoration=origins[u['object_sha256']]))
  request+=b''.join(struct.pack('<Q',len(raw))+raw for raw in objects);need(pin(request)==lock['original_failed_request'],'reconstructed request exactly matches unique actual failed link input')
  path=a.output/'link.request.bin';path.write_bytes(request);need(path.read_bytes()==request,'entire original request readback');(a.output/'ORIGINAL_FAILED_BUILD.json').write_bytes(rawbuild)
  report.update(status='PASS_ALL64_ORIGINAL_OBJECT_BYTES_AND_EXACT_FAILED_LINK_REQUEST_RECOVERED',objects=rows,complete_request=pin(request),original_actual_compile_count=64,original_actual_link_exit=2,original_large_capsule_custody_claim=False)
 except BaseException as exc:failure=exc;report.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
 finally:
  try:
   for name,(v,p)in watched.items():
    path=Path(name);need(version(path)==v and pin(path.read_bytes())==p,'every whole admitted transport byte and current version unchanged')
   report['all_admitted_whole_bytes_and_current_physical_fields_unchanged']=True
  except BaseException as exc:failure=failure or exc;report['status']='FAIL_EXACT_CONTENT_RECOVERY';report['stability_error']=traceback.format_exc()
  report['archives']=archive_rows;report['complete_input_reads']=readrows;report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);(a.output/'REPORT.json').write_bytes(raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),objects=len(report.get('objects',[])),request=report.get('complete_request'),elapsed_seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
