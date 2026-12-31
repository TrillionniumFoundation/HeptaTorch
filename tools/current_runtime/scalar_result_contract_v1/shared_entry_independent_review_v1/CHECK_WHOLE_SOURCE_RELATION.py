"""Independent complete-block symbolic relation for three fixed public entries.
Pure source analysis only: does not execute native code or inherit image gates."""
from pathlib import Path
import gzip,hashlib,importlib.util,json,re,sys,time
sys.dont_write_bytecode=True
NAMES=['adam_scalar65_ua_entry','adam_scalar66_ua_entry','adam_scalar67_ua_entry']
OLD_SHA=['f829af9a0bb93d8ce77f3fe0469a96b31dd53141482cb35f96ce91b5e3ad028e','4649b2c6ac610d10639d087da78cb0627ab07fe0af1ec801574e9f3718858917','6795528cda672aa720956cea21beb6d7f188f04d57d6c2f03913fa03e3745310']
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def read(path,expected=None):
 path=Path(path);a=path.stat();b=path.read_bytes();c=path.stat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(not path.is_symlink()and fields(a)==fields(c),'stable complete input')
 if expected is not None:need(pin(b)==expected,'whole frozen source identity')
 return b
def extract(raw):
 text=raw.decode();header=re.match(r'hia-asm.v1 hepta.hia.program.v8 \w+\n',text);need(header,'complete program header')
 pos=header.end();exports=[]
 if text[pos:].startswith('exports('):
  end=text.index(')\n',pos);exports=text[pos+8:end].split(',');pos=end+2
  need(len(set(exports))==len(exports),'unique exports')
 functions={};external={};order=[]
 while pos<len(text):
  m=re.match(r'fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (entry\((\w+)\)|external\(\))\n',text[pos:]);need(m,'complete top-level syntax')
  name,params,results,effects,kind,entry=m.groups();need(name not in functions and name not in external,'unique complete function')
  signature=dict(parameters=[p.split(':')[1]for p in params.split(',')]if params else[],results=results.split(',')if results else[],effects=effects.split(',')if effects else[])
  start=pos;pos+=m.end()
  if kind=='external()':external[name]=dict(text=text[start:pos],signature=signature);continue
  end=text.index('\nend\n',pos)+5;body=text[start:end];pos=end
  types={}
  for b in re.finditer(r'^block (\w+)\(([^\n]*)\)\n',body,re.M):
   need(b[1]not in types,'unique block label');types[b[1]]=[p.split(':')[1]for p in b[2].split(',')]if b[2]else[]
  functions[name]=dict(text=body,signature=signature,entry=entry,block_types=types);order.append(name)
 return dict(functions=functions,external=external,exports=exports,header=header[0],order=order)
def const(typ,n):return('constant',typ,int(n))
def isconst(v):return isinstance(v,tuple)and len(v)==3 and v[0]=='constant'
def pure(op,typ,args,meta):
 if op=='const':return const(typ,meta['value'])
 if op=='select'and isconst(args[0]):return args[1]if args[0][2]else args[2]
 if all(isconst(a)for a in args):
  a=[x[2]for x in args];v=None;mask=(1<<{'u8':8,'u16':16,'u32':32,'u64':64,'usize':64}.get(typ,64))-1
  if op.startswith('compare.'):
   x,y=a;v={'eq':x==y,'ne':x!=y,'lt':x<y,'le':x<=y,'gt':x>y,'ge':x>=y}[op[8:]]
  elif op=='bool.and':v=bool(a[0]and a[1])
  elif op=='bool.or':v=bool(a[0]or a[1])
  elif op=='bool.not':v=not a[0]
  elif op=='bit.and':v=a[0]&a[1]
  elif op=='bit.or':v=a[0]|a[1]
  elif op=='bit.xor':v=a[0]^a[1]
  elif op=='int.add.wrap':v=(a[0]+a[1])&mask
  elif op=='int.sub.wrap':v=(a[0]-a[1])&mask
  elif op=='int.mul.wrap':v=(a[0]*a[1])&mask
  elif op=='int.cast'and meta.get('mode')=='wrap':v=a[0]&((1<<{'u8':8,'u16':16,'u32':32,'u64':64,'usize':64}[typ])-1)
  if v is not None:return const(typ,int(v))
 return('pure',op,typ,tuple(args),json.dumps(meta,sort_keys=True,separators=(',',':')))
