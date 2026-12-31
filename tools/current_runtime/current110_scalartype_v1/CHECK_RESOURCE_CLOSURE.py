#!/usr/bin/env python3
"""Execute the original resource helper closure before acquiring native artifacts."""
import argparse,ast,builtins,dis,hashlib,json,os,sys,time,traceback,types
from decimal import Decimal
from pathlib import Path

CURRENT_DRIVER_PIN = {'bytes': 16382, 'sha256': '232252b6c3be36cee521e9d2028db6333187afee144fc6c274fd62a0dbd22e54'}
ORIGINAL_DRIVER_PIN={'bytes':16338,'sha256':'b5d617598f3a8c76b11b84c5095131c43e3d83020c1e7a5291a0fdbb2e1b7de0'}
FAILURE_PIN={'bytes':1195,'sha256':'11e8c91ae8f0636099f9192ee5fbe2f2dc1af7b38dae1ca742b4f4fbbed8fb59'}
ACTUAL_RESOURCE_INVERSE_PIN={'bytes':10839,'sha256':'6e3dc0e011c4431c1709ae7089c0725d6e220a22f9676444c09a1eba4315d126'}

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def module(raw,path,name):
    value=types.ModuleType(name);value.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value
def inverse(raw):
    q=json.loads(raw);before=q['before']['utf8'].encode();after=q['after']['utf8'].encode()
    need(pin(before)=={k:q['before'][k]for k in ('bytes','sha256')}and pin(after)=={k:q['after'][k]for k in ('bytes','sha256')},'complete driver inverse endpoint identities')
    value=before
    for step in q['steps']:
        at=step['offset'];removed=step['removed'].encode();inserted=step['inserted'].encode()
        need(pin(value)==step['before']and value[at:at+len(removed)]==removed,'whole forward driver edit range')
        value=value[:at]+inserted+value[at+len(removed):];need(pin(value)==step['after'],'whole forward intermediate identity')
    need(value==after,'whole forward driver endpoint')
    for step in reversed(q['steps']):
        at=step['offset'];removed=step['removed'].encode();inserted=step['inserted'].encode()
        need(pin(value)==step['after']and value[at:at+len(inserted)]==inserted,'whole reverse driver edit range')
        value=value[:at]+removed+value[at+len(inserted):];need(pin(value)==step['before'],'whole reverse intermediate identity')
    need(value==before,'whole reverse original driver endpoint');return before,after,q
def global_reads(code):
    names={i.argval for i in dis.get_instructions(code)if i.opname=='LOAD_GLOBAL'}
    for value in code.co_consts:
        if isinstance(value,types.CodeType):names.update(global_reads(value))
    return names
def closure(observe):
    namespace=observe.__globals__;rows=[];missing=set()
    for name in ('need','duration_seconds','observe_limits'):
        fn=namespace[name];need(isinstance(fn,types.FunctionType)and fn.__globals__ is namespace,'one exact extracted resource helper namespace')
        names=global_reads(fn.__code__);absent=sorted(n for n in names if n not in namespace and n not in vars(builtins));missing.update(absent)
        rows.append({'function':name,'all_recursive_global_reads':sorted(names),'missing':absent})
    return rows,sorted(missing)

