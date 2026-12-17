#!/usr/bin/env python3
"""Explicit pure transport read controller; no HIA or Torch execution."""
from pathlib import Path
import importlib.util,json,os,signal,subprocess,sys,time,resource
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transport_profile',ROOT/'download-one.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
control=ROOT/'full-read-control-v1';p.need(not control.exists(),'fresh full read control');control.mkdir()
argv=[sys.executable,'-I','-S','-B',str(ROOT/'reader/read.py'),'--metadata',str(ROOT/'official-artifacts.json'),'--receipt',str(ROOT/'receipt.zip'),'--data-directory',str(ROOT/'data'),'--output',str(ROOT/'readback/full-v1')]
before=p.guard();start=time.monotonic();samples=[];process=None
(control/'argv.json').write_bytes(p.encoded(argv))
(control/'resource-before.json').write_bytes(p.encoded(before))
try:
 with (control/'stdout').open('xb') as out,(control/'stderr').open('xb') as err:
  process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
  last=0
  while process.poll() is None:
   if time.monotonic()-last>=2:
    samples.append(dict(elapsed_seconds=time.monotonic()-start,**p.guard()));last=time.monotonic()
   p.need(time.monotonic()-start<600,'bounded full pure archive read deadline')
   time.sleep(.1)
 result=dict(status='PASS_FULL_ORIGINAL_PAX_READER' if process.returncode==0 else 'FAIL_FULL_ORIGINAL_PAX_READER',argv=argv,pid=process.pid,exit_code=process.returncode,elapsed_seconds=time.monotonic()-start,stdout=p.sha_file(control/'stdout'),stderr=p.sha_file(control/'stderr'),stdout_EOF=True,stderr_EOF=True,resource_before=before,resource_after=p.guard(),samples=samples,peak_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,native_executed=False,Torch_executed=False)
 (control/'process.json').write_bytes(p.encoded(result))
 print(json.dumps({k:result[k] for k in ('status','exit_code','elapsed_seconds','stdout','stderr','peak_child_RSS_KiB')}))
 raise SystemExit(process.returncode)
except BaseException as error:
 if process is not None and process.poll() is None:
  os.killpg(process.pid,signal.SIGTERM)
  try:process.wait(timeout=3)
  except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
 if not (isinstance(error,SystemExit) and error.code==0):
  (control/'failure.json').write_bytes(p.encoded(dict(error_type=type(error).__name__,error_message=str(error),elapsed_seconds=time.monotonic()-start,samples=samples,exit_code=None if process is None else process.returncode,all_original_inputs_and_failures_retained=True)))
 raise