PURE={'const','select','bool.and','bool.or','bool.not','bit.and','bit.or','bit.xor','int.add.wrap','int.sub.wrap','int.mul.wrap','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'}
def parse_one(M,info,name,signatures):
 P=M.parse(info['text']);need(set(P)=={name}and P[name]['text']==info['text'],'fixed parser consumes one complete body')
 f=P[name];types=info['block_types']
 def unique(pairs):
  out={}
  for k,v in pairs:need(k not in out,'no duplicate source metadata keys');out[k]=v
  return out
 for line in info['text'].splitlines():
  if ' = 'in line and ' {'in line:json.loads(line[line.index(' {')+1:],object_pairs_hook=unique)
 need(set(f['blocks'])==set(types)and f['start']==info['entry'],'complete block census')
 need(types[f['start']]==info['signature']['parameters'],'complete entry argument types')
 for label,(params,code)in f['blocks'].items():
  need(len(params)==len(types[label]),'complete typed block parameters')
  env=dict(zip(params,types[label]));need(len(env)==len(params),'unique parameter slots')
  def typ(i):need(i in env,'block-local SSA source');return env[i]
  def edge(target,values):
   need(target in types and [typ(x)for x in values]==types[target],'all parallel edge argument types')
  for n,ins in enumerate(code):
   if ins[0]=='op':
    need(n+1<len(code),'assignment is not block terminator')
    _,dest,t,op,aa,meta=ins;at=[typ(x)for x in aa]
    need(isinstance(dest,int),'single-result original entry instruction')
    if op=='const':need(not aa and t in ('u8','u16','u32','u64','usize')and set(meta)=={'value'}and type(meta.get('value'))is int and 0<=meta['value']<(1<<{'u8':8,'u16':16,'u32':32,'u64':64,'usize':64}[t]),'typed whole constant')
    elif op=='call':need(meta.get('function')in signatures and at==signatures[meta['function']]['parameters']and [t]==signatures[meta['function']]['results'],'exact typed whole callee')
    elif op.startswith('compare.'):need(len(at)==2 and at[0]==at[1]and t=='bool','typed comparison')
    elif op.startswith('bool.'):need(at==['bool']*(1 if op=='bool.not'else 2)and t=='bool','typed Boolean')
    elif op=='select':need(len(at)==3 and at[0]=='bool'and at[1]==at[2]==t,'typed select')
    elif op=='int.cast':need(len(at)==1 and at[0]in ('u8','u16','u32','u64','usize')and t in ('u8','u16','u32','u64','usize'),'typed cast')
    elif op.startswith('int.')or op.startswith('bit.'):need(at==[t,t]and t in ('u8','u16','u32','u64','usize'),'typed numeric operation')
    elif op=='buffer.len':need(len(at)==1 and at[0]in ('readbuf','mutbuf')and t=='usize','typed buffer length')
    elif op=='buffer.fill_range':need(at==['mutbuf','usize','usize','u8']and t is None,'typed complete fill primitive')
    else:raise AssertionError('unsupported typed entry operation '+op)
    if op in PURE and op!='const':need(not meta,'pure operation exact empty metadata')
    if op=='int.cast':need(set(meta)=={'mode'}and meta['mode']in ('wrap','checked'),'complete cast mode metadata')
    if op=='call':need(set(meta)=={'function'},'complete call metadata')
    env[dest]=t
   else:
    need(n==len(code)-1,'only final terminator')
    if ins[0]=='jump':edge(ins[1],ins[2])
    elif ins[0]=='branch':need(typ(ins[1])=='bool','branch condition type');edge(ins[2],ins[3]);edge(ins[4],ins[5])
    elif ins[0]=='ret':need([typ(x)for x in ins[1]]==info['signature']['results'],'exact return signature')
    else:raise AssertionError('unknown complete terminator')
 return f
