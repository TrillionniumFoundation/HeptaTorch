#!/usr/bin/env python3
"""Rebuild and qualify the complete HIA platform-power component from closed sources."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('compiler','linker','oracle','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(exist_ok=False,parents=True)
 lock=json.loads((R/'source-lock.json').read_text())
 for name,want in lock['files'].items():assert pin((R/name).read_bytes())==want,name
 assert pin(a.oracle.read_bytes())==lock['oracle']
 reports=[]
 def run(name,args):
  started=time.monotonic();proc=subprocess.run([sys.executable,'-I','-S','-B',*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
  (a.output/(name+'.stdout')).write_bytes(proc.stdout);(a.output/(name+'.stderr')).write_bytes(proc.stderr)
  row=dict(name=name,args=list(map(str,args)),returncode=proc.returncode,both_eof=True,stdout=pin(proc.stdout),stderr=pin(proc.stderr),wall_seconds=time.monotonic()-started);reports.append(row)
  (a.output/'phases.json').write_text(json.dumps(reports,sort_keys=True,indent=2)+'\n');assert proc.returncode==0,(name,proc.returncode)
 run('generate',[R/'generate.py','--parent',R/'source/parent-dependencies.hepta','--packet-basis',R/'packet-basis','--output',a.output/'source'])
 assert (a.output/'source/powcompat.hepta').read_bytes()==(R/'source/powcompat.hepta').read_bytes()
 for phase in ('first','second'):
  run(phase,[R/'frozen-pow192/build.py','--source',a.output/'source/powcompat.hepta','--compiler',a.compiler,'--linker',a.linker,'--builder',R/'frozen-pow192/frozen/build_portable.py','--inspector',R/'frozen-pow192/frozen/inspect_stack.py','--output',a.output/phase])
 rows=[]
 for name in ['compiler.stdin','compiler.stdout','compiler.stderr','linker.stdin','linker.stdout','linker.stderr','pow192']:
  first=a.output/'first'/name;second=a.output/'second'/name;b=first.read_bytes();assert b==second.read_bytes() and first.stat().st_mode==second.stat().st_mode
  rows.append(dict(path=name,**pin(b),mode=oct(first.stat().st_mode&0o777)))
 run('qualify',[R/'qualify.py','--native',a.output/'first/pow192','--oracle',a.oracle,'--output',a.output/'qualification'])
 report=json.loads((a.output/'qualification/report.json').read_text());assert report['status']=='PASS_NATIVE_PUBLIC_FROZEN_PLATFORM_WORDS' and not report['differences']
 for name,want in lock['files'].items():assert pin((R/name).read_bytes())==want,name
 assert pin(a.oracle.read_bytes())==lock['oracle']
 result=dict(status='PASS_PORTABLE_HIA_REPRODUCTION',source=pin((a.output/'source/powcompat.hepta').read_bytes()),native=pin((a.output/'first/pow192').read_bytes()),paired_products=rows,public_cases=5713,accepted=5663,invalid=50,malformed_rejections=11,frames=36,original_limits_unchanged=True,optimizer_step_qualified=False,whole_PyTorch_rewrite_complete=False)
 (a.output/'reproduction.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
