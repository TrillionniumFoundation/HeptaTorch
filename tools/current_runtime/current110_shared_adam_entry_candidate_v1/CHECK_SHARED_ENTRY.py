#!/usr/bin/env python3
"""Independent symbolic partial evaluation of all52 blocks for all3 fixed modes.
The proof keeps every original operation and opaque callee in order. It assumes
no input values, buffer lengths, buffer non-aliasing, or callee outcome.
"""
import argparse,copy,hashlib,json,os,re,resource,signal,time,traceback,types
from pathlib import Path
NAMES=['adam_scalar65_ua_entry','adam_scalar66_ua_entry','adam_scalar67_ua_entry']
SHARED='adam_scalar65_66_67_shared_ua_entry_v1'
REPORT_PIN=(59945,'7971f526174e877c14402f169a3afc310260cddaf74f81496105bc9f6ee24374')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):s=p.lstat();return{k:getattr(s,k)for k in FIELDS}
def module(name,raw,path):m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def sym(name,dtype):return('s',name,dtype)
def const(dtype,value):return('c',dtype,value)
def dtype(v):return v[2]if v[0]=='s'else v[1]
def normalize(fn,label,original_block,mode=None):
 original_labels=set(fn['blocks'])if mode is None else None
 parameters=original_block['params'];preserve={o[1]for o in original_block['ops']if o[0]=='assign'}
 block=fn['blocks'][label];need(block['params'][:len(parameters)]==parameters,'original block parameter names/types exact')
 expected_count=len(parameters)+(mode is not None);need(len(block['params'])==expected_count,'one mode parameter only')
 env={n:sym('p'+str(i),t)for i,(n,t)in enumerate(parameters)}
 if mode is not None:need(block['params'][-1][1]=='u64','mode has exact u64 type');env[block['params'][-1][0]]=const('u64',mode)
 current=label;kept=[];path=[];folded=[];assigned=0;limit=0
 def values(names):need(all(n in env for n in names),'all SSA operands defined');return[env[n]for n in names]
 def target(edge,args_):
  need(edge in fn['blocks'],'all branch targets exist');ps=fn['blocks'][edge]['params'];need(len(ps)==len(args_)and all(t==dtype(v)for(n,t),v in zip(ps,args_)),'all CFG argument types exact');return{n:v for(n,t),v in zip(ps,args_)}
 def terminal_edge(edge,args_):
  need(edge in fn['_original_blocks'],'dynamic target is an original block')
  if mode is not None:need(args_[-1]==const('u64',mode),'mode invariant at every original CFG edge');args_=args_[:-1]
  ps=fn['_original_blocks'][edge]['params'];need(len(ps)==len(args_)and all(t==dtype(v)for(n,t),v in zip(ps,args_)),'all original CFG arguments exact')
  return[edge,args_]
 while True:
  limit+=1;need(limit<=64,'finite mode-only administrative path');path.append(current);block=fn['blocks'][current];next_block=None
  for op in block['ops']:
   kind=op[0]
   if kind=='assign':
    _,name,typ,opcode,names,attrs=op;vs=values(names)
    can_fold=mode is not None and name not in preserve and opcode in('const','compare.eq')and all(v[0]=='c'for v in vs)
    if can_fold:
     if opcode=='const':
      need(typ=='u64'and not names and set(attrs)=={'value'}and type(attrs['value'])is int and 0<=attrs['value']<1<<64,'only bounded pure u64 administrative literal');value=attrs['value']
     else:
      need(typ=='bool'and len(vs)==2 and vs[0][1]==vs[1][1]=='u64'and not attrs,'only pure u64 mode equality');value=vs[0][2]==vs[1][2]
     env[name]=const(typ,value);folded.append(dict(block=current,operation=op,value=env[name]));continue
    kept.append(['assign',typ,opcode,vs,attrs]);env[name]=sym('r'+str(assigned),typ);assigned+=1
   elif kind=='void':kept.append(['void',op[1],values(op[2])])
   elif kind=='jump':
    edge,vs=op[1],values(op[2]);new_env=target(edge,vs)
    if edge in fn['_original_blocks']:return dict(operations=kept,terminal=['jump',*terminal_edge(edge,vs)],path=path,folded=folded)
    need(mode is not None,'original graph contains no new administrative block');env=new_env;next_block=edge;break
   elif kind=='branch':
    c=values([op[1]])[0];need(dtype(c)=='bool','boolean CFG condition')
    ya,na=values(op[3]),values(op[5]);target(op[2],ya);target(op[4],na)
    if c[0]=='c':
     need(mode is not None,'only newly introduced mode branch may fold');edge,vs=(op[2],ya)if c[2]else(op[4],na)
     if edge in fn['_original_blocks']:return dict(operations=kept,terminal=['jump',*terminal_edge(edge,vs)],path=path,folded=folded)
     env=target(edge,vs);next_block=edge;break
    return dict(operations=kept,terminal=['branch',c,*terminal_edge(op[2],ya),*terminal_edge(op[4],na)],path=path,folded=folded)
   elif kind=='ret':
    vs=values(op[1]);need(len(vs)==1 and dtype(vs[0])=='u32','same original u32 return');return dict(operations=kept,terminal=['ret',vs],path=path,folded=folded)
   else:raise AssertionError('all actual instructions parsed')
  need(next_block is not None,'every full block has a terminal');current=next_block
