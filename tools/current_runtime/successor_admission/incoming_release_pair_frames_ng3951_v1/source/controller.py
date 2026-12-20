import hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 label=sys.argv[1];phase=sys.argv[2]if len(sys.argv)>2 else'full';assert phase in('full','proof')
 out=R/label;control=R/(label+'-controller');control.mkdir(exist_ok=False)
 def save(name,v):
  with(control/name).open('xb')as f:f.write((json.dumps(v,sort_keys=True,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())
 args=[sys.executable,'-I','-B','-S',str(R/'run.py'),'--output',str(out),'--phase',phase];save('request.json',dict(argv=args,timeout_seconds=300,phase=phase,source_only=True));start=time.monotonic()
 try:
  with(control/'stdout').open('xb')as stdout,(control/'stderr').open('xb')as stderr:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=300,check=False)
  result=dict(exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(control/'stdout'),stderr=pin(control/'stderr'));save('terminal.json',result);print(json.dumps(result,sort_keys=True));return p.returncode
 except BaseException as e:save('controller-failure.json',dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start));raise
if __name__=='__main__':sys.exit(main())
