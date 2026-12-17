"""Fresh source/OS and explicitly synthetic complete-wire controls; no HIA/Torch."""
import ast, copy, hashlib, importlib.util, json, os, struct, types
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--producer',type=Path,required=True)
parser.add_argument('--source-root',type=Path,required=True)
parser.add_argument('--live32-package',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
R=Path(__file__).resolve().parent
P=args.producer.resolve()
S=args.source_root.resolve()
L=args.live32_package.resolve()
OUT=args.output.resolve()
OUT.mkdir()
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
H=load(P,'legacy_candidate')
positive=[];refused=[]
def reject(label,fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,TypeError,IndexError) as e:refused.append({'control':label,'rejected':True,'error':repr(e)})
    else:raise AssertionError('accepted negative '+label)
paths=dict(bridge=S/'bridge.py',lifecycle=S/'lifecycle.py',owned=S/'pytorch_owned_tensor_oracle.py',
    session=S/'pytorch_session_oracle.py',support=S/'pytorch_oracle.py',legacy=S/'legacy_owner_rules.py',
    entry=S/'object-entry.py',observer=S/'owner_accounting_to.py',launcher=S/'run_frozen35_accounted.py')
raw,recs=H.sources(paths,'current35');spec=H.specification('current35',recs)
scope,defs,_,owned,nodes,_=spec['bridge'].prepare_sources(paths['owned'],paths['session'],paths['support'])
support={'struct':struct}
exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<fixed support definitions>','exec'),support)
observer=types.ModuleType('explicit_synthetic_owner_definition_provider')
observer.__file__=str(paths['observer']);observer.SESSIONS=[];observer.SCHEMA='SYNTHETIC_NO_OWNER_QUALIFICATION'
class NoReader:
    def __init__(self,*args):pass
class NoJournal:
    def __init__(self,*args):self.directory=OUT/'NO_OWNER_EVIDENCE'
    def close(self):pass
observer.OwnerReader=NoReader;observer.Journal=NoJournal
node=H.find_ast(ast.parse(raw['legacy']),['install'])
exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(paths['legacy']),'exec'),observer.__dict__)
exe=Path('/usr/bin/cat').resolve();image=H.sha(exe.read_bytes());trace=OUT/'constructor-current35-traces'
observer.install(spec['bridge'].install,scope,defs,owned,support['Program'],exe,trace,{'name':'SYNTHETIC_NO_OWNER'},OUT/'unused-owner')
b=H.bind_current35(scope,observer_module=observer,trace_directory=trace,capture_directory=OUT/'current35-birth',binary=exe,
    expected_image_sha256=image,source_paths=paths)