def verify(here,out):
    path=here/'RUN_CI_SCALARTYPE.py';current=path.read_bytes();need(pin(current)==CURRENT_DRIVER_PIN,'complete source-owned current CI driver')
    R=module(current,path,'_current_resource_closure_driver');watched=[]
    def read(path):
        raw=R.read(path);watched.append((path,raw));return raw
    need(read(path)==current,'physical complete current driver custody')
    old,new,relation=inverse(read(here/'preflight/RESOURCE_NAMESPACE_WHOLE_INVERSE.json'))
    need(pin(old)==ORIGINAL_DRIVER_PIN and new==current and len(relation['steps'])==2,'exact actual failed driver and two dependency-only edits')
    old_functions=functions(old);new_functions=functions(new)
    need(set(old_functions)==set(new_functions)and all(new_functions[n]==raw for n,raw in old_functions.items()if n!='resource_checker'),'all original launch, stage, native population, replay and input functions unchanged')
    need(new_functions['resource_checker']==old_functions['resource_checker'].replace(b'm.__dict__.update(re=re,',b'm.__dict__.update(Decimal=Decimal,re=re,',1),'only complete missing Decimal namespace binding')
    expected=old.replace(b'from pathlib import Path,PurePosixPath\n',b'from pathlib import Path,PurePosixPath\nfrom decimal import Decimal\n',1).replace(b'm.__dict__.update(re=re,',b'm.__dict__.update(Decimal=Decimal,re=re,',1)
    need(expected==current,'all other complete driver bytes unchanged')
    failed_raw=read(here/'preflight/resource_failure/REPORT.json');need(pin(failed_raw)==FAILURE_PIN,'whole original actual stage report');failed=json.loads(failed_raw)
    need(failed['status']=='FAIL'and failed['error'].endswith("NameError: name 'Decimal' is not defined\n")and 'native_executed'not in failed,'actual failure occurred before native observation')
    actual_inverse=read(here/'preflight/resource_failure/RESOURCE_CHECKER_WHOLE_INVERSE.json');need(pin(actual_inverse)==ACTUAL_RESOURCE_INVERSE_PIN,'whole actual failed-stage resource derivation')
    original_resource=read(here/'ORIGINAL_CI_DRIVER.py');need(pin(original_resource)=={'bytes':66111,'sha256':'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'},'same complete original resource source')
    OLD=module(old,path,'_actual_failed_resource_closure_driver');old_out=out/'original';new_out=out/'repaired';old_out.mkdir();new_out.mkdir()
    old_observe=OLD.resource_checker(here,old_out);new_observe=R.resource_checker(here,new_out)
    old_rows,old_missing=closure(old_observe);new_rows,new_missing=closure(new_observe)
    need(old_missing==['Decimal']and not new_missing,'complete original global dependency closure repaired')
    try:old_observe.__globals__['duration_seconds']('30min')
    except NameError as error:
        need(str(error)=="name 'Decimal' is not defined",'same actual missing Decimal error');old_error={'type':type(error).__name__,'text':str(error)}
    else:raise AssertionError('original missing namespace unexpectedly accepted')
    need(new_observe.__globals__['Decimal']is Decimal,'exact standard-library Decimal binding')
    duration=new_observe.__globals__['duration_seconds'];positive=[]
    for text,expected in [('1800s','1800'),('30min','1800'),('1d','86400'),('1h 2min 3.004s 5ms 6us','3723.009006'),('0us','0'),('000.5s','0.5'),('900000000us','900')]:
        result=duration(text);need(isinstance(result,Decimal)and result==Decimal(expected),'exact original duration evaluation '+text);positive.append({'input':text,'exact_seconds':str(result)})
    refusals=[]
    for text,message in [('', 'incomplete systemd duration'),('infinity','incomplete systemd duration'),('-1s','unsupported systemd duration'),('.5s','unsupported systemd duration'),('1800','incomplete systemd duration'),('1s trailing','incomplete systemd duration')]:
        try:duration(text)
        except ValueError as error:need(str(error)==message,'unchanged original duration refusal');refusals.append({'input':text,'error':str(error)})
        else:raise AssertionError('original duration refusal absent')
    service_refusals=[]
    for service in ('heptatorch-current110-scalartype-x-1','heptatorch-current110-scalartype-1-1.service','heptatorch-current110-unknown-1-1'):
        try:new_observe(service,19,memory_max=4294967296,wall_seconds=1800)
        except ValueError as error:need(str(error)=='explicit CI stage service name required','unchanged original first guard refusal');service_refusals.append({'service':service,'error':str(error)})
        else:raise AssertionError('invalid service name accepted')
    need(new_observe.__defaults__==(4294967296,600)and R.MEMORY==OLD.MEMORY==4294967296 and R.OUTER_SECONDS==OLD.OUTER_SECONDS==1800 and R.CHILD_SECONDS==OLD.CHILD_SECONDS==1500 and R.NICE==OLD.NICE==19,'all original resource constants, defaults and explicit stage budgets unchanged')
    old_inverse=read(old_out/'RESOURCE_CHECKER_WHOLE_INVERSE.json');new_inverse=read(new_out/'RESOURCE_CHECKER_WHOLE_INVERSE.json')
    need(old_inverse==new_inverse==actual_inverse,'every actual original resource predicate and derivation byte unchanged')
    for p,raw in watched:need(R.read(p)==raw,'all complete watched source inputs unchanged')
    return {'schema':'heptatorch.current110.scalartype.resource-namespace-actual-failure-regression.v1','status':'PASS_COMPLETE_ORIGINAL_RESOURCE_GLOBAL_CLOSURE','original_failure_run':52932108998,'original_failure_artifact':18317326649,'old_driver':pin(old),'current_driver':pin(current),'actual_failure':pin(failed_raw),'original_error_reproduced':old_error,'old_closure':old_rows,'new_closure':new_rows,'old_missing_globals':old_missing,'new_missing_globals':new_missing,'exact_duration_cases':positive,'unchanged_duration_refusals':refusals,'unchanged_first_service_guard_refusals':service_refusals,'whole_original_resource_derivation':pin(actual_inverse),'all_other_driver_bytes_unchanged':True,'all_original_cgroup_predicates_unchanged':True,'original_resources':{'child_seconds':1500,'outer_seconds':1800,'aggregate_memory_max_bytes':4294967296,'nice':19,'cpu_quota':None},'all_inputs':[{'path':str(p),**pin(raw)}for p,raw in watched],'native_executed':False,'reference_executed':False,'systemd_executed':False,'observed_CI_resource_admission':None,'registry_qualification':None,'scope':'Real source-derived namespace closure, original Decimal arithmetic and original first-guard refusals. No mock cgroup data or inferred resource/native success.'}

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=Path(os.path.abspath(a.output));need(not out.exists()and not out.is_symlink(),'fresh preflight output');out.mkdir(parents=True);started=time.monotonic()
    try:report=verify(Path(__file__).resolve().parent,out)
    except BaseException:report={'schema':'heptatorch.current110.scalartype.resource-namespace-actual-failure-regression.v1','status':'FAIL','error':traceback.format_exc(),'native_executed':False,'systemd_executed':False,'registry_qualification':None}
    report['elapsed_seconds']=time.monotonic()-started;raw=enc(report)
    with (out/'REPORT.json').open('xb')as stream:stream.write(raw)
    need((out/'REPORT.json').read_bytes()==raw,'whole local preflight output readback');print(json.dumps({'status':report['status'],'report':pin(raw),'error':report.get('error'),'native_executed':False},sort_keys=True));return int(report['status']!='PASS_COMPLETE_ORIGINAL_RESOURCE_GLOBAL_CLOSURE')
if __name__=='__main__':raise SystemExit(main())
