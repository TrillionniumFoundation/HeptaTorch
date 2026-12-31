#!/usr/bin/env python3
"""Complete the unchanged linker source model through its refusal return.
Uses the exact recovered failed request, original 44 functions, and original VM.
No compiler, linker executable, candidate application, or CI is executed.
"""
import argparse,gzip,hashlib,json,os,resource,signal,time,traceback,types,zlib
from pathlib import Path
PINS={
 'request':(20766708,'5a9f1d03e634f5db70d34151084a85a2009ca775d6225d4e4f3a36555d30bf46'),
 'source':(309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
 'source_parser':(4069,'399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598'),
 'model':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'),
 'cut_report':(245690,'ef60fca08388336a6f441a1b6286ba1e4e56b459b733f2cdeacf9b4d4e62533a'),
 'cut_trace':(192842,'74ec3a6bf2b691499efbbe962001c78f857d708eb19e7615cc3cf32090f099e6')}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def version(p):s=p.lstat();return{k:getattr(s,k)for k in FIELDS}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def alarm(_a,_b):raise TimeoutError('original120second source-only wall bound')
def main():
 ap=argparse.ArgumentParser()
 for name in PINS:ap.add_argument('--'+name.replace('_','-'),type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();watched={};raws={};failure=None
 report=dict(schema='heptatorch.scalar-bulk.exact-link-request.original44-full-refusal-return.v1',status='FAIL_COMPLETE_SOURCE_RETURN',native_executed=False,original_native_branch_trace_observed=False,source_or_model_changed=False,cuts_used=[],model_step_limit=2000000,resources=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1<<30),qualification=None)
 try:
  for name,(size,sha)in PINS.items():
   p=getattr(a,name);need(p.is_file()and not p.is_symlink(),'ordinary complete fixed input '+name);before=version(p);raw=p.read_bytes();need(version(p)==before and(len(raw),pin(raw)['sha256'])==(size,sha),'whole stable input '+name);raws[name]=raw;watched[name]=dict(path=str(p),version=before,content=pin(raw))
  cut=json.loads(raws['cut_report']);need(cut['status']=='PASS_EXACT_REQUEST_AND_BOUNDED_ORIGINAL_SOURCE_REACH_SECTION_CAP_REFUSAL'and cut['source_model_steps']<2000000,'original completed cut diagnostic')
  d=zlib.decompressobj(31);decoded=d.decompress(raws['cut_trace'],67108865);need(d.eof and not d.unused_data and not d.unconsumed_tail and len(decoded)<=67108864,'one complete bounded original trace gzip');prior=json.loads(decoded)
  need(prior['steps']==cut['source_model_steps']and set(prior)=={'steps','ordered_calls','complete_loads','complete_stores'},'entire original trace fields')
  parser=module('fixed_complete_linker_parser',raws['source_parser'],a.source_parser);M=module('fixed_complete_original_VM',raws['model'],a.model)
  fs={n:M.parse(body)for n,body in parser.functions(raws['source']).items()};need(len(fs)==44,'all44 original functions');typed=M.validate(fs)
  output=bytearray(16777216);work=bytearray(33554432);vm=M.VM(fs)
  result=vm.run('f0',[raws['request'],output,work])
  need(result==4294967295,'actual original source full refusal result')
  need(vm.calls==prior['ordered_calls']and vm.loads==prior['complete_loads']and vm.stores==prior['complete_stores'],'every ordered call/read/write equals complete prior trace')
  need(pin(output)==cut['source_model_output']and pin(work)==cut['source_model_work'],'both whole output and working buffers equal prior refusal state')
  need(vm.steps>prior['steps']and vm.steps<=2000000,'unchanged bounded model completes refusal suffix')
  report.update(status='PASS_ORIGINAL44_FULL_RETURN_AND_COMPLETE_TRACE_EQUAL',actual_modeled_return=result,source_model_steps=vm.steps,prior_cut_steps=prior['steps'],refusal_suffix_steps=vm.steps-prior['steps'],whole44_typed_source=typed,complete_ordered_calls=len(vm.calls),complete_loads=len(vm.loads),complete_stores=len(vm.stores),all_ordered_trace_arrays_equal=True,prior_complete_trace_compressed=pin(raws['cut_trace']),prior_complete_trace_decoded=pin(decoded),whole_output=pin(output),whole_work=pin(work),actual_native_exit_is_separate_record=2)
 except BaseException as error:failure=error;report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 finally:
  try:
   for name,row in watched.items():
    p=Path(row['path']);need(version(p)==row['version']and p.read_bytes()==raws[name],'complete admitted input remains unchanged '+name)
   report['all_admitted_bytes_and_current9_physical_fields_unchanged']=True
  except BaseException as error:failure=failure or error;report['status']='FAIL_COMPLETE_SOURCE_RETURN';report['stability_error']=traceback.format_exc()
  report['inputs']=watched;report['elapsed_seconds']=time.monotonic()-started;raw=encode(report);(a.output/'REPORT.json').write_bytes(raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),steps=report.get('source_model_steps'),result=report.get('actual_modeled_return'),seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()

