"""Create-only complete3838 reader staging and unchanged source-only1200 gate."""
from pathlib import Path,PurePosixPath
import ast,hashlib,json,os,stat,subprocess,sys
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:stream.write(raw)
 path.chmod(0o644);assert path.read_bytes()==raw
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert len(sys.argv)==3;root=Path(sys.argv[1]);wanted=sys.argv[2];os.umask(0o022)
 assert root.is_absolute()and '..'not in root.parts
 raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==wanted
 payload=json.loads(raw);assert set(payload)=={'schema','files','inputs','source_report'}and payload['schema']=='heptatorch.complete3838.source-only-staging.v1'
 files=payload['files'];assert len(files)==43 and set(files)==set(payload['inputs'])
 for name,content in files.items():
  path=PurePosixPath(name);assert not path.is_absolute()and all(x not in ('','.','..')for x in path.parts)and path.parts[0]in('package','support')and str(path)==name
  b=content.encode();row=payload['inputs'][name];assert pin(b)=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_sha']
  if name.endswith('.py'):ast.parse(b)
 root.mkdir(exist_ok=False);save(root/'complete-staging-payload.json',raw)
 for name,content in files.items():save(root/name,content.encode())
 expected={root/name for name in files};actual={p for base in('package','support')for p in(root/base).rglob('*')if p.is_file()}
 assert actual==expected and not any(p.is_symlink()for base in('package','support')for p in(root/base).rglob('*'))
 physical={}
 for name,content in files.items():
  path=root/name;s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and path.read_bytes()==content.encode()and s==path.lstat()
  physical[name]=dict(**pin(content.encode()),mode=0o644,identity=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns])
 save(root/'installed-source-inputs.json',encode(dict(status='COMPLETE43_SOURCE_BYTES_MODES_AND_PHYSICAL_IDENTITIES',payload=pin(raw),files=physical)))
 support=root/'support';argv=[sys.executable,'-I','-S','-B',str(support/'run_admission_monitored.py'),'--supervisor',str(support/'basis-process.py'),'--control',str(root/'actual-source-gate/control'),'--cwd',str(root),'--',sys.executable,'-I','-S','-B',str(support/'run_source_gate.py'),'--source-package',str(root/'package'),'--output',str(root/'actual-source-gate/source-check.json')]
 save(root/'original-monitor-request.json',encode(dict(argv=argv,cwd=str(root),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600)))
 result=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(root/'monitor.stdout',result.stdout);save(root/'monitor.stderr',result.stderr)
 save(root/'monitor-terminal.json',encode(dict(argv=argv,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),source_only=True)))
 assert result.returncode==0 and result.stderr==b''
 report_raw=(root/'actual-source-gate/source-check.json').read_bytes();report=json.loads(report_raw)
 assert pin(report_raw)==payload['source_report']and report['source_files']==38 and report['whole_admission_edits']==24 and report['whole_source_evidence_edits']==3 and len(report['actual_source_request_controls']['negative_controls'])==14 and report['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 for name,content in files.items():assert (root/name).read_bytes()==content.encode()
 receipt=dict(status='PASS_COMPLETE43_STAGING_AND_ACTUAL38_SOURCE_GATE_ONLY',source_report=pin(report_raw),payload=pin(raw),complete_inputs=pin((root/'installed-source-inputs.json').read_bytes()),source_files=38,support_files=5,original_worker_timeout_seconds=1200,outer_timeout_seconds=3600,complete_J_executed=False,native_executed=False,Torch_executed=False)
 save(root/'report.json',encode(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
