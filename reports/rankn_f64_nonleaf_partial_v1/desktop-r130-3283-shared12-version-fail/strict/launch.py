import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
data=json.loads(sys.stdin.read())
R=Path('/data/heptatorch-native-gap-r5-partial3283-shared12-strict-r130-v1');R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete file')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'complete stable input');return b
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
source={}
for scope,record in data['comparators'].items():
 basis,current=record['basis'],record['compare']
 text=basis
 for before,after,count in record['edits']:
  need(text.count(before)==count,'whole source edit count');text=text.replace(before,after)
 need(text==current,'entire original comparator derivation')
 for before,after,count in reversed(record['edits']):
  need(text.count(after)==count,'whole source inverse count');text=text.replace(after,before)
 need(text==basis,'every original comparator byte recovered');ast.parse(current)
 for filename,raw in [('basis-'+scope+'.py',basis),('compare-'+scope+'.py',current),('inverse-'+scope+'.json',json.dumps(record['edits'],sort_keys=True,indent=2)+'\n')]:
  (R/filename).write_text(raw);source[filename]=pin(read(R/filename))
save(R/'source-index.json',source)
process=Path('/data/heptatorch-native-gap-r5-suffix3238-r126-v2/source/tests/rankn_nonleaf_f64_probe_v1/observer-basis/process.py')
need(pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process supervisor')
sp=importlib.util.spec_from_file_location('partial3283_original_strict_process',process);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
rows=[]
for spec in data['scopes']:
 label=spec['scope'];D=R/('process-'+label);D.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(R/('compare-'+label+'.py')),'--native',spec['native'],
  '--reference',spec['reference'],'--reference-source',spec['reference_source'],
  '--output',str(R/('strict-'+label)),'--source-sha256','a81e3931acac43c9d7d3b75e2832989886f8a70f9214e56c28646d31fa2d173b',
  '--native-sha256','60a566bc225971cb5cd3c4c0b53d65df8bf2cce7aa520410e94162be24df394e',
  '--reference-sha256',spec['reference_sha256'],'--functions','3283',
  '--build-label','/data/heptatorch-native-gap-r5-partial3283-r127-v1/cold3283']
 save(D/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=900))
 t=M.execute(argv,D,900,cwd=R,mirror_stderr=False);save(D/'terminal.json',t)
 need(t['exit_code'] in (0,1) and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['running_descendants_after_cleanup'] and not t.get('timed_out'),'complete original strict process '+label)
 raw=read(R/('strict-'+label)/'report.json');report=json.loads(raw)
 need(t['exit_code']==int(bool(report['differences'])) and report['cases_observed']==spec['cases'] and report['completed_cases']==12 and len(report['functionality_incomplete'])==8 and report['version6_cases_qualified'] is False,'complete actual scope and all numerical differences retained')
 summary={k:report[k] for k in ('status','cases_observed','completed_cases','tensor_snapshots','field_comparisons','absent_gradients','differences','functionality_incomplete','functions','source_sha256','native_sha256','reference_sha256','numerically_qualified_cases')}
 summary.update(scope=label,report=pin(raw),complete_inputs=len(report['inputs']),terminal=t)
 save(R/(label+'-summary.json'),summary)
 for i,at in enumerate(range(0,len(raw),60000)):(R/('strict-'+label)/('report-'+str(i)+'.txt')).write_bytes(raw[at:at+60000])
 rows.append(summary)
for filename,wanted in source.items():need(pin(read(R/filename))==wanted,'whole comparator source unchanged')
failed=[row['scope'] for row in rows if row['differences']]
summary=dict(schema='heptatorch.partial3283.shared12-strict-with-eight-fill-refusals.v1',status='FAIL_STRICT_NUMERICS' if failed else 'PASS_SHARED12_WITH_EIGHT_PRE58_FILL_REFUSALS',rows=rows,source=source,source_index=pin(read(R/'source-index.json')),failed_scopes=failed,partial58_executed=True,ordinary57_held_failures_unchanged=True,full_pytorch_rewrite_complete=False)
save(R/'qualification.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(int(bool(failed)))