positive.append({'control':'complete original current35 class, defaults, closures and overlay pin','passed':True})
cls=scope['Session'];row={'case':spec['plan'][0]['case'],'frames':0};instance=cls(row)
base=cls.__mro__[2];base.close(instance);instance.stop()
launch=json.loads((b.target/'processes/000000/launch.json').read_bytes())
birth=H.BASIS.birth((b.target/'processes/000000/birth.proc-stat.bin').read_bytes(),instance.process.pid,os.getpid())
assert birth==launch['birth'] and instance.process.returncode==0 and H.same(b.pin(initial=False),b.before)
positive.append({'control':'actual original current35 Popen and complete original base close','pid':instance.process.pid,'birth':birth,'frames':0,'synthetic_owner_definition_provider':True})
old=cls.exchange.__defaults__;cls.exchange.__defaults__=(None,False)
reject('current35 Boolean default replaces integer',lambda:b.pin(initial=False));cls.exchange.__defaults__=old
old=base.close;base.close=lambda self:None
reject('current35 original direct close replacement',lambda:b.pin(initial=False));base.close=old
base.unexpected=lambda self:None
reject('extra original class method',lambda:b.pin(initial=False));del base.unexpected
old=scope['EXE'];scope['EXE']=Path('/bin/false')
reject('wrong original image global',lambda:b.pin(initial=False));scope['EXE']=old
reject('one constructor cannot qualify original35',lambda:b.finish(OUT/'absent35.json',OUT/'absent35outer.json'))
assert b.closed and scope['subprocess'] is b.real_subprocess
original_capture=(L/'run.py').read_bytes();old=b"IMAGE = '80445a8c433f20314d3bc7b00ebb68f6a70fa200ee2e6aba193cff21aabfbc17'"
new=("IMAGE = '"+image+"'").encode();assert original_capture.count(old)==1
loaded=OUT/'synthetic-loaded-capture.py';loaded.write_bytes(original_capture.replace(old,new));assert loaded.read_bytes().replace(new,old)==original_capture
cap=load(loaded,'synthetic_live32_capture');ns={'__name__':'fixed_live32_definitions','__file__':str(L/'frozen/oracle32.py')}
exec(compile((L/'frozen/oracle32.py').read_bytes(),ns['__file__'],'exec'),ns)
owner=types.SimpleNamespace(decode_owner=lambda *a:None,verify_snapshot=lambda *a:None,OwnerReader=NoReader)
out32=OUT/'constructor-live32-capture';out32.mkdir();audit=cap.Audit(out32,exe,ns,owner)
ns['Native']=audit.native_class();ns['os']=cap.OSTap(ns['os'],audit)
live=H.bind_live32(ns,audit=audit,capture_basis=L/'run.py',capture_directory=OUT/'live32-birth',binary=exe,expected_image_sha256=image)
positive.append({'control':'complete original live32 class/property/capture pin','passed':True})
child=ns['Native'](exe);child.close();audit.reports()
launch=json.loads((live.target/'processes/000000/launch.json').read_bytes())
birth=H.BASIS.birth((live.target/'processes/000000/birth.proc-stat.bin').read_bytes(),child.process.pid,os.getpid())
assert launch['birth']==birth and child.process.returncode==0 and H.same(live.pin(initial=False),live.before)
positive.append({'control':'actual original live32 Popen and complete original close/ProcessTap','pid':child.process.pid,'birth':birth,
    'communications':audit.children[0]['communications'],'close_calls':audit.children[0]['close_calls'],'synthetic_owner_definition_provider':True})
old=cap.ProcessTap.stdin;cap.ProcessTap.stdin=property(old.fget,lambda self,v:None)
reject('original ProcessTap property setter changed',lambda:live.pin(initial=False));cap.ProcessTap.stdin=old
old=cap.PLAN;cap.PLAN=old[::-1]
reject('original live32 plan order changed',lambda:live.pin(initial=False));cap.PLAN=old
base32=ns['Native'].__mro__[1];old=base32.run.__defaults__;base32.run.__defaults__=(False,None)
reject('live32 Boolean status default',lambda:live.pin(initial=False));base32.run.__defaults__=old
reject('one constructor cannot qualify original32',lambda:live.finish(OUT/'absent32.json',OUT/'absent32outer.json'))
assert live.closed and ns['subprocess'] is live.real_subprocess
def wire(ops,status=0,returned=None):
    body=b'HTORCH03'+struct.pack('<3Q',len(ops),32+64*len(ops),0)+b''.join(struct.pack('<8Q',op,0,0,0,0,0,0,0) for op in ops)
    count=0 if status else len(ops) if returned is None else returned
    reply=b'HTORSP03'+struct.pack('<3Q',3,count,status)+b''.join(struct.pack('<4Q',op,0,0,0) for op in ops[:count])
    return b'HTOWNR01'+struct.pack('<Q',len(body))+body,b'HTOWNS01'+struct.pack('<Q',len(reply))+reply
q,a=wire([53]);assert H.parse_pair(q,a,expected_status=0)['command_opcodes']==[53]
positive.append({'control':'explicit synthetic complete protocol framing','actual_native_frame':False})
for label,fn in [
    ('wrong external old protocol',lambda:H.parse_pair(b'HTOSES01'+q[8:],a)),
    ('wrong inner response protocol',lambda:H.parse_pair(q,a[:16]+b'HTORSP02'+a[24:])),
    ('truncated full response',lambda:H.parse_pair(q,a[:-1])),
    ('response trailing bytes',lambda:H.parse_pair(q,a+b'x')),
    ('Boolean expected status',lambda:H.parse_pair(q,a,expected_status=False)),
    ('Boolean returned count',lambda:H.parse_pair(q,a,expected_status=0,returned=True)),
    ('two frames cannot replace one',lambda:H.parse_pair(q+q,a+a))]:reject(label,fn)
