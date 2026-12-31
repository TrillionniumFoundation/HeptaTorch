#!/usr/bin/env python3
"""Capture the fixed complete independent readback run metadata, logs and whole ZIP."""
import argparse,hashlib,json,os,re,stat,time,traceback,urllib.error,urllib.parse,urllib.request,zipfile
from pathlib import Path,PurePosixPath
REPO='TrillionniumFoundation/HeptaTorch';RUN=53015340656;JOB=164155012069;HEAD='84080c3b85bf70be2fa73ae957f016853b077487';ARTIFACT='scalar-complete-runtime-independent-readback-53015340656-1'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def parse(b):
 def pairs(rows):
  out={}
  for k,v in rows:need(k not in out,'duplicate official JSON key');out[k]=v
  return out
 return json.loads(b,object_pairs_hook=pairs)
def save(path,value):
 b=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,'whole saved official metadata inverse');return pin(b)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,request,fp,code,msg,headers,newurl):return None
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();need(not a.output.exists(),'fresh official source-run custody directory');a.output.mkdir(parents=True);out=a.output;started=time.monotonic();failure=None;result={};token=os.environ.get('GH_TOKEN');need(token and os.environ.get('GITHUB_REPOSITORY')==REPO,'authorized repository-scoped Actions token and repository')
 opener=urllib.request.build_opener(NoRedirect());requests=[]
 def api(path,label):
  need(path.startswith('/repos/'+REPO+'/actions/')and '..'not in path,'fixed repository API path');url='https://api.github.com'+path;req=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'HeptaTorch-fixed-complete-readback'})
  with opener.open(req,timeout=60)as response:need(response.status==200,'complete official API response');raw=response.read(16777217);need(len(raw)<=16777216,'bounded full metadata response');headers={k:response.headers.get(k)for k in('Content-Length','ETag','X-GitHub-Request-Id','Link')}
  (out/(label+'.json')).write_bytes(raw);need((out/(label+'.json')).read_bytes()==raw,'whole official JSON response inverse');value=parse(raw);requests.append({'path':path,'output':label+'.json','body':pin(raw),'response_headers':headers});return value,headers
 def pages(path,key,label):
  all_rows=[];page=1;expected=None
  while True:
   value,headers=api(path+('&'if'?'in path else'?')+'per_page=100&page='+str(page),label+'-page'+str(page));need(type(value['total_count'])is int,'actual complete collection count')
   if expected is None:expected=value['total_count']
   need(value['total_count']==expected,'stable full official collection count');all_rows.extend(value[key])
   if 'rel="next"'not in(headers.get('Link')or''):break
   page+=1;need(page<=100,'bounded complete pagination')
  need(len(all_rows)==expected and len({r['id']for r in all_rows})==expected,'all distinct official collection records');return all_rows
 def download(path,target,maximum,expected_size=None,expected_sha=None):
  req=urllib.request.Request('https://api.github.com'+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'HeptaTorch-fixed-complete-readback'})
  try:response=opener.open(req,timeout=60)
  except urllib.error.HTTPError as e:
   need(e.code in(301,302,303,307,308),'official archive/log redirect status');destination=e.headers.get('Location');u=urllib.parse.urlsplit(destination);need(u.scheme=='https'and not u.username and not u.password and u.hostname and any(u.hostname.endswith(s)for s in('.blob.core.windows.net','.amazonaws.com','.githubusercontent.com','.actions.githubusercontent.com')),'authorized artifact/log storage redirect')
   request_identity={'api_path':path,'redirect_status':e.code,'redirect_host':u.hostname,'signed_redirect_sha256':hashlib.sha256(destination.encode()).hexdigest()};response=urllib.request.urlopen(urllib.request.Request(destination,headers={'User-Agent':'HeptaTorch-fixed-complete-readback'}),timeout=60)
  else:request_identity={'api_path':path,'redirect_status':None,'response_status':response.status}
  count=0;digest=hashlib.sha256();partial=target.with_suffix(target.suffix+'.partial')
  with response,partial.open('xb')as stream:
   need(response.status==200,'whole official binary download status')
   while True:
    block=response.read(1048576)
    if not block:break
    count+=len(block);need(count<=maximum,'bounded complete artifact/log stream');stream.write(block);digest.update(block)
   stream.flush();os.fsync(stream.fileno())
  if expected_size is not None:need(count==expected_size,'complete official artifact byte count')
  if expected_sha is not None:need(digest.hexdigest()==expected_sha,'complete official artifact SHA256')
  need(pin(partial.read_bytes())=={'bytes':count,'sha256':digest.hexdigest()},'whole downloaded file EOF readback');os.replace(partial,target);row={**request_identity,'file':target.name,'bytes':count,'sha256':digest.hexdigest(),'complete_EOF':True,'authorization_forwarded_to_storage':False};requests.append(row);return row
 try:
  run,_=api('/repos/'+REPO+'/actions/runs/'+str(RUN),'RUN');need(run['id']==RUN and run['run_attempt']==1 and run['head_sha']==HEAD and run['path']=='.github/workflows/scalar-result-runtime-readback.yml'and run['event']=='push'and run['repository']['full_name']==REPO,'exact original official source run/head/workflow/repository');need(run['status']=='completed','sole actual source run must finish before readback')
  jobs=pages('/repos/'+REPO+'/actions/runs/'+str(RUN)+'/jobs','jobs','JOBS');need(len(jobs)==1 and jobs[0]['id']==JOB and jobs[0]['run_id']==RUN and jobs[0]['name']=='scalar-runtime-readback'and jobs[0]['status']=='completed','exact complete official original job')
  all_artifacts=pages('/repos/'+REPO+'/actions/runs/'+str(RUN)+'/artifacts','artifacts','ARTIFACTS');matches=[r for r in all_artifacts if r['name']==ARTIFACT];need(len(matches)==1,'one exact complete runtime artifact');artifact=matches[0];need(artifact['expired']is False and artifact['workflow_run']['id']==RUN and artifact['workflow_run']['head_sha']==HEAD and 0<artifact['size_in_bytes']<=2147483648,'actual available same-run artifact identity');digest=artifact.get('digest');need(isinstance(digest,str)and re.fullmatch('sha256:[0-9a-f]{64}',digest),'official artifact full SHA256 digest required');need(artifact['id']==18355874644 and artifact['size_in_bytes']==144870543 and digest=='sha256:709c14c89e815b6cb21dae89c9f93251d318bbffe66c93e3012b4bc3d3aa32eb','exact fixed official independent-readback artifact')
  zip_row=download('/repos/'+REPO+'/actions/artifacts/'+str(artifact['id'])+'/zip',out/'COMPLETE_READBACK_RUN.zip',2147483648,artifact['size_in_bytes'],digest.split(':',1)[1]);log_row=download('/repos/'+REPO+'/actions/jobs/'+str(JOB)+'/logs',out/'COMPLETE_READBACK_JOB.log',268435456)
  archive={k:zip_row[k]for k in('bytes','sha256')};members=[];names=set();decoded=0;root=out/'artifact';root.mkdir()
  with zipfile.ZipFile(out/'COMPLETE_READBACK_RUN.zip')as z:
   for info in z.infolist():
    name=PurePosixPath(info.filename);need(info.filename==str(name)and not name.is_absolute()and'..'not in name.parts and '\\'not in info.filename and not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16)and info.filename not in names,'all unique ordinary canonical artifact files');names.add(info.filename);decoded+=info.file_size;need(decoded<=2147483648,'bounded whole artifact decoded bytes');raw=z.read(info);need(len(raw)==info.file_size,'every complete member CRC and EOF');members.append({'path':info.filename,**pin(raw),'git_blob_sha':git(raw),'CRC32':info.CRC,'compressed_bytes':info.compress_size})
    target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as stream:stream.write(raw)
    need(target.read_bytes()==raw,'whole extracted original member inverse')
  census={'archive':archive,'member_count':len(members),'decoded_bytes':decoded,'members':members,'all_member_CRC_SHA256_GitSHA_EOF_checked':True};census_pin=save(out/'CENSUS.json',census)
  binding={'schema':'heptatorch.scalar-result.actual-independent-readback-artifact-binding.v1','run_id':RUN,'job_id':JOB,'run_attempt':1,'head':HEAD,'artifact_id':artifact['id'],'artifact_name':artifact['name'],'official_artifact':artifact,'archive':archive,'census':census_pin,'complete_job_log':{k:log_row[k]for k in('bytes','sha256')},'metadata_files':{r['output']:r['body']for r in requests if'output'in r},'all_archive_members_full_read':True,'physical_versions_are_current_readback_only':True,'native_executed':False};save(out/'ACTUAL_RUN_BINDING.json',binding)
  result={'status':'PASS_COMPLETE_OFFICIAL_FIXED_READBACK_CUSTODY','binding':pin((out/'ACTUAL_RUN_BINDING.json').read_bytes()),'archive':archive,'members':len(members),'decoded_bytes':decoded,'source_run_conclusion':run['conclusion'],'source_job_conclusion':jobs[0]['conclusion']}
  need(run['conclusion']==jobs[0]['conclusion']=='success'and all(s['conclusion']=='success'for s in jobs[0]['steps']),'all actual source job steps must succeed before positive semantic readback')
 except BaseException:failure=traceback.format_exc()
 save(out/'OFFICIAL_REQUEST_CUSTODY.json',requests);report={'schema':'heptatorch.scalar-result.complete-official-runtime-download.v1','status':'FAIL_COMPLETE_OFFICIAL_RUNTIME_CUSTODY'if failure else result['status'],'error':failure,'result':result,'elapsed_seconds':time.monotonic()-started,'source_run':RUN,'source_head':HEAD,'native_executed':False,'Torch_executed':False,'signed_storage_urls_saved':False,'runtime_qualified':False};save(out/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(failure is not None)
if __name__=='__main__':raise SystemExit(main())
