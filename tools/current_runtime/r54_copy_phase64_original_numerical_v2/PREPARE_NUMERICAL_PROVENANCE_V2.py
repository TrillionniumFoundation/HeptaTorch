import ast,copy,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent
D=W/'native-original'
P1=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v1')
P=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
N=H+'/r54-smallint-copy-phase64-comparison-controls-v2'
A=H+'/r54-smallint-copy-phase64-comparison-actual-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def edit(b,old,new,label,steps):
 if isinstance(old,str):old=old.encode()
 if isinstance(new,str):new=new.encode()
 assert b.count(old)==1,(label,b.count(old));off=b.index(old);a=b[:off]+new+b[off+len(old):]
 steps.append(dict(label=label,offset=off,before=pin(b),after=pin(a),removed=old.decode(),inserted=new.decode()));return a
def inverse(b,a,label,steps=None):
 if steps is None:steps=[dict(offset=0,before=pin(b),after=pin(a),removed=b.decode(),inserted=a.decode())]
 v=b
 for s in steps:
  x,y=s['removed'].encode(),s['inserted'].encode();i=s['offset'];assert pin(v)==s['before']and v[i:i+len(x)]==x;v=v[:i]+y+v[i+len(x):];assert pin(v)==s['after']
 assert v==a
 for s in steps[::-1]:
  x,y=s['removed'].encode(),s['inserted'].encode();i=s['offset'];assert v[i:i+len(y)]==y;v=v[:i]+x+v[i+len(y):]
 assert v==b
 return dict(schema='r54.copy-phase64.reference-provenance.whole-inverse.v2',label=label,before=dict(**pin(b),whole_utf8=b.decode()),after=dict(**pin(a),whole_utf8=a.decode()),steps=steps)
