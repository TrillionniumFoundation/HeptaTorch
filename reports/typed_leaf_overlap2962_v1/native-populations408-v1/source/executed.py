import ast,gzip,hashlib,importlib.util,json,re,stat,subprocess,sys,time
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=sys.stdin.buffer.read();cfg=json.loads(payload_raw)
M=Path('/tmp/heptatorch-bound2962-all324-plus84-source-c10d-v1')
COLD=Path(cfg['cold']);BINDER=Path(cfg['binder']);BIN=COLD/'native/heptatorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 raw=path.read_bytes();b=path.lstat();assert all(getattr(a,k)==getattr(b,k)for k in('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink'));return raw
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644);assert read(path)==b
def dump(path,o):put(path,(json.dumps(o,sort_keys=True,indent=2)+'\n').encode())
def change(raw,edits,a,b,n):
 assert raw.count(a)==n,(a,raw.count(a),n)
 at=0
 for unused in range(n):
  at=raw.index(a,at);edits.append(dict(offset=at,old=a.decode(),new=b.decode()));raw=raw[:at]+b+raw[at+len(a):];at+=len(b)
 return raw
def inverse(raw,edits):
 for e in reversed(edits):
  at=e['offset'];a=e['old'].encode();b=e['new'].encode();assert raw[at:at+len(b)]==b;raw=raw[:at]+a+raw[at+len(b):]
 return raw
