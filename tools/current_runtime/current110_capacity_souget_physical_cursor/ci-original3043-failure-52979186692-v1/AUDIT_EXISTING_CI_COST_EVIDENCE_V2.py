"""Extract only cost evidence that the original CI actually retained."""
from pathlib import Path
import collections,hashlib,json,re,resource,signal,time,zipfile
ROOT=Path(__file__).resolve().parent
BASE=Path('/dev/shm/heptatorch-physical-formal-failure-audit-v1/full-audit')
ZIP=Path('/tmp/heptatorch-physical-formal-failure-audit-v1/complete.zip')
JOB=Path('/tmp/heptatorch-physical-formal-failure-audit-v1/JOB.log')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(a,b):raise TimeoutError('existing cost evidence120second wall limit')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);start=time.monotonic()
 report_raw=(BASE/'REPORT.json').read_bytes();need(pin(report_raw)=={'bytes':39411,'sha256':'89bf003ec47fadbfaac5e6a1c2d88ab12778839cdf3291843cc0d86fb6256e08'},'whole actual complete ZIP/wire audit');report=json.loads(report_raw)
 owner_raw=(ROOT/'ACTUAL_COMPLETE_OWNER_AUDIT_REPORT.json').read_bytes();need(pin(owner_raw)=={'bytes':4887,'sha256':'4cbcfec48724169d9f58c66624e8a94302a31ddcb8e2e6da1f3c97730f7a0bfe'},'whole complete physical Owner audit');owner=json.loads(owner_raw)
 job=JOB.read_bytes();need(pin(job)=={'bytes':7935400,'sha256':'7ddb151f325c810e1f30373b49dc65ce9c8380aaa23db2fa737759e649250d6f'},'whole original JOB log')
 with ZIP.open('rb')as f:need({'bytes':ZIP.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}==report['archive'],'whole exact original ZIP')
 census=json.loads((BASE/'COMPLETE_ZIP_CENSUS.json').read_bytes())['members'];by={r['name']:r for r in census};readbacks={};fields=[];physical_time_fields=0;children=[];worker_scopes=[];workloads=[]
 metric=re.compile(r'cpu|rusage|(?:^|_)utime|(?:^|_)stime|elapsed|duration|seconds|timeout|timestamp|runtime.?max',re.I)
 limits=re.compile(r'quota|limit|timeout|nice|runtime.?max|memory.?max|address_space|task.?max|service_cpu',re.I)
 with zipfile.ZipFile(ZIP)as z:
  def read(n):
   raw=z.read(n);need(pin(raw)=={k:by[n][k]for k in('bytes','sha256')},'complete original metadata '+n);readbacks[n]=pin(raw);return raw
  def walk(value,path,name):
   nonlocal physical_time_fields
   if isinstance(value,dict):
    for k,v in value.items():walk(v,path+[k],name)
   elif isinstance(value,list):
    if any('version'in str(x).lower()for x in path):physical_time_fields+=1;return
    for i,v in enumerate(value):walk(v,path+[i],name)
   else:
    parts=[str(x)for x in path]
    if any(re.search(r'^[mac]time(?:_ns)?$',x)for x in parts):physical_time_fields+=1;return
    if any(metric.search(x)for x in parts):
     fields.append({'member':name,'JSON_path':path,'value':value,'classification':'configured_limit_or_resource_observation'if any(limits.search(x)for x in parts)else'existing_retained_value_requires_scope_of_member'})
  selected=sorted(n for n in by if n.endswith('.json')and(n.endswith('/CHILD.json')or n.startswith('original3043-')and '/result/reference/'not in n and '/owners/census-'not in n and not n.endswith('/owners/index.json')))
  for n in selected:
   d=json.loads(read(n));walk(d,[],n)
   if n.endswith('/CHILD.json'):
    children.append({'stage':n.split('/')[0],'member':n,'whole':readbacks[n],'elapsed_seconds':d.get('elapsed_seconds'),'exit_code':d.get('exit_code'),'scope':'entire stage child process','CPU_seconds':None,'CPU_usage_fields_present':[k for k in d if re.search(r'cpu|rusage|utime|stime',k,re.I)]})
  for client in ('matching','canonical'):
   p='original3043-'+client+'/';worker=json.loads(read(p+'result/WORKER_PROCESS.json'));child=json.loads(read(p+'CHILD.json'));observed=json.loads(read(p+'OBSERVED_LIMITS.json'))
   worker_scopes.append({'client':client,'whole_worker_process':readbacks[p+'result/WORKER_PROCESS.json'],'worker_elapsed_seconds':worker['elapsed_seconds'],'outer_child_elapsed_seconds':child['elapsed_seconds'],'outside_worker_elapsed_difference_seconds':child['elapsed_seconds']-worker['elapsed_seconds'],'timed_out':worker['timed_out'],'worker_exit_code':worker['exit_code'],'configured_worker_timeout_seconds':worker['timeout_seconds'],'CPU_seconds':None,'native_CPU_seconds':None,'replay_CPU_seconds':None,'Owner_capture_CPU_seconds':None,'service_CPU_quota':observed['service_CPU_quota'],'ancestor_CPU_limits':observed['ancestor_CPU_limits'],'meaning':'quota fields describe limits; no native/replay/Owner CPU timing is manufactured'})
  for s in report['sessions']:
   p=s['prefix'];index_name=p.replace('/replay/','/native/')+'owners/index.json';index=json.loads(read(index_name));replay=p+'full-owner-replay.json'
   measured=None;replay_record=None
   if p.endswith('/native/'):measured={'complete_observations':len(index),'sum_complete_raw_Owner_bytes':sum(x['length']for x in index),'evidence':'every complete original index record independently verified against full raw bytes and census'}
   elif replay in by:
    rr=json.loads(read(replay));need(rr['status']=='PASS'and rr['reads']==len(index),'complete original replay Owner record count')
    measured={'complete_observations':rr['reads'],'sum_complete_raw_Owner_bytes':sum(x['bytes']for x in rr['records']),'evidence':'complete original full-owner-replay records independently matched to native index'};replay_record=readbacks[replay]
   unique_names={p+'owners/'+x['raw']for x in index}if p.endswith('/native/')else set()
   work={'prefix':p,'complete_wire_events':s['events'],'complete_transport_present':s['transport']is not None,'actions':s['action_counts'],'request_stream':{k:by[p+'requests.frames.bin'][k]for k in('bytes','sha256')},'response_stream':{k:by[p+'responses.frames.bin'][k]for k in('bytes','sha256')},'whole_frame_events':{k:by[p+'frames.jsonl'][k]for k in('bytes','sha256')},'raw_Owner_observations':measured,'complete_replay_report':replay_record,'unique_native_Owner_compressed_files':len(unique_names)if unique_names else None,'unique_native_Owner_compressed_bytes':sum(by[n]['bytes']for n in unique_names)if unique_names else None,'native_Owner_watermarks':report['owner_watermark_summaries'].get(p.rstrip('/')),'phase_elapsed_seconds':None,'phase_CPU_seconds':None,'per_frame_time_seconds':None,'incomplete_replay_Owner_read_count_inferred':False}
   workloads.append(work)
  complete_meta_names=set(selected)|{n for n in readbacks if n.endswith('/owners/index.json')}
  need(complete_meta_names==set(readbacks),'all selected original metadata consumed')
 lines=job.decode().splitlines();cpu_line_pattern=re.compile(r'Consumed .*CPU|CPUUsageN|cpu\.stat|usage_usec|user_usec|system_usec|\butime\b|\bstime\b|\brusage\b',re.I)
 direct_cpu_lines=[{'line':i+1,'whole_utf8':line}for i,line in enumerate(lines)if cpu_line_pattern.search(line)]
 scope_fields=[x for x in fields if x['classification']!='configured_limit_or_resource_observation'];cpu_value_fields=[x for x in scope_fields if any(re.search(r'cpu|rusage|utime|stime',str(p),re.I)for p in x['JSON_path'])]
 result={'schema':'heptatorch.physical-failure.existing-CI-cost-evidence.v2','status':'PASS_COMPLETE_SELECTED_ORIGINAL_METADATA_AND_WORKLOAD_EVIDENCE','archive':report['archive'],'complete_archive_audit':pin(report_raw),'complete_Owner_audit':pin(owner_raw),'complete_JOB_log':pin(job),'all_selected_metadata_files':selected,'excluded_frozen_reference_data':[{'member':n,'whole':{k:by[n][k]for k in('bytes','sha256')},'reason':'previously frozen numerical oracle data; not a measurement of this current CI execution'}for n in sorted(by)if n.startswith('original3043-')and '/result/reference/'in n and n.endswith('.json')],'all_complete_metadata_readbacks':readbacks,'all_retained_time_or_resource_fields':fields,'physical_file_version_records_not_treated_as_timing_measurements':physical_time_fields,'stage_children':children,'original3043_worker_scopes':worker_scopes,'all8_session_workloads':workloads,'all_original_wire_events':sum(s['events']for s in report['sessions']),'original_cpu_usage_candidate_fields':cpu_value_fields,'original_JOB_direct_CPU_lines':direct_cpu_lines,'native_replay_Owner_wall_or_CPU_attribution':None,'source_of_missing_phase_measurements':'complete original transport records contain no elapsed or CPU fields; whole exact events contain only frame/request/response/status; no per-phase timing is recovered from absent final reports','new_native_or_CI_execution':False,'cross_run_speed_comparison_claimed':False,'elapsed_seconds':time.monotonic()-start}
 signal.alarm(0);raw=enc(result);target=ROOT/'EXISTING_CI_COST_EVIDENCE_REPORT_V2.json'
 with target.open('xb')as f:f.write(raw)
 need(target.read_bytes()==raw,'whole cost report readback');print(json.dumps({'status':result['status'],'report':pin(raw),'metadata_files':len(readbacks),'metric_fields':len(fields),'CPU_usage_candidate_fields':len(cpu_value_fields),'JOB_CPU_lines':len(direct_cpu_lines),'all_original_wire_events':result['all_original_wire_events'],'elapsed_seconds':result['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()
