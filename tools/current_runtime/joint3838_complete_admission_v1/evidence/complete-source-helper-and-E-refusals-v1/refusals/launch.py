"""Stage and supervise one source-only current E/read refusal suite."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==2
 raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==sys.argv[1]
 c=json.loads(raw);root=Path(c['root']);assert root.is_absolute();os.umask(0o022);root.mkdir(exist_ok=False)
 body=c['driver'].encode();assert pin(body)==c['driver_pin'];save(root/'check_refusals.py',body);save(root/'request-input.json',raw)
 support=Path(c['support']);assert pin((support/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 assert pin((support/'run_admission_monitored.py').read_bytes())==dict(bytes=2863,sha256='814274055aa0ebc672b1a04f6159ffb34ef8b67506baeae2b5b90fd749a6c624')
 child=[sys.executable,'-I','-S','-B',str(root/'check_refusals.py'),c['package'],c['binding'],c['preflight'],c['outer_preflight'],str(root/'actual')]
 argv=[sys.executable,'-I','-S','-B',str(support/'run_admission_monitored.py'),'--supervisor',str(support/'basis-process.py'),'--control',str(root/'control'),'--cwd',str(root),'--',*child]
 save(root/'monitor-request.json',(json.dumps(dict(argv=argv,cwd=str(root),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600),sort_keys=True,indent=2)+'\n').encode())
 r=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(root/'monitor.stdout',r.stdout);save(root/'monitor.stderr',r.stderr);save(root/'monitor-terminal.json',(json.dumps(dict(exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr)),sort_keys=True,indent=2)+'\n').encode())
 sys.stdout.buffer.write(r.stdout);sys.stdout.buffer.flush();sys.stderr.buffer.write(r.stderr);sys.stderr.buffer.flush()
 assert r.returncode==0 and r.stderr==b''
 report_raw=(root/'actual/report.json').read_bytes();report=json.loads(report_raw);assert report['status']=='PASS_ORIGINAL_CURRENT_E_AND_WHOLE_R_REFUSALS_ONLY'and report['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 assert not report['new_admission_executed']and not report['native_executed']and not report['Torch_executed']
 save(root/'report.json',(json.dumps(dict(status=report['status'],report=pin(report_raw),negative_controls=report['negative_control_count'],original_worker_timeout_seconds=1200,outer_timeout_seconds=3600,native_executed=False,Torch_executed=False),sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':main()
