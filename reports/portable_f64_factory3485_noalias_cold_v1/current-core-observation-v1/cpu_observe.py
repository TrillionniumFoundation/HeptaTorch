import hashlib,json,os,pathlib,sys,time
P=pathlib.Path
OUT=P('/tmp/heptatorch-noalias-pair-core-observation-c10d-v1')
assert not OUT.exists()
OUT.mkdir();os.chmod(OUT,0o755)
assert sys.version_info[:3]==(3,12,16)
allowed=sorted(os.sched_getaffinity(0));chosen=min(allowed)
def cpus(raw):
 out=set()
 for word in raw.split(','):
  if '-' in word:
   a,b=word.split('-');out.update(range(int(a),int(b)+1))
  elif word:out.add(int(word))
 return sorted(out)
def sample():
 text=P('/proc/stat').read_text();rows={}
 for line in text.splitlines():
  words=line.split()
  if words and words[0].startswith('cpu') and words[0][3:].isdigit():
   rows[int(words[0][3:])]=[int(x) for x in words[1:]]
 return {'monotonic_ns':time.monotonic_ns(),'unix_ns':time.time_ns(),'loadavg':P('/proc/loadavg').read_text(),'raw_proc_stat':text,'cpus':rows}
def processes():
 rows=[];errors=0
 for p in P('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   fields=dict(x.split(':',1) for x in (p/'status').read_text().splitlines() if ':' in x)
   if int(fields['Uid'].split()[1])!=os.geteuid():continue
   affinity=cpus(fields['Cpus_allowed_list'].strip());comm=fields['Name'].strip()
   if not ('python' in comm or 'compiler' in comm or 'heptatorch' in comm or affinity==[chosen]):continue
   raw=(p/'stat').read_text();end=raw.rfind(')');v=raw[end+2:].split()
   rows.append({'pid':int(p.name),'comm':comm,'affinity':affinity,'start_ticks':int(v[19]),'user_ticks':int(v[11]),'system_ticks':int(v[12]),'last_processor':int(v[36]),'state':v[0]})
  except (OSError,KeyError,ValueError):errors+=1
 return {'rows':rows,'raced_or_unreadable':errors}
before=processes();samples=[sample()]
for unused in range(4):
 time.sleep(1);samples.append(sample())
after=processes();usage=[]
for cpu in allowed:
 start=samples[0]['cpus'][cpu];end=samples[-1]['cpus'][cpu];delta=[b-a for a,b in zip(start,end)]
 total=sum(delta[:8]);idle=delta[3]+delta[4]
 usage.append({'cpu':cpu,'total_ticks':total,'idle_and_iowait_ticks':idle,'busy_fraction':None if total<=0 else (total-idle)/total})
old={(r['pid'],r['start_ticks']):r for r in before['rows']};running=[]
for row in after['rows']:
 prev=old.get((row['pid'],row['start_ticks']))
 if prev is not None:
  delta=row['user_ticks']+row['system_ticks']-prev['user_ticks']-prev['system_ticks']
  if delta>0:running.append(dict(row,observed_cpu_ticks_delta=delta))
exe=P(sys.executable).resolve();raw=exe.read_bytes()
assert len(raw)==13363368 and hashlib.sha256(raw).hexdigest()=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
result={'schema':'heptatorch.noalias3485.current-core-observation.v1','status':'PASS_CURRENT_READONLY_CPU_OBSERVATION_ONLY','python':str(exe),'python_sha256':hashlib.sha256(raw).hexdigest(),'self_pid':os.getpid(),'allowed_cpus':allowed,'original_reader_min_allowed_cpu':chosen,'affinity_was_changed':False,'original_limits_changed':False,'samples':samples,'processes_before':before,'processes_after':after,'observed_running_processes':running,'per_allowed_cpu_usage':usage,'historical605d_or6178_contention_not_inferred':True,'compiler_executed':False,'native_executed':False,'Torch_executed':False}
data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();path=OUT/'report.json'
with path.open('xb') as f:f.write(data)
path.chmod(0o644)
print(json.dumps({'status':result['status'],'path':str(path),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'min_cpu':chosen,'min_usage':next(x for x in usage if x['cpu']==chosen),'least_busy_legal_cpus':sorted(usage,key=lambda x:x['busy_fraction'])[:6],'running_processes':running},sort_keys=True))
