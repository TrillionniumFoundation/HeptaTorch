"""Bounded ordinary-57 own-Saved retained seed prefix; no general error commit."""
from pathlib import Path
import copy,hashlib,json,os,re,stat,sys,time,types
import argparse
parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
parser.add_argument('--basis',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
B=args.basis.resolve(strict=True)
OUT=args.output.resolve()
SOURCE=B/'candidate/tools/current_runtime/source'
EXPECTED_SOURCE='6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7'
EXPECTED_MANIFEST='f381e12e8f2b9a7654b2a6a544da49cdb48cc570e29cf2f46a9735e0c07cd86e'
MARKER=int.from_bytes(b'HT57ERR1','little')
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
def save(p,x): write(p,enc(x))
started=time.monotonic();assert not OUT.exists()
builder=B/'candidate/tools/current_runtime/build.py'
builder_raw=read(builder,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
mod=types.ModuleType('exact_builder');mod.__file__=str(builder);exec(compile(builder_raw,str(builder),'exec'),mod.__dict__)
original=read(SOURCE/'runtime.hepta',EXPECTED_SOURCE)
original_manifest=read(SOURCE/'manifest.json',EXPECTED_MANIFEST)
manifest=json.loads(original_manifest);parsed=mod.parse_source(original);F=parsed['definitions']
assert parsed['functions']==3758 and len(manifest['units'])==31 and len(mod.LIMITS)==14
build=json.loads(read(B/'build.json','c06d91402a474e1f6602616c67585c4396c87110a427141d877dd0c532afcf72'))
assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==EXPECTED_SOURCE and not build['objects_reused'] and build['limits']==mod.LIMITS

class Function:
 def __init__(self,name,params):
  self.name=name;self.params=params;self.lines=[f'fn {name}('+','.join(k+':'+v for k,v in params)+') -> (u64) effects(read,write,trap) entry(start)'];self.counter=0
 def block(self,label,params=None):
  if params is None:params=self.params if label=='start' else []
  names={k:(k if label=='start' else label+'_'+k) for k,v in params}
  self.lines.append('block '+label+'('+','.join(names[k]+':'+v for k,v in params)+')');return names
 def i(self,kind,op,args=(),meta=None):
  self.counter+=1;n='v'+str(self.counter)
  self.lines.append('  '+n+':'+kind+' = '+op+'('+','.join(args)+')'+(' '+json.dumps(meta,separators=(',',':')) if meta else ''));return n
 def c(self,value,kind='u64'):return self.i(kind,'const',(),{'value':value})
 def call(self,name,*args):return self.i('u64','call',args,{'function':name})
 def op(self,op,*args,kind='u64'):return self.i(kind,op,args)
 def eq(self,a,b):return self.op('compare.eq',a,b,kind='bool')
 def ne(self,a,b):return self.op('compare.ne',a,b,kind='bool')
 def le(self,a,b):return self.op('compare.le',a,b,kind='bool')
 def both(self,*conditions):
  x=conditions[0]
  for y in conditions[1:]:x=self.op('bool.and',x,y,kind='bool')
  return x
 def branch(self,cond,yes,ya=(),no='no',na=()):self.lines.append('  branch '+cond+' '+yes+'('+','.join(ya)+') '+no+'('+','.join(na)+')')
 def jump(self,label,args=()):self.lines.append('  jump '+label+'('+','.join(args)+')')
 def ret(self,x):self.lines.append('  ret('+x+')')
 def no(self):self.block('no');self.ret(self.c(0))
 def body(self):return ('\n'.join(self.lines)+'\nend\n').encode()
def rword(f,r,off):return f.call('getr',r,f.c(off))
def field(f,s,p,off,which='getw'):return f.call(which,s,f.op('int.add.wrap',p,f.c(off)))
helpers=[]
def add(name,unit,body,derivation=None):
 assert name not in F and not any(x['name']==name for x in helpers)
 helpers.append({'name':name,'unit':unit,'body':body.decode(),'sha256':sha(body),'derivation':derivation})

# Exact canonical single ordinary request. No seed, row, or state is touched.
name='unary57_error_single_request_v1';f=Function(name,[('r','readbuf')]);p=f.block('start');length=f.i('usize','buffer.len',[p['r']]);same=f.eq(length,f.c(96,'usize'));f.branch(same,'fields',[p['r']]);p=f.block('fields',[('r','readbuf')]);r=p['r'];checks=[]
for off,value in [(0,3688527548797375560),(8,1),(16,96),(24,0),(32,57),(64,0),(72,0),(80,0),(88,0)]:checks.append(f.eq(rword(f,r,off),f.c(value)))
checks.append(f.le(rword(f,r,56),f.c(1)));ok=f.both(*checks);f.ret(f.i('u64','select',[ok,f.c(1),f.c(0)]));f.no();add(name,'scan3920v1_14',f.body())

# Preserve the entire original 142 matcher under one declaration-only alias.
old_match='native_targeted_grad_commit_error';old_alias='unary57_previous_142_commit_error_v1'
alias=F[old_match].replace(('fn '+old_match+'(').encode(),('fn '+old_alias+'(').encode(),1)
add(old_alias,'scan3920v1_14',alias,{'source':old_match,'source_sha256':sha(F[old_match]),'declaration_rename_only':True})

name='unary57_commit_error_v1';f=Function(name,[('r','readbuf'),('o','mutbuf'),('returned','u64')]);p=f.block('start');ok=f.eq(p['returned'],f.c(64));f.branch(ok,'request',[p['r'],p['o']]);p=f.block('request',[('r','readbuf'),('o','mutbuf')]);ok=f.eq(f.call('unary57_error_single_request_v1',p['r']),f.c(1));f.branch(ok,'capacity',[p['o']]);p=f.block('capacity',[('o','mutbuf')]);length=f.i('usize','buffer.len',[p['o']]);ok=f.op('compare.ge',length,f.c(64,'usize'),kind='bool');f.branch(ok,'reply',[p['o']]);p=f.block('reply',[('o','mutbuf')]);checks=[]
for off,value in [(0,3688536413609874504),(8,3),(16,1),(24,0),(32,57),(40,6),(48,MARKER),(56,0)]:checks.append(f.eq(f.call('getw',p['o'],f.c(off)),f.c(value)))
ok=f.both(*checks);f.ret(f.i('u64','select',[ok,f.c(6),f.c(0)]));f.no();add(name,'scan3920v1_14',f.body())
f=Function(old_match,[('r','readbuf'),('o','mutbuf'),('returned','u64')]);p=f.block('start');old=f.call(old_alias,p['r'],p['o'],p['returned']);ok=f.ne(old,f.c(0));f.branch(ok,'old',[old],'new',[p['r'],p['o'],p['returned']]);p=f.block('old',[('result','u64')]);f.ret(p['result']);p=f.block('new',[('r','readbuf'),('o','mutbuf'),('returned','u64')]);f.ret(f.call('unary57_commit_error_v1',p['r'],p['o'],p['returned']));new_match=f.body()

# Direct handles only: preserve the complete public lookup tests, replace its
# alias resolver by identity and only its error tails by a zero result.
name='unary57_public_plain_v1';plain=F['rankn_previous_public_node']
plain=plain.replace(b'fn rankn_previous_public_node(',('fn '+name+'(').encode(),1)
old=b'  v10:u64 = call(v7,v8) {"function":"resolve_handle"}\n';new=b'  v10:u64 = bit.or(v8,v8)\n';assert plain.count(old)==1;plain=plain.replace(old,new)
plain,n=re.subn(rb'(  [A-Za-z0-9_]+:u64 = )call\([^\n]+\) \{"function":"terror"\}',rb'\1const() {"value":0}',plain);assert n==3
add(name,'scan3920v1_05',plain,{'source':'rankn_previous_public_node','source_sha256':sha(F['rankn_previous_public_node']),'resolve_handle_identity':True,'terror_zero_tails':n,'aliases_not_selected':True})

name='unary57_error_eligible_v1';f=Function(name,[('r','readbuf'),('s','mutbuf')]);p=f.block('start');err=f.call('getw',p['s'],f.c(0));ok=f.eq(err,f.c(0));f.branch(ok,'lookup',[p['r'],p['s']]);p=f.block('lookup',[('r','readbuf'),('s','mutbuf')]);r,s=p['r'],p['s'];h=rword(f,r,40);seedh=rword(f,r,48);node=f.call('unary57_public_plain_v1',s,h);seed=f.call('unary57_public_plain_v1',s,seedh);ok=f.both(f.ne(node,f.c(0)),f.ne(seed,f.c(0)));f.branch(ok,'fields',[s,node,seed,h]);p=f.block('fields',[('s','mutbuf'),('node','u64'),('seed','u64'),('handle','u64')]);s,node,seed,h=[p[x] for x in ('s','node','seed','handle')];dp=f.call('dptr',s,node);sp=f.call('dptr',s,seed);checks=[]
checks += [f.le(f.call('getw',s,dp),f.c(4)),f.le(f.call('getw',s,sp),f.c(4))]
checks += [f.eq(field(f,s,dp,576),f.c(4)),f.eq(field(f,s,sp,576),f.c(4))]
checks += [f.le(field(f,s,dp,8),f.c(256)),f.le(field(f,s,sp,8),f.c(256))]
checks += [f.eq(field(f,s,dp,32),f.c(1))]
for off in [600,664,328]:checks.append(f.eq(field(f,s,dp,off),f.c(0)))
kind=field(f,s,dp,40);checks.append(f.op('bool.or',f.eq(kind,f.c(5)),f.eq(kind,f.c(11)),kind='bool'))
f.branch(f.both(*checks),'structural',[s,node,seed,h,dp])
p=f.block('structural',[('s','mutbuf'),('node','u64'),('seed','u64'),('handle','u64'),('dp','u64')]);s,node,seed,h,dp=[p[x]for x in ('s','node','seed','handle','dp')]
root=f.call('f64mmad2806_previous_f64ad_node_valid',s,node);seedok=f.call('typed_autograd217_gradient_structure',s,seed);shape=f.call('gradient_shape_matches',s,node,seed)
ok=f.both(f.eq(root,f.c(1)),f.eq(seedok,f.c(1)),f.eq(shape,f.c(1)));f.branch(ok,'retained',[s,node,h,dp])
p=f.block('retained',[('s','mutbuf'),('node','u64'),('handle','u64'),('dp','u64')]);s,node,h,dp=[p[x]for x in ('s','node','handle','dp')];row=f.call('so_slot_lookup',s,f.c(1),h);ok=f.ne(row,f.c(0));f.branch(ok,'flag',[s,node,dp,row])
p=f.block('flag',[('s','mutbuf'),('node','u64'),('dp','u64'),('row','u64')]);s,node,dp,row=[p[x]for x in ('s','node','dp','row')];flag=field(f,s,row,56,'so_uget');f.branch(f.eq(flag,f.c(1)),'mismatch',[s,node,dp])
p=f.block('mismatch',[('s','mutbuf'),('node','u64'),('dp','u64')]);s,node,dp=[p[x]for x in ('s','node','dp')];token=field(f,s,dp,296);mismatch=f.call('so_saved_check',s,token);err=f.call('getw',s,f.c(0));ok=f.both(f.eq(mismatch,f.c(5)),f.eq(err,f.c(0)));f.ret(f.i('u64','select',[ok,node,f.c(0)]));f.no();add(name,'scan3920v1_05',f.body())

name='unary57_error_prefix_command_v1';f=Function(name,[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('at','u64'),('node','u64')]);p=f.block('start');r,o,s,at,node=[p[x]for x in ('r','o','s','at','node')];floor=f.call('getw',s,f.c(8));seed=f.call('unary57_public_plain_v1',s,rword(f,r,48));copied=f.call('f64ad_seed',s,node,seed);err=f.call('getw',s,f.c(0));ok=f.both(f.ne(copied,f.c(0)),f.eq(err,f.c(0)));f.branch(ok,'retain',[o,s,at,node,floor,copied],'failure',[o,s,at])
p=f.block('retain',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('node','u64'),('floor','u64'),('copied','u64')]);o,s,at,node,floor,copied=[p[x]for x in ('o','s','at','node','floor','copied')];retained=f.call('f64binaryad_retain',s,node,copied);err=f.call('getw',s,f.c(0));ok=f.both(f.eq(retained,f.c(1)),f.eq(err,f.c(0)));f.branch(ok,'cleanup',[o,s,at,floor],'failure',[o,s,at])
p=f.block('cleanup',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('floor','u64')]);o,s,at,floor=[p[x]for x in ('o','s','at','floor')];finished=f.call('finish_command',s,floor);err=f.call('getw',s,f.c(0));ok=f.both(f.eq(finished,f.c(1)),f.eq(err,f.c(0)));f.branch(ok,'marker',[o,s,at],'failure',[o,s,at])
p=f.block('marker',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);o,s,at=[p[x]for x in ('o','s','at')];end=f.call('native_softmin_protocol_reply',s,o,at,f.c(57),f.c(MARKER),f.c(0));statusat=f.op('int.add.wrap',at,f.c(8));f.call('putw',o,statusat,f.c(6));f.ret(end)
p=f.block('failure',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);o,s,at=[p[x]for x in ('o','s','at')];f.call('terror',s,f.c(9));f.ret(f.call('native_softmin_protocol_reply',s,o,at,f.c(57),f.c(0),f.c(0)));add(name,'scan3920v1_18',f.body())

