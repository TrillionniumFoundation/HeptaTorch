#!/usr/bin/env python3
"""Join actual2912 completed gates and immutable per-group Library checkpoints."""
import hashlib,json,os
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-fiveaxis2912-original876-v1')
EXEC=ROOT/'execution-v1'
CP=Path('/dev/shm/heptatorch-fiveaxis2912-checkpoints')
OUT=CP/'final-join-source-v1'
SRC='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'
ELF='9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd'
GROUPS={'special48':48,'strided72':72,'rankn96':96,'zero_rank72':72,'zero_axis120':120,'inline_view216':216,'outer_nan96':96,'multiplezero96':96}
def need(x,m):
 if not x:raise AssertionError(m)
def load(p):return json.loads(Path(p).read_text())
def ident(p):
 p=Path(p)
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'bytes':p.stat().st_size,'sha256':h}
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def terminal(t,scope):
 need(t['exit_code']==0 and t['stdout_EOF'] is True and t['stderr_EOF'] is True,scope+' clean exit and EOF')
 need(not t.get('timed_out',False) and not t.get('forced_cleanup',False),scope+' no timeout or forced cleanup')
 need(t.get('stderr_bytes',t.get('stderr',{}).get('bytes',0))==0,scope+' empty stderr')
 need(not t.get('cleanup_errors',[]) and not t.get('running_descendants_after_cleanup',[]),scope+' cleanup')
OUT.mkdir(exist_ok=False)
q=load(EXEC/'qualification.json');q816=load(EXEC/'original816/qualification.json');s816=load(EXEC/'original816/groups/summary.json')
need(q['status']=='PASS_ACTUAL2912_COMPLETE_ORIGINAL876_UNCHANGED_PREDICATES' and q['cases']==876 and q['frames']==35892 and q['owner_observations']==130764,'complete actual876')
need(q['source_sha256']==SRC and q['native_sha256']==ELF and q['functions']==2912 and q['objects']==55 and q['native_processes']==56 and q['outside_inputs']==17,'full actual image identity')
need(q['complete_build_before_after_equal'] and q['all_original_source_inverses_and_full_Owner_predicates_preserved'],'full original predicates')
need(q['prior_qualification_transferred'] is False and q['old_UNKNOWN_jobs_restarted'] is False and q['full_PyTorch_rewrite_complete'] is False,'truthful scope')
tool=load(ROOT/'original876-tool-terminal.json')
need(tool['original_session_id']==89426 and tool['authoritative_poll_result']['exit_code']==0 and tool['authoritative_poll_result']['chunk_id']=='08e01f','exact sole tool terminal')
for t in q['terminals']:terminal(t,'original876 outer')
for pair in [('complete-build-binding-before.json','complete-build-binding-after.json'),('source-inputs-before.json','source-inputs-after.json')]:
 need((EXEC/pair[0]).read_bytes()==(EXEC/pair[1]).read_bytes(),'complete before/after '+pair[0])
