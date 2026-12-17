#!/usr/bin/env python3
import argparse,ast,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
BUILD=Path('/tmp/heptatorch-typed-rankn2821-r3-explicit-v2/paired-v1/native-first')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def inverse(directory,proofname,original,new):
 proof=json.loads((directory/proofname).read_bytes());basis=(directory/original).read_bytes();derived=(directory/new).read_bytes()
 need(pin(basis)==proof['basis'] and pin(derived)==proof['derived'],'whole source identities')
 b=basis.decode()
 for e in proof['edits']:
  need(b.count(e['before'])==e['count'],'counted complete forward');b=b.replace(e['before'],e['after'])
 need(b.encode()==derived,'derived whole source exact')
 for e in reversed(proof['edits']):
  need(b.count(e['after'])==e['count'],'counted complete inverse');b=b.replace(e['after'],e['before'])
 need(b.encode()==basis,'original whole source restored')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated runner')
 inputs={}
 for name in ('rankn-source','lowrank-source','pure94-source','pure52-source'):
  for p in sorted((R/name).rglob('*')):
   if p.is_file():
    b=p.read_bytes();inputs[str(p)]=pin(b)
    if p.suffix=='.py':compile(ast.parse(b,filename=str(p)),str(p),'exec')
 ix=R/'rankn-source/source-index.json';need(pin(ix.read_bytes())==dict(bytes=3457,sha256='8fe49e5c5246562dd88eb02b82c5a2428db98af8df2c0b9bbaa0a22199049cc1'),'whole original52 frozen successor index')
 index=json.loads(ix.read_bytes());need({p.relative_to(ix.parent).as_posix() for p in ix.parent.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete24 census')
 for n,w in index['files'].items():need(pin((ix.parent/n).read_bytes())==w,'whole actual source '+n)
 inverse(R/'rankn-source','exact2821-build-identity-inverse.json','basis-original2792-probe.py','probe.py')
 inverse(R/'lowrank-source','exact2821-build-identity-inverse.json','basis-combined2806-probe.py','probe.py')
 inverse(R/'pure94-source','complete-original-pure-inverse.json','basis-pure28.py','pure.py')
 save(R/'source-preflight.json',dict(status='PASS_FULL_ORIGINAL_OBSERVER_INVERSES_AST_AND_FROZEN_INDEX',inputs=inputs,numerical_executed=False))
 stages=[
 ('native-original52',[str(R/'rankn-source/probe.py'),'--build',str(BUILD),'--source-index-sha256','8fe49e5c5246562dd88eb02b82c5a2428db98af8df2c0b9bbaa0a22199049cc1','--output',str(R/'native52')]),
 ('native-original94',[str(R/'lowrank-source/probe.py'),'--build-directory',str(BUILD),'--expected-source-sha256','3567ef445e4ff3428c7c5789afeb92381c15b56ef21d8cde6803c2432894ac77','--output',str(R/'native94')]),
 ('pure-original52',[str(R/'pure52-source/pure.py'),'--native-directory',str(R/'native52'),'--observer-directory',str(R/'rankn-source'),'--build-directory',str(BUILD),'--output',str(R/'pure52')]),
 ('pure-original94',[str(R/'pure94-source/pure.py'),'--native-directory',str(R/'native94'),'--observer-directory',str(R/'lowrank-source'),'--build-directory',str(BUILD),'--output',str(R/'pure94')])]
 results=[]
 for label,args in stages:
  directory=R/'processes'/label;directory.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',*args];save(directory/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=1800))
  start=time.monotonic();timed=False
  with (directory/'stdout.bin').open('xb') as out,(directory/'stderr.bin').open('xb') as err:
   proc=subprocess.Popen(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
   try:code=proc.wait(timeout=1800)
   except subprocess.TimeoutExpired:
    timed=True;os.killpg(proc.pid,signal.SIGKILL);code=proc.wait()
  receipt=dict(argv=argv,cwd=str(R),pid=proc.pid,exit_code=code,timed_out=timed,elapsed_seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout=pin((directory/'stdout.bin').read_bytes()),stderr=pin((directory/'stderr.bin').read_bytes()))
  save(directory/'process.json',receipt);results.append(dict(label=label,process=receipt));print(json.dumps(dict(stage=label,exit_code=code,timed_out=timed,stdout=receipt['stdout'],stderr=receipt['stderr'])),flush=True)
  need(code==0 and not timed and receipt['stderr']['bytes']==0,'actual original stage failed '+label)
 for p,w in inputs.items():need(pin(Path(p).read_bytes())==w,'every original source unchanged')
 records={n:dict(pin=pin((R/n/'report.json').read_bytes()),report=json.loads((R/n/'report.json').read_bytes())) for n in ('native52','native94','pure52','pure94')}
 save(R/'report.json',dict(status='PASS_ALL_ORIGINAL146_NATIVE_AND_INDEPENDENT_COMPLETE_RAW_REPLAY',original_rankn_cases=52,original_lowrank_cases=94,source_sha256='3567ef445e4ff3428c7c5789afeb92381c15b56ef21d8cde6803c2432894ac77',native_sha256='8dc5a0db8f9de483b76a9ee47257e68a5ff984c3684ffd330693dae829c85fd6',inputs=inputs,processes=results,complete_child_report_pins={k:v['pin'] for k,v in records.items()},native_frames=sum(records[n]['report']['frames'] for n in ('native52','native94')),new_Torch_execution=False,fixed_Torch_numerical_join=False))
 print(json.dumps(dict(status='PASS_ALL_ORIGINAL146_NATIVE_AND_INDEPENDENT_COMPLETE_RAW_REPLAY',cases=146)),flush=True)
if __name__=='__main__':main()