root35=OUT/'synthetic-full-current35';root35.mkdir();rows=[]
for case in spec['plan']:
    d=root35/H.sha(case['case'].encode())[:16];d.mkdir();pairs=[wire([1]),wire([1]),wire([54])]
    q=b''.join(v[0] for v in pairs);a=b''.join(v[1] for v in pairs)
    (d/'requests.frames.bin').write_bytes(q);(d/'responses.frames.bin').write_bytes(a);chain=bytes(32)
    for qq,aa in pairs:chain=hashlib.sha256(chain+qq+aa).digest()
    rows.append(dict(case=case['case'],status='PASS',frames=3,request_bytes=len(q),response_bytes=len(a),
        all_responses_before_stdin_eof=True,single_native_process=True,
        private_node_observer=dict(status='PASS',frames_checked=3,eof_exit_assertions_executed=True,post_close_parameter_version_assertions_executed=True),
        v3_bridge={'ordered_wire_sha256':chain.hex()}))
original35=dict(schema='heptatorch.live-pytorch-owned-tensor-objects-v3.v1',status='PASS',cases=35,expected_cases=35,failed_cases=0,
    case_plan=spec['plan'],native_executable_sha256='1'*64,native_unchanged_during_run=True,
    source_files_unchanged_during_run={'synthetic':True},rows=rows,frames=105,compared_values=1,EXPLICIT_SYNTHETIC_NOT_NUMERICAL=True)
p35=OUT/'synthetic-original35.json';H.dump(p35,original35);f35=H.whole(p35)[1]
outer35=dict(schema='heptatorch.frozen35-private-node-accounted-run.v1',status='PASS',original_entry_return_code=0,exception=None,
    all_original_EOF_and_post_close_Version_gates_executed=True,numeric_oracle_rows_reclassified_by_wrapper=False,
    observer_overlay={'inverse_runtime_restoration_checked_after_execution':True},source_files_unchanged_during_run={'entry':True},
    source_custody={'entry':{k:recs['entry'][k] for k in ('path','bytes','sha256')}},
    original_oracle_report={**{k:f35[k] for k in ('path','bytes','sha256')},**{k:original35[k] for k in ('status','cases','failed_cases','frames','compared_values')}},
    observer_cases=[dict(case=r['case'],**r['private_node_observer']) for r in rows],EXPLICIT_SYNTHETIC_NOT_NUMERICAL=True)
i35=dict(trace_directory=str(root35),image={'sha256':'1'*64})
def c35(o=None,p=None):
    x=H.Inputs();v=H.current_wires(spec,i35,original35 if o is None else o,outer35 if p is None else p,f35,x);x.finish();return v