# Try returns 0 only on the pure nonselection path; a selected ordinary
# failure still returns its full nonzero reply end and cannot run the backend.
name='unary57_try_command_v1';f=Function(name,[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('ca','u64'),('ra','u64')]);p=f.block('start');r,o,s,ca,ra=[p[x]for x in ('r','o','s','ca','ra')];ok=f.both(f.eq(ca,f.c(32)),f.eq(ra,f.c(32)));f.branch(ok,'request',[r,o,s,ra]);p=f.block('request',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('ra','u64')]);r,o,s,ra=[p[x]for x in ('r','o','s','ra')];ok=f.eq(f.call('unary57_error_single_request_v1',r),f.c(1));f.branch(ok,'eligible',[r,o,s,ra]);p=f.block('eligible',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('ra','u64')]);r,o,s,ra=[p[x]for x in ('r','o','s','ra')];node=f.call('unary57_error_eligible_v1',r,s);f.branch(f.ne(node,f.c(0)),'selected',[r,o,s,ra,node]);p=f.block('selected',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('ra','u64'),('node','u64')]);f.ret(f.call('unary57_error_prefix_command_v1',*[p[x]for x in ('r','o','s','ra','node')]));f.no();add(name,'scan3920v1_18',f.body())

# Intercept inside the original fully admitted command loop, not before entry.
old_dispatch='memory_formats_previous_command';old=F[old_dispatch]
prefix='''fn memory_formats_previous_command(r:readbuf,o:mutbuf,s:mutbuf,command_at:u64,reply_at:u64,payload_at:u64) -> (u64) effects(read,write,trap) entry(prefix)
block prefix(r:readbuf,o:mutbuf,s:mutbuf,command_at:u64,reply_at:u64,payload_at:u64)
  p1:u64 = call(r,o,s,command_at,reply_at) {"function":"unary57_try_command_v1"}
  p2:u64 = const() {"value":0}
  p3:bool = compare.ne(p1,p2)
  branch p3 selected(p1) start(r,o,s,command_at,reply_at,payload_at)
block selected(result:u64)
  ret(result)
'''.encode()
new_dispatch=prefix+old[old.index(b'block start('):]
moves=[{'name':'owned_adam_config','from':'scan3920v1_22','to':'scan3920v1_23','sha256':sha(F['owned_adam_config'])}]
changes=[{'name':old_match,'before':F[old_match].decode(),'after':new_match.decode()},{'name':old_dispatch,'before':old.decode(),'after':new_dispatch.decode()}]
for row in changes:row.update(before_sha256=sha(row['before'].encode()),after_sha256=sha(row['after'].encode()))
runtime=original
for row in changes:
 a=row['before'].encode();b=row['after'].encode();assert runtime.count(a)==1;runtime=runtime.replace(a,b)