def render_original(fn,normalized,header):
 lines=[header]
 for label,block in fn['blocks'].items():
  ps=block['params'];names=[o[1]for o in block['ops']if o[0]=='assign'];n=normalized[label];at=0
  def v(value):
   need(value[0]=='s','no mode value substituted into an original operation')
   tag=value[1];return ps[int(tag[1:])][0]if tag[0]=='p'else names[int(tag[1:])]
  lines.append('block '+label+'('+','.join(a+':'+b for a,b in ps)+')')
  for op in n['operations']:
   if op[0]=='assign':
    _,typ,opcode,vs,attrs=op;line='  '+names[at]+':'+typ+' = '+opcode+'('+','.join(v(x)for x in vs)+')';at+=1
    if attrs:line+=' '+json.dumps(attrs,separators=(',',':'),ensure_ascii=False)
    lines.append(line)
   else:lines.append('  _ = '+op[1]+'('+','.join(v(x)for x in op[2])+')')
  term=n['terminal']
  if term[0]=='jump':line='  jump '+term[1]+'('+','.join(v(x)for x in term[2])+')'
  elif term[0]=='branch':line='  branch '+v(term[1])+' '+term[2]+'('+','.join(v(x)for x in term[3])+') '+term[4]+'('+','.join(v(x)for x in term[5])+')'
  else:line='  ret('+','.join(v(x)for x in term[1])+')'
  lines.append(line)
 lines.append('end');return('\n'.join(lines)+'\n').encode()
def prove_modes(originals,wrappers,shared,M):
 sf=M.parse(shared);need(sf['name']==SHARED and sf['entry']=='b0','whole shared function entry/name')
 rows=[];specialized={}
 for mode,name in enumerate(NAMES):
  old=M.parse(originals[name]);wf=M.parse(wrappers[name])
  need(wf['name']==old['name']==name and wf['params']==old['params']and wf['returns']==old['returns']and wf['effects']==old['effects']and wf['entry']==old['entry']=='b0','entire public signature retained')
  need(len(wf['blocks'])==1 and wf['blocks']['b0']['params']==old['params'],'one complete fixed-mode public wrapper')
  ops=wf['blocks']['b0']['ops'];need(len(ops)==3,'only literal, shared call, return in wrapper')
  c,call,ret=ops;need(c==['assign','sh_fixed_mode','u64','const',[],{'value':mode}],'mode is exact fixed wrapper literal')
  need(call==['assign','sh_public_result','u32','call',[n for n,t in old['params']]+['sh_fixed_mode'],{'function':SHARED}]and ret==['ret',['sh_public_result']],'same four buffers in order and direct returned result')
  need(sf['params']==old['params']+[('sh_mode_b0','u64')]and sf['returns']==old['returns']and sf['effects']==old['effects'],'shared header differs only by explicit u64 mode')
  need(len(old['blocks'])==52 and set(old['blocks'])<=set(sf['blocks']),'all original52 blocks present')
  base=copy.deepcopy(old);base['_original_blocks']=old['blocks'];current=copy.deepcopy(sf);current['_original_blocks']=old['blocks'];actual={};block_rows=[]
  for label,block in old['blocks'].items():
   expected=normalize(base,label,block);found=normalize(current,label,block,mode)
   need(found['operations']==expected['operations']and found['terminal']==expected['terminal'],'complete ordered operations and edges equal '+name+'/'+label)
   actual[label]=found;block_rows.append(dict(block=label,original=expected,specialized=found,equal=True))
  restored=render_original(old,actual,originals[name].decode().splitlines()[0]);need(restored==originals[name],'complete specialized SSA bytes equal original '+name)
  specialized[name]=restored;rows.append(dict(name=name,mode=mode,original=pin(originals[name]),specialized=pin(restored),all52_blocks=block_rows,byte_identical=True))
 return rows,specialized
