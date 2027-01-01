#!/usr/bin/env python3
"""Complete113 successor: keep held-release/alpha; scope the missing planner to scalar67."""
import argparse,hashlib,json,re,sys,time,traceback,types,zlib
from pathlib import Path
sys.dont_write_bytecode=True
COMMON=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py')
COMMON_PIN=(14309,'26b9f4c49f00a62dff4ed5c97720b824877f49d3204ee0713583af73d4499929')
PARENT_PROFILE=dict(bytes=32219,sha256='2517fdd137905bc37a66b6bc522003f71f481828845159c7826a6c1c5f9b107a')
PARENT_ENTRY=dict(bytes=11421,sha256='778459125a6cdb7a11131b3bd00352fe446ffe5d7257dd0ae86e6641c9c01d0b')
PARENT_RUNTIME=dict(bytes=16092814,sha256='03f1578b9e1eb74de88805f7a587cf584b0f45e2e74ab37a835bd152e4a7dd4d')
RUNTIME='source82/tools/current_runtime/source/runtime.hepta';UNIT='source82/tools/current_runtime/source/units/scan3920v1_26.hepta';MANIFEST='source82/tools/current_runtime/source/manifest.json';NAME='current4627-adam-lowp-rankn-scoped-planner-v1'
OLD_PLAN='owned_adam_plan_group';NEW_PLAN='adam_rankn_lowp_plan_group_v1';CALLER='adam_scalar67_step_loop'
def load_common():
 raw=COMMON.read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==COMMON_PIN
 m=types.ModuleType('frozen_complete113_helpers');m.__file__=str(COMMON);exec(compile(raw,str(COMMON),'exec'),m.__dict__);return m,raw
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('package','entry','output'):ap.add_argument('--'+n,required=True)
 a=ap.parse_args();C,common=load_common();C.cap();start=time.monotonic();cpu=time.process_time();out=Path(a.output).absolute();report=dict(schema='heptatorch.adam-lowp-rankn.scoped-planner.complete113.v1',status='FAIL',native_or_VM_or_Torch_executed=False)
 try:
  parent=Path(a.package).resolve(strict=True);ep=Path(a.entry).resolve(strict=True);C.need(not out.exists()and parent not in out.parents and out not in parent.parents,'fresh independent complete113 output');out.mkdir(parents=True)
  eb=C.safe_read(ep,PARENT_ENTRY);E=C.module(eb,'fixed_composed_parent_entry',ep);C.need(E.EXPECTED_PROFILE==PARENT_PROFILE,'parent entry binds exact composed profile')
  ctx=E.load(parent);old=ctx['data'];B=ctx['builder'];C.same(old['PROFILE.json'],PARENT_PROFILE,'whole composed profile');C.same(old[RUNTIME],PARENT_RUNTIME,'whole composed runtime');C.write(out/'PARENT_SOURCE_REPORT.json',C.dump(E.check(ctx)))
  before=B.parse_source(old[RUNTIME]);defs=before['definitions'];C.need(len(defs)==4626 and NEW_PLAN not in defs,'original4626 and fresh private name')
  op=defs[OLD_PLAN];oc=defs[CALLER]
  edits_plan=[(b'fn '+OLD_PLAN.encode()+b'(',b'fn '+NEW_PLAN.encode()+b'('),(b'"function":"private_tensor"',b'"function":"adam_rankn_lowp_private_tensor_v1"')]
  np=op
  for x,y in edits_plan:C.need(np.count(x)==1,'one exact new planner edit');np=np.replace(x,y)
  ecall=(b'"function":"owned_adam_plan_group"',b'"function":"adam_rankn_lowp_plan_group_v1"');C.need(oc.count(ecall[0])==1,'one exact scalar67 planner call');nc=oc.replace(*ecall)
  restored=np
  for x,y in reversed(edits_plan):C.need(restored.count(y)==1,'one exact planner inverse');restored=restored.replace(y,x)
  C.need(restored==op and nc.replace(ecall[1],ecall[0])==oc,'whole two-body inverse')
  calls_old=sorted(n for n,b in defs.items()if ecall[0]in b);C.need(calls_old==sorted(['adam_scalar64_previous_owned_adam_step','adam_scalar65_step_loop','adam_scalar66_step_loop',CALLER]),'complete exact direct planner callers')
  runtime=old[RUNTIME].replace(oc,nc)+np;C.need(old[RUNTIME].count(oc)==1 and runtime[:-len(np)].replace(nc,oc)==old[RUNTIME],'complete runtime inverse')
  parsed=B.parse_source(runtime);nd=parsed['definitions'];C.need(set(nd)==set(defs)|{NEW_PLAN},'exact one added definition')
  for n,b in defs.items():C.need(nd[n]==(nc if n==CALLER else b),'every original body retained except scalar67 caller');C.need(B.signature(B.HEADER.match(b))==B.signature(B.HEADER.match(nd[n])),'all original ABI headers identical')
  pu=B.parse_source(old[UNIT],unit=True);C.need(pu['definitions'][CALLER]==oc and pu['definitions'][OLD_PLAN]==op,'complete original planner/provider unit')
  oldexport=b'exports('+b','.join(n.encode()for n in pu['exports'])+b')\n';newexport=oldexport[:-2]+b','+NEW_PLAN.encode()+b')\n'
  C.need(old[UNIT].count(oldexport)==1,'original exact export table');newunit=old[UNIT].replace(oc,nc).replace(oldexport,newexport)+np
  C.need(newunit[:-len(np)].replace(nc,oc).replace(newexport,oldexport)==old[UNIT],'entire unit26 forward inverse')
  punit=B.parse_source(newunit,unit=True);C.need(punit['imports']==pu['imports'],'no new external imports');C.need(len(punit['signatures'])<=256 and punit['blocks']<=2560 and punit['instructions']<=8192,'original unit bounds')
  data=dict(old);data[RUNTIME]=runtime;data[UNIT]=newunit
  manifest=E.parse(old[MANIFEST]);manifest['name']=NAME;manifest.pop('expected_native_sha256',None);manifest['runtime']={'path':'runtime.hepta','sha256':C.pin(runtime)['sha256'],**{k:parsed[k]for k in('functions','blocks','instructions')}}
  for row in manifest['units']:
   if row['path'].split('/')[-1]=='scan3920v1_26.hepta':row['sha256']=C.pin(newunit)['sha256']
   row.pop('expected_object_sha256',None)
  data[MANIFEST]=C.dump(manifest);profile=E.parse(old['PROFILE.json']);previous_derivation=profile['source_derivation'];profile['name']=NAME;profile['expected_native_sha256']=None;profile['source_counts']={**{k:parsed[k]for k in('functions','blocks','instructions')},'units_planned':64}
  for name in profile['files']:profile['files'][name]=C.pin(data[name])
  profile['source_derivation']=dict(parent_profile=PARENT_PROFILE,parent_runtime=PARENT_RUNTIME,parent_entry=PARENT_ENTRY,parent_source_derivation=previous_derivation,changed_functions=[CALLER],new_functions=[NEW_PLAN],original_plan_unchanged=True,scalar64_65_66_callers_unchanged=True,only_scalar67_reachable_new_plan=True,global_private_tensor_unchanged=True,old_plan_clone_only_private_predicate_changed=True,held_release_alpha_and_relocation_retained=True,original14_limits_unchanged=True,native_execution=False,full_SOURCE_admission=False,whole_Owner_qualification=False,numerical_qualified=False)
  data['PROFILE.json']=C.dump(profile);expected=C.pin(data['PROFILE.json']);newentry=re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = '+json.dumps(expected,separators=(',',':')).encode()+b'\n',eb,count=1,flags=re.M)
  neutral=lambda b:re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = PIN\n',b,count=1,flags=re.M)
  C.need(neutral(newentry)==neutral(eb),'only profile-pin entry edit');package=out/'package'
  for n,b in data.items():C.write(package/n,b)
  C.write(out/'ENTRY.py',newentry);NE=C.module(newentry,'new_scoped_planner_entry',out/'ENTRY.py');ctxn=NE.load(package);check=NE.check(ctxn);E.recheck(ctx);NE.recheck(ctxn)
  C.need(profile['original14_limits']==ctx['profile']['original14_limits']==B.LIMITS,'original14 limits unchanged');C.need(len(data)==len(old)==113,'complete113 unchanged population')
  changed=sorted(n for n in data if data[n]!=old[n]);C.need(changed==sorted(['PROFILE.json',RUNTIME,UNIT,MANIFEST]),'only four expected whole members changed')
  census=[]
  for row in manifest['units']:
   path='source82/tools/current_runtime/source/units/'+row['path'].split('/')[-1];p=B.parse_source(data[path],unit=True);census.append(dict(path=path,content=C.pin(data[path]),definitions=len(p['definitions']),declarations=len(p['signatures']),blocks=p['blocks'],instructions=p['instructions']))
  for u in ('scan3920v1_04.hepta','scan3920v1_18.hepta'):C.need(next(x['declarations']for x in census if x['path'].endswith('/'+u))==256,'original held relocation unit declarations exactly256')
  bodyrels=[dict(source=OLD_PLAN,target=NEW_PLAN,before=op.decode(),after=np.decode(),edits=[dict(before=x.decode(),after=y.decode(),occurrences=1)for x,y in edits_plan]),dict(source=CALLER,target=CALLER,before=oc.decode(),after=nc.decode(),edits=[dict(before=ecall[0].decode(),after=ecall[1].decode(),occurrences=1)])]
  proof=dict(schema='heptatorch.adam-lowp-rankn.scoped-planner.complete-inverse.v1',body_relations=bodyrels,complete_body_inverses=True,all4626_original_ABI_unchanged=True,unchanged_original_bodies=4625,direct_original_callers=calls_old,direct_new_callers=[n for n,b in nd.items()if ecall[1]in b],all_other63_units_byte_identical=True,all113_before=[dict(path=n,**C.pin(b))for n,b in sorted(old.items())],all113_after=[dict(path=n,**C.pin(b))for n,b in sorted(data.items())],whole_changed_members=[dict(path=n,before=old[n].decode(),after=data[n].decode(),before_pin=C.pin(old[n]),after_pin=C.pin(data[n]))for n in changed if n!=RUNTIME],runtime_before=C.pin(old[RUNTIME]),runtime_after=C.pin(runtime),whole_runtime_inverse_equal=True,ENTRY_before=eb.decode(),ENTRY_after=newentry.decode(),common_helpers=C.pin(common),complete64_census=census,source_check=check)
  raw=C.dump(proof);packed=zlib.compress(raw,6);C.write(out/'COMPLETE_SOURCE_RELATION.json.zlib',packed);C.need(zlib.decompress(packed)==raw,'complete relation inverse');C.write(out/'COMPLETE_BODY_RELATIONS.json',C.dump(bodyrels));C.write(out/'ALL64_CENSUS.json',C.dump(census));C.write(out/'SOURCE_REPORT.json',C.dump(check))
  elapsed=time.monotonic()-start;used=time.process_time()-cpu;C.need(elapsed<=90 and used<=60,'original complete source limits')
  report.update(status='PASS_COMPLETE113_SCOPED_PLANNER_SOURCE_ONLY',runtime=C.pin(runtime),profile=expected,entry=C.pin(newentry),functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],units=64,complete113_files=113,changed_members=changed,changed_functions=[CALLER],new_functions=[NEW_PLAN],whole_inverse_equal=True,all_fixed_inputs_unchanged=True,all_original14_limits=profile['original14_limits'],relation=dict(encoded=C.pin(packed),decoded=C.pin(raw)),actual_CPU_seconds=used,actual_wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=2147483648),application_qualification=False,Owner_qualification=False,hard_cgroup_qualification=False)
  C.write(out/'REPORT.json',C.dump(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
 except BaseException as e:
  report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),actual_CPU_seconds=time.process_time()-cpu,actual_wall_seconds=time.monotonic()-start)
  if out.is_dir()and not(out/'REPORT.json').exists():C.write(out/'REPORT.json',C.dump(report))
  print(json.dumps(report,sort_keys=True),file=sys.stderr,flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
