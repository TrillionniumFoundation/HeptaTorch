#!/usr/bin/env python3
"""Derive an isolated shared three-entry HIA candidate under the original14 caps."""
import argparse,copy,hashlib,json,os,re,resource,signal,time,traceback,types
from pathlib import Path
NAMES=['adam_scalar65_ua_entry','adam_scalar66_ua_entry','adam_scalar67_ua_entry']
SHARED='adam_scalar65_66_67_shared_ua_entry_v1'
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):s=p.lstat();return{k:getattr(s,k)for k in F}
def module(name,raw,path):m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def ps(s):return[]if not s else[tuple(x.split(':'))for x in s.split(',')]
def args(s):return[]if not s else s.split(',')
def uses(op):
 if op[0]=='assign':return op[4]
 if op[0]=='void':return op[2]
 if op[0]=='jump':return op[2]
 if op[0]=='branch':return[op[1]]+op[3]+op[5]
 if op[0]=='ret':return op[1]
 raise AssertionError('unknown complete operation')
def rewrite(line,names):
 return re.sub(r'\b[A-Za-z_][A-Za-z_0-9]*\b',lambda m:names.get(m[0],m[0]),line)
def edge_mode(line,mode):
 if line.startswith('  jump '):
  return re.sub(r'(\w+)\(([^()]*)\)',lambda m:m[1]+'('+m[2]+(','if m[2]else'')+mode+')',line)
 if line.startswith('  branch '):
  return re.sub(r'(\w+)\(([^()]*)\)',lambda m:m[1]+'('+m[2]+(','if m[2]else'')+mode+')',line)
 return line
def blocks(raw):
 lines=raw.decode().splitlines();out=[];current=None
 for line in lines[1:-1]:
  m=re.fullmatch(r'block (\w+)\(([^()]*)\)',line)
  if m:current=dict(name=m[1],params=ps(m[2]),ops=[]);out.append(current)
  else:need(current is not None,'instruction after block');current['ops'].append(line)
 return lines[0],out
