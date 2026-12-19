"""Install the separately frozen context helper; run one unchanged-budget complete J."""
from pathlib import Path
import hashlib,json,os,stat,subprocess,sys
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(s):return tuple(getattr(s,k)for k in FIELDS)
def ordinary(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,str(p)
 return s
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==2
 raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==sys.argv[1]
 p=json.loads(raw);assert p['schema']=='heptatorch.current3838.context-successor-launcher.v2'
 config=p['configuration'].encode();c=json.loads(config);root=Path(c['root']);out=root/'context-successor-v2';os.umask(0o022)
 assert root.is_absolute()and Path(c['output'])==root/'actual-current-J-v2'
 out.mkdir(exist_ok=False);package=out/'package';package.mkdir()
 assert set(p['files'])=={'basis-prepare_context.py','prepare_context.py','whole-inverse.json','source_check.py'}and set(p['pins'])==set(p['files'])
 for name,text in p['files'].items():
  b=text.encode();assert pin(b)==p['pins'][name];save(package/name,b)
 old=p['original_controller'].encode();new=p['current_controller'].encode();inv=p['controller_inverse'];v=old.decode()
 assert pin(old)=={k:inv['original'][k]for k in('bytes','sha256')}and pin(new)=={k:inv['derived'][k]for k in('bytes','sha256')}
 for e in inv['changes']:assert v.count(e['before'])==e['count'];v=v.replace(e['before'],e['after'])
 assert v.encode()==new
 for e in reversed(inv['changes']):assert v.count(e['after'])==e['count'];v=v.replace(e['after'],e['before'])
 assert v.encode()==old
 for name,b in [('payload.json',raw),('original-controller.py',old),('current-controller.py',new),('controller-inverse.json',enc(inv))]:save(out/name,b)
 support=root/'support'
 child=[sys.executable,'-I','-S','-B',str(package/'source_check.py'),str(package),str(out/'actual-helper-controls')]
 argv=[sys.executable,'-I','-S','-B',str(support/'run_admission_monitored.py'),'--supervisor',str(support/'basis-process.py'),'--control',str(out/'source-control'),'--cwd',str(root),'--',*child]
 save(out/'source-monitor-request.json',enc(dict(argv=argv,cwd=str(root),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600)))
 result=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(out/'source-monitor.stdout',result.stdout);save(out/'source-monitor.stderr',result.stderr);save(out/'source-monitor-terminal.json',enc(dict(argv=argv,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr))))
 assert result.returncode==0 and result.stderr==b''
 roots={k:Path(v)for k,v in c['roots'].items()}
 paths=dict(source_proof=roots['source_root']/'source-report.json',source_request=roots['source_request'],source_terminal=roots['source_control']/'runner.json',projection_adaptation=roots['projection_package'].parent/'adaptation.json',projection_supervisor_request=roots['projection_package'].parent/'original-supervisor-request.json',preflight=roots['preflight'],supervised_preflight=roots['preflight'].parent.parent/'report.json',previous_admission=roots['previous_admission_report'],paired=roots['build_root']/'paired.json',native_request=roots['build_root'].parent/'control/request-intent.json',native_terminal=roots['build_root'].parent/'control/terminal.json')
 assert len(paths)==11
 records=[]
 for name,path in paths.items():
  a=ordinary(path);body=path.read_bytes();b=ordinary(path);again=path.read_bytes();d=ordinary(path)
  assert stable(a)==stable(b)==stable(d)and body==again and len(body)==a.st_size,(name,str(path))
  actual=pin(body)
  if name in c['expected_reports']:assert actual==c['expected_reports'][name],(name,actual,c['expected_reports'][name])
  json.loads(body)
  fields=(*FIELDS,'st_atime','st_atime_ns')
  records.append(dict(name=name,path=str(path),pin=actual,before={k:getattr(a,k)for k in fields},middle={k:getattr(b,k)for k in fields},after={k:getattr(d,k)for k in fields},whole_bytes_second_read_equal=True,all9_nonaccess_physical_fields_equal=True))
 save(out/'complete11-report-read-diagnostic.json',enc(dict(status='PASS_ALL11_COMPLETE_BYTES_AND9_NONACCESS_PHYSICAL_FIELDS',reports=records,original9131_failure_field_not_logged=True,no_original_stat_or_file_modified=True)))
 for name,want in p['pins'].items():assert pin((package/name).read_bytes())==want
 argv=[sys.executable,'-I','-S','-B','-c',new.decode(),pin(config)['sha256']]
 save(out/'current-controller-request.json',enc(dict(argv=argv,cwd=str(root),stdin=pin(config),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600)))
 result=subprocess.run(argv,input=config,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(out/'current-controller.stdout',result.stdout);save(out/'current-controller.stderr',result.stderr);save(out/'current-controller-terminal.json',enc(dict(argv=argv,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr))))
 sys.stdout.buffer.write(result.stdout);sys.stdout.buffer.flush();sys.stderr.buffer.write(result.stderr);sys.stderr.buffer.flush()
 assert result.returncode==0
if __name__=='__main__':main()