def prove_inline(before,after,pure,M):
 f=M.parse(pure);expected=[['assign','v1','u64','const',[],{'value':552}],['assign','v2','u64','int.mul.wrap',['v0','v1'],{}],['assign','v3','u64','const',[],{'value':144}],['assign','v4','u64','int.add.wrap',['v2','v3'],{}],['ret',['v4']]]
 need(f['params']==[('v0','u64')]and f['returns']==['u64']and len(f['blocks'])==1 and f['blocks']['b0']['ops']==expected,'whole original pure wrap64 callee')
 source=before.decode();candidate=after.decode();sites=[];original_lines=source.splitlines();pure_ops=pure.decode().splitlines()[2:-2]
 for index,line in enumerate(original_lines):
  m=re.fullmatch(r'  (\w+):u64 = call\((\w+)\) \{"function":"so_data_base"\}',line)
  if not m:continue
  number=len(sites);mapping={'v0':m[2],'v1':'sh_db'+str(number)+'_mul','v2':'sh_db'+str(number)+'_scaled','v3':'sh_db'+str(number)+'_base','v4':m[1]}
  materialized='\n'.join(re.sub(r'\b[A-Za-z_][A-Za-z_0-9]*\b',lambda w:mapping.get(w[0],w[0]),x)for x in pure_ops)
  need(candidate.count(materialized)==1 and len(materialized.splitlines())==4,'all four exact alpha-inline operations present once');candidate=candidate.replace(materialized,line,1)
  sites.append(dict(original_line=line,inlined_utf8=materialized,argument=m[2],result=m[1],all_u64_wrap_domain=True))
 need(len(sites)==2 and candidate.encode()==before,'whole migration caller byte inverse')
 return dict(whole_before=pin(before),whole_after=pin(after),entire_pure_callee=pin(pure),complete_two_sites=sites,whole_reverse_equal=True,domain='all u64 values; exact original wrap arithmetic; no reads/writes/checked arithmetic introduced')
