"""Capture one pure archive/readback process without running the native candidate."""
from pathlib import Path
import argparse, hashlib, json, platform, subprocess, sys, time
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--control',required=True,type=Path)
    p.add_argument('--index-sha256',required=True)
    a=p.parse_args();root=Path(__file__).resolve().parent
    a.control.mkdir(parents=True,exist_ok=False)
    command=[sys.executable,'-I','-S','-B',str(root/'restore.py'),'--output',str(a.output),'--index-sha256',a.index_sha256]
    request=dict(command=command,timeout_seconds=120,python=sys.version,platform=platform.platform(),
                 controller=pin(Path(__file__)),reader_before=pin(root/'restore.py'),index=pin(root/'originals-index.json'))
    (a.control/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
    start=time.monotonic()
    with (a.control/'stdout').open('xb')as out,(a.control/'stderr').open('xb')as err:
        result=subprocess.run(command,stdout=out,stderr=err,timeout=120,check=False)
    terminal=dict(exit_code=result.returncode,elapsed_seconds=time.monotonic()-start,
                  reader_after=pin(root/'restore.py'),stdout=pin(a.control/'stdout'),stderr=pin(a.control/'stderr'))
    (a.control/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
    print(json.dumps(terminal,sort_keys=True));raise SystemExit(result.returncode)
if __name__=='__main__':main()
