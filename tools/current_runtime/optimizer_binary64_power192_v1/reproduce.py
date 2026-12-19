#!/usr/bin/env python3
"""Regenerate, build twice and qualify the complete standalone power component."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=False,parents=True)
    lock=json.loads((HERE/'source-lock.json').read_text())
    for name,identity in lock['files'].items():assert pin(HERE.joinpath(name).read_bytes())==identity
    phases=[]
    def run(name,script,args):
        command=[sys.executable,'-I','-S','-B',str(HERE/script),*map(str,args)];started=time.monotonic()
        process=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
        (a.output/(name+'.stdout')).write_bytes(process.stdout);(a.output/(name+'.stderr')).write_bytes(process.stderr)
        phases.append(dict(name=name,command=command,returncode=process.returncode,both_eof=True,stdout=pin(process.stdout),stderr=pin(process.stderr),wall_seconds=time.monotonic()-started))
        (a.output/'phases.json').write_text(json.dumps(phases,sort_keys=True,indent=2)+'\n');assert process.returncode==0,(name,process.stderr.decode(errors='replace'))
    run('generate','generate.py',['--output',a.output/'source'])
    source=a.output/'source/pow192.hepta';assert pin(source.read_bytes())['sha256']=='d418862f789d745815f12eeb6ead197ce6bc038c6679a973e2856b0cf8a75792'
    common=['--source',source,'--compiler',HERE/'toolchain/stack-module-compiler','--linker',HERE/'toolchain/stack-linker-session','--builder',HERE/'frozen/build_portable.py','--inspector',HERE/'frozen/inspect_stack.py']
    for name in ('native-first','native-second'):run(name,'build.py',[*common,'--output',a.output/name])
    paired={}
    for name in ['compiler.stdin','compiler.stdout','compiler.stderr','linker.stdin','linker.stdout','linker.stderr','pow192']:
        raw=(a.output/'native-first'/name).read_bytes();assert raw==(a.output/'native-second'/name).read_bytes();paired[name]=pin(raw)
    (a.output/'paired.json').write_text(json.dumps(dict(status='PASS_ALL_SEVEN_FULL_PRODUCTS_IDENTICAL',files=paired),sort_keys=True,indent=2)+'\n')
    run('qualification','qualify.py',['--native',a.output/'native-first/pow192','--output',a.output/'qualification'])
    result=json.loads((a.output/'qualification/report.json').read_text());assert result['status']=='PASS_NATIVE_PUBLIC_POWER_ENCLOSURES'
    for name,identity in lock['files'].items():assert pin(HERE.joinpath(name).read_bytes())==identity
    report=dict(status='PASS_COMPLETE_POWER_COMPONENT_REPRODUCTION',source=pin(source.read_bytes()),native=paired['pow192'],cases=result['cases'],counts=result['counts'],all_source_inputs_unchanged=True,paired_complete_products=len(paired),phases=len(phases),optimizer_step_connected=False,full_pytorch_rewrite_complete=False)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