def derive_shared(before,M):
 template=before[NAMES[0]];head,bs=blocks(template);parsed=M.parse(template);generated=[];made=[];selectors=[]
 need(len(bs)==52 and SHARED not in template.decode(),'entire expected52-block template')
 for block in bs:
  label=block['name'];mode='sh_mode_'+label;params=block['params'];lines=block['ops'];ir=parsed['blocks'][label]['ops'];need(len(lines)==len(ir),'whole instruction correspondence')
  header='block '+label+'('+','.join(n+':'+t for n,t in params)+(','if params else'')+mode+':u64)'
  select=[i for i,o in enumerate(ir)if o[0]=='assign'and o[3]=='call'and o[5].get('function')in('adam_scalar65_frame_valid','adam_scalar65_optimizer_command')]
  if not select:made.extend([header]+[edge_mode(line,mode)for line in lines]);continue
  need(len(select)==1,'one selector call per split block');at=select[0];call=ir[at];result,typ,callargs,callee=call[1],call[2],call[4],call[5]['function'];env=dict(params)
  for op in ir[:at]:
   if op[0]=='assign':env[op[1]]=op[2]
  tail_free=set();defined=set()
  for op in ir[at+1:]:
   tail_free.update(n for n in uses(op)if n not in defined)
   if op[0]=='assign':defined.add(op[1])
  carry_set=(tail_free-{result})|set(callargs);carry=[n for n in env if n in carry_set];need(set(carry)==carry_set,'all call and continuation inputs in original scope')
  env_after={**env,result:typ};join_names=[n for n in env_after if n in tail_free];need(len(carry)+1<=16 and len(join_names)+1<=16,'original16 parameter cap for split blocks')
  tag='sh_'+label;join=tag+'_join'
  made.extend([header]+lines[:at]+['  '+tag+'_zero:u64 = const() {"value":0}','  '+tag+'_is65:bool = compare.eq('+mode+','+tag+'_zero)','  branch '+tag+'_is65 '+tag+'_case65('+','.join(carry+[mode])+') '+tag+'_next('+','.join(carry+[mode])+')'])
  next_names={n:tag+'_next_'+n for n in carry};next_mode=tag+'_next_mode'
  generated.extend(['block '+tag+'_next('+','.join(next_names[n]+':'+env[n]for n in carry)+','+next_mode+':u64)','  '+tag+'_one:u64 = const() {"value":1}','  '+tag+'_is66:bool = compare.eq('+next_mode+','+tag+'_one)','  branch '+tag+'_is66 '+tag+'_case66('+','.join([next_names[n]for n in carry]+[next_mode])+') '+tag+'_case67('+','.join([next_names[n]for n in carry]+[next_mode])+')'])
  for number in(65,66,67):
   case=tag+'_case'+str(number);mapping={n:case+'_'+n for n in carry};case_mode=case+'_mode';fresh=case+'_result';mapping[result]=fresh
   generated.extend(['block '+case+'('+','.join(mapping[n]+':'+env[n]for n in carry)+','+case_mode+':u64)','  '+fresh+':'+typ+' = call('+','.join(mapping[n]for n in callargs)+') '+json.dumps({'function':callee.replace('65',str(number),1)},separators=(',',':')),'  jump '+join+'('+','.join([mapping[n]for n in join_names]+[case_mode])+')'])
  join_mapping={n:join+'_'+n for n in join_names};join_mode=join+'_mode'
  generated.append('block '+join+'('+','.join(join_mapping[n]+':'+env_after[n]for n in join_names)+','+join_mode+':u64)')
  generated.extend(edge_mode(rewrite(line,join_mapping),join_mode)for line in lines[at+1:])
  selectors.append(dict(original_block=label,original_call_line=lines[at],call_index=at,carried_values=carry,continuation_values=join_names,original_callee=callee,new_blocks=[tag+'_next']+[tag+'_case'+str(n)for n in(65,66,67)]+[join]))
 signature=head.replace('fn '+NAMES[0]+'(','fn '+SHARED+'(',1);end=signature.index(') ->');signature=signature[:end]+',sh_mode_b0:u64'+signature[end:]
 shared=('\n'.join([signature]+made+generated+['end'])+'\n').encode()
 wrappers={}
 for mode,name in enumerate(NAMES):
  h,own=blocks(before[name]);need(own==bs or before[name].replace(name.encode(),NAMES[0].encode()).replace(('adam_scalar'+str(65+mode)+'_frame_valid').encode(),b'adam_scalar65_frame_valid').replace(('adam_scalar'+str(65+mode)+'_optimizer_command').encode(),b'adam_scalar65_optimizer_command')==template,'complete three clone relation')
  p=own[0]['params'];need(len(p)==4 and h.endswith('entry(b0)'),'original public signature')
  wrappers[name]=('\n'.join([h,'block b0('+','.join(n+':'+t for n,t in p)+')','  sh_fixed_mode:u64 = const() '+json.dumps({'value':mode},separators=(',',':')),'  sh_public_result:u32 = call('+','.join([n for n,t in p]+['sh_fixed_mode'])+') '+json.dumps({'function':SHARED},separators=(',',':')),'  ret(sh_public_result)','end'])+'\n').encode()
 return shared,wrappers,selectors
