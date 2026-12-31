"""Publish fresh complete destination observations, preserving the entire prior custody.

This is a present full-read/entity-rebinding event. It does not assert an
observed historical copy, any cause of inode replacement, or SOURCE success.
The unchanged original existing-alias contract observes actual destinations.
"""
import copy,hashlib,json,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r56-current110-source147-controls-v4'
OUT=H+'/r56-current110-source147-current-entity-observation-v1'
CONFIG=dict(path=STAGE+'/MODEL_ENTITY_BINDING.json',bytes=1605,sha256='bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1')
RELATION=dict(path=STAGE+'/MODEL_ENTITY_RELOCATION.py',bytes=21986,sha256='d258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987')
DIAG=dict(path=H+'/r56-current110-source147-entity-diagnosis-v1/REPORT.json',bytes=3198745,sha256='a3d12381df076781bca685221f3f1fad878b5cca3465db5348076d3ce5c75799')
DIRECTORIES=dict(path=H+'/ai-current-source-inputs-v2/DIRECTORY_ALIASES.json',bytes=189465,sha256='3e807535114af9462dc6d5d943c6c4d8de29bdcfae8b4e2573084778376e3764')
ORIGINAL_CREATOR=dict(path=H+'/ai-current-source-inputs-v2/CONTROLLER.py',bytes=17610,sha256='f7804257b9354808728766d20f1572ac0b59fb1f43bd1d414d1b63f1104fc42e')
ORIGINAL_REQUEST=dict(path=H+'/ai-current-source-inputs-v2/REQUEST.json',bytes=2104,sha256='782980369007ea263d1893bfb306583588fe5a41d3c711f59e53797070ef9dd6')
ORIGINAL_RESULT=dict(path=H+'/ai-current-source-inputs-v2/REPORT.json',bytes=6437,sha256='2d213cd492d010f8eaa1e43a342162d956b638d5074ec6e8c8f3720f2789a9c9')
CHANGED_LOGICAL='/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/ef9b/candidate/source82/tools/current_runtime/source/runtime.hepta'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(90)
 started=time.monotonic_ns();cpu=time.process_time_ns()
 assert len(sys.argv)==2 and len(sys.argv[1])==64
 selfpath=Path(__file__).absolute();selfraw=selfpath.read_bytes();assert pin(selfraw)['sha256']==sys.argv[1]
 raw=Path(RELATION['path']).read_bytes();assert pin(raw)=={k:RELATION[k]for k in['bytes','sha256']}
 M=types.ModuleType('_unchanged_original300_relation');M.__file__=RELATION['path'];exec(compile(raw,M.__file__,'exec'),M.__dict__)
 controls=[]
 def read(r):
  body,e=M.stable_read(r['path'],r);controls.append(dict(row=r,entity=e));return body
 selfrow=dict(path=str(selfpath),**pin(selfraw));assert read(selfrow)==selfraw and read(RELATION)==raw
 relation=M.Relocation(CONFIG);oldconfig=relation.configuration;oldconfigraw=read(CONFIG)
 aliasraw=read(oldconfig['aliases']);aliases=M.parse(aliasraw)
 copyraw=read(oldconfig['copy_custody']);oldcopy=M.parse(copyraw)
 diagraw=read(DIAG);diag=M.parse(diagraw)
 directoryraw=read(DIRECTORIES);directories=M.parse(directoryraw)
 creatorraw=read(ORIGINAL_CREATOR);request_raw=read(ORIGINAL_REQUEST);result_raw=read(ORIGINAL_RESULT)
 original_request=M.parse(request_raw);original_result=M.parse(result_raw)
 assert original_result['custody']==oldconfig['copy_custody']and original_result['read_aliases']==oldconfig['aliases']
 assert original_result['status']=='PASS_ALL1046_COMPLETE_INPUTS_AND_ORIGINAL300_REAL_ENTITY_RELATIONS_ONLY'
 assert original_request['input_root']==M.INPUT_ROOT and original_request['old_aliases']==oldcopy['previous_aliases']
 assert diag['old_copy_custody']['whole_utf8'].encode()==copyraw and diag['old_destination_mismatch_count']==1
 assert diag['all1046_bytes_equal_original_pins']is True and diag['all1046_actual_entities_stable_across_two_complete_reads']is True
 assert len(aliases['aliases'])==1046 and len(relation.rows)==300 and len(relation.original_control_entities)==276
 expected={r['logical']['path']:r for r in diag['all1046_initial_reads']};assert len(expected)==1046
 oldrows={r['logical']['path']:r for r in oldcopy['rows']};assert len(oldrows)==300
 oldchanged=oldrows[CHANGED_LOGICAL];assert oldchanged['source_route']=='existing_logical_alias'
 assert oldchanged['logical']['bytes']==15647368 and oldchanged['logical']['sha256']=='bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff'
 assert [r['logical']['path']for r in diag['all_changed_destinations']]==[CHANGED_LOGICAL]
 out=M.path(OUT);assert not out.exists()and not any(p.is_symlink()for p in(out,*out.parents))
 first=[];first_by={}
 for item in aliases['aliases']:
  logical,actual=item['logical'],item['actual'];previous=expected[logical['path']]
  body,e=M.stable_read(actual['path'],actual)
  assert actual==previous['actual']and logical==previous['logical']and pin(body)==M.ident(logical)and e==previous['observed_actual_entity']
  r=dict(logical=logical,actual=actual,actual_entity=e,result=pin(body),whole_original_stable_read=True)
  assert logical['path']not in first_by;first_by[logical['path']]=r;first.append(r)
 assert sum(x['result']['bytes']for x in first)==249582537
 actualpaths={a['actual']['path']for a in aliases['aliases']};found=set()
 for p in Path(M.INPUT_ROOT+'/logical').rglob('*'):
  assert not p.is_symlink();s=p.lstat();assert stat.S_ISREG(s.st_mode)or stat.S_ISDIR(s.st_mode)
  if stat.S_ISREG(s.st_mode):assert s.st_nlink==1;found.add(str(p))
 assert found==actualpaths and len(found)==1046
 assert len(directories['directories'])==169 and len(directories['closed_scopes'])==10 and directories['complete_file_aliases']==oldconfig['aliases']
 for d in directories['directories']:
  p=M.path(d['actual']);assert p.is_dir()and not any(x.is_symlink()for x in(p,*p.parents))and str(p)==M.INPUT_ROOT+'/logical'+d['logical']
 closed=[]
 for scope in directories['closed_scopes']:
  p=M.path(scope['actual']);names=sorted(x.relative_to(p).as_posix()for x in p.rglob('*')if x.is_file())
  assert names==scope['expected_relative_files']==scope['actual_relative_files']and len(names)==scope['expected_count'];closed.append(copy.deepcopy(scope))
 final=[]
 for item in aliases['aliases']:
  logical,actual=item['logical'],item['actual'];body,e=M.stable_read(actual['path'],actual);before=first_by[logical['path']]
  assert e==before['actual_entity']and pin(body)==before['result']==M.ident(logical)
  final.append(dict(logical=logical['path'],actual=actual['path'],actual_entity=e,result=pin(body),whole_original_stable_read=True))
 newcopy=copy.deepcopy(oldcopy);changes=[]
 for i,r in enumerate(newcopy['rows']):
  p=r['logical']['path'];current=first_by[p];assert r['actual']==current['actual']and r['logical']==current['logical']
  if r['actual_entity']!=current['actual_entity']:
   changes.append(dict(json_path=['rows',i,'actual_entity'],logical=p,before=copy.deepcopy(r['actual_entity']),after=copy.deepcopy(current['actual_entity'])))
   r['actual_entity']=copy.deepcopy(current['actual_entity'])
 assert len(changes)==1 and changes[0]['logical']==CHANGED_LOGICAL
 assert {k for k in M.ACTUAL_FIELDS if changes[0]['before'][k]!=changes[0]['after'][k]}=={'st_ino','st_mode','st_mtime_ns','st_ctime_ns'}
 assert newcopy['actual_destination_host']==dict(uname=list(os.uname()),uid=os.getuid(),gid=os.getgid())
 inverse=copy.deepcopy(newcopy)
 for edit in reversed(changes):inverse['rows'][edit['json_path'][1]]['actual_entity']=edit['before']
 assert enc(inverse)==copyraw and set(newcopy)==set(oldcopy)and len({(r['actual_entity']['st_dev'],r['actual_entity']['st_ino'])for r in newcopy['rows']})==300
 relation.check_documents()
 for c in controls:assert M.stable_read(c['row']['path'],c['row'])[1]==c['entity']
 out.mkdir(mode=0o700)
 published=[]
 def put(name,body):
  body=body if type(body)is bytes else enc(body);p=out/name
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,'wb')as f:f.write(body);f.flush();os.fsync(f.fileno())
  rr=dict(path=str(p),**pin(body));back,e=M.stable_read(str(p),rr);assert back==body;published.append(dict(row=rr,entity=e));return rr
 newcopyrow=put('MODEL300_CURRENT_ENTITY_CUSTODY.json',newcopy)
 newconfig=copy.deepcopy(oldconfig);newconfig['copy_custody']=newcopyrow
 restored=copy.deepcopy(newconfig);restored['copy_custody']=oldconfig['copy_custody'];assert (json.dumps(restored,indent=2,allow_nan=False)+'\n').encode()==oldconfigraw
 newconfigrow=put('MODEL_ENTITY_BINDING.json',newconfig)
 fresh=M.Relocation(newconfigrow)
 assert len(fresh.rows)==300 and fresh.original_control_entities==relation.original_control_entities
 for p,r in fresh.rows.items():assert r['actual_entity']==first_by[p]['actual_entity']and r['actual']==first_by[p]['actual']and r['logical']==first_by[p]['logical']
 fresh.check_documents();relation.check_documents()
 for c in controls:assert M.stable_read(c['row']['path'],c['row'])[1]==c['entity']
 proof=dict(schema='heptatorch.actual-current-entity-rebinding-complete-inverse.v1',observation_kind='CURRENT_ENTITY_FULL_READ_REBINDING',observed_historical_copy_event=False,historical_entity_change_cause=None,old_copy_custody=dict(oldconfig['copy_custody'],whole_utf8=copyraw.decode()),new_copy_custody=newcopyrow,metadata_changes=changes,whole_inverse_restored_original=True,old_configuration=dict(CONFIG,whole_utf8=oldconfigraw.decode()),new_configuration=newconfigrow,configuration_changed_fields=['copy_custody'],configuration_whole_inverse_restored_original=True,read_aliases_unchanged=oldconfig['aliases'],source_custody_unchanged=oldconfig['origin_custody'],original300=300,original276_predicates_unchanged=True,original_nine_field_entity_reader_unchanged=RELATION,full_SOURCE_admission=None)
 proofrow=put('COMPLETE_ENTITY_REBINDING_INVERSE.json',proof)
 report=dict(schema='heptatorch.actual-complete1046-current-destination-observation.v1',status='PASS_ALL1046_CURRENT_FULL_READS_AND300_DESTINATION_OBSERVATIONS_ONLY',observation_kind='CURRENT_ENTITY_FULL_READ_REBINDING',controller=selfrow,original_relation=RELATION,original_creator=ORIGINAL_CREATOR,original_creator_request=ORIGINAL_REQUEST,original_creator_result=ORIGINAL_RESULT,contract_existing_alias_route='existing_logical_alias',prior_complete_diagnosis=DIAG,configuration=newconfigrow,custody=newcopyrow,whole_inverse=proofrow,initial_all1046_reads=first,final_all1046_reads=final,complete_file_count=1046,complete_bytes_per_read=249582537,total_input_bytes_read=499165074,original300_count=300,original300_bytes=97308752,original276_predicates_preserved=True,nine_actual_entity_fields=list(M.ACTUAL_FIELDS),unchanged_destination_entities=299,changed_destination_entities=changes,actual_complete_hierarchy_matches_aliases=True,complete_directory_count=169,original_closed_scopes=closed,whole_original_control_reads=controls,fresh_configuration_document_reads=fresh.document_reads,fresh_independent_binding_read=fresh.binding_read,published_before_report=published,old_custody_preserved=True,old_files_modified=False,observed_historical_copy_event=False,historical_entity_change_cause=None,source_model_or_compiler_executed=False,full_SOURCE_admission=None,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-started,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 body=enc(report);rr=put('REPORT.json',body);zr=put('REPORT.json.zlib',zlib.compress(body,9))
 fd=os.open(out,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 signal.alarm(0)
 print(json.dumps(dict(status=report['status'],report=rr,compressed=zr,custody=newcopyrow,configuration=newconfigrow,whole_inverse=proofrow,original1046=1046,original300=300,original276=276,changed_destination_entities=1,observed_historical_copy_event=False,full_SOURCE_admission=None),sort_keys=True),flush=True)
if __name__=='__main__':main()
