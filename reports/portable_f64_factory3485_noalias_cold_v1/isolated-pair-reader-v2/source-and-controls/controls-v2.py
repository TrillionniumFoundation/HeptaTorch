"""Finite source controls: no production binding, cold, native or Torch."""
import copy,hashlib,importlib.util,json,os,resource,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=HERE/'candidate-v2/repository/tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
OUT=HERE/'controls-v2'
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
I=load(PACKAGE/'isolation.py','isolated_pair_source_controls')
K=load(PACKAGE/'basis-custody.py','original_custody_source_controls')
need=I.need;rows=[]
def positive(name,fn):
    value=fn();rows.append(dict(name=name,outcome='PASS_POSITIVE',result=value));return value
def negative(name,fn):
    try:fn()
    except (AssertionError,ValueError,TypeError,OSError) as e:
        rows.append(dict(name=name,outcome='PASS_REJECTED',exception_type=type(e).__name__,message=str(e)));return
    raise AssertionError('control did not reject: '+name)
def pinned(path):return I.stream_record(path)
def full(value):return dict(schema='heptatorch.noalias3485.full-cold-binding.v1',
    status='PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING',native_sha256='c'*64,
    control_fixture_only=True,complete_original_source_bindings_executed=False,value=value)
need(not OUT.exists(),'fresh complete finite controls root');OUT.mkdir()
lock=hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest()
positive('whole explicit source lock and original full inverse',lambda:I.bootstrap(lock)[1])
negative('wrong complete reader lock',lambda:I.bootstrap('0'*64))
corpus=[None,True,False,0,1,-1,1<<64,-(1<<64),0.0,-0.0,1.0,1.5,1e-300,1e300,
    '', 'quote"slash\\ newline\n tab\t', '中文 α 😃',[],{},[True,1,1.0,-0.0],
    {'z':[],'a':{'k':[None,{},[],False]}}, {'insertion-b':2,'insertion-a':1},
    {'long_boundary':'x'*(2*(1<<20)+19)+'\n"尾'}]
for number,value in enumerate(corpus):
    case=OUT/('format-%02d'%number);case.mkdir()
    left=full(value);right=full({'nested':value,'different':[value,False]})
    a=I.save(case/'first.json',K.json_bytes(left));b=I.save(case/'second.json',K.json_bytes(right))
    comparison=dict(compared_files=96,native_sha256='c'*64,
        actual_artifacts_compared_byte_for_byte=True,shared_artifact_inodes_rejected=True)
    inverse=dict(complete_original={'unicode':'λ','flag':False,'null':None},value=value)
    actual=I.original_pair_values(K,I.OriginalJSON(a),I.OriginalJSON(b),inverse,comparison)
    expected=I.original_pair_values(K,left,right,inverse,comparison)
    raw=K.json_bytes(expected);got=b''.join(I.canonical_pair_chunks(actual))
    need(got==raw,'all complete rendered bytes equal original K.json_bytes')
    I.save_pair(case/'pair.json',actual)
    need((case/'pair.json').read_bytes()==raw and K.same(expected,K.parse_json(raw)),
         'all complete fields equal original canonical predicate')
    rows.append(dict(name='complete original canonical embedding %02d'%number,
        outcome='PASS_POSITIVE',compared_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        whole_nested_values_retained=True))
    positive('complete top-level original scalar read %02d'%number,lambda row=a:I.original_summary(row))
for name,a,b,want in [('bool-int',True,1,False),('int-float',1,1.0,False),
    ('float-signed-zero',0.0,-0.0,False),('list-tuple',[1,False],(1,False),True),
    ('dictionary-insertion',{'b':2,'a':1},{'a':1,'b':2},True)]:
    need(I.same(a,b)==K.same(a,b)==want,'exact original JSON equality semantics')
    rows.append(dict(name='original equality '+name,outcome='PASS_POSITIVE',original_equal=want))
negative('nonfinite NaN remains rejected',lambda:I.encoded(float('nan')))
negative('nonfinite infinity remains rejected',lambda:I.parse(b'Infinity'))
negative('duplicate complete JSON key rejected',lambda:I.parse(b'{"key":1,"key":2}'))
base=OUT/'format-20';aa=pinned(base/'first.json');bb=pinned(base/'second.json')
original=K.parse_json((base/'pair.json').read_bytes())
comparison=original['complete_original_pair_result'];inverse=original['whole_original_pair_reader_inverse']
values=I.original_pair_values(K,I.OriginalJSON(aa),I.OriginalJSON(bb),inverse,comparison)
mutations={
    'main status':lambda v:v.__setitem__('status','OTHER'),
    'main source':lambda v:v['source'].__setitem__('sha256','0'*64),
    'main profile':lambda v:v.__setitem__('profile','OTHER'),
    'first full nested field':lambda v:v['first']['value'].__setitem__('new_unread_field',True),
    'second full nested field':lambda v:v['second']['value'].__setitem__('new_unread_field',1.0),
    'full original inverse':lambda v:v['whole_original_pair_reader_inverse'].__setitem__('unread',False),
    'full96 result':lambda v:v['complete_original_pair_result'].__setitem__('compared_files',95),
    'native digest':lambda v:v.__setitem__('native_sha256','0'*64),
    'scope flag type':lambda v:v.__setitem__('runtime_qualified',0),
    'missing original field':lambda v:v.pop('historical_parent_binding_executed'),
    'extra main field':lambda v:v.__setitem__('extra',None),
}
for number,(name,mutate) in enumerate(mutations.items()):
    value=copy.deepcopy(original);mutate(value);path=OUT/('bad-main-%02d.json'%number)
    updated=I.save(path,K.json_bytes(value))
    negative('synchronized main record rejected: '+name,lambda p=path:I.complete_render_equal(p,values))
    rows[-1]['synchronized_corrupted_main_record']=updated