def normalize_block(f,types,start,inputs,boundaries,mode=None,pure_callees=None):
 """Symbolic normal form of one complete original block and any new pure
 selector/split blocks. Calls, checked operations and every buffer effect
 remain ordered opaque events, including their complete arguments."""
 block=start;incoming=inputs;events=[];visited=[];pure_steps=[];steps=0
 def boundary(target,values):
  if mode is not None:
   need(values and values[-1]==const('u64',mode),'fixed mode preserved on every original edge')
   values=values[:-1]
  return dict(target=boundaries[target],arguments=values)
 while True:
  steps+=1;need(steps<=1000,'finite complete selector path')
  visited.append(block);params,code=f['blocks'][block]
  need(len(params)==len(incoming),'symbolic parallel block arity')
  env=dict(zip(params,incoming))
  def get(k):need(k in env,'symbolic block-local value');return env[k]
  transferred=False
  for ins in code:
   steps+=1;need(steps<=2000,'finite whole-block symbolic path')
   if ins[0]=='op':
    _,dest,typ,op,aa,meta=ins;args=[get(k)for k in aa]
    if op=='call'and meta.get('function')in(pure_callees or {}):
     callee=pure_callees[meta['function']];cp,cc=callee['blocks'][callee['start']];ce=dict(zip(cp,args))
     for ci in cc:
      if ci[0]=='ret':v=ce[ci[1][0]];break
      need(ci[0]=='op'and ci[3]in ('const','int.mul.wrap','int.add.wrap'),'pure complete four-operation callee')
      ce[ci[1]]=pure(ci[3],ci[2],[ce[a]for a in ci[4]],ci[5])
     pure_steps.append(dict(block=block,op='expand-total-pure-callee',callee=meta['function'],arguments=args,result=v))
    elif op in PURE or(op=='int.cast'and meta.get('mode')=='wrap'):
     v=pure(op,typ,args,meta);pure_steps.append(dict(block=block,op=op,type=typ,arguments=args,metadata=meta,result=v))
    else:
     event=dict(op=op,result_type=typ,arguments=args,metadata=meta)
     v=('effect_result',len(events),typ);events.append(event)
    env[dest]=v;continue
   if ins[0]=='ret':return dict(events=events,terminator=dict(kind='return',arguments=[get(k)for k in ins[1]])),dict(visited_blocks=visited,steps=steps,pure_steps=pure_steps)
   if ins[0]=='jump':
    target=ins[1];values=[get(k)for k in ins[2]]
    if target in boundaries:return dict(events=events,terminator=dict(kind='jump',edge=boundary(target,values))),dict(visited_blocks=visited,steps=steps,pure_steps=pure_steps)
    block=target;incoming=values;transferred=True;break
   need(ins[0]=='branch','supported complete terminator')
   cond=get(ins[1])
   if isconst(cond):
    take=bool(cond[2]);target=ins[2]if take else ins[4];values=[get(k)for k in(ins[3]if take else ins[5])]
    if target in boundaries:return dict(events=events,terminator=dict(kind='jump',edge=boundary(target,values))),dict(visited_blocks=visited,steps=steps,pure_steps=pure_steps)
    block=target;incoming=values;transferred=True;break
   need(ins[2]in boundaries and ins[4]in boundaries,'all nonconstant control returns to original block graph')
   yes=boundary(ins[2],[get(k)for k in ins[3]]);no=boundary(ins[4],[get(k)for k in ins[5]])
   return dict(events=events,terminator=dict(kind='branch',condition=cond,yes=yes,no=no)),dict(visited_blocks=visited,steps=steps,pure_steps=pure_steps)
  need(transferred,'every path transfers or terminates')