need(q816['cases']==s816['cases']==816 and q816['frames']==s816['frames']==33372 and q816['owner_snapshots']==s816['owner_snapshots']==121224,'816 aggregate join')
terminal(q816['terminal'],'original816 original pidfd')
need(set(x['population'] for x in s816['populations'])==set(GROUPS),'exact 8 populations')
populations=[]
for name,cases in GROUPS.items():
 base=EXEC/'original816/groups'/name
 s=load(base/'result/summary.json');r=load(base/'complete-owner-readback.json')
 need(s==next(x for x in s816['populations'] if x['population']==name),'original population exact whole summary')
 need(r==next(x for x in s816['complete_owner_readback'] if x['population']==name),'original complete Owner reader exact whole result')
 need(s['cases']==cases and s['source_sha256']==SRC and s['native_sha256']==ELF,'population identity')
 need(s['status']=='PASS_ACTUAL2912_UNCHANGED_ORIGINAL_POPULATION' and s['all_inputs_unchanged'] and s['complete2912_binding_before_after'] and s['unchanged_original_supervisor_and_fixture'],'unchanged original gate')
 need(ident(base/'result/native-v1/report.json')==s['original_report'],'complete actual report bytes')
 need(r['all_paths_lengths_SHA256_GZIP_CRC_and_EOF_verified'] and r['owner_observations']==s['owner_snapshots'] and r['logical_referenced_bytes']==s['owner_logical_bytes'],'complete Owner join')
 terminal(load(base/'process/terminal.json'),name)
 populations.append({'population':name,'cases':cases,'frames':s['frames'],'owner_observations':s['owner_snapshots'],'owner_logical_bytes':s['owner_logical_bytes'],'unique_owner_capsules':r['unique_capsules'],'all_unique_expanded_owner_bytes':r['unique_expanded_bytes'],'complete_original_report':s['original_report'],'summary':ident(base/'result/summary.json'),'complete_owner_reader':ident(base/'complete-owner-readback.json')})
need(sum(x['cases'] for x in populations)==816 and sum(x['frames'] for x in populations)==33372 and sum(x['owner_observations'] for x in populations)==121224,'all group totals')
archives=[]
for key in ['inputs-v1','original-four-v1','original56-v1']+[name+'-v1' for name in GROUPS]:
 base=CP/key;ready=load(base/'archive-ready.json');receipt=load(base/'library-receipt.json')['structuredContent'];post=load(base/'library-post-create-readback.json')
 need(receipt['status']=='succeeded' and post['status']=='PASS_LIBRARY_CREATE_AND_COMPLETE_ORIGINAL_MEMBER_POSTCREATE_READBACK','successful Library preservation '+key)
 need(receipt['file_size_bytes']==ready['bytes']==post['bytes'] and ready['sha256']==post['sha256'],'exact archive '+key)
 need(receipt['library_file_id']==post['library_file_id'] and receipt['file_id']==post['file_id'],'exact Library identity '+key)
 need(post['all_member_bytes_modes_types_links_sha256'] and post['ZIP_and_gzip_CRC_EOF'],'complete archive read '+key)
 need(post['tar_entries']==ready['entries'] and post['tar_files']==ready['files'] and post['raw_file_bytes']==ready['raw_file_bytes'],'complete census '+key)
 p=Path(ready['path']);need(ident(p)=={'bytes':ready['bytes'],'sha256':ready['sha256']},'whole immutable ZIP '+key)
 need(os.getxattr(p,'user.library-file-id').decode()==receipt['library_file_id'],'official local identity '+key)
 if key.removesuffix('-v1') in GROUPS:
  spec=load(CP/(key.removesuffix('-v1')+'-spec.json'))
  group=EXEC/'original816/groups'/key.removesuffix('-v1')
  need(str(group) in spec['roots'].values(),'complete group directory included, not reports only')
 archives.append({'key':key,'name':receipt['file_name'],'library_file_id':receipt['library_file_id'],'file_id':receipt['file_id'],'version':receipt['current_version_number'],'bytes':post['bytes'],'sha256':post['sha256'],'entries':post['tar_entries'],'files':post['tar_files'],'raw_file_bytes':post['raw_file_bytes'],'receipt':ident(base/'library-receipt.json'),'complete_postcreate_readback':ident(base/'library-post-create-readback.json')})