assert pin(read(BIN))==cfg['native'] and pin(read(BINDER))==cfg['binder_pin']
M.mkdir(exist_ok=False);put(M/'executed.py',cfg['program'].encode());put(M/'request-payload.json',payload_raw)
rows=[]
for population in (108,216,84):
 base=108 if population==108 else 216
 parent_root=Path('/tmp/heptatorch-typed-overlap108-native2960-c10d-v1'if base==108 else'/tmp/heptatorch-typed-overlap-viewbounds216-native2960-c10d-v1')
 stem='overlap108'if base==108 else'viewbounds216'
 final_stem='overlap108'if population==108 else'viewbounds216'if population==216 else'prefix84'
 out=Path('/tmp/heptatorch-typed-overlap108-native2962-c10d-v1'if population==108 else'/tmp/heptatorch-typed-overlap-viewbounds216-native2962-c10d-v1'if population==216 else'/tmp/heptatorch-typed-overlap-prefix84-native2962-c10d-v1')
 parent=read(parent_root/'source/fixture'/(stem+'.py'));wrapper=read(parent_root/'source/run_bound.py')
 expected_parent={108:dict(bytes=26355,sha256='741cd39e57026deafcef3d41a4658f50fb46ba517d0b2b0e0cb27135c2a0b554'),216:dict(bytes=28083,sha256='0463d9115d9000b9ba7e4eac6a3b5d935a4c980daf622121d59a8cc6a7ead4a4')}[base]
 expected_wrapper={108:dict(bytes=4855,sha256='390742a547f7d3345622fc5c20bac3b0130f830c2d0700c24e68144bb2d882ee'),216:dict(bytes=4855,sha256='99073ae400d7c12f327a908c5bffb846c46b385947943d956ff02a3388755be6')}[base]
 assert pin(parent)==expected_parent and pin(wrapper)==expected_wrapper
 fixture=parent;bound=wrapper;fe=[];we=[]
 if population==84:
  for src in(parent,wrapper):
   for value in re.findall(rb'[0-9a-f]{64}',src):assert b'216'not in value and b'648'not in value
  fixture=change(fixture,fe,b'216',b'84',18);fixture=change(fixture,fe,b'648',b'252',1)
  fixture=change(fixture,fe,b'viewbounds84',b'prefix84',3);fixture=change(fixture,fe,b'VIEWBOUNDS84',b'PREFIX84',3)
  fixture=change(fixture,fe,b'355859',b'226908',1)
  fixture=change(fixture,fe,b'1c1c7ff6ccc2945c609fc17928bbefe7f72b8405b776603ac3732e70804a4af8',b'4f57232c2140b720ef4d9db9b39d8987b8c3bcef92d4788cd102d9c1b8f66b7a',1)
  fixture=change(fixture,fe,b'13201322',b'8553577',1)
  fixture=change(fixture,fe,b'2a61277f61790714f4b74003458e73057dd3d9ee8f6d9004de9fad5a80928132',b'd43450bdd8100719db42273f0e6dc70293c8a75f62de59fca0322839e5bd7d15',1)
  fixture=change(fixture,fe,b"('rank6_all_zero',[2]*6,[0]*6)]",b"('rank6_all_zero',[2]*6,[0]*6),('rank6_visible_vector_boundary',[2]*6,[1,1,2,4,8,16])]",1)
  old_views=b"views=[('full_physical_span_1d',[extent],[1],1),('last_visible_scalar',[],[],extent),('before_base_scalar',[],[],0),('after_base_padding_scalar',[],[],extent+1),('different_rank_all_zero',[2,3,1],[0,0,0],1),('different_rank_empty',[2,0,3],[3,3,1],1)]"
  new_views=b"views=[('offset0_full_common_span_1d',[extent+1],[1],0),('offset0_broadcast_missing_leaf_tail',[2,extent,1],[0,1,1],0)]"
  fixture=change(fixture,fe,old_views,new_views,1)
  fixture=change(fixture,fe,b'Complete fixed-reference84 different-rank, offset and empty overlapping leaf views.',b'Complete fixed-reference84 offset-zero overlapping leaf views with a visible BF16 vector boundary.',1)
  fixture=change(fixture,fe,b"not report['candidate2954_qualified'] and report",b"not report['candidate2954_qualified'] and not report['candidate2960_qualified'] and report",1)
  bound=change(bound,we,b'216',b'84',7);bound=change(bound,we,b'648',b'252',2)
 fixture=change(fixture,fe,b'36935b01bd0f7553a86e73e31c610e7d5ea789062d6af9815d243469af87f0fa',cfg['native']['sha256'].encode(),1)
 fixture=change(fixture,fe,b'11206656',str(cfg['native']['bytes']).encode(),1)
 bound=change(bound,we,b'b7598ce457ffa450d535dc336b14f3d764405e259156f74d3ae0fdc3a5b60b5e',cfg['binder_pin']['sha256'].encode(),1)
 bound=change(bound,we,b'36935b01bd0f7553a86e73e31c610e7d5ea789062d6af9815d243469af87f0fa',cfg['native']['sha256'].encode(),1)
 bound=change(bound,we,b'11016',str(cfg['binder_pin']['bytes']).encode(),2)
 bound=change(bound,we,b'11206656',str(cfg['native']['bytes']).encode(),2)
 bound=change(bound,we,b'PASS_COMPLETE_TYPED_LEAF_OVERLAP2960_BUILD_BINDING',cfg['binding_status'].encode(),1)
 bound=change(bound,we,b'whole actual2960 cold build',b'whole actual2962 cold build',1)
 assert inverse(fixture,fe)==parent and inverse(bound,we)==wrapper
 ast.parse(fixture);ast.parse(bound)
 out.mkdir(exist_ok=False);source=out/'source';F=source/'fixture';F.mkdir(parents=True)
 put(source/'basis-fixture.py',parent);put(source/'basis-run_bound.py',wrapper)
 put(F/(final_stem+'.py'),fixture);put(source/'run_bound.py',bound)
 original_tree=ast.parse(parent)
 input_expr=next(n.value for n in original_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='INPUTS'for t in n.targets))
 original_inputs=ast.literal_eval(input_expr)
 for name,(size,sha)in original_inputs.items():
  original=parent_root/'source/fixture'/name;b=read(original);assert pin(b)==dict(bytes=size,sha256=sha)
  if population==84 and name=='references/viewbounds216.json.gz':
   b=read('/tmp/heptatorch-overlap-prefix84-preservation-c10d-v1/originals/report.json.gz')
   assert pin(b)==dict(bytes=226908,sha256='4f57232c2140b720ef4d9db9b39d8987b8c3bcef92d4788cd102d9c1b8f66b7a')
   assert pin(gzip.decompress(b))==dict(bytes=8553577,sha256='d43450bdd8100719db42273f0e6dc70293c8a75f62de59fca0322839e5bd7d15')
   name='references/prefix84.json.gz'
  put(F/name,b)
 before={str(p):read(p)for p in source.rglob('*')if p.is_file()}
 source_check=out/'source-check'
 argv=[sys.executable,'-I','-S','-B',str(F/(final_stem+'.py')),'--population','full%d'%population,'--check-inputs','--output',str(source_check)]
 q=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=False)
 put(out/'source-check.stdout',q.stdout);put(out/'source-check.stderr',q.stderr)
 terminal=dict(argv=argv,exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True)
 dump(out/'source-check-terminal.json',terminal);assert q.returncode==0 and not q.stdout and not q.stderr
 rr=read(source_check/'report.json');report=json.loads(rr);assert report['planned_cases']==population and report['backward_calls']==3*population and not report['native_executed']and not report['Torch_executed']
 put(out/'source-check.json.gz',gzip.compress(rr,mtime=0))
 assert all(read(Path(path))==b for path,b in before.items())
 proof=dict(population='full%d'%population,fixture=pin(fixture),wrapper=pin(bound),parent_fixture=expected_parent,parent_wrapper=expected_wrapper,fixture_edits=fe,wrapper_edits=we,whole_fixture_inverse=True,whole_wrapper_inverse=True,all_source_inputs_unchanged=True,original_owner_predicates_and_cleanup_unchanged=True,source_check=pin(rr),source_check_gzip=pin(read(out/'source-check.json.gz')),terminal=terminal,source=str(source),native=cfg['native'],binder=cfg['binder_pin'],binding_status=cfg['binding_status'],native_executed=False,Torch_executed=False)
 dump(out/'derivation.json',proof)
 dump(out/'source-manifest.json',{str(Path(path).relative_to(source)):{**pin(b),'mode':stat.S_IMODE(Path(path).stat().st_mode)}for path,b in before.items()})
 rows.append(proof)
assert pin(read(BIN))==cfg['native']and pin(read(BINDER))==cfg['binder_pin']
dump(M/'report.json',dict(status='PASS_COMPLETE108_216_84_FIXED_INPUTS_FULL_INVERSES_AND_OWNER_SOURCE_ONLY',populations=rows,total_cases=408,total_backwards=1224,native_executed=False,Torch_executed=False,runtime_qualified=False))
print(json.dumps(dict(status='PASS_COMPLETE108_216_84_FIXED_INPUTS_FULL_INVERSES_AND_OWNER_SOURCE_ONLY',cases=408,backwards=1224,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
