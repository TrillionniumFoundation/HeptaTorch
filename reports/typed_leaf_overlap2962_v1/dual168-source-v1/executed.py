import ast,gzip,hashlib,json,stat,subprocess,sys,time,traceback
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
ROOT=Path('/tmp/heptatorch-typed-overlap-dual168-native2962-c10d-v1')
BASIS=Path('/tmp/heptatorch-typed-overlap-prefix84-native2962-c10d-v1/source')
REFERENCE=Path('/tmp/heptatorch-typed-overlap-dual168-reference-c10d-v1/report.json')
snapshots={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 b=path.read_bytes();z=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 assert all(getattr(a,k)==getattr(z,k)for k in fields)
 value=tuple(getattr(a,k)for k in fields)
 if str(path)in snapshots:assert snapshots[str(path)]==(b,value)
 snapshots[str(path)]=(b,value);return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644)
def dump(path,j):put(path,(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def change(raw,edits,a,b,n):
 a=a.encode();b=b.encode();assert raw.count(a)==n,(a,raw.count(a),n)
 at=0
 for unused in range(n):
  at=raw.index(a,at);edits.append(dict(offset=at,old=a.decode(),new=b.decode()));raw=raw[:at]+b+raw[at+len(a):];at+=len(b)
 return raw
def inverse(raw,edits):
 for e in reversed(edits):
  at=e['offset'];a=e['old'].encode();b=e['new'].encode();assert raw[at:at+len(b)]==b;raw=raw[:at]+a+raw[at+len(b):]
 return raw
ROOT.mkdir(exist_ok=False);put(ROOT/'executed.py',payload['program'].encode());put(ROOT/'request-payload.json',payload_raw)
result=dict(status='FAIL_SOURCE_ONLY',native_executed=False,Torch_executed=False)
try:
 original=read(BASIS/'fixture/prefix84.py');wrapper=read(BASIS/'run_bound.py')
 assert pin(original)==dict(bytes=28021,sha256='fbcfc5b355744b6a6e04e961c9954742a005329c854736aafbee5a6462e6e91d')
 assert pin(wrapper)==dict(bytes=4848,sha256='19094cf6f8079f88837d01d9162e3154230fb04d3e2738e3f831cc553320e950')
 raw_reference=read(REFERENCE);assert pin(raw_reference)==dict(bytes=15444805,sha256='8c4292ab0750097fa152a22f6878458d685052451c0ba8ecb99832ebcd9c3545')
 rr=json.loads(raw_reference);assert rr['status']=='PASS_FIXED_TORCH_TYPED_OVERLAP_DUAL168_OBSERVATIONS_ONLY'and rr['cases_count']==len(rr['cases'])==168 and rr['backward_calls']==504
 assert not rr['native_HIA_executed']and not rr['numerical_qualification_granted']and not rr['candidate2962_qualified']
 compressed=gzip.compress(raw_reference,mtime=0);assert gzip.decompress(compressed)==raw_reference
 cp=pin(compressed);fixture=original;bound=wrapper;fe=[];we=[]
 fixture=change(fixture,fe,'Complete fixed-reference84 offset-zero overlapping leaf views with a visible BF16 vector boundary.','Complete fixed-reference168 genuinely overlapping views of genuinely overlapping leaves.',1)
 for old,new,count in [('prefix84','dual168',3),('PREFIX84','DUAL168',3),('full84','full168',4),('complete84','complete168',1),('all84','all168',1),('actual84','actual168',1),('==84','==168',4),('==252','==504',1)]:
  fixture=change(fixture,fe,old,new,count)
 fixture=change(fixture,fe,"(226908, '4f57232c2140b720ef4d9db9b39d8987b8c3bcef92d4788cd102d9c1b8f66b7a')","(%d, '%s')"%(cp['bytes'],cp['sha256']),1)
 fixture=change(fixture,fe,"bytes=8553577,sha256='d43450bdd8100719db42273f0e6dc70293c8a75f62de59fca0322839e5bd7d15'","bytes=15444805,sha256='8c4292ab0750097fa152a22f6878458d685052451c0ba8ecb99832ebcd9c3545'",1)
 fixture=change(fixture,fe,"not report['candidate2960_qualified'] and report","not report['candidate2960_qualified'] and not report['candidate2962_qualified'] and report",1)
 old_views="views=[('offset0_full_common_span_1d',[extent+1],[1],0),('offset0_broadcast_missing_leaf_tail',[2,extent,1],[0,1,1],0)]"
 new_views="views=[('wide_overlap_zero_origin',[2,extent+1,1],[1,1,1],0),('wide_overlap_leaf_origin',[2,extent+1,1],[1,1,1],1),('step2_overlap_zero_origin',[2,2,1],[2,2,1],0),('tail_overlap',[2,2,1],[1,1,1],extent)]"
 fixture=change(fixture,fe,old_views,new_views,1)
 old_check="need(len(view_addresses)==view_count and len(view_shape)!=len(shape) and all(0<=a<capacity for a in view_addresses),'independent view rank and exact original-capacity bounds')"
 new_check=old_check+"\n    need(view_count>0 and len(set(view_addresses))<view_count,'all four new view families are genuinely overlapping')"
 fixture=change(fixture,fe,old_check,new_check,1)
 for old,new,count in [('full84','full168',2),('complete84','complete168',4),('==252','==504',1),('expected=84','expected=168',1),('all252','all504',1)]:
  bound=change(bound,we,old,new,count)
 assert inverse(fixture,fe)==original and inverse(bound,we)==wrapper
 old_tree=ast.parse(original);new_tree=ast.parse(fixture);ast.parse(bound)
 def functions(tree):return {n.name:ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 old_functions=functions(old_tree);new_functions=functions(new_tree)
 unchanged=[k for k in old_functions if old_functions[k]==new_functions[k]]
 assert set(old_functions)==set(new_functions)and all(k in unchanged for k in('need','pin','save','load','canonical','words_hex','physical_words','raw_geometry','input_records','check_tensor_actual','source_predicates'))
 assert b"'child_timeout_seconds'"not in bound or b'child_timeout_seconds=3600'in bound
 assert b'child_timeout_seconds=3600'in bound and b'free>=20*(1<<30)'in bound
 source=ROOT/'source';F=source/'fixture';F.mkdir(parents=True)
 put(source/'basis-fixture.py',original);put(source/'basis-run_bound.py',wrapper)
 put(F/'dual168.py',fixture);put(source/'run_bound.py',bound)
 old_inputs=ast.literal_eval(next(n.value for n in old_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='INPUTS'for t in n.targets)))
 for name,(size,sha)in old_inputs.items():
  if name=='references/prefix84.json.gz':put(F/'references/dual168.json.gz',compressed)
  else:
   b=read(BASIS/'fixture'/name);assert pin(b)==dict(bytes=size,sha256=sha);put(F/name,b)
 manifest={str(p.relative_to(source)):{**pin(read(p)),'mode':stat.S_IMODE(p.stat().st_mode)}for p in sorted(source.rglob('*'))if p.is_file()}
 dump(ROOT/'source-manifest.json',manifest)
 proof=dict(population='full168',fixture=pin(fixture),wrapper=pin(bound),basis_fixture=pin(original),basis_wrapper=pin(wrapper),
  fixture_edits=fe,wrapper_edits=we,whole_fixture_inverse=True,whole_wrapper_inverse=True,unchanged_definitions=unchanged,
  original_reference=pin(raw_reference),reference_gzip=cp,source=str(source),native_executed=False,Torch_executed=False)
 dump(ROOT/'derivation.json',proof)
 argv=[sys.executable,'-I','-S','-B',str(F/'dual168.py'),'--population','full168','--check-inputs','--output',str(ROOT/'source-check')]
 started=time.monotonic();q=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
 put(ROOT/'source-check.stdout',q.stdout);put(ROOT/'source-check.stderr',q.stderr)
 terminal=dict(argv=argv,exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started)
 dump(ROOT/'source-check-terminal.json',terminal);assert q.returncode==0 and not q.stdout and not q.stderr
 checked_raw=read(ROOT/'source-check/report.json');checked=json.loads(checked_raw)
 assert checked['status']=='PASS_OVERLAP_DUAL168_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'and checked['planned_cases']==len(checked['plan'])==168 and checked['backward_calls']==504 and not checked['native_executed']and not checked['Torch_executed']
 checked_gz=gzip.compress(checked_raw,mtime=0);put(ROOT/'source-check.json.gz',checked_gz)
 for path in list(snapshots):read(path)
 result.update(status='PASS_COMPLETE168_FIXED_REFERENCE_FULL_INVERSES_AND_OWNER_SOURCE_ONLY',cases=168,backwards=504,proof=proof,terminal=terminal,source_check=pin(checked_raw),source_check_gzip=pin(checked_gz),original_child_timeout_seconds=3600,original_filesystem_floor_bytes=20*(1<<30),all_original_inputs_physically_unchanged=True,runtime_qualified=False)
except BaseException:result['error']=traceback.format_exc()
dump(ROOT/'report.json',result);print(json.dumps({k:result.get(k)for k in('status','cases','backwards','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
