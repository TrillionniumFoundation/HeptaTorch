#!/usr/bin/env python3
"""One distinct-host cold rebuild and complete numerical successor qualification."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
ROOT=Path('/data/heptatorch-root26f138-r46-clone-view2774-v11')
PARENT=Path('/data/heptatorch-native-retainedview2748-paired-v1/paired/composed/aggregate.hepta')
PROJECT=Path('/data/heptatorch-root26f138-r33-native2743/new2743/project')
TOOLS=Path('/data/heptatorch-root26f138-r33-native2743/new2743/paired/native-first/toolchain')
SOURCE='54c4d79e8935aa9f1a5651445bf9029f44bf52649d8ebb65f18ecb1d835cd273'
FILES=json.loads("{\"source2774-v2/compose.py\":{\"bytes\":40854,\"sha256\":\"ffec998474f6eb06138d610cbe5ffd42b6bc1464750c26bdb05058e09d93c1b5\"},\"source2774-v2/paired-build-derived.py\":{\"bytes\":14022,\"sha256\":\"6dc72f823a9e29af2f203bb121e55c4203940671b8ffe5e649ec712ab268d305\"},\"source2774-v2/basis-build2748.py\":{\"bytes\":3426,\"sha256\":\"738420a78d201b70ec58bdaabc67428f80ee8e59cee162974d1cbb0a5f2f4c4b\"},\"source2774-v2/paired-build-inverse.json\":{\"bytes\":2918,\"sha256\":\"53b2ccafd5040a61d9d433bb565a11b33d2b302da6f3c6bfcd84a96ccab7a5b1\"},\"source2774-v2/basis-paired-build2748.py\":{\"bytes\":14026,\"sha256\":\"9681a8a0a97f21b9a15e73c32ac1521f3cc7fd8dea5d076901b742fecf76185e\"},\"source2774-v2/build-wrapper-inverse.json\":{\"bytes\":698,\"sha256\":\"464817adbd3a5a43e649742b62d0d70b39a39db2f80c44763118b84cf7a515b0\"},\"source2774-v2/build-dependencies.json\":{\"bytes\":1987,\"sha256\":\"c16163c562019d930d9f7c7f13bae02d6f63e7539ac3de69027df36e80a750a3\"},\"source2774-v2/basis-hia-dsl.py\":{\"bytes\":50301,\"sha256\":\"22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77\"},\"source2774-v2/build.py\":{\"bytes\":3426,\"sha256\":\"435c061ef1dd22b96b3e39329d5f791599aa17fb4b6528a6d234097f0b668714\"},\"source2774-v2/tools/current_runtime/typed_view_retained2743_v2/basis-source-checker.py\":{\"bytes\":9493,\"sha256\":\"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7\"},\"numeric-clone-view2774-v7.py\":{\"bytes\":18440,\"sha256\":\"5a1796925d324d76e13ba598d06c3ec6a90c922aba014a9c65e47456758f1176\"},\"numeric2774-v7-inverse.json\":{\"bytes\":681,\"sha256\":\"da9be88bf3a68a090b7474551838c210ede0f1669791294e12bcbffaf358be5c\"},\"compose2774-v11-recovered-inverse.json\":{\"bytes\":7574,\"sha256\":\"8f5768ba4d0acf45c0d0be8e1fc81f4a77c494b70385cd9c6aa4249ff235be6e\"},\"protocol.py\":{\"bytes\":4215,\"sha256\":\"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9\"},\"owner_client.py\":{\"bytes\":9780,\"sha256\":\"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b\"}}")
PINNED={
 str(PARENT):dict(bytes=9091888,sha256='012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'),
 str(TOOLS/'stack-module-compiler'):dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
 str(TOOLS/'stack-linker-session'):dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def check_inputs():
 for name,wanted in FILES.items():assert pin((ROOT/name).read_bytes())==wanted, name
 for name,wanted in PINNED.items():assert pin(Path(name).read_bytes())==wanted, name
def main():
 check_inputs()
 with (ROOT/'qualification.lock').open('a+b') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  output=ROOT/'qualification-v1'
  output.mkdir(exist_ok=False)
  report=dict(schema='heptatorch.clone-view2774.distinct-host.v1',actual_argv=sys.orig_argv,
    actual_pid=os.getpid(),actual_ppid=os.getppid(),python=sys.version,
    original_cloud_job=dict(session_id=94502,status='UNKNOWN_TRANSPORT_DISCONNECTED'),
    distinct_host_run=True,qualification_transferred=False,stages=[],status='RUNNING',
    full_PyTorch_rewrite_complete=False)
  dump(output/'report.json',report)
  def run(label,argv,timeout):
   start=time.monotonic()
   out=output/(label+'.stdout');err=output/(label+'.stderr')
   with out.open('xb') as stdout,err.open('xb') as stderr:
    child=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr)
    timed_out=False
    try:rc=child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
     timed_out=True;child.terminate()
     try:child.wait(timeout=15)
     except subprocess.TimeoutExpired:child.kill();child.wait()
     rc=child.returncode
   result=dict(label=label,argv=argv,actual_pid=child.pid,exit_code=rc,timed_out=timed_out,
     elapsed_seconds=time.monotonic()-start,stdout=pin(out.read_bytes()),stderr=pin(err.read_bytes()))
   report['stages'].append(result);dump(output/'report.json',report)
   print(json.dumps(result,sort_keys=True),flush=True)
   if timed_out or rc!=0:
    report['status']='FAIL_ACTUAL_'+label.upper();dump(output/'report.json',report)
    raise SystemExit(rc if rc and rc>0 else 1)
  py=[sys.executable,'-I','-S','-B']
  run('source',py+[str(ROOT/'source2774-v2/compose.py'),'--parent',str(PARENT),'--output',str(ROOT/'emitted-v11')],120)
  admission=json.loads((ROOT/'emitted-v11/source-admission.json').read_bytes())
  assert admission['source_sha256']==SOURCE and admission['functions']==2774
  assert admission['complete_parent_inverse'] and not admission['runtime_qualified']
  run('paired',py+[str(ROOT/'source2774-v2/build.py'),'--project',str(PROJECT),
      '--parent',str(PARENT),'--compiler',str(TOOLS/'stack-module-compiler'),
      '--linker-image16',str(TOOLS/'stack-linker-session'),'--output',str(ROOT/'paired-v1')],1800)
  paired=json.loads((ROOT/'paired-v1/report.json').read_bytes())
  assert paired['functions']==2774 and paired['source']['sha256']==SOURCE
  assert paired['complete_products_identical'] and paired['all_inputs_unchanged']
  run('numeric100',py+[str(ROOT/'numeric-clone-view2774-v7.py'),'--build',str(ROOT/'paired-v1'),
      '--output',str(ROOT/'numeric100-v1')],1800)
  actual=json.loads((ROOT/'numeric100-v1/report.json').read_bytes())
  assert actual['cases']==100 and not actual['failures'] and not actual['explicit_diagnostic_prefix']
  assert actual['source_sha256']==SOURCE and not actual['actual_PyTorch_reference_executed']
  check_inputs()
  report.update(status='PASS_ACTUAL_DISTINCT_HOST_PAIRED_AND_INTEGER100',cases=100,
    source_sha256=SOURCE,native=actual['native'],paired_report=pin((ROOT/'paired-v1/report.json').read_bytes()),
    complete_actual_report=pin((ROOT/'numeric100-v1/report.json').read_bytes()),all_inputs_unchanged=True)
  dump(output/'report.json',report)
  print(json.dumps({k:report[k] for k in ('status','cases','source_sha256','native','all_inputs_unchanged')},sort_keys=True),flush=True)
if __name__=='__main__':main()