added=b''.join(row['body'].encode()for row in helpers);runtime+=added
current=mod.parse_source(runtime);assert current['functions']==3758+len(helpers)
inverse=runtime[:-len(added)];assert runtime.endswith(added)
for row in reversed(changes):inverse=inverse.replace(row['after'].encode(),row['before'].encode())
assert inverse==original
for n,b in F.items():
 if n not in {r['name']for r in changes}:assert current['definitions'][n]==b,n
for n in ['entry','native_targeted_grad_command','native_targeted_grad_error_single_request','native_targeted_grad_error_clear_reply','f64ad_seed','f64binaryad_retain','finish_command']:
 assert current['definitions'][n]==F[n]

target=copy.deepcopy(manifest);target['name']='ordinary57_own_saved_retained_prefix_v1';target.pop('expected_native_sha256',None)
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
  e=re.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  symbols=e[1].split(b',');assert symbols.count(row['name'].encode())==1;symbols.remove(row['name'].encode())
  new=new.replace(e[0],b'exports('+b','.join(symbols)+b')\n',1)
 for row in moved_in:
  body=F[row['name']];assert row['name']not in po['definitions']
  e=re.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
  new=new.replace(e[0],b'exports('+e[1]+b','+row['name'].encode()+b')\n',1)+body
 if local:
  e=re.search(rb'(?m)^exports\(([^)]*)\)\n',new);assert e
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
   header=mod.HEADER.match(current['definitions'][n])[0];header=re.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$',b'external()\n',header);headers.append(header)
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
assert baseline_calls==32573 and candidate_calls<=32768,(baseline_calls,candidate_calls)
assert {r['name']for r in unit_deltas}=={'scan3920v1_05','scan3920v1_14','scan3920v1_18','scan3920v1_22','scan3920v1_23'}
for relative in ['units/owners.hepta','units/rng03.hepta']:assert files[relative]==read(SOURCE/relative)
files['manifest.json']=enc(target);virtual=OUT/'tools/current_runtime/source'
def bind(p,expected):
 b=files[str(p.relative_to(virtual))];assert sha(b)==expected;return b
