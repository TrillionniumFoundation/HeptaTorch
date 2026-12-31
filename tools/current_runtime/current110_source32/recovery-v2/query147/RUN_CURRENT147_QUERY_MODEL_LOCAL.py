"""Execute the complete original Query SSA model against its current-derived baseline.

This is a separate local model run, not a full SOURCE or native qualification.
The whole model, all cases, and all comparisons are kept byte-for-byte outside
the three explicit source identity substitutions made by the pure producer.
"""
import argparse, contextlib, hashlib, json, os, resource, signal, sys, time, types
from pathlib import Path

def need(v,m):
    if not v:raise AssertionError(m)

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def record(p):return dict(path=str(p.resolve()),**pin(p.read_bytes()))
def put(p,b):
    if type(b)is not bytes:b=enc(b)
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'complete output readback')
    return dict(path=str(p),**pin(b))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepared',type=Path,required=True)
    parser.add_argument('--assets',type=Path,required=True);parser.add_argument('--package',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    need(args.output.is_absolute()and not args.output.exists(),'fresh absolute local execution directory')
    prepared=json.loads((args.prepared/'REPORT.json').read_bytes())
    need(prepared['status']=='PASS_COMPLETE_CURRENT_MODEL_DERIVATION_AND_ORIGINAL_REJECTIONS_ONLY'
         and prepared['model_executed']is False,'complete prepared model scope')
    source=args.assets/'query-page-cursor-v1';inputs=source/'inputs'
    raw=(source/'PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes();I=types.ModuleType('_original_query_bindings')
    I.__file__=str(source/'PAGE_CURSOR_QUERY_INTEGRATION.py');exec(compile(raw,I.__file__,'exec'),I.__dict__)
    need(pin(raw)==prepared['input_pins']['integration'],'whole original integration identity')
    for name,pinvalue in prepared['output_pins'].items():
        need(pin((args.prepared/name).read_bytes())==pinvalue,'whole prepared payload '+name)
    model=args.prepared/'PAGE_CURSOR_WHOLE_SSA_CONTROL.py';baseline=args.prepared/'runtime.before.hepta'
    need(pin(baseline.read_bytes())==prepared['baseline'],'complete current-derived target-before runtime')
    builder=args.package/'source82/tools/current_runtime/build.py'
    need(pin(builder.read_bytes())==prepared['input_pins']['builder'],'same entire actual canonical parser')
    fixture_rows=[]
    for row in I.K['fixtures']:
        name=row['role'];new=dict(row,path=str(inputs/(name+'.owner.xz')))
        new['census']=dict(row['census'],path=str(inputs/(name+'.census.json')))
        need(pin(Path(new['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'whole original fixture')
        need(pin(Path(new['census']['path']).read_bytes())==row['census'],'whole original census')
        fixture_rows.append(new)
    args.output.mkdir(parents=True,exist_ok=False)
    request=dict(schema='heptatorch.r47.page-cursor.whole-ssa.request.v1',controller=record(model),
      builder=record(builder),runtime=record(baseline),before=record(inputs/'FUNCTION.before.hepta'),
      after=record(inputs/'FUNCTION.after.hepta'),derivation=record(inputs/'EXACT_DERIVATION.json'),
      read_chain=record(inputs/'FULL_READ_CHAIN.json'),byte_summary_source_pins=I.K['byte_summary_source_pins'],
      fixtures=fixture_rows,original_14_limits=I.K['limits'],allow_native_execution=False,allow_compilation=False,
      output=str(args.output/'model'),full_SOURCE_admission=None,full3043_qualification=None)
    request_pin=put(args.output/'REQUEST.json',request)
    resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(180)
    limits=dict(cpu_seconds=180,alarm_seconds=180,address_space_bytes=2147483648,
                note='isolated Query model within the original180-second SOURCE constraint; not a new whole-SOURCE allowance')
    put(args.output/'EXECUTION_DECLARATION.json',dict(schema='heptatorch.current110.query147.local-model-execution.v1',
      request=request_pin,controller=request['controller'],pid=os.getpid(),limits=limits,
      full_original_model_invoked=True,full_SOURCE_executed=False,original32_executed=False,native_executed=False))
    M=types.ModuleType('_complete_current_query_model');M.__file__=str(model)
    exec(compile(model.read_bytes(),str(model),'exec'),M.__dict__)
    start=time.monotonic();cpu=time.process_time();exit_code=None;failure=None
    original_argv=sys.argv
    with(args.output/'stdout.log').open('x')as stdout,(args.output/'stderr.log').open('x')as stderr:
      try:
        sys.argv=[str(model),'--request',request_pin['path'],'--request-sha256',request_pin['sha256']]
        with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):exit_code=M.main()
      except BaseException as error:
        import traceback
        failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
      finally:
        sys.argv=original_argv;stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
    elapsed=time.monotonic()-start;used=time.process_time()-cpu
    report=dict(schema='heptatorch.current110.query147.local-model-observed.v1',
      status='PASS_ISOLATED_ORIGINAL_QUERY_MODEL_ONLY'if exit_code==0 and failure is None else'FAIL_ISOLATED_ORIGINAL_QUERY_MODEL',
      actual_exit_code=exit_code,error=failure,request=request_pin,limits=limits,elapsed_seconds=elapsed,cpu_seconds=used,
      maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,stdout=record(args.output/'stdout.log'),
      stderr=record(args.output/'stderr.log'),model_report=record(args.output/'model/REPORT.json')if(args.output/'model/REPORT.json').exists()else None,
      complete_same_original_model_called=True,full_SOURCE_admission=None,original32_qualification=None,native_qualification=None)
    observed=put(args.output/'REPORT.json',report);print(json.dumps(dict(status=report['status'],report=observed,elapsed_seconds=elapsed,cpu_seconds=used),sort_keys=True))
    return 0 if exit_code==0 and failure is None else 1

if __name__=='__main__':sys.exit(main())
