"""Genuine archive binding and boundary checks; no H or native execution."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import types
import zlib

ROOT=Path(__file__).resolve().parent
P=ROOT/'prepared-actual'
I=ROOT/'installer-actual'


def need(x,m):
    if not x:raise AssertionError(m)


def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def module(raw,name):
    m=types.ModuleType(name);m.__file__=name
    exec(compile(raw,name,'exec'),m.__dict__);return m


F=module((P/'READONLY_BINDING_FACTORY.py').read_bytes(),'_genuine_unified_factory')
R=F.parse((P/'FACTORY_REQUEST.ready.json').read_bytes())
summary=F.parse((ROOT/'LOCAL_ACTUAL_BINDING.json').read_bytes())
raws={row['row']['path']:Path(row['local']).read_bytes()for row in summary['actual_factory_local_inputs']}
packed=(ROOT/'actual-machine/COMPLETE64_MACHINE_STACK_PROOF.json.zlib').read_bytes()
raws[R['complete_machine_proof']['compressed']['path']]=packed
actual_read=[]


def read(row):
    b=raws[row['path']];need(pin(b)==F.ident(row),'whole original actual fixture')
    actual_read.append(row);return b


before={path:pin(raw)for path,raw in raws.items()}
positive=F.bind(read,copy.deepcopy(R))
need(all(raw==(P/name).read_bytes()for name,raw in positive.items()),'all six factory outputs whole-byte identical')
need(len(actual_read)==36,'all18 exact initial and final reads')
checks=[]


def negative(label,mutate):
    request=copy.deepcopy(R);fixtures=dict(raws);extra={}
    mutate(request,fixtures,extra)
    calls=[]
    def rd(row):
        b=fixtures[row['path']];need(pin(b)==F.ident(row),'repinned complete negative fixture');calls.append(row);return b
    try:F.bind(rd,request)
    except (AssertionError,ValueError,KeyError,zlib.error)as e:
        checks.append(dict(label=label,rejected=True,exception=type(e).__name__,message=str(e),
                           complete_read_count=len(calls),fixture_changes=extra));return
    raise AssertionError('negative was accepted: '+label)


def put_actual(q,b,key,value):
    raw=enc(value);path=q['inputs'][key]['path'];b[path]=raw;q['inputs'][key]=dict(path=path,**pin(raw))


def raw_record(key,field,value):
    def mutate(q,b,extra):
        x=F.parse(b[q['inputs'][key]['path']]);x[field]=value;put_actual(q,b,key,x)
        extra.update(record=key,field=field,replacement=value)
    return mutate


def coherent_record_refresh(q,b,report):
    put_actual(q,b,'actual_report',report)
    hand=F.parse(b[q['inputs']['actual_handoff']['path']])
    hand['report']=q['inputs']['actual_report'];hand['complete_machine_proof']=q['complete_machine_proof']
    put_actual(q,b,'actual_handoff',hand)
    streams=F.parse(b[q['inputs']['actual_streams']['path']])
    terminal=F.parse(streams['stdout']['text'])
    terminal.update(report=q['inputs']['actual_report'],handoff=q['inputs']['actual_handoff'],stack=report['stack'])
    out=(json.dumps(terminal,sort_keys=True,allow_nan=False)+'\n').encode()
    streams['stdout'].update(bytes_hex=out.hex(),text=out.decode(),offset=0,next_offset=len(out),size=len(out),eof=True)
    put_actual(q,b,'actual_streams',streams)
    status=F.parse(b[q['inputs']['actual_status']['path']])
    status['log_bytes']['stdout']={'seen':len(out),'stored':len(out)}
    put_actual(q,b,'actual_status',status)


def report_mutation(label,fn):
    def mutate(q,b,extra):
        report=F.parse(b[q['inputs']['actual_report']['path']]);fn(report)
        coherent_record_refresh(q,b,report);extra.update(kind='repinned_complete_report',change=label)
    return mutate


def proof_mutation(label,fn=None,stream_mode=None):
    def mutate(q,b,extra):
        proof=F.parse(F.strict_proof(b[q['complete_machine_proof']['compressed']['path']],q['complete_machine_proof']['decoded']))
        if fn is not None:fn(proof)
        raw=enc(proof);pack=zlib.compress(raw,9)
        if stream_mode=='trailing':pack+=zlib.compress(b'{}',9)
        if stream_mode=='truncated':pack=pack[:-1]
        old_path=q['complete_machine_proof']['compressed']['path']
        q['complete_machine_proof']=dict(compressed=dict(path=old_path,**pin(pack)),decoded=pin(raw))
        b[old_path]=pack
        report=F.parse(b[q['inputs']['actual_report']['path']])
        report['complete_machine_proof']=q['complete_machine_proof']
        coherent_record_refresh(q,b,report);extra.update(kind='repinned_complete_proof',change=label,
            compressed=pin(pack),decoded=pin(raw))
    return mutate


negative('unbound-ready',lambda q,b,e:q.update(ready=False))
negative('wrong-actual-job',lambda q,b,e:q.update(job_id='unexecuted-job'))
negative('missing-original-build-input',lambda q,b,e:q['inputs'].pop('original_build'))
negative('reused-start',raw_record('actual_start','reused',True))
negative('incomplete-status',raw_record('actual_status','output_durable',False))
negative('timed-out-status',raw_record('actual_status','timed_out',True))
negative('watched-input-omission',report_mutation('one actual watched row removed',lambda x:x['watched_inputs'].pop(next(iter(x['watched_inputs'])))))
negative('unobserved-original65-argv',report_mutation('runtime observation false',lambda x:x.update(original65_child_argv_cwd_env_runtime_observed=False)))
negative('proof-one-unit-omitted',proof_mutation('one unit removed',lambda x:x['units'].pop()))
negative('proof-original65-terminal-corruption',proof_mutation('one original process exit changed',lambda x:x['original_processes'][0].update(exit_code=1)))
negative('proof-complete-stack-corruption',proof_mutation('required stack changed',lambda x:x['complete_stack'].update(required_stack_bytes=x['complete_stack']['required_stack_bytes']+8)))
negative('proof-page-stack-authority-corruption',proof_mutation('page stack authority changed',lambda x:x['page_stack_authority'].update(extra_unobserved=True)))
negative('proof-second-zlib-stream',proof_mutation('second zlib stream',stream_mode='trailing'))
negative('proof-truncated-zlib',proof_mutation('truncated original stream',stream_mode='truncated'))
need(len(checks)==14,'all14 actual binding refusals')
need({path:pin(raw)for path,raw in raws.items()}==before,'all original actual input bytes unchanged')

installer=(I/'INSTALL.py').read_bytes()
boundary=b'root=ordinary(FIXED["root"]);'
need(installer.count(boundary)==1,'one first mutation boundary')
prefix=installer[:installer.index(boundary)]
preflight=prefix+b'print(json.dumps(dict(status="PASS_ORIGINAL_INSTALLER_COMPLETE_PREWRITE", files=len(files), syntax=len(syntax), inverse_documents=len(inverse_checked)),sort_keys=True),flush=True)\n'
started=time.monotonic()
p=subprocess.run([sys.executable,'-I','-S','-B','-c',preflight.decode()],input=(I/'TRANSPORT.json').read_bytes(),
                 stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
need(p.returncode==0 and p.stderr==b'','real bounded installer prewrite succeeds: '+p.stderr.decode())
preflight_result=json.loads(p.stdout)
need(preflight_result==dict(status='PASS_ORIGINAL_INSTALLER_COMPLETE_PREWRITE',files=35,syntax=9,inverse_documents=14),
     'all35 controls nine ASTs and14 inverse checks before creation')
defs=installer[:installer.index(b'resource.setrlimit(resource.RLIMIT_CPU,(15,15));')]
NS={'__name__':'_installer_pure_prefix'};exec(compile(defs,'INSTALL.py#pure-definitions','exec'),NS)
inverse_neg=[]
for name,expected in NS['FIXED']['inverse_chains'].items():
    raw=(P/name).read_bytes();d=json.loads(raw)
    NS['verify_whole_chain'](raw,expected)
    d['edits'][0]['input']['sha256']='0'*64
    try:NS['verify_whole_chain'](enc(d),expected)
    except ValueError as e:inverse_neg.append(dict(name=name,rejected=True,error=str(e)))
    else:raise AssertionError('repinned damaged inverse accepted: '+name)
need(len(inverse_neg)==14,'every complete inverse checked')
old=(ROOT/'original/INSTALL.py').read_bytes();inv=json.loads((I/'INSTALLER_WHOLE_INVERSE.json').read_bytes())
F.whole_inverse(old,installer,inv,17)
report=dict(schema='r54.unified-page-stack.genuine-readonly-ready-checks.v1',
            status='PASS_ACTUAL_BINDING_AND_COMPLETE_INSTALLER_PREWRITE_ONLY',
            genuine_factory_outputs={name:pin(raw)for name,raw in positive.items()},
            genuine_complete_inputs=18,genuine_complete_reads=36,
            full_original_inputs_unchanged=True,actual_binding_negative_controls=checks,
            installer_prewrite=dict(controller=pin(installer),exact_prewrite_prefix=pin(prefix),
                local_process_exit=p.returncode,stdout_utf8=p.stdout.decode(),stdout=pin(p.stdout),stderr=pin(p.stderr),
                elapsed_seconds=time.monotonic()-started,full_prewrite_result=preflight_result,
                original_CPU_seconds=15,original_alarm_seconds=30,original_outer_seconds=35,
                original_AS_bytes=268435456,filesystem_mutation_executed=False),
            all14_inverse_negative_controls=inverse_neg,installer_complete_inverse_edits=17,
            H_process_started=False,readonly_physical_replay_executed=False,native_executed=False,
            full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)
(ROOT/'LOCAL_READY_CHECKS.json').write_bytes(enc(report))
print(json.dumps(dict(status=report['status'],factory_outputs=6,factory_inputs=18,factory_reads=36,
                     binding_negative_controls=14,inverse_negative_controls=14,installer=preflight_result,
                     report=pin(enc(report))),sort_keys=True))
