from pathlib import Path
import base64,gzip,hashlib,json,zipfile
R=Path(__file__).resolve().parent;O=R/'cpu-publication-v1';O.mkdir()
P='reports/portable_f64_factory3485_noalias_cold_v1/current-core-observation-v1/'
Q='reports/portable_f64_factory3485_noalias_cold_v1/isolated-pair-reader-v2/actual-execution-v1/'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def js(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
files=[]
def add(n,b):files.append({'path':n,'bytes':len(b),'sha256':sha(b),'git_blob_sha1':git(b),'mode':'100644','content':base64.b64encode(b).decode(),'encoding':'base64'})
names=['cpu_observe.py','cpu-observation-request.json','cpu-observation-launch.json','cpu-observation-terminal.json','cpu-observation-streams.json','cpu-observation-streams-tail.json','cpu-observation-report.json']+[('cpu-report-chunk-%03d.json'%i) for i in range(6)]
report=json.loads((R/'cpu-observation-report.json').read_bytes());terminal=json.loads((R/'cpu-observation-terminal.json').read_bytes())
assert terminal['exit_code']==0 and terminal['output_complete'] and terminal['output_durable']
streams=[json.loads((R/n).read_bytes()) for n in ['cpu-observation-streams.json','cpu-observation-streams-tail.json']]
stdout=b''.join(bytes.fromhex(s['stdout']['bytes_hex']) for s in streams)
assert len(stdout)==terminal['log_bytes']['stdout']['seen']==20636
assert streams[0]['stdout']['offset']==0 and streams[1]['stdout']['offset']==streams[0]['stdout']['next_offset']==16384 and streams[1]['stdout']['eof']
assert all(s['stderr']['bytes_hex']=='' and s['stderr']['eof'] for s in streams)
assert json.loads(stdout)['sha256']==sha((R/'cpu-observation-report.json').read_bytes())
members=[];archive=O/'complete-originals.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for n in names:
  b=(R/n).read_bytes();info=zipfile.ZipInfo(n,(1980,1,1,0,0,0));info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b);members.append({'path':n,'bytes':len(b),'sha256':sha(b)})
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and z.namelist()==names
 for m in members:assert sha(z.read(m['path']))==m['sha256']
for n in names[:6]:add(P+n,(R/n).read_bytes())
add(P+'report.json.gz',gzip.compress((R/'cpu-observation-report.json').read_bytes(),mtime=0))
add(P+'complete-originals.zip',archive.read_bytes())
add(P+'complete-originals-manifest.json',js({'members':members,'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),'crc_and_complete_members_verified':True}))
add(P+'stdout',stdout);add(P+'stderr',b'')
add(P+'observation.json',js({'status':'ACTUAL_CURRENT_READONLY_OBSERVATION','job_id':terminal['job_id'],'interval_seconds':(report['samples'][-1]['monotonic_ns']-report['samples'][0]['monotonic_ns'])/1e9,'default_cpu':report['original_reader_min_allowed_cpu'],'usage':report['per_allowed_cpu_usage'],'active_singleton_default_core':[r for r in report['observed_running_processes'] if r['affinity']==[report['original_reader_min_allowed_cpu']]],'past_contention_not_inferred':True,'source_checks_or_limits_modified':False,'current_pair_selected_original_default_core':True}))
add(P+'prepare-publication.py',Path(__file__).read_bytes())
for n in ['isolated-pair-request.json','isolated-pair-launch.json']:add(Q+n,(R/n).read_bytes())
(O/'upload.json').write_bytes(js(files));print(json.dumps({'files':len(files),'bytes':sum(x['bytes'] for x in files),'archive_bytes':archive.stat().st_size},sort_keys=True))
