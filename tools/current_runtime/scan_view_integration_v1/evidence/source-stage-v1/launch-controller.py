"""Persist the complete dry run and launch one archived public Make execution."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,time

W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
I=W/'scan-view-integration-v1'
STAGE=W/'public-lifecycle-build-v1'
PHYSICAL=Path('/run/heptatorch-public-lifecycle-v1')

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())

def main():
 stage=json.loads((STAGE/'staging-report.json').read_bytes())
 assert stage['status']=='PASS_COMPLETE_INPUT_MAPPING_AND_BYTE_READBACK'
 assert not PHYSICAL.exists();PHYSICAL.mkdir()
 control=STAGE/'dryrun-control';control.mkdir(exist_ok=False)
 make=Path(shutil.which('make')).resolve(strict=True)
 args=[str(make),'-C',stage['repository'],'native-scan-view-build',
       'HT_SCAN_VIEW_PYTHON='+sys.executable,
       'HT_SCAN_VIEW_BASIS='+stage['basis'],
       'HT_SCAN_VIEW_AGGREGATE='+stage['aggregate'],
       'HT_SCAN_VIEW_OUTPUT='+str(PHYSICAL/'actual'),
       'HT_SCAN_VIEW_WORKERS=4']
 dry=[args[0],'-n',*args[1:]]
 write(control/'request.json',dict(argv=dry,cwd=str(control),timeout_seconds=60,make=pin(make.read_bytes()),controller=pin(Path(__file__).read_bytes())))
 start=time.monotonic()
 result=subprocess.run(dry,cwd=control,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
 elapsed=time.monotonic()-start
 write(control/'stdout.bin',result.stdout);write(control/'stderr.bin',result.stderr)
 write(control/'terminal.json',dict(exit_code=result.returncode,elapsed_seconds=elapsed,stdout=pin(result.stdout),stderr=pin(result.stderr),stdout_EOF=True,stderr_EOF=True))
 assert result.returncode==0 and not result.stderr
 assert b'tools/current_runtime/scan_view_integration_v1/run.py'in result.stdout
 assert b'--workers "4"'in result.stdout
 write(STAGE/'actual-make-request.json',dict(argv=args,outer_timeout_seconds=4980,physical_root=str(PHYSICAL),dryrun=pin((control/'terminal.json').read_bytes()),source=stage['source'],full_source=stage['full_source'],native=stage['native']))
 wrapper=I/'run-archived-stage.py'
 launch=[sys.executable,'-I','-S','-B',str(wrapper),
         '--control',str(STAGE/'actual-control'),
         '--archive',str(I/'public-make-actual-v1-archive'),
         '--artifact',str(PHYSICAL),
         '--timeout','4980','--',*args]
 print(json.dumps(dict(status='DRYRUN_PASS_LAUNCHING_ONE_PUBLIC_MAKE',argv=launch,dryrun_exit=0),sort_keys=True),flush=True)
 os.execv(sys.executable,launch)

if __name__=='__main__':main()