def review_relation(before_unit,after_unit,before_runtime,after_runtime,M):
 U=extract(before_unit);V=extract(after_unit);A=extract(before_runtime);B=extract(after_runtime)
 need(pin(before_unit)['sha256']=='32d59583ac4dff9f0179c8e1afb8f16926250b4116854704ba5b56d1d84bd748','original whole unit28 identity')
 need(pin(before_runtime)['sha256']=='6ef7a8977ae72f4526a3303e6fa81ffbcf94858198c84e7668385688a43d6258','original complete aggregate identity')
 need(U['header']==V['header']and A['header']==B['header'],'complete program headers preserved')
 added=set(B['functions'])-set(A['functions']);need(len(added)==1,'one new complete helper')
 shared=added.pop();need(set(B['functions'])==set(A['functions'])|{shared},'all original aggregate definitions retained')
 need(len(A['functions'])==4482 and len(B['functions'])==4483,'entire aggregate body census')
 changed=[n for n in A['functions']if A['functions'][n]['text']!=B['functions'][n]['text']]
 need(set(changed)==set(NAMES)|{'so_state_migrate'},'only three wrappers and two-site inline body changed')
 need(len(A['functions'])-len(changed)==4478,'all 4478 other whole bodies identical')
 need(shared in V['functions']and shared not in U['functions'],'new local helper definition')
 need(set(V['functions'])==set(U['functions'])|{shared},'all complete original local definitions retained')
 for name,body in U['functions'].items():
  need(body['text']==A['functions'][name]['text'],'entire old unit/aggregate equality')
  need(V['functions'][name]['text']==B['functions'][name]['text'],'entire new unit/aggregate equality')
 need(V['functions'][shared]['text']==B['functions'][shared]['text'],'entire helper unit/aggregate equality')
 need(set(U['external'])-set(V['external'])=={'so_data_base'}and set(V['external'])<=set(U['external']),'one exact removed pure import')
 for name in V['external']:need(V['external'][name]==U['external'][name],'all retained entire import signatures')
 need([x for x in V['exports']if x!=shared]==U['exports']and V['exports'].count(shared)==1,'old export order and one explicit new helper export')
 need(set(U['exports'])==set(U['functions'])and set(V['exports'])==set(V['functions']),'complete core function exports')
 oldsig={n:f['signature']for n,f in {**U['external'],**U['functions']}.items()}
 newsig={n:f['signature']for n,f in {**V['external'],**V['functions']}.items()}
 need(len(oldsig)==256 and len(newsig)==256,'unchanged original signature cap including imports')
 original={}
 for i,name in enumerate(NAMES):
  info=A['functions'][name];need(pin(info['text'].encode())['sha256']==OLD_SHA[i],'fixed original public full body')
  need(info['signature']==B['functions'][name]['signature']==dict(parameters=['readbuf','mutbuf','mutbuf','mutbuf'],results=['u32'],effects=['read','write','trap']),'original public four-buffer signature')
  original[name]=parse_one(M,info,name,oldsig)
 helperinfo=B['functions'][shared]
 need(helperinfo['signature']==dict(parameters=['readbuf','mutbuf','mutbuf','mutbuf','u64'],results=['u32'],effects=['read','write','trap']),'one extra by-value u64 mode only')
 helper=parse_one(M,helperinfo,shared,newsig)
 wrapper_rows=[]
 for mode,name in enumerate(NAMES):
  w=parse_one(M,B['functions'][name],name,newsig);need(len(w['blocks'])==1,'public wrapper one complete block')
  params,code=w['blocks'][w['start']];need(len(code)==3,'public wrapper only constant/call/return')
  a,c,r=code;need(a[:1]==('op',)and a[3]=='const'and a[2]=='u64'and a[5]=={'value':mode},'fixed mode from wrapper literal')
  need(c[0]=='op'and c[3]=='call'and c[2]=='u32'and c[5]=={'function':shared},'one exact helper call')
  need(c[4]==tuple(params)+(a[1],),'complete original buffer order and by-value mode')
  need(r==('ret',(c[1],)),'original return unchanged')
  wrapper_rows.append(dict(name=name,mode=mode,complete_wrapper=B['functions'][name]['text'],signature=B['functions'][name]['signature']))
 calls=[]
 for caller,info in B['functions'].items():
  hits=re.findall(r'"function":"'+re.escape(shared)+r'"',info['text'])
  if hits:calls.extend([caller]*len(hits))
 need(sorted(calls)==sorted(NAMES),'whole4483 direct helper callers are exactly three fixed wrappers')
 need(shared not in A['external']and shared not in A['functions'],'fresh helper identity')
 rows=[];covered=set()
 for mode,name in enumerate(NAMES):
  old=original[name];types=A['functions'][name]['block_types'];labels=set(old['blocks'])
  need(len(labels)==52 and labels<=set(helper['blocks'])and helper['start']==old['start'],'complete original52 block correspondence')
  for label in old['blocks']:
   ts=types[label];need(helperinfo['block_types'][label]==ts+['u64'],'complete original block arguments plus mode')
   arguments=[('input',t,i)for i,t in enumerate(ts)]
   x,xt=normalize_block(old,types,label,arguments,{k:k for k in labels})
   y,yt=normalize_block(helper,helperinfo['block_types'],label,arguments+[const('u64',mode)],{k:k for k in labels},mode)
   need(x==y,'exact ordered effects/dataflow/terminator at '+name+'::'+label)
   covered.update(yt['visited_blocks'])
   rows.append(dict(name=name,mode=mode,block=label,original_arguments=arguments,normal_form=x,old_trace=xt,new_trace=yt,whole_relation_equal=True))
 need(covered==set(helper['blocks']),'all shared blocks independently covered across fixed modes')
 oldpure=A['functions']['so_data_base'];need(oldpure==B['functions']['so_data_base'],'global original so_data_base whole definition unchanged')
 need(oldpure['signature']==U['external']['so_data_base']['signature'],'original removed import exactly matches global definition')
 pf=parse_one(M,oldpure,'so_data_base',oldsig)
 need(len(pf['blocks'])==1,'total pure data-base callee has one block')
 pp,pc=pf['blocks'][pf['start']]
 need(oldpure['signature']==dict(parameters=['u64'],results=['u64'],effects=['read','write','trap']),'exact old pure helper signature')
 need([i[3]if i[0]=='op'else i[0]for i in pc]==['const','int.mul.wrap','const','int.add.wrap','ret'],'all pure helper operations are total modulo-u64')
 oldm=parse_one(M,A['functions']['so_state_migrate'],'so_state_migrate',oldsig)
 newm=parse_one(M,B['functions']['so_state_migrate'],'so_state_migrate',newsig)
 need(A['functions']['so_state_migrate']['signature']==B['functions']['so_state_migrate']['signature'],'migrate signature unchanged')
 need(oldm['start']==newm['start']and set(oldm['blocks'])==set(newm['blocks']),'complete migrate block graph')
 migrate=[]
 for label in oldm['blocks']:
  ts=A['functions']['so_state_migrate']['block_types'][label]
  need(ts==B['functions']['so_state_migrate']['block_types'][label],'migrate block argument types unchanged')
  arguments=[('input',t,i)for i,t in enumerate(ts)];boundaries={k:k for k in oldm['blocks']}
  x,xt=normalize_block(oldm,A['functions']['so_state_migrate']['block_types'],label,arguments,boundaries,pure_callees={'so_data_base':pf})
  y,yt=normalize_block(newm,B['functions']['so_state_migrate']['block_types'],label,arguments,boundaries)
  need(x==y,'complete pure-inline ordered effect/dataflow relation at '+label)
  migrate.append(dict(block=label,arguments=arguments,normal_form=x,old_trace=xt,new_trace=yt))
 inline_count=sum(1 for r in migrate for p in r['old_trace']['pure_steps']if p['op']=='expand-total-pure-callee')
 need(inline_count==2,'exact two original pure calls expanded')
 used=set()
 for r in rows:
  for event in r['normal_form']['events']:used.add(event['op'])
 return dict(schema='heptatorch.adam-shared.independent-symbolic-source-relation.v1',status='PASS',shared_name=shared,whole_runtime_before=pin(before_runtime),whole_runtime_after=pin(after_runtime),whole_unit_before=pin(before_unit),whole_unit_after=pin(after_unit),old_global_functions=4482,new_global_functions=4483,unchanged_complete_global_bodies=4478,old_and_new_unit_signatures=256,shared_is_explicitly_exported=True,physical_export_inaccessibility_claimed=False,whole_runtime_direct_callers=calls,public_wrapper_rows=wrapper_rows,mode_values=[0,1,2],original_blocks_each=52,symbolic_original_block_pairs=len(rows),complete_shared_blocks=len(covered),mode_invariant_on_all_original_edges=True,mode_source='wrapper u64 constant only; no mutable external mode state',first_trap_relation='exact ordered opaque call/checked/buffer primitives and arguments, including fill_range; checked casts and calls are not evaluated away',observed_opaque_opcodes=sorted(used),all_uninterpreted_inputs_preserved=True,concrete_input_domain_restricted=False,pure_inline_calls=inline_count,complete_original_pure_helper=oldpure['text'],pure_inline_block_pairs=len(migrate),proof_rows=rows,pure_inline_rows=migrate,extra_machine_stack_frame_qualified=False,native_executed=False,Torch_executed=False,aggregate_resource_admission=False,existing_image_qualification_inherited=False,qualification_changed=False)