_,_,summary=mod.check_sources(target,virtual,bind)
assert summary['units_planned']==31 and summary['functions']==current['functions']
OUT.mkdir()
for relative,b in sorted(files.items()):write(virtual/relative,b)
write(OUT/'tools/current_runtime/build.py',builder_raw)
write(OUT/'tools/stack_budget/inspect_stack.py',read(B/'candidate/tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'))
for row in changes:
 write(OUT/'delta/before'/(row['name']+'.hepta'),row['before'].encode());write(OUT/'delta/after'/(row['name']+'.hepta'),row['after'].encode())
for row in helpers:write(OUT/'delta/added'/(row['name']+'.hepta'),row['body'].encode())
request={'basis_source_sha256':EXPECTED_SOURCE,'basis_manifest_sha256':EXPECTED_MANIFEST,'changes':changes,'helpers':helpers,'complete_body_moves':moves,'marker':MARKER,'canonical57_only':True,'qualified_global_source33':False}
save(OUT/'source-request.json',request)
for p,want in bound.items():assert physical(Path(p))==want['physical']and sha(Path(p).read_bytes())==want['sha256']
report={'schema':'heptatorch.unary57.saved-prefix.source.v1','status':'PASS_SOURCE_ENVELOPE_COMPLETE_INVERSES_NATIVE_NOT_RUN','elapsed_seconds':time.monotonic()-started,'source_bytes':len(runtime),'source_sha256':sha(runtime),'manifest_sha256':sha(files['manifest.json']),'functions':current['functions'],'changed_functions':[r['name']for r in changes],'added_functions':[r['name']for r in helpers],'limits':mod.LIMITS,'baseline_external_calls':baseline_calls,'external_calls':candidate_calls,'unit_deltas':unit_deltas,'unit_envelopes':envelopes,'inputs':bound,'inputs_physically_unchanged':True,'complete_runtime_inverse':True,'entry_owners_rng_unchanged':True,'summary':summary,'source33_qualified':False,'original35_qualified':False,'global_ownership_qualified':False,'default_promoted':False,'compiler_executed':False,'native_executed':False}
save(OUT/'source-materialization.json',report)
print(json.dumps({k:report[k]for k in ['status','elapsed_seconds','source_bytes','source_sha256','manifest_sha256','functions','changed_functions','added_functions','external_calls']},sort_keys=True))