def funcs(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
P.mkdir(parents=True,exist_ok=False)
old_q=json.loads((P1/'REQUEST.json').read_bytes());q=copy.deepcopy(old_q)
original_manifest=json.loads((D/'COMPLETE_SOURCE_INPUTS.original.json').read_bytes())
references=json.loads((D/'BINDING_REQUEST.original.json').read_bytes())['request']['references']
roles={}
for role,key,here,reader,filename,body_pin in [
 ('original731','legacy_reference','tests/rankn_typed_classify_v1','tests/rankn_typed_classify_v1/run.py','ORIGINAL731',dict(bytes=5760,sha256='bb3d41c50c658fd0beb09bd8cafa6f83186f5af0c8c2ed582d59f1b5b5a0cf49')),
 ('additional1068','added_reference','tests/r54_smallint_classify_v1','tests/r54_smallint_classify_v1/reference_readback.py','ADDITIONAL1068',dict(bytes=5764,sha256='8e61852abf6abff4fee839d52e4c2deaf115932edd83cf6b5a2155f4a92ec3d9'))]:
  report=json.loads((D/(filename+'_REPORT.json')).read_bytes());raw=(D/(role+'.process.json')).read_bytes();process=json.loads(raw)
  assert pin(raw)=={k:references[role]['inner_process'][k]for k in('bytes','sha256')}
  roles[role]=dict(request_key=key,relative_directory=here,reader_file=reader,reader_body=body_pin,
    endpoint=q['new_request'][key],process=references[role]['inner_process'],actual_argv=process['argv'],captured_source_files=report['source_files'])
K=dict(original_repository=H+'/r54-smallint-classify-comparison-controls-v1/repository',original_installation=q['original_installation'],
 original_manifest=pin((D/'COMPLETE_SOURCE_INPUTS.original.json').read_bytes()),original_files=original_manifest['files'],roles=roles,
 interpreter=json.loads((D/'ORIGINAL731_REPORT.json').read_bytes())['interpreter'])
helper=('import ast,json\nfrom pathlib import Path\nfrom types import FunctionType\nK='+repr(K)+'\n\n').encode()+(W/'REFERENCE_PROVENANCE_BODY.py').read_bytes()
ast.parse(helper);put('REFERENCE_PROVENANCE.py',helper);put('REFERENCE_PROVENANCE_CONSTANTS.json',K)
base=(D/'aggregate_native_compare.py').read_bytes();steps=[];s=base
s=edit(s,'def run_original(scopes, binder, q):','def run_original(scopes, binder, q, reference_reader):','explicit whole original reader binding',steps)
s=edit(s,'    namespace["binder"] = binder\n','    namespace["binder"] = binder\n    namespace["read_reference"] = reference_reader\n','only additional reader global',steps)
s=edit(s,'and all(namespace[k] is v for k, v in original.main.__globals__.items() if k != "binder"),\n                        "whole original 731 main body and all non-binding globals retained")',
 'and reference_reader.__code__ is original.read_reference.__code__\n                        and all(namespace[k] is v for k, v in original.main.__globals__.items() if k not in ("binder", "read_reference")),\n                        "whole original 731 main code and reader code; all other globals retained")','retain exact code-object and all other global identities',steps)
s=edit(s,'return {"main_code_object_identical": True, "all_other_globals_identical": True,',
 'return {"main_code_object_identical": True, "reader_code_object_identical": True, "explicit_binding_globals": ["binder", "read_reference"], "all_other_globals_identical": True,','record exact two binding globals',steps)
anchor='    added_reader = module(HERE / "reference_readback.py", "smallint_complete_additive_readback")\n'
s=edit(s,anchor,anchor+'    provenance_module = module(HERE / "REFERENCE_PROVENANCE.py", "smallint_actual_producer_provenance")\n    reference_readers, provenance_proof = provenance_module.bind(strict, ROOT, q, scopes.original_run, added_reader)\n','independent old/new/captured producer proof',steps)
for i in range(2):
 old='scopes.original_run.read_reference(Path(q["legacy_reference"]["directory"]))'
 at=s.find(old.encode());assert at>=0
 before=s;s=s[:at]+b'reference_readers["original731"](Path(q["legacy_reference"]["directory"]))'+s[at+len(old):]
 steps.append(dict(label='bind original731 reader at complete read '+str(i),offset=at,before=pin(before),after=pin(s),removed=old,inserted='reference_readers["original731"](Path(q["legacy_reference"]["directory"]))'))
for i in range(3):
 old=b'added_reader.read_reference';at=s.find(old);assert at>=0;before=s;s=s[:at]+b'reference_readers["additional1068"]'+s[at+len(old):]
 steps.append(dict(label='bind unchanged additive reader at use '+str(i),offset=at,before=pin(before),after=pin(s),removed=old.decode(),inserted='reference_readers["additional1068"]'))
s=edit(s,'legacy_invocation = run_original(scopes, binder, q)','legacy_invocation = run_original(scopes, binder, q, reference_readers["original731"])','pass exact same-code reader to original main',steps)
s=edit(s,'        runtime.final_read(repository, strict, original_manifest, original_inputs)\n','        runtime.final_read(repository, strict, original_manifest, original_inputs)\n        provenance_module.final_read(strict, provenance_proof)\n','complete final producer identity read',steps)
s=edit(s,'"complete_source_inputs": initial_sources,','"complete_source_inputs": initial_sources, "complete_reference_provenance": provenance_proof,','retain whole provenance in actual result',steps)
ast.parse(s);put('native_compare.py',s);native_inverse=inverse(base,s,'whole aggregate; original main/reader code objects and all numerical control bodies retained',steps);put('NATIVE_COMPARE_WHOLE_INVERSE.json',native_inverse)
for n in ['module','enc','functions','derived_controls','input_rows','execute_added']:assert funcs(base)[n]==funcs(s)[n]
q['output']=N;q['schema']='r54.copy-phase64.original-numerical-rerun.preparation.v2'
manifest=json.loads((P1/'COMPLETE_SOURCE_INPUTS.json').read_bytes())
manifest['files']['tests/r54_smallint_classify_v1/native_compare.py']=pin(s)
manifest['files']['tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py']=pin(helper)
mr=enc(manifest)
q['metadata']['repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json']=dict(**pin(mr),whole_utf8=mr.decode())
q['metadata']['repository/tests/r54_smallint_classify_v1/native_compare.py']=dict(**pin(s),whole_utf8=s.decode())
q['extra_files']={'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py':dict(**pin(helper),whole_utf8=helper.decode())}
q['new_request']['source_manifest']=dict(path=N+'/repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json',**pin(mr))
q['new_request']['output']=A
q['new_launch']['args']=['-I','-S','-B',N+'/repository/tests/r54_smallint_classify_v1/native_compare.py','--request',N+'/NATIVE_REQUEST.ready.json']
q['new_launch']['idempotency_key']='r54-copy-phase64-native-original731-additional1068-2'
q['whole_inverses']={
 'repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json':old_q['whole_inverses']['repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'],
 'repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json':inverse((D/'COMPLETE_SOURCE_INPUTS.original.json').read_bytes(),mr,'one current source pin plus exact new aggregate/provenance producer'),
 'repository/tests/r54_smallint_classify_v1/native_compare.py':native_inverse,
 'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py':inverse(b'',helper,'one new explicit source-provenance helper; no prior body deleted'),
 'native_request':inverse((P1/'NATIVE_REQUEST.previous-actual.json').read_bytes(),enc(q['new_request']),'actual current source/native unchanged; fresh producer manifest and output'),
 'native_launch':inverse((D/'native_args.txt').read_bytes(),enc(q['new_launch']),'same original budgets; explicit new producer and unique fresh run')}
body=(W/'MATERIALIZE_NUMERICAL_RERUN_BODY.py').read_bytes();bs=[]
body=edit(body,"'metadata','new_request'","'metadata','extra_files','new_request'",'one explicit added source file field',bs)
body=edit(body,'r54.copy-phase64.original-numerical-rerun.preparation.v1','r54.copy-phase64.original-numerical-rerun.preparation.v2','fresh preparation schema',bs)
body=edit(body,"'repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json'}","'repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json','repository/tests/r54_smallint_classify_v1/native_compare.py'}",'three exact original file changes',bs)
body=edit(body,"for name,record in q['metadata'].items():","assert set(q['extra_files'])=={'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py'}\nfor name,record in {**q['metadata'],**q['extra_files']}.items():",'one complete added provenance helper',bs)
body=edit(body,"len(manifest['files'])==88","len(manifest['files'])==89",'exact added manifest member',bs)
body=edit(body,"if label in q['metadata']:assert b==before[label]and a==after[label]","if label in q['metadata']:assert b==before[label]and a==after[label]\n if label in q['extra_files']:assert b==b''and a==after[label]",'complete new helper inverse',bs)
body=edit(body,'assert len(syntax)==73','assert len(syntax)==74','one exact new Python helper',bs)
anchor='finish_watch()\nreport=dict('
preflight='''# Actual full readers execute here with their original predicates and actual captures.
aggregate_path=O/'repository/tests/r54_smallint_classify_v1/native_compare.py'
aggregate=types.ModuleType('current_copy_phase64_original_numerical_preflight');aggregate.__file__=str(aggregate_path)
exec(compile(read(aggregate_path),str(aggregate_path),'exec'),aggregate.__dict__)
runtime=aggregate.module(aggregate.HERE/'runtime_support.py','current_reference_preflight_runtime')
repository,strict,cases,scopes,original_manifest=runtime.load()
added_module=aggregate.module(aggregate.HERE/'reference_readback.py','current_reference_preflight_added')
provenance_module=aggregate.module(aggregate.HERE/'REFERENCE_PROVENANCE.py','current_reference_preflight_provenance')
reference_readers,reference_binding=provenance_module.bind(strict,repository,new_request,scopes.original_run,added_module)
actual_reference_readback={}
for role,key,count,calls in [('original731','legacy_reference',731,2193),('additional1068','added_reference',1068,3204)]:
 result=reference_readers[role](Path(new_request[key]['directory']))
 assert len(result[0])==len(result[1])==result[2]['cases']==count and result[2]['calls']==calls
 assert result[0]==(cases.legacy if role=='original731'else cases.added)
 assert reference_readers[role](Path(new_request[key]['directory']))==result
 actual_reference_readback[role]=dict(cases=count,calls=calls,complete_original_return=pin(enc(result)),all_original_predicates_executed=True,full_repeated_read_equal=True)
provenance_module.final_read(strict,reference_binding)
finish_watch()
report=dict('''
body=edit(body,anchor,preflight,'whole actual reference readback before any native process is launched',bs)
body=edit(body,"original_input_files=92,original_repository_files=89,unchanged_original_files=90,changed_data_files=2,python_AST_and_compile=len(syntax),original66_inputs_unchanged=True,","original_input_files=92,current_input_files=93,original_repository_files=89,current_repository_files=90,unchanged_original_files=89,changed_original_files=3,added_files=1,python_AST_and_compile=len(syntax),original66_inputs_unchanged=True,",'explicit full original/current populations',bs)
body=edit(body,'all_original_numerical_entry_and_controls_bytes_unchanged=True,','all_original731_main_and_reader_code_objects_unchanged=True,all_original_numerical_controls_bytes_unchanged=True,actual_reference_readback=actual_reference_readback,complete_reference_binding=reference_binding,','actual reader result and exact dispatch scope',bs)
body=edit(body,'source_members=110,whole_inverses=4,','source_members=110,whole_inverses=6,','complete six inverses',bs)
put('MATERIALIZER_BODY_V1_TO_V2_WHOLE_INVERSE.json',inverse((W/'MATERIALIZE_NUMERICAL_RERUN_BODY.py').read_bytes(),body,'complete preparation body inverse; all original physical and numerical limits retained',bs))
put('MATERIALIZE_NUMERICAL_RERUN_BODY.v2.py',body)
qr=enc(q);assert len(qr)<=1048576;put('REQUEST.json',qr)
old_controller=(P1/'MATERIALIZE_NUMERICAL_RERUN.py').read_bytes();header=old_controller[:old_controller.index((W/'MATERIALIZE_NUMERICAL_RERUN_BODY.py').read_bytes())];cs=[]
header=edit(header,'sys,time,zlib','sys,time,zlib,types','explicit pure module namespace for original readers',cs)
header=edit(header,repr(pin((P1/'REQUEST.json').read_bytes())),repr(pin(qr)),'exact current request identity',cs)
header=edit(header,"comparison-controls-v1'","comparison-controls-v2'",'fresh controls root',cs)
header=edit(header,"comparison-actual-v1'","comparison-actual-v2'",'fresh actual output',cs)
controller=header+body;ast.parse(controller);put('MATERIALIZE_NUMERICAL_RERUN.py',controller)
put('MATERIALIZER_V1_TO_V2_WHOLE_INVERSE.json',inverse(old_controller,controller,'complete prior prepared controller preserved; v1 actual failure not reused'))
launch=copy.deepcopy(json.loads((P1/'INSTALL_LAUNCH.json').read_bytes()));launch['args']=['-I','-S','-B','-c',controller.decode()];launch['stdin']=qr.decode();launch['idempotency_key']='r54-copy-phase64-original731-additional1068-controls-v2';put('INSTALL_LAUNCH.json',launch)
put('INSTALL_LAUNCH_WHOLE_INVERSE.json',inverse((P1/'INSTALL_LAUNCH.json').read_bytes(),enc(launch),'fresh exact code, request and key only; all original preparation budgets unchanged'))
for n,r in q['metadata'].items():
 target=P/Path(n).name
 if target.exists():assert target.read_bytes()==r['whole_utf8'].encode()
 else:put(target.name,r['whole_utf8'].encode())
put('NATIVE_REQUEST.ready.json',q['new_request']);put('NATIVE_LAUNCH.ready.json',q['new_launch'])
for n,r in q['whole_inverses'].items():put('inverses/'+n.replace('/','__')+'.json',r)
print(json.dumps(dict(output=str(P),controller=pin(controller),request=pin(qr),launch=pin(enc(launch)),original_files=92,current_files=93,unchanged_original_files=89,changed_original_files=3,added_files=1,qualification=None),sort_keys=True))