result=c35();assert len(result)==35 and sum(len(v['frames']) for v in result)==105
counts=H.collections.Counter(f['request']['body_sha256'] for r in result for f in r['frames']);assert max(counts.values())==70
positive.append({'control':'all35 synthetic complete wire/case join','cases':35,'frames':105,'repeated_wire_occurrences':70})
v=copy.deepcopy(original35);v['rows'].reverse();reject('current35 rows reordered',lambda:c35(v))
v=copy.deepcopy(original35);v['rows'][0]['private_node_observer']['post_close_parameter_version_assertions_executed']=False
p=copy.deepcopy(outer35);p['observer_cases'][0]['post_close_parameter_version_assertions_executed']=False
reject('post-close Version removed with matching outer record',lambda:c35(v,p))
p=copy.deepcopy(outer35);p['observer_cases'][0]['frames_checked']=True;reject('full observer counter Boolean',lambda:c35(p=p))
p=copy.deepcopy(outer35);p['source_custody']['entry']['bytes']+=1;reject('full original source bytes changed',lambda:c35(p=p))
extra=root35/'unlisted-complete-case';extra.mkdir();reject('extra current35 trace directory',c35);extra.rmdir()
first=root35/H.sha(rows[0]['case'].encode())[:16];p=first/'requests.frames.bin';old=p.read_bytes();p.write_bytes(old+old[:112])
reject('extra repeated current35 request',c35);p.write_bytes(old)
extra=first/'unlisted.bin';extra.write_bytes(b'');reject('extra current35 trace file',c35);extra.unlink()
p.rename(first/'held');p.symlink_to('held');reject('current35 trace symlink',c35);p.unlink();(first/'held').rename(p)
_,r32=H.sources(dict(oracle32=L/'frozen/oracle32.py',capture32=L/'run.py',loaded_capture32=L/'run.py'),'live32')
spec32=H.specification('live32',r32);root32=OUT/'synthetic-full-live32';(root32/'native').mkdir(parents=True)
i32=dict(trace_directory=str(root32),image={'sha256':spec32['capture'].IMAGE},loaded_original_code={'source_sha256':spec32['capture'].SOURCE})
children=[];rows32=[]
for index,case in enumerate(spec32['plan']):
    d=root32/'native'/('%02d-%s'%(index,case));d.mkdir();recipes=[([53],0,None)]
    if 22<=index<26:recipes.insert(0,([1,2,3],0,2))
    if case=='invalid-ordered-interval':recipes.insert(0,([1],7,None))
    frames=[];qh=hashlib.sha256();rh=hashlib.sha256()
    for number,(ops,status,returned) in enumerate(recipes):
        q,a=wire(ops,status,returned);fd=d/('frame-%05d'%number);fd.mkdir()
        for n,data in [('attempted-request.bin',q),('request.bin',q),('response.bin',a)]:(fd/n).write_bytes(data)
        frame=dict(index=number,directory=str(fd.relative_to(root32)),request_bytes=len(q),response_bytes=len(a),
            request_sha256=H.sha(q),response_sha256=H.sha(a),command_count=len(ops),expected_transport_status=status,
            returned_records_override=returned,early_stdout_EOF=False,original_assertions_passed=True,error=None,
            owner_before={'passed':True,'verification':{'all_original_84Q_predicates_retained':True}},
            owner_after={'passed':True,'verification':{'all_original_84Q_predicates_retained':True}})
        frames.append(frame);H.dump(fd/'transport.json',frame);qh.update(q);rh.update(a)
    for n in ['close-00.stdout','close-00.stderr']:(d/n).write_bytes(b'')
    ch=dict(case=case,directory=str(d.relative_to(root32)),started=True,pid=100000+index,proc_exe_sha256=i32['image']['sha256'],
        initialization_error=None,frames=frames,frames_completed=len(frames),request_stream_sha256=qh.hexdigest(),response_stream_sha256=rh.hexdigest(),
        close_calls=[{'failed_argument':False,'returned':True,'error':None}],
        communications=[dict(exit_code=0,stdout_EOF=True,stderr_EOF=True,stdout_bytes=0,stderr_bytes=0,stdout_sha256=H.sha(b''),stderr_sha256=H.sha(b''),error=None)])
    H.dump(d/'transport.json',ch);children.append(ch);rows32.append(dict(case=case,status='PASS',frames=len(frames),
        request_stream_sha256=qh.hexdigest(),response_stream_sha256=rh.hexdigest(),exact_binary32_words=1,
        serialized_state_bytes=1,absolute_version_comparisons=1,gradient_presence_comparisons=1))
original32=dict(schema='heptatorch.live-pytorch-tensor-rng-backward.v1',status='PASS',cases=32,expected_cases=32,failed_cases=0,
    pytorch_executed=True,one_native_process_per_trajectory=True,native_source_sha256=spec32['capture'].SOURCE,native_executable_sha256=spec32['capture'].IMAGE,
    oracle_provenance={'status':'PASS','checks':{k:True for k in spec32['capture'].CHECKS}},
    source_files_unchanged_during_run={k:True for k in ['native','source','oracle','reference_support','lock']},
    rows=rows32,EXPLICIT_SYNTHETIC_NOT_NUMERICAL=True)