def alarm(_a,_b):raise TimeoutError('original120second source-proof wall bound')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--derived',type=Path,required=True);ap.add_argument('--original-model',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();watched={};failure=None
 report=dict(schema='heptatorch.shared-entry.all-modes-all-blocks-symbolic-inverse.v1',status='FAIL_FULL_SOURCE_PROOF',native_executed=False,input_values_enumerated=False,input_domain_restricted=False,qualification=None,resources=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1<<30))
 def read(p,want):
  ver=version(p);raw=p.read_bytes();need(version(p)==ver and pin(raw)==want,'entire fixed proof input '+str(p));watched[str(p)]=(ver,pin(raw));return raw
 try:
  D=a.derived;sr=json.loads(read(D/'SOURCE_REPORT.json',dict(bytes=REPORT_PIN[0],sha256=REPORT_PIN[1])));need(sr['status']=='PASS_COMPLETE112_SOURCE_AND_ORIGINAL14_CAPS','completed full source derivation')
  relation_raw=read(D/'source/COMPLETE_RELATION.json',sr['whole_relation']);relation=json.loads(relation_raw)
  mraw=read(a.original_model,dict(bytes=24974,sha256='039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'));M=module('fixed_complete_HIA_parser',mraw,a.original_model)
  originals={n:relation['whole_original_bodies'][n].encode()for n in NAMES};wrappers={n:relation['whole_new_bodies'][n].encode()for n in NAMES};shared=relation['shared_utf8'].encode()
  for name in NAMES:
   read(D/'source'/(name+'.before.hepta'),pin(originals[name]));read(D/'source'/(name+'.after.hepta'),pin(wrappers[name]))
  read(D/'source/SHARED_ENTRY.hepta',pin(shared))
  rows,specialized=prove_modes(originals,wrappers,shared,M)
  migrate_before=relation['whole_original_bodies']['so_state_migrate'].encode();migrate_after=relation['whole_new_bodies']['so_state_migrate'].encode();pure=relation['whole_original_pure_data_base'].encode()
  inline=prove_inline(migrate_before,migrate_after,pure,M)
  file_rows={r['path']:r for r in sr['files']};P=D/'package'
  for name in('source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_28.hepta','tools/current_runtime/build.py'):
   read(P/name,{k:file_rows[name][k]for k in('bytes','sha256')})
  B=module('same_source_checker',(P/'tools/current_runtime/build.py').read_bytes(),P/'tools/current_runtime/build.py');R=B.parse_source((P/'source82/tools/current_runtime/source/runtime.hepta').read_bytes());U=B.parse_source((P/'source82/tools/current_runtime/source/units/scan3920v1_28.hepta').read_bytes(),True)
  incoming=sorted(n for n,cs in R['calls'].items()if SHARED in cs);need(incoming==sorted(NAMES),'all4483 source functions contain only three explicit fixed-mode calls')
  need(R['definitions'][SHARED]==shared and all(R['definitions'][n]==wrappers[n]for n in NAMES)and R['definitions']['so_state_migrate']==migrate_after and R['definitions']['so_data_base']==pure,'proved exact bodies are actual full-runtime bodies')
  need(len(U['signatures'])==256 and len(U['definitions'])==96 and len(U['imports'])==160 and'so_data_base'not in U['imports'],'original256 signature cap retained by exact inline')
  mutants=[]
  def negative(name,mutshared=shared,mutwrappers=None,mutmigration=None):
   error=None
   try:
    prove_modes(originals,wrappers if mutwrappers is None else mutwrappers,mutshared,M)
    prove_inline(migrate_before,migrate_after if mutmigration is None else mutmigration,pure,M)
   except BaseException as exc:error=type(exc).__name__+': '+str(exc)
   need(error is not None,'complete actual changed-source mutant rejected '+name);mutants.append(dict(name=name,shared=pin(mutshared),wrappers={n:pin(b)for n,b in(wrappers if mutwrappers is None else mutwrappers).items()},migration=pin(migrate_after if mutmigration is None else mutmigration),rejected=error))
  def replace_once(raw,old,new):
   need(raw.count(old)==1,'one exact actual source mutant location');return raw.replace(old,new,1)
  negative('wrong_frame65_callee',replace_once(shared,b'{"function":"adam_scalar65_frame_valid"}',b'{"function":"adam_scalar66_frame_valid"}'))
  negative('wrong_optimizer67_callee',replace_once(shared,b'{"function":"adam_scalar67_optimizer_command"}',b'{"function":"adam_scalar66_optimizer_command"}'))
  negative('wrong_first_mode_selector',replace_once(shared,b'sh_b2_zero:u64 = const() {"value":0}',b'sh_b2_zero:u64 = const() {"value":1}'))
  negative('wrong_second_mode_selector',replace_once(shared,b'sh_b27_one:u64 = const() {"value":1}',b'sh_b27_one:u64 = const() {"value":2}'))
  negative('drop_original_ordered_reply_error',replace_once(shared,b'  v19:u64 = call(v13,v18) {"function":"reply_error"}\n',b''))
  for i,name in enumerate(NAMES):
   changed=dict(wrappers);changed[name]=replace_once(changed[name],('{"value":'+str(i)+'}').encode(),('{"value":'+str((i+1)%3)+'}').encode());negative('wrong_public_mode_'+str(i),mutwrappers=changed)
  negative('wrong_inline_wrap_multiplier',mutmigration=replace_once(migrate_after,b'sh_db0_mul:u64 = const() {"value":552}',b'sh_db0_mul:u64 = const() {"value":553}'))
  negative('wrong_inline_wrap_base',mutmigration=replace_once(migrate_after,b'sh_db1_base:u64 = const() {"value":144}',b'sh_db1_base:u64 = const() {"value":145}'))
  for name,raw in specialized.items():(a.output/(name+'.specialized.hepta')).write_bytes(raw)
  (a.output/'COMPLETE_MODE_BLOCK_RELATIONS.json').write_bytes(enc(rows));(a.output/'COMPLETE_PURE_INLINE_PROOF.json').write_bytes(enc(inline));(a.output/'ACTUAL_MUTANT_REJECTIONS.json').write_bytes(enc(mutants))
  report.update(status='PASS_ALL3_MODES_ALL156_BLOCKS_AND_COMPLETE_SSA_INVERSES',modes=3,whole_original_blocks=156,original_blocks_each=52,current_shared_blocks=len(M.parse(shared)['blocks']),source_relations=pin(relation_raw),complete_block_relations=pin(enc(rows)),pure_inline_proof=pin(enc(inline)),actual_mutants=mutants,mutant_count=len(mutants),specialized_original_whole_bodies={n:pin(b)for n,b in specialized.items()},current_source_shared_callers=incoming,helper_is_exported_per_unchanged_core_rule=True,only_original_public_wrapper_domains_qualified=True,all_buffer_lengths_and_aliasing_patterns_retained=True,opaque_callee_returns_traps_and_state_effects_in_original_order=True,mode_only_admin_operations=['const.u64','compare.eq','CFG parameter passing'],original_global_so_data_base_unchanged=True,unit28_signatures=256,all_source_input_shapes_unrestricted=True,native_stack_bound_still_requires_actual_inspector=True)
 except BaseException as exc:failure=exc;report.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
 finally:
  try:
   for name,(ver,p)in watched.items():need(version(Path(name))==ver and pin(Path(name).read_bytes())==p,'entire proof input and9 fields unchanged')
   report['all_input_bytes_and9_physical_fields_unchanged']=True
  except BaseException as exc:failure=failure or exc;report['status']='FAIL_FULL_SOURCE_PROOF';report['stability_error']=traceback.format_exc()
  report['elapsed_seconds']=time.monotonic()-started;raw=enc(report);(a.output/'PROOF_REPORT.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],report=pin(raw),modes=report.get('modes'),blocks=report.get('whole_original_blocks'),mutants=report.get('mutant_count'),seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
