"""Bounded no-AD real Tensor and complex scalar promotion; preserve old real paths."""
from pathlib import Path
import copy,hashlib,json,os,stat,sys,time,types
import re as rx
import argparse,gzip
R=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument('--basis-source',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
OUT=args.output.absolute()
SOURCE=args.basis_source.resolve(strict=True)
EXPECTED_SOURCE='e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016'
EXPECTED_MANIFEST='3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd'
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 return dict(dev=str(s.st_dev),ino=str(s.st_ino),mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,mtime_ns=str(s.st_mtime_ns),ctime_ns=str(s.st_ctime_ns),nlink=s.st_nlink)
bound={}
def read(p,expected=None):
 a=physical(p);b=p.read_bytes();assert physical(p)==a
 if expected: assert sha(b)==expected,(str(p),sha(b),expected)
 bound[str(p)]={'physical':a,'bytes':len(b),'sha256':sha(b)};return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),mode)
def save(p,x):write(p,enc(x))
started=time.monotonic();assert not OUT.exists()
builder=R/'reference/build.py'
builder_raw=read(builder,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
mod=types.ModuleType('exact_builder');mod.__file__=str(builder);exec(compile(builder_raw,str(builder),'exec'),mod.__dict__)
original=read(SOURCE/'runtime.hepta',EXPECTED_SOURCE)
original_manifest=read(SOURCE/'manifest.json',EXPECTED_MANIFEST)
manifest=json.loads(original_manifest);parsed=mod.parse_source(original);F=parsed['definitions']
assert parsed['functions']==3765 and len(manifest['units'])==31 and len(mod.LIMITS)==14
build=json.loads(read(R/'reference/basis-build.json','8efaa1787023dc6c3475007b7a68d6318562abb1b9c0fb28bb1db94e4c758313'))
assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==EXPECTED_SOURCE and not build['objects_reused'] and build['limits']==mod.LIMITS

request_raw=gzip.decompress(read(R/'source-request.json.gz'))
assert sha(request_raw)=='c579437af85d7ec912cb6ecc56568583c4b31392094e886de1825cd228c17b13'
actual_request=json.loads(request_raw)
assert actual_request['basis_source_sha256']==EXPECTED_SOURCE and actual_request['basis_manifest_sha256']==EXPECTED_MANIFEST
changes=actual_request['changes'];helpers=actual_request['helpers'];moves=actual_request['complete_body_moves']
assert len(changes)==20 and len(helpers)==5 and len(moves)==2
assert len({r['name']for r in changes})==20 and len({r['name']for r in helpers})==5
for row in changes:
 assert F[row['name']]==row['before'].encode()
 assert sha(row['before'].encode())==row['before_sha256'] and sha(row['after'].encode())==row['after_sha256']
for row in helpers:
 assert row['name']not in F and sha(row['body'].encode())==row['sha256']
for row in moves:
 assert sha(F[row['name']])==row['sha256'] and row['name']not in {r['name']for r in changes}
expected_manifest=read(R/'reference/candidate-manifest.json','6bdda3fa035b2e2d981461c0fc9667ee8a0e556c66c6ccb6eae7d4022364e8a8')

# Candidate-only checks supplement the unchanged original builder.
opcode_pattern=rb'(?m)^  [A-Za-z_][A-Za-z0-9_]*(?::[A-Za-z0-9_]+)? = ([A-Za-z_][A-Za-z0-9_.]*)\('
allowed_opcodes=set(rx.findall(opcode_pattern,original))
for row in changes+helpers:
 body=(row['after']if 'after'in row else row['body']).encode()
 assert set(rx.findall(opcode_pattern,body))<=allowed_opcodes,row['name']
 header=body.split(b'\n',1)[0];decl=rx.search(rb'^fn [^(]+\(([^)]*)\)',header)[1]
 entry=rx.search(rb'\bentry\(([^)]*)\)',header)[1];entry_params=rx.search(rb'(?m)^block '+entry+rb'\(([^)]*)\)',body)[1]
 assert decl==entry_params,(row['name'],decl,entry_params)


runtime=original
for row in changes:
 a=row['before'].encode();b=row['after'].encode();assert runtime.count(a)==1;runtime=runtime.replace(a,b)
added=b''.join(row['body'].encode()for row in helpers);runtime+=added
assert b'comparx.'not in runtime
current=mod.parse_source(runtime);assert current['functions']==3765+len(helpers)
inverse=runtime[:-len(added)];assert runtime.endswith(added)
for row in reversed(changes):inverse=inverse.replace(row['after'].encode(),row['before'].encode())
assert inverse==original
for n,b in F.items():
 if n not in {r['name']for r in changes}:assert current['definitions'][n]==b,n
for n in ['entry','native_targeted_grad_command','native_targeted_grad_error_single_request','native_targeted_grad_error_clear_reply','f64ad_seed','f64binaryad_retain','finish_command','gradient_get_public','f64nestedview_overlap_gradient_v1']:
 assert current['definitions'][n]==F[n]

target=copy.deepcopy(manifest);target['name']='complex_scalar_real_binary_noad_v1';target.pop('expected_native_sha256',None)
target['runtime'].update(sha256=sha(runtime),**{k:current[k]for k in ('functions','blocks','instructions')})
files={'runtime.hepta':runtime};unit_deltas=[];envelopes=[];baseline_calls=0;candidate_calls=0
for entry in target['units']:
 relative=entry['path'];old=read(SOURCE/relative,entry['sha256']);po=mod.parse_source(old,unit=True);new=old
 baseline_calls+=sum(n.decode()not in po['definitions']for body in po['definitions'].values()for n in mod.CALL.findall(body))
 for row in changes:new=new.replace(row['before'].encode(),row['after'].encode())
 local=[row for row in helpers if row['unit']==entry['name']]
 moved_out=[row for row in moves if row['from']==entry['name']]
 moved_in=[row for row in moves if row['to']==entry['name']]
 for row in moved_out:
  body=F[row['name']];assert po['definitions'][row['name']]==body
  assert all(('\"function\":\"'+row['name']+'\"').encode()not in other for other in po['definitions'].values())
  assert new.count(body)==1;new=new.replace(body,b'')
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  symbols=e[1].split(b',');assert symbols.count(row['name'].encode())==1;symbols.remove(row['name'].encode())
  new=new.replace(e[0],b'exports('+b','.join(symbols)+b')\n',1)
 for row in moved_in:
  body=F[row['name']];assert row['name']not in po['definitions']
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  new=new.replace(e[0],b'exports('+e[1]+b','+row['name'].encode()+b')\n',1)+body
 if local:
  e=rx.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  new=new.replace(e[0],b'exports('+e[1]+b','+b','.join(row['name'].encode()for row in local)+b')\n',1)+b''.join(row['body'].encode()for row in local)
 missing=[];removed=[]
 if new!=old:
  defs={}
  for m in mod.HEADER.finditer(new):
   if m[5]==b'external()':continue
   end=new.index(b'\nend\n',m.end())+5;defs[m[1].decode()]=new[m.start():end]
  calls={n.decode()for body in defs.values()for n in mod.CALL.findall(body)}
  for m in list(mod.HEADER.finditer(new)):
   if m[5]==b'external()'and (m[1].decode()not in calls or m[1].decode()in defs):removed.append(m[0]);new=new.replace(m[0],b'',1)
  signatures={m[1].decode()for m in mod.HEADER.finditer(new)};missing=sorted(calls-signatures);headers=[]
  for n in missing:
   header=mod.HEADER.match(current['definitions'][n])[0];header=rx.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$',b'external()\n',header);headers.append(header)
  first=next(mod.HEADER.finditer(new)).start();new=new[:first]+b''.join(headers)+new[first:]
 pn=mod.parse_source(new,unit=True);candidate_calls+=sum(n.decode()not in pn['definitions']for body in pn['definitions'].values()for n in mod.CALL.findall(body))
 if new!=old:
  firstold=next(m for m in mod.HEADER.finditer(old)if m[5]!=b'external()').start();firstnew=next(m for m in mod.HEADER.finditer(new)if m[5]!=b'external()').start();inv=new[firstnew:]
  for row in reversed(local):assert inv.count(row['body'].encode())==1;inv=inv.replace(row['body'].encode(),b'')
  for row in reversed(moved_in):assert inv.count(F[row['name']])==1;inv=inv.replace(F[row['name']],b'')
  for row in reversed(changes):inv=inv.replace(row['after'].encode(),row['before'].encode())
  for row in moved_out:
   body=F[row['name']];offset=old.index(body)-firstold;inv=inv[:offset]+body+inv[offset:]
  assert old[:firstold]+inv==old,entry['name']
  entry.pop('expected_object_sha256',None)
  unit_deltas.append({'name':entry['name'],'before_sha256':sha(old),'after_sha256':sha(new),'before_prefix':old[:firstold].decode(),'after_prefix':new[:firstnew].decode(),'added_functions':[row['name']for row in local],'moved_out':moved_out,'moved_in':moved_in,'added_imports':missing,'removed_imports':[h.decode()for h in removed],'complete_inverse':True})
 else:entry['expected_object_sha256']=next(x['object_sha256']for x in build['units']if x['name']==entry['name'])
 entry['sha256']=sha(new);files[relative]=new;envelopes.append({'name':entry['name'],'functions':pn['functions'],'signatures':len(pn['signatures']),'blocks':pn['blocks'],'instructions':pn['instructions'],'bytes':len(new)})
assert baseline_calls==32640 and candidate_calls<=32768,(baseline_calls,candidate_calls)
for relative in ['units/owners.hepta','units/rng03.hepta']:assert files[relative]==read(SOURCE/relative)
files['manifest.json']=enc(target);assert files['manifest.json']==expected_manifest
assert len(runtime)==12021645 and sha(runtime)=='35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88'
virtual=OUT/'tools/current_runtime/source'
def bind(p,expected):
 b=files[str(p.relative_to(virtual))];assert sha(b)==expected;return b

provider={}
for ent in target['units']:
 pu=mod.parse_source(files[ent['path']],unit=True)
 for n in rx.search(rb'(?m)^exports\(([^)]*)\)',files[ent['path']])[1].decode().split(','):
  assert n not in provider,n
  provider[n]=ent['name']
dependencies={}
for ent in target['units']:
 pu=mod.parse_source(files[ent['path']],unit=True)
 dependencies[ent['name']]=sorted({provider[x.decode()]for b in pu['definitions'].values()for x in mod.CALL.findall(b)if x.decode()not in pu['definitions']})
counter=[0];stack=[];on=set();index={};low={};components=[]
def visit(v):
 index[v]=low[v]=counter[0];counter[0]+=1;stack.append(v);on.add(v)
 for w in dependencies[v]:
  if w not in index:visit(w);low[v]=min(low[v],low[w])
  elif w in on:low[v]=min(low[v],index[w])
 if low[v]==index[v]:
  out=[]
  while True:
   w=stack.pop();on.remove(w);out.append(w)
   if w==v:break
  components.append(sorted(out))
for v in sorted(dependencies):
 if v not in index:visit(v)
cycles=[x for x in components if len(x)>1]
diagnostic={'source_sha256':sha(runtime),'manifest_sha256':sha(files['manifest.json']),'external_calls':candidate_calls,'envelopes':envelopes,'unit_deltas':unit_deltas,'dependencies':dependencies,'cycles':cycles,'provider':provider,'helpers':[{k:x[k]for k in ['name','unit','sha256']}for x in helpers],'changed_functions':[x['name']for x in changes],'native_executed':False,'compiler_executed':False}
diagnostic_for_output=diagnostic
print(json.dumps({'source_sha256':sha(runtime),'external_calls':candidate_calls,'cycles':cycles,'placements':{x['name']:provider[x['name']]for x in changes+helpers},'changed_envelopes':[e for e in envelopes if e['name']in {x['name']for x in unit_deltas}]},sort_keys=True),flush=True)

_,_,summary=mod.check_sources(target,virtual,bind)
assert summary['units_planned']==31 and summary['functions']==current['functions']
OUT.mkdir()
save(OUT/'source-diagnostics.json',diagnostic_for_output)
for relative,b in sorted(files.items()):write(virtual/relative,b)
write(OUT/'tools/current_runtime/build.py',builder_raw)
write(OUT/'tools/stack_budget/inspect_stack.py',read(R/'reference/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'))
for row in changes:
 write(OUT/'delta/before'/(row['name']+'.hepta'),row['before'].encode());write(OUT/'delta/after'/(row['name']+'.hepta'),row['after'].encode())
for row in helpers:write(OUT/'delta/added'/(row['name']+'.hepta'),row['body'].encode())
request={'basis_source_sha256':EXPECTED_SOURCE,'basis_manifest_sha256':EXPECTED_MANIFEST,'changes':changes,'helpers':helpers,'complete_body_moves':moves,'native_dtype_codes':{'7':{'name':'complex64','bytes':8,'component_bytes':4},'8':{'name':'complex128','bytes':16,'component_bytes':8}},'scope':'noAD matching-precision realTensor rank0..4 and complex rank0 scalar','constructor_rank0_only':True,'metadata_opcodes':[13,96],'values_opcode':98,'release_opcode':41,'qualified_global_source33':False}
assert enc(request)==request_raw
save(OUT/'source-request.json',request)
for p,want in bound.items():assert physical(Path(p))==want['physical']and sha(Path(p).read_bytes())==want['sha256']
report={'schema':'heptatorch.complex-scalar-real-binary.source.v1','status':'PASS_SOURCE_ENVELOPE_COMPLETE_INVERSES_NATIVE_NOT_RUN','elapsed_seconds':time.monotonic()-started,'source_bytes':len(runtime),'source_sha256':sha(runtime),'manifest_sha256':sha(files['manifest.json']),'functions':current['functions'],'changed_functions':[r['name']for r in changes],'changed_callers':{r['name']:[n for n,b in F.items()if r['name'].encode()in mod.CALL.findall(b)]for r in changes},'added_functions':[r['name']for r in helpers],'limits':mod.LIMITS,'baseline_external_calls':baseline_calls,'external_calls':candidate_calls,'unit_deltas':unit_deltas,'unit_envelopes':envelopes,'inputs':bound,'inputs_physically_unchanged':True,'complete_runtime_inverse':True,'entry_owners_rng_unchanged':True,'summary':summary,'source33_qualified':False,'original35_qualified':False,'global_ownership_qualified':False,'default_promoted':False,'compiler_executed':False,'native_executed':False}
save(OUT/'source-materialization.json',report)
print(json.dumps({k:report[k]for k in ['status','elapsed_seconds','source_bytes','source_sha256','manifest_sha256','functions','changed_functions','added_functions','external_calls']},sort_keys=True))