for f in ['frames','exact_binary32_words','serialized_state_bytes','absolute_version_comparisons','gradient_presence_comparisons']:original32[f]=sum(r[f] for r in rows32)
p32=OUT/'synthetic-original32.json';H.dump(p32,original32);f32=H.whole(p32)[1]
outer32=dict(status='PASS_CURRENT701_ORIGINAL_LIVE32',cases=32,native_children=32,original_entry_exit=0,Torch_executed=True,
    native_executed=True,all_inputs_unchanged=True,native_children_actual=children,
    original_report={k:f32[k] for k in ['bytes','sha256','mode']},
    inputs={r32['capture32']['path']:{k:r32['capture32'][k] for k in ['bytes','sha256','mode']}},
    input_checks_after_execution={r32['capture32']['path']:True},EXPLICIT_SYNTHETIC_NOT_NUMERICAL=True)
def c32(o=None,p=None):
    x=H.Inputs();v=H.live_wires(spec32,i32,original32 if o is None else o,outer32 if p is None else p,f32,x);x.finish();return v
result=c32();assert len(result)==32 and sum(len(v['frames']) for v in result)==37
positive.append({'control':'all32 synthetic complete original check_actual/wire/capture join','cases':32,'frames':37,'original_refusal_population':1,'original_partial_prefix_population':4})
p=copy.deepcopy(outer32);p['native_children_actual'].append(copy.deepcopy(children[-1]));reject('extra live32 successful child record',lambda:c32(p=p))
o=copy.deepcopy(original32);o['rows'][0]['frames']=True;reject('True cannot replace original count one',lambda:c32(o=o))
p=copy.deepcopy(outer32);p['native_children_actual'][0]['close_calls'][0]['failed_argument']=True;reject('failed cleanup replaces normal original close',lambda:c32(p=p))
p=copy.deepcopy(outer32);p['native_children_actual'][0]['outer_cleanup_required']=True;reject('outer cleanup retry cannot qualify',lambda:c32(p=p))
p=copy.deepcopy(outer32);p['inputs'][r32['capture32']['path']]['mode']^=0o100;reject('whole input mode changed',lambda:c32(p=p))
fd=root32/children[0]['frames'][0]['directory'];p=fd/'transport.json';old=p.read_bytes();v=json.loads(old);del v['owner_after'];p.write_text(json.dumps(v))
reject('complete original frame ledger field removed',c32);p.write_bytes(old)
p=fd/'request.bin';old=p.read_bytes();p.write_bytes(b'x'+old[1:]);reject('complete actual request bytes changed',c32);p.write_bytes(old)
p=fd.parent/'close-00.stdout';p.write_bytes(b'x');reject('original EOF tail changed',c32);p.write_bytes(b'')
p=fd.parent/'close-01.stdout';p.write_bytes(b'');reject('unlisted retry close file',c32);p.unlink()
p=root32/'native'/'extra-child';p.mkdir();reject('extra actual native directory',c32);p.rmdir()
report=dict(schema='heptatorch.original35.legacy-identity-fresh-controls.v1',status='PASS_SOURCE_OS_BIRTH_AND_EXPLICIT_SYNTHETIC_WIRE_CONTROLS_ONLY',
    positive_controls=positive,refusal_controls=refused,positive_count=len(positive),refusal_count=len(refused),
    actual_standard_OS_children=2,actual_HIA_processes=0,actual_Torch_processes=0,original35_executed=False,original32_executed=False,
    numerical_or_owner_qualification=False,all_full_case_data_explicitly_synthetic=True,
    source={'path':str(P),'bytes':P.stat().st_size,'sha256':H.sha(P.read_bytes())},
    control_source={'path':__file__,'bytes':Path(__file__).stat().st_size,'sha256':H.sha(Path(__file__).read_bytes())})
H.dump(OUT/'report.json',report)
print(json.dumps({k:report[k] for k in ['status','positive_count','refusal_count','actual_standard_OS_children']}))