def main():
 ROOT=Path(__file__).resolve().parent;request=json.loads(read(ROOT/'REQUEST.json'));OUT=ROOT/'actual-v1';OUT.mkdir(exist_ok=False);snap=OUT/'whole-inputs';snap.mkdir()
 started=time.monotonic();raw={};fixed={}
 for key,item in request['inputs'].items():
  b=read(item['path'],item['identity']);raw[key]=b;fixed[key]=dict(path=item['path'],identity=pin(b))
  (snap/item['snapshot_name']).write_bytes(b)
 need(pin(raw['vm'])['git_blob_sha']=='3f8925cde57c5c236cfe4401269bc2e3b47f8529','exact fixed original parser source')
 spec=importlib.util.spec_from_file_location('independent_original_parser',snap/request['inputs']['vm']['snapshot_name'])
 M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 relation=review_relation(raw['before_unit'],raw['after_unit'],raw['before_runtime'],raw['after_runtime'],M)
 provided=json.loads(raw['candidate_relation'])
 need(provided['original_runtime']=={k:pin(raw['before_runtime'])[k]for k in ('bytes','sha256')}and provided['new_runtime']=={k:pin(raw['after_runtime'])[k]for k in ('bytes','sha256')},'candidate full runtime input relation bound')
 after=extract(raw['after_unit']);before=extract(raw['before_unit'])
 need(provided['shared_name']==relation['shared_name']and provided['shared_utf8']==after['functions'][relation['shared_name']]['text'],'entire owner shared source bound')
 for name in NAMES+['so_state_migrate']:
  need(provided['whole_original_bodies'][name]==before['functions'][name]['text']and provided['whole_new_bodies'][name]==after['functions'][name]['text'],'entire owner old/new body relation checked independently')
 before_root=Path(request['before_package']);after_root=Path(request['after_package'])
 old_profile=json.loads(read(before_root/'PROFILE.json'));new_profile=json.loads(read(after_root/'PROFILE.json'))
 need(set(old_profile['files'])==set(new_profile['files'])and len(old_profile['files'])==110,'entire profile population')
 need(old_profile['original14_limits']==new_profile['original14_limits'],'all original14 limits unchanged')
 need(new_profile['toolchain']==old_profile['toolchain'],'exact original toolchain identity')
 package_rows=[];changed=[]
 for name in sorted(old_profile['files']):
  old=read(before_root/name);new=read(after_root/name)
  need({k:pin(old)[k]for k in ('bytes','sha256')}==old_profile['files'][name],'entire original profile input '+name)
  need({k:pin(new)[k]for k in ('bytes','sha256')}==new_profile['files'][name],'entire candidate profile input '+name)
  package_rows.append(dict(path=name,before=pin(old),after=pin(new),equal=old==new))
  if old!=new:changed.append(name)
 expected_changed=['source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_28.hepta']
 need(changed==expected_changed,'entire other107 profile-bound source files unchanged')
 need(read(before_root/'tools/current_runtime/build.py')==read(after_root/'tools/current_runtime/build.py'),'complete extra wrapper unchanged')
 manifest=json.loads(read(after_root/new_profile['source_manifest']))
 need(len(manifest['units'])==64,'complete64 source units remain')
 need(manifest['runtime']['sha256']==pin(raw['after_runtime'])['sha256'],'entire new manifest source identity')
 counts=dict(functions=len(extract(raw['after_runtime'])['functions']),blocks=len(re.findall(rb'^block ',raw['after_runtime'],re.M)),instructions=raw['after_runtime'].count(b' = '),units_planned=64)
 need(new_profile['source_counts']==counts,'entire new profile source counts')
 for key in ('functions','blocks','instructions'):need(manifest['runtime'][key]==counts[key],'entire manifest count '+key)
 def changed_body(name,old,new):
  body=after['functions'][name]['text'];need(body.count(old)==1,'negative edit unique inside complete body')
  replacement=body.replace(old,new)
  unit=raw['after_unit'].replace(body.encode(),replacement.encode())
  runtime=raw['after_runtime'].replace(body.encode(),replacement.encode())
  return unit,runtime,dict(function=name,before_whole_body=body,after_whole_body=replacement)
 shared=relation['shared_name']
 specs=[
  ('wrapper_mode_changed',NAMES[0],'sh_fixed_mode:u64 = const() {"value":0}','sh_fixed_mode:u64 = const() {"value":1}'),
  ('mode_edge_changed',shared,'b7(v27,v28,v29,v30,v42,sh_mode_b4)','b7(v27,v28,v29,v30,v42,v35)'),
  ('extra_first_read',shared,'  v4:usize = buffer.len(v1)','  independent_probe_zero:u64 = const() {"value":0}\n  independent_probe:u64 = call(v0,independent_probe_zero) {"function":"getr"}\n  v4:usize = buffer.len(v1)'),
  ('pure_inline_multiplier_changed','so_state_migrate','sh_db0_mul:u64 = const() {"value":552}','sh_db0_mul:u64 = const() {"value":553}')
 ]
 negatives=[];negative_root=OUT/'negative-controls';negative_root.mkdir()
 for label,name,old,new in specs:
  unit,runtime,inverse=changed_body(name,old,new);error=None
  try:review_relation(raw['before_unit'],unit,raw['before_runtime'],runtime,M)
  except AssertionError as e:error=str(e)
  need(error is not None,'whole-source negative control refused '+label)
  target=negative_root/label;target.mkdir()
  (target/'COMPLETE_BODY_INVERSE.json').write_bytes(enc(inverse))
  (target/'unit28.hepta').write_bytes(unit)
  with (target/'runtime.hepta.gz').open('xb')as stream:
   with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0)as z:z.write(runtime)
  with gzip.open(target/'runtime.hepta.gz','rb')as z:need(z.read()==runtime,'entire mutant aggregate gzip EOF')
  negatives.append(dict(name=label,reason=error,unit=pin(unit),runtime=pin(runtime),all_original4482_bodies_parsed=True))
 for key,item in request['inputs'].items():need(read(item['path'])==raw[key],'whole fixed inputs unchanged after review')
 proof=enc(relation);(OUT/'COMPLETE_SYMBOLIC_RELATION.json').write_bytes(proof)
 report=dict(schema='heptatorch.adam-shared.independent-complete-review.v1',status='PASS',elapsed_seconds=time.monotonic()-started,fixed_inputs=fixed,source_package_bindings=package_rows,new_counts=counts,proof=pin(proof),source_block_pairs=156,inline_block_pairs=6,shared_blocks=relation['complete_shared_blocks'],negative_controls=negatives,opaque_events_exact=True,first_trap_order_equal=True,mode_invariant_on_all_edges=True,shared_physically_exported=True,only_existing_fixed_callers=True,extra_machine_stack_frame_qualified=False,native_executed=False,Torch_executed=False,aggregate_resource_admission=False,qualification_changed=False)
 (OUT/'REPORT.json').write_bytes(enc(report));print(json.dumps({k:report[k]for k in ('status','elapsed_seconds','source_block_pairs','inline_block_pairs','shared_blocks','qualification_changed')},sort_keys=True))
if __name__=='__main__':main()
