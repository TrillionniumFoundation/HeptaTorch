"""Finite rejection controls for the strict final3485 source-domain reader."""
import argparse,json,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 p=HERE/'resource_audit.py';m=types.ModuleType('_resource_controls_reader');m.__file__=str(p)
 sys.modules[m.__name__]=m;exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__)
 return m
def run(actual_raw,canonical_raw,template):
 m=load();m.need(m.sha(actual_raw)==m.SOURCE and m.sha(canonical_raw)==m.CANONICAL,'both complete immutable control subjects')
 a,_=m.basis('resource_audit_domain.py');part,_=m.basis('fe_partition.py');g=part.load_guard(HERE/'basis/bounded_guard.py')
 actual=a.functions(actual_raw);canonical=a.functions(canonical_raw)
 source_inputs={str(p):m.snapshot(p) for p in m.source_paths()}
 positives=[];negatives=[]
 def positive(name,call):
  result=call();positives.append(dict(name=name,complete_result=result));return result
 caller=positive('actual complete scalar scan provenance',lambda:m.scalar_live_call_domain(a,actual,canonical,g))
 positive('whole original validator and both error-word partitions',lambda:m.live_original_validator(a,actual,canonical,g,part,caller))
 for name in ('ranknmmad3128_basic','ranknf64suffix_basic'):
  positive('complete abstract exclusion '+name,lambda name=name:m.basic_original_dtype_exclusion(a,actual,g,name))
 positive('complete added scalar continuations',lambda:m.new_scalar_continuations(a,actual,canonical,g,part))
 positive('actual scalar family dispatch',lambda:m.actual_scalar_dispatch(a,actual,g,part))
 positive('explicit historical scalar dispatch inverse',lambda:m.retained_scalar_dispatch(a,actual,g,part))
 def reject(label,fn,target,before,after,call,contains):
  m.need(type(before) is bytes and type(after) is bytes and before!=after and actual[fn].count(before)==1,'one explicit control edit: '+label)
  changed=actual[fn].replace(before,after,1)
  m.need(changed.count(after)==1 and changed.replace(after,before,1)==actual[fn],'whole control inverse: '+label)
  subjects=dict(actual,**{fn:changed})
  try:call(subjects)
  except ValueError as error:
   m.need(contains in str(error),'intended control rejection: '+label+' / '+str(error))
   negatives.append(dict(name=label,proof_target=target,source_function=fn,
    before=m.pin(actual[fn]),after=m.pin(changed),complete_before=actual[fn].decode(),complete_after=changed.decode(),
    replacement_before=before.decode(),replacement_after=after.decode(),whole_inverse_exact=True,
    expected_error_fragment=contains,actual_exception=str(error),complete_traceback=traceback.format_exc(),
    rejection_reached=True,normal_admission_census_bypassed_for_direct_helper_control=True))
  else:raise ValueError('control unexpectedly admitted: '+label)
 scan=lambda bodies:m.scalar_live_call_domain(a,bodies,canonical,g)
 fn='halfclone2806_global_dtype_audit'
 for label,before,after,error in [
  ('zero initial scan index',b'v49:u64 = const() {"value":1}',b'v49:u64 = const() {"value":0}','scan guard and counter block'),
  ('two-step scan increment',b'v366:u64 = const() {"value":1}',b'v366:u64 = const() {"value":2}','scan guard and counter block'),
  ('inclusive descriptor bound',b'compare.lt(v52,v54)',b'compare.le(v52,v54)','scan guard and counter block'),
  ('inverted live-row condition',b'compare.ne(v75,v76)',b'compare.eq(v75,v76)','scan guard and counter block'),
  ('wrong selector index argument',b'branch v94 b17(v78,v92,v80,v81)',b'branch v94 b17(v78,v92,v81,v80)','scan guard and counter block'),
  ('extra selector predecessor',b'jump b43(v159,v312,v161)',b'jump b17(v159,v312,v161,v162)','backedges and new selector entries'),
  ('changed backedge state argument',b'jump b43(v159,v312,v161)',b'jump b43(v161,v312,v159)','every taken backedge'),
 ]:reject(label,fn,'complete scan caller relation',before,after,scan,error)
 reject('changed original error branch','rankn_previous_valid','whole original validator',
  b'compare.ne(v3,v2)',b'compare.eq(v3,v2)',lambda bodies:m.live_original_validator(a,bodies,canonical,g,part,caller),'entire original validator body')
 for fn in ('ranknmmad3128_basic','ranknf64suffix_basic'):
  basic=lambda bodies,fn=fn:m.basic_original_dtype_exclusion(a,bodies,g,fn)
  for label,before,after,error in [
   ('wrong dtype word',b'v6:u64 = const() {"value":576}',b'v6:u64 = const() {"value":568}','dtype word passed unchanged'),
   ('metadata false result becomes one',b'v269:u64 = const() {"value":0}',b'v269:u64 = const() {"value":1}','normal metadata execution returns zero'),
   ('rejected geometry returns one',b'v271:u64 = const() {"value":0}',b'v271:u64 = const() {"value":1}','rejected geometry path returns zero'),
   ('reversed geometry condition',b'compare.eq(v1,v2)',b'compare.ne(v1,v2)','entire entry admits every geometry result'),
   ('different metadata argument binding',b'block metadata(metadata_s:mutbuf,metadata_node:u64)',b'block metadata(metadata_node:u64,metadata_s:mutbuf)','same metadata arguments'),
   ('unadmitted abstract bitwise operation',b'v13:u64 = bit.or(v9,v12)',b'v13:u64 = bit.xor(v9,v12)','unadmitted actual metadata instruction'),
  ]:reject(fn+' / '+label,fn,'complete abstract basic exclusion',before,after,basic,error)
  for dtype in (1,2,3):
   reject(fn+' / admit excluded dtype '+str(dtype),'ranknmmad3128_dtype','actual complete dtype predicate',
    b'v1:u64 = const() {"value":0}',('v1:u64 = const() {"value":'+str(dtype)+'}').encode(),
    basic,'entire actual dtype predicate excludes original dtype')
  geometry={'ranknmmad3128_basic':'ranknmmad3128_geometry','ranknf64suffix_basic':'ranknf64suffix_geometry'}[fn]
  before=a.block(actual[geometry],'start').splitlines(True)[0]
  reject(fn+' / added geometry state write',geometry,'entire readonly closure',before,
   before+b'  _ = buffer.store(start_s,start_node,start_node)\n',basic,'entire basic predicate closure is read-only')
 fn='halfclone2806_global_dtype_audit'
 reject('changed retained counter continuation',fn,'whole new scalar inverse',b'v366:u64 = const() {"value":1}',
  b'v366:u64 = const() {"value":3}',lambda bodies:m.new_scalar_continuations(a,bodies,canonical,g,part),
  'complete original function inverse')
 fn='scalar_previous_dtype_audit'
 reject('changed actual scalar dispatch target',fn,'actual family dispatch',
  b'{"function":"halfclone2806_global_dtype_audit"}',b'{"function":"ua2019_scalar_previous_dtype_audit"}',
  lambda bodies:m.actual_scalar_dispatch(a,bodies,g,part),'one actual scalar target')
 reject('changed historical scalar inverse target',fn,'whole historical dispatch inverse',
  b'{"function":"halfclone2806_global_dtype_audit"}',b'{"function":"ua2019_scalar_previous_dtype_audit"}',
  lambda bodies:m.retained_scalar_dispatch(a,bodies,g,part),'one actual additional global target')
 reject('changed actual function census body','ranknmmad3128_dtype','normal whole admission census',
  b'v1:u64 = const() {"value":0}',b'v1:u64 = const() {"value":1}',
  lambda bodies:m.prove(bodies,canonical,template),'whole actual population and every body')
 negatives[-1]['normal_admission_census_bypassed_for_direct_helper_control']=False
 for label,which,subjects in [
  ('missing actual function','actual',dict(actual)),
  ('missing canonical function','canonical',dict(canonical)),
 ]:
  removed=next(iter(subjects));del subjects[removed]
  try:m.prove(subjects if which=='actual' else actual,subjects if which=='canonical' else canonical,template)
  except ValueError as error:
   m.need('whole '+which+' population and every body' in str(error),'complete population rejection')
   negatives.append(dict(name=label,removed_function=removed,actual_exception=str(error),complete_traceback=traceback.format_exc(),
    rejection_reached=True,normal_admission_census_bypassed_for_direct_helper_control=False))
  else:raise ValueError('missing function admitted')
 try:m.prove(actual,canonical,template+b'\n')
 except ValueError as error:
  m.need('whole original audit template' in str(error),'entire original template rejection')
  negatives.append(dict(name='changed complete audit template',actual_exception=str(error),complete_traceback=traceback.format_exc(),
   rejection_reached=True,normal_admission_census_bypassed_for_direct_helper_control=False))
 else:raise ValueError('modified template admitted')
 after={str(p):m.snapshot(p) for p in m.source_paths()}
 m.need(source_inputs==after,'all complete producer dependencies unchanged through controls')
 return dict(schema='heptatorch.final3485.resource-audit-source-controls.v1',
  status='PASS_FINITE_RESOURCE_AUDIT_SOURCE_CONTROLS',positive_count=len(positives),negative_count=len(negatives),
  complete_positives=positives,complete_negative_controls=negatives,
  whole_inputs_before=source_inputs,whole_inputs_after=after,all_inputs_unchanged=True,
  whole_original_audit_cli_separate=True,finite_controls_are_not_universal_domain_proofs=True,
  native_executed=False,numerical_qualification_transferred=False,original_owner_and_seven_recipes_still_required=True)
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in ('actual','canonical','template','output'):p.add_argument('--'+n,type=Path,required=True)
 args=p.parse_args();m=load()
 m.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12),'isolated original CPython3.12 controls')
 paths=[args.actual,args.canonical,args.template,Path(__file__).resolve(),*m.source_paths()]
 before={str(p):m.snapshot(p) for p in paths}
 result=run(args.actual.read_bytes(),args.canonical.read_bytes(),args.template.read_bytes())
 after={str(p):m.snapshot(p) for p in paths};m.need(before==after,'all entire control CLI inputs unchanged')
 result.update(complete_cli_inputs_before=before,complete_cli_inputs_after=after)
 report=m.write_report(args.output,result)
 print(json.dumps(dict(status=result['status'],positive_count=result['positive_count'],negative_count=result['negative_count'],report=report),sort_keys=True))
if __name__=='__main__':main()