def inline_data_base(caller,callee,M):
 cf=M.parse(callee);need(cf['params']==[('v0','u64')]and len(cf['blocks'])==1,'entire original one-block data address function');ops=cf['blocks']['b0']['ops']
 need(ops==[['assign','v1','u64','const',[],{'value':552}],['assign','v2','u64','int.mul.wrap',['v0','v1'],{}],['assign','v3','u64','const',[],{'value':144}],['assign','v4','u64','int.add.wrap',['v2','v3'],{}],['ret',['v4']]],'complete original four pure u64 instructions')
 lines=caller.decode().splitlines();result=[];sites=[];body=callee.decode().splitlines()[2:-2]
 for line in lines:
  m=re.fullmatch(r'  (\w+):u64 = call\((\w+)\) \{"function":"so_data_base"\}',line)
  if not m:result.append(line);continue
  index=len(sites);mapping={'v0':m[2],'v1':'sh_db'+str(index)+'_mul','v2':'sh_db'+str(index)+'_scaled','v3':'sh_db'+str(index)+'_base','v4':m[1]};new=[rewrite(x,mapping)for x in body];need(len(new)==4,'all original pure instructions');result.extend(new);sites.append(dict(original_line=line,replacement_lines=new,argument=m[2],result=m[1]))
 need(len(sites)==2,'two complete original call sites')
 return('\n'.join(result)+'\n').encode(),sites
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--parent-package',type=Path,required=True);ap.add_argument('--original-model',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));signal.alarm(120);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();watched={};failure=None
 report=dict(schema='heptatorch.adam656667.shared-entry.complete-source-derivation.v1',status='FAIL_SOURCE_DERIVATION',native_executed=False,all_original14_caps_unchanged=True,qualification=None)
 def read(p,want):
  v=version(p);raw=p.read_bytes();need(version(p)==v and pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole stable source '+str(p));watched[str(p)]=(v,pin(raw));return raw
 try:
  P=a.parent_package;pr=read(P/'PROFILE.json',dict(bytes=28507,sha256='2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59'));profile=json.loads(pr);raws={'PROFILE.json':pr}
  for name,want in profile['files'].items():raws[name]=read(P/name,want)
  builder_name=profile['builder']['path'];raws[builder_name]=read(P/builder_name,profile['builder']);need(len(raws)==112,'complete original112 logical inputs')
  mr=read(a.original_model,dict(bytes=24974,sha256='039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'));M=module('original_HIA_syntax_parser',mr,a.original_model);B=module('unchanged_source_checker',raws[builder_name],P/builder_name)
  need(B.LIMITS==profile['original14_limits'],'all original14 bound values')
  runtime_name='source82/tools/current_runtime/source/runtime.hepta';unit_name='source82/tools/current_runtime/source/units/scan3920v1_28.hepta';manifest_name=profile['source_manifest'];runtime=raws[runtime_name];unit=raws[unit_name];R=B.parse_source(runtime);U=B.parse_source(unit,True)
  need(len(R['definitions'])==4482 and len(U['signatures'])==256 and len(U['definitions'])==95 and len(U['imports'])==161,'original exact source and full signature ceiling')
  before={n:U['definitions'][n]for n in NAMES};shared,wrappers,selectors=derive_shared(before,M);migrated,inline=inline_data_base(U['definitions']['so_state_migrate'],R['definitions']['so_data_base'],M);changes={**wrappers,'so_state_migrate':migrated}
  new_runtime=runtime;new_unit=unit
  for name,body in changes.items():
   old=U['definitions'][name];need(old==R['definitions'][name]and new_runtime.count(old)==new_unit.count(old)==1,'one entire original body '+name);new_runtime=new_runtime.replace(old,body,1);new_unit=new_unit.replace(old,body,1)
  new_runtime+=shared;new_unit+=shared
  imports=[m for m in B.HEADER.finditer(new_unit)if m[1]==b'so_data_base'and m[5]==b'external()'];need(len(imports)==1,'one exact original imported declaration');declaration=imports[0][0];new_unit=new_unit[:imports[0].start()]+new_unit[imports[0].end():]
  end=new_unit.index(b')\n',new_unit.index(b'exports('));new_unit=new_unit[:end]+b','+SHARED.encode()+new_unit[end:]
  NR=B.parse_source(new_runtime);NU=B.parse_source(new_unit,True);need(len(NU['signatures'])==256 and len(NU['definitions'])==96 and len(NU['imports'])==160,'shared function fits unchanged256 signatures')
  need(NU['signatures'][SHARED][0]==('readbuf','mutbuf','mutbuf','mutbuf','u64')and NU['signatures'][SHARED][1]==('u32',),'shared signature types')
  need(set(NU['imports'])==set(U['imports'])-{'so_data_base'}and all(NU['imports'][n]==sig for n,sig in U['imports'].items()if n!='so_data_base'),'all160 remaining imported signatures identical')
  need(all(NR['definitions'][n]==body for n,body in R['definitions'].items()if n not in changes)and NR['definitions']['so_data_base']==R['definitions']['so_data_base'],'all4478 other original bodies and original global data_base ABI intact')
  incoming={n for n,cs in NR['calls'].items()if SHARED in cs};need(incoming==set(NAMES),'only three fixed-mode wrappers call new shared entry in entire4483 source')
  need('so_data_base'not in set().union(*NU['calls'].values()),'removed import has no remaining unit reference')
  relation=dict(schema='heptatorch.adam656667.full-source-and-pure-inline-relations.v1',original_runtime=pin(runtime),new_runtime=pin(new_runtime),original_unit28=pin(unit),new_unit28=pin(new_unit),shared_name=SHARED,shared_utf8=shared.decode(),whole_original_bodies={n:U['definitions'][n].decode()for n in changes},whole_new_bodies={n:b.decode()for n,b in changes.items()},whole_original_pure_data_base=R['definitions']['so_data_base'].decode(),removed_import_utf8=declaration.decode(),pure_inline_sites=inline,selector_splits=selectors)
  back_runtime=new_runtime[:-len(shared)];back_unit=new_unit[:-len(shared)]
  for name,body in changes.items():back_runtime=back_runtime.replace(body,U['definitions'][name],1);back_unit=back_unit.replace(body,U['definitions'][name],1)
  back_unit=back_unit.replace(b','+SHARED.encode()+b')\n',b')\n',1);need(new_unit.count(declaration)==0,'import removed only once')
  original_before=unit[:imports[0].start()]if False else None
  old_match=next(m for m in B.HEADER.finditer(unit)if m[1]==b'so_data_base'and m[5]==b'external()');offset=old_match.start()
  need(back_runtime==runtime and back_unit[:offset]+declaration+back_unit[offset:]==unit,'complete runtime and whole unit exact inverse')
  new_raws=dict(raws);new_raws[runtime_name]=new_runtime;new_raws[unit_name]=new_unit
  manifest=json.loads(raws[manifest_name]);manifest['runtime'].update(sha256=pin(new_runtime)['sha256'],functions=NR['functions'],blocks=NR['blocks'],instructions=NR['instructions']);next(x for x in manifest['units']if x['name']=='scan3920v1_28')['sha256']=pin(new_unit)['sha256'];new_raws[manifest_name]=enc(manifest)
  new_profile=copy.deepcopy(profile);new_profile['name']='isolated-adam656667-shared-entry-v1';new_profile['source_counts']={k:NR[k]for k in('functions','blocks','instructions')};new_profile['source_counts']['units_planned']=64
  for name in(runtime_name,unit_name,manifest_name):new_profile['files'][name].update(pin(new_raws[name]))
  new_profile['source_derivation']={'schema':'heptatorch.adam656667.shared-entry-source.v1','parent_profile':pin(pr),'whole_relation':pin(enc(relation)),'original14_limits_unchanged':True,'shared_entry':SHARED,'changed_original_functions':sorted(changes),'new_functions':[SHARED],'current_signatures_unit28':256,'original_global_so_data_base_preserved':True,'native_qualification':None};new_raws['PROFILE.json']=enc(new_profile)
  package=a.output/'package';package.mkdir()
  installed=[]
  for name,b in new_raws.items():
   p=package/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);need(p.read_bytes()==b,'whole current materialized source');installed.append(dict(path=name,**pin(b),git_blob_sha=git(b),changed=b!=raws[name]))
  source_root=package/'source82/tools/current_runtime/source';_,checked,summary=B.check_sources(manifest,source_root,B.read_file);need(len(checked)==64 and summary['functions']==4483,'complete64 original source gate')
  sd=a.output/'source';sd.mkdir()
  for name,b in before.items():(sd/(name+'.before.hepta')).write_bytes(b);(sd/(name+'.after.hepta')).write_bytes(wrappers[name])
  (sd/'SHARED_ENTRY.hepta').write_bytes(shared);(sd/'so_state_migrate.before.hepta').write_bytes(U['definitions']['so_state_migrate']);(sd/'so_state_migrate.after.hepta').write_bytes(migrated);(sd/'so_data_base.original.hepta').write_bytes(R['definitions']['so_data_base']);(sd/'COMPLETE_RELATION.json').write_bytes(enc(relation))
  report.update(status='PASS_COMPLETE112_SOURCE_AND_ORIGINAL14_CAPS',files=installed,whole_relation=pin(enc(relation)),source_summary=summary,all14_limits=B.LIMITS,unit28_before=dict(signatures=len(U['signatures']),definitions=len(U['definitions']),imports=len(U['imports']),blocks=U['blocks'],instructions=U['instructions']),unit28_after=dict(signatures=len(NU['signatures']),definitions=len(NU['definitions']),imports=len(NU['imports']),blocks=NU['blocks'],instructions=NU['instructions']),original_signature_import_limit_preserved=256,new_shared_callers=sorted(incoming),all_original_public_signatures_equal=True,whole_runtime_inverse_exact=True,whole_unit_inverse_exact=True,source_semantic_proof_executed=False)
 except BaseException as exc:failure=exc;report.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
 finally:
  try:
   for path,(v,p)in watched.items():need(version(Path(path))==v and pin(Path(path).read_bytes())==p,'all original source bytes and9 physical fields unchanged')
   report['all_original_inputs_unchanged']=True
  except BaseException as exc:failure=failure or exc;report['status']='FAIL_SOURCE_DERIVATION';report['stability_error']=traceback.format_exc()
  report['elapsed_seconds']=time.monotonic()-started;raw=enc(report);(a.output/'SOURCE_REPORT.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],report=pin(raw),unit28=report.get('unit28_after'),source_counts=report.get('source_summary',{}),seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