physical=OUT/'physical';physical.mkdir()
raw=K.json_bytes(full({'same':'whole'}));I.save(physical/'a.json',raw);I.save(physical/'b.json',raw)
positive('whole equality through two actual EOFs',lambda:I.complete_equal(physical/'a.json',physical/'b.json'))
I.save(physical/'changed.json',raw.replace(b'whole',b'wholE'))
negative('same-length complete report byte mutation',lambda:I.complete_equal(physical/'a.json',physical/'changed.json'))
negative('same report inode is not independent',lambda:I.complete_equal(physical/'a.json',physical/'a.json'))
os.link(physical/'a.json',physical/'linked.json')
negative('hardlink report refused',lambda:I.stream_record(physical/'linked.json'))
(physical/'linked.json').unlink()
I.save(physical/'mode.json',raw);(physical/'mode.json').chmod(0o600)
negative('changed exact mode refused',lambda:I.stream_record(physical/'mode.json'))
I.save(physical/'trailing.json',raw+b' ')
negative('terminal canonical newline required',lambda:list(I.original_chunks(pinned(physical/'trailing.json'))))

# Ordinary Python harnesses exercise only process/EOF/resource preservation.
# The complete production original_module and original bind are never called.
process_root=OUT/'benign-python-children';process_root.mkdir()
fixture='''import argparse,json,os,sys,time
p=argparse.ArgumentParser()
for n in ('build','source-package','expected-source-report-sha256','expected-successor-report-sha256','expected-lock-sha256','output'):p.add_argument('--'+n,required=True)
a=p.parse_args()
mode=os.path.basename(os.getcwd())
if mode=='fail':
 print('original diagnostic prefix',flush=True);print('actual diagnostic stderr',file=sys.stderr,flush=True);raise SystemExit(3)
if mode=='timeout':
 print('partial before timeout',flush=True);print('stderr before timeout',file=sys.stderr,flush=True);time.sleep(5);raise SystemExit(4)
v={'schema':'heptatorch.noalias3485.full-cold-binding.v1','status':'PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING','native_sha256':'c'*64,'benign_control_fixture_only':True,'full_source_binding_executed':False}
with open(a.output,'x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\\n')
os.chmod(a.output,0o644)
print(v['status'],flush=True)
'''
for mode in ('success','fail','timeout'):
    (process_root/mode).mkdir();I.save(process_root/mode/'binding.py',fixture.encode())
args=types.SimpleNamespace(build=physical,second=physical,source_package=physical,
    expected_source_report_sha256='1'*64,expected_successor_report_sha256='2'*64,
    expected_second_source_report_sha256='3'*64,expected_second_successor_report_sha256='4'*64)
resource.setrlimit(resource.RLIMIT_AS,(I.TOTAL_ADDRESS_BYTES,)*2)
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
stage=positive('actual benign isolated Python child complete EOF and shared4GiB',
    lambda:I.run_one(None,None,process_root/'success',args,0,'actual-success',process_root,time.monotonic()+1200))
request=I.parse(Path(stage['request']['path']).read_bytes())
positive('full actual benign request terminal streams readback',lambda:I.checked_stage(
    stage,'actual-success',request['argv'],process_root/'success',1200))
negative('actual benign failing child preserves full raw streams',lambda:I.run_one(
    None,None,process_root/'fail',args,0,'actual-failure',process_root,time.monotonic()+1200))
negative('actual benign timeout preserves raw prefixes and cleanup',lambda:I.run_one(
    None,None,process_root/'timeout',args,0,'actual-timeout',process_root,time.monotonic()+15.2))
failure=I.parse((process_root/'actual-failure/terminal.json').read_bytes())
timeout=I.parse((process_root/'actual-timeout/terminal.json').read_bytes())
need(failure['returncode']==3 and (process_root/'actual-failure/stdout').read_bytes()==b'original diagnostic prefix\n'
     and (process_root/'actual-failure/stderr').read_bytes()==b'actual diagnostic stderr\n','actual complete original failure streams')
need(timeout['timed_out'] is True and timeout['cleanup_signals']
     and (process_root/'actual-timeout/stdout').read_bytes()==b'partial before timeout\n'
     and (process_root/'actual-timeout/stderr').read_bytes()==b'stderr before timeout\n','actual timeout prefixes preserved')
report=dict(schema='heptatorch.noalias3485.isolated-pair-finite-controls.v2',
    status='PASS_FINITE_SOURCE_SERIALIZATION_AND_PROCESS_CONTROLS_ONLY',
    positive_count=sum(r['outcome']=='PASS_POSITIVE' for r in rows),
    rejected_count=sum(r['outcome']=='PASS_REJECTED' for r in rows),rows=rows,
    fixed_reader_lock_sha256=lock,full_source_binding_executed=False,
    original_pair_executed=False,actual_pair_qualified=False,compiler_executed=False,
    native_executed=False,Torch_executed=False,ordinary_benign_python_children=3,
    original_budgets_not_increased=True,complete_original_functions_retained=True,
    all_complete_controls_files={p.relative_to(OUT).as_posix():pinned(p) for p in sorted(OUT.rglob('*'))
        if p.is_file() and p.stat().st_nlink==1 and (p.stat().st_mode&0o777)==0o644})
I.save(OUT/'report.json',report)
print(json.dumps(dict(status=report['status'],positive_count=report['positive_count'],rejected_count=report['rejected_count'])),flush=True)
