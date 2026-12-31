#!/usr/bin/env python3
"""Read every byte of the original successful capacity-application artifact."""
import argparse,base64,hashlib,io,json,resource,signal,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def ident(x):return {k:x[k]for k in ('bytes','sha256')}
def main():
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--output',type=Path,required=True);q=p.parse_args()
 need(not q.output.exists(),'fresh result directory')
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 t=time.monotonic();cpu=time.process_time();raw=q.zip.read_bytes()
 archive={'bytes':73749709,'sha256':'aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd'}
 need(pin(raw)==archive,'complete original artifact')
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  names=z.namelist();infos=z.infolist()
  need(len(names)==len(set(names))==12075 and not any(i.is_dir()for i in infos),'all unique regular original members')
  need(all(not PurePosixPath(n).is_absolute()and '..'not in PurePosixPath(n).parts for n in names),'safe complete paths')
  c=json.loads(z.read('_capacity-collection/REPORT.json'));invraw=z.read('_capacity-collection/COMPLETE_ARTIFACT_INVENTORY.json');inv=json.loads(invraw)
  need(pin(invraw)==ident(c['complete_inventory']),'collector entire inventory binding')
  need(pin(invraw)=={'bytes':9622955,'sha256':'3f0e7b942c444ff58b7c2b2594f738bd160ce8025bcec8c1641b7477675cbd59'},'exact inventory')
  need(c['run_id']=='52901716347'and c['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6','actual run/source binding')
  need(inv['all_files_complete_EOF']and inv['second_snapshot_equal']and inv['excluded_only_collector_owned_directory']=='_capacity-collection','complete quiescent original inventory')
  allrows=[];inventoried=0;inventory_bytes=0
  need(set(inv['files'])=={n for n in names if not n.startswith('_capacity-collection/')},'every original noncollector member in census')
  for i in infos:
   b=z.read(i);r={'name':i.filename,**pin(b),'git_blob_sha1':git(b),'crc32':zlib.crc32(b)&0xffffffff}
   need(r['crc32']==i.CRC,'every original CRC '+i.filename)
   if i.filename in inv['files']:
    v=inv['files'][i.filename]
    need(pin(b)==ident(v)and r['git_blob_sha1']==v['git_blob_sha1'],'original complete SHA identities '+i.filename)
    need(v['EOF']and v['version_before']==v['version_after'],'original stable metadata and EOF '+i.filename)
    inventoried+=1;inventory_bytes+=len(b)
   allrows.append(r)
  need(inventoried==inv['file_count']==c['file_count']==12018,'complete noncollector population')
  need(inventory_bytes==inv['total_bytes']==c['total_bytes']==510974291,'all inventory bytes')
  need(sum(r['bytes']for r in allrows)==520661228,'all raw original member bytes')
  root=PurePosixPath(c['root'])
  def bound(v):
   n=str(PurePosixPath(v['path']).relative_to(root));b=z.read(n);need(pin(b)==ident(v),'complete inner binding '+n);return b
  stages=[]
  need(len(c['stages'])==13 and not c['service_observation_errors_before']and not c['service_observation_errors_after'],'all stage/service records')
  for s in c['stages']:
   r=json.loads(bound(s['report']))
   need(s['directory_exists']and s['final_report_exists']and s['raw_service_launch_complete']and s['recorded_error']is None,'complete executed stage '+s['stage'])
   need(s['recorded_head']==c['head']and s['recorded_status']==r['status']and r['status'].startswith('PASS_'),'exact successful stage '+s['stage'])
   launch=s['raw_service_launch'];need(launch['observed_exit_code']==0 and int(bound(launch['exit_code']))==0,'actual stage return '+s['stage'])
   bound(launch['stdout']);bound(launch['stderr'])
   stages.append({'stage':s['stage'],'status':r['status'],'complete_report':ident(s['report']),'exit_code':0})
  observations=[]
  for when in ('before','after'):
   os=json.loads(bound(c['service_observations_'+when]))
   need(len(os)==13 and {o['stage']for o in os}=={s['stage']for s in c['stages']},'all service observations '+when)
   for o in os:
    stdout=bound(o['stdout']);bound(o['stderr'])
    properties=dict(line.split('=',1)for line in stdout.decode().splitlines()if '='in line)
    need(properties==o['properties']and o['exit_code']==0 and o['quiescent']and all(g['quiescent']for g in o['groups']),'exact quiescent service '+when+'/'+o['stage'])
    need(properties['MainPID']=='0'and properties['ActiveState']=='inactive','no remaining stage process '+when+'/'+o['stage'])
   observations.append({'when':when,'services':len(os),'all_quiescent':True,'all_raw_properties_equal':True})
  binaries={}
  for role,path,want in [('baseline','native/result/cold/heptatorch',{'bytes':16756736,'sha256':'8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}),('candidate','capacity-native/result/cold/heptatorch',{'bytes':16748544,'sha256':'081a981fc1fc146e03eae0fb581a47a9d248b3876a43b96f84c6ce8d8b48dfa6'})]:
   b=z.read(path);need(pin(b)==want,'entire '+role+' linked image');binaries[role]={'path':path,**pin(b),'headroom_bytes':16777216-len(b)}
 need(q.zip.read_bytes()==raw,'complete original archive reread unchanged')
 census=enc({'schema':'heptatorch.capacity-success.root-complete-member-census.v1','artifact':archive,'members':allrows});packed=zlib.compress(census,9)
 report={'schema':'heptatorch.capacity-applications.success.root-whole-archive.v1','status':'PASS_COMPLETE_ORIGINAL_ARCHIVE_CUSTODY','run_id':52901716347,'head':'b6bbc25ef118ae630be1dc510a77444eba1cb8a6','artifact':archive,'whole_original_members':len(allrows),'whole_original_member_bytes':520661228,'noncollector_original_members':inventoried,'noncollector_original_member_bytes':inventory_bytes,'all_original_CRC_SHA256_GitSHA1_recomputed':True,'all_original_integer_metadata_compared_losslessly':True,'all_original_noncollector_version_pairs_equal':True,'stages':stages,'service_observations':observations,'native_images':binaries,'census':pin(census),'compressed_census':pin(packed),'new_native_executed':False,'new_full_SOURCE_qualification':None,'new_original3043_qualification':None,'elapsed_seconds':time.monotonic()-t,'cpu_seconds':time.process_time()-cpu,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 q.output.mkdir();(q.output/'ROOT_REPORT.json').write_bytes(enc(report));(q.output/'WHOLE_CENSUS.json.zlib').write_bytes(packed)
 envelope={'schema':'heptatorch.capacity-success.root-census-transport.v1','decoded':pin(census),'compressed':pin(packed),'data_base64':base64.b64encode(packed).decode()}
 (q.output/'WHOLE_CENSUS_ENVELOPE.json').write_bytes(enc(envelope));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