fresh=load(Path('/dev/shm/heptatorch-fiveaxis2912-fourgate-v1/qualification.json'))
need(fresh['source_sha256']==SRC and fresh['native_sha256']==ELF,'new four same image')
need(fresh.get('cases')==4,'new four exact cases')
report={'schema':'heptatorch.actual2912.original876.complete-library-join.v1','status':'PASS_ACTUAL2912_ORIGINAL876_COMPLETE_RAW_AND_LIBRARY_JOIN','source_sha256':SRC,'native_sha256':ELF,'functions':2912,'objects':55,'native_processes':56,'outer_inputs':17,'original876_cases':876,'original876_frames':35892,'original876_owner_observations':130764,'original816_cases':816,'original816_owner_logical_bytes':84168081792,'original816_unique_owner_capsules':sum(x['unique_owner_capsules'] for x in populations),'original816_all_unique_expanded_owner_bytes':sum(x['all_unique_expanded_owner_bytes'] for x in populations),'populations':populations,'archives':archives,'complete876_qualification':ident(EXEC/'qualification.json'),'complete816_qualification':ident(EXEC/'original816/qualification.json'),'actual_tool_terminal':tool,'new_five_axis_four':ident('/dev/shm/heptatorch-fiveaxis2912-fourgate-v1/qualification.json'),'same_image_bounded_cases_including_separate_new_four':880,'same_image_bounded_frames_including_separate_new_four':36060,'same_image_bounded_owner_observations_including_separate_new_four':131400,'all_original_predicates_unchanged':True,'all_original_cases_actually_executed_on_this_image':True,'all_eight_complete_Owner_populations_read':True,'all_eleven_checkpoint_archives_Library_created_and_full_member_postread':True,'new_numeric_execution_in_this_join':False,'old_UNKNOWN_jobs_restarted':False,'prior_qualification_transferred':False,'complete_private17467_environment_claimed':False,'full_PyTorch_rewrite_complete':False}
write(OUT/'join.json',report)
roots={'join':str(OUT),'actual-run.py':str(ROOT/'run.py'),'actual-tool-terminal.json':str(ROOT/'original876-tool-terminal.json'),'execution/processes':str(EXEC/'processes'),'original816/process':str(EXEC/'original816/process'),'original816/groups/summary.json':str(EXEC/'original816/groups/summary.json')}
for p in sorted(EXEC.iterdir()):
 if p.is_file():roots['execution/'+p.name]=str(p)
for p in sorted((EXEC/'original816').iterdir()):
 if p.is_file():roots['original816/'+p.name]=str(p)
for name in GROUPS:
 base=EXEC/'original816/groups'/name
 for suffix in ['result/summary.json','result/native-v1/report.json','complete-owner-readback.json']:
  roots['original816/groups/'+name+'/'+suffix]=str(base/suffix)
for a in archives:
 base=CP/a['key']
 for name in ['archive-ready.json','library-receipt.json','library-post-create-readback.json']:
  roots['checkpoints/'+a['key']+'/'+name]=str(base/name)
for key,base in [('cold',Path('/dev/shm/heptatorch-fiveaxis2912-cold-preservation-v2')),('new-four',Path('/dev/shm/heptatorch-fiveaxis2912-fourgate-preservation-v1'))]:
 for name in ['library-receipt.json','library-post-create-readback.json']:
  p=base/name
  need(p.is_file(),'prior complete checkpoint '+str(p));roots['prior-checkpoints/'+key+'/'+name]=str(p)
roots['producer/join.py']=str(Path(__file__).resolve())
roots['producer/library-postcreate-reader.py']='/dev/shm/heptatorch-fiveaxis2912-fourgate-preservation-v1/library-postcreate-reader.py'
write(CP/'final-join-spec.json',{'name':'HeptaTorch_FiveAxis2912_Original876_FinalJoin_AndAllLibraryReceipts_v1','scope':'Complete final actual876 coordinator and original816 final joins, all outer original processes and full before/after source/build bindings. The eleven distinct already-saved Library archives retain all complete original fixture/reference/process/response/Owner raw; this join creates no new numeric qualification and restarts no UNKNOWN job. Separate newfive4 on the same image makes the bounded current total880, not full PyTorch compatibility.','roots':roots})
print(json.dumps({k:report[k] for k in ['status','original876_cases','original876_frames','original876_owner_observations','original816_unique_owner_capsules','original816_all_unique_expanded_owner_bytes','same_image_bounded_cases_including_separate_new_four']}))
