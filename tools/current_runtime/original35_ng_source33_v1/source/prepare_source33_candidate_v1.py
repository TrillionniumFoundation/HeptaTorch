"""Derive a separate original33 diagnostic candidate from frozen F64 v3.

No native, Torch, compiler or final35 qualification is performed here.
Command-domain prerequisites remain open until independently discharged.
"""
from pathlib import Path
import argparse,ast,hashlib,json,shutil,stat,sys,traceback,types
HERE=Path(__file__).resolve().parent
BASIS='f99c8fe04280d2a1306e6184c6b2daf1d945f94e7ef8dd9d96156b166f9bd0c1'
V3_GATE='ac89a55990a922b37c3b4e5530ac73b12f8290a0ce42b4021b30ff6694e98166'
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('v3','output','payload','original-candidate'):parser.add_argument('--'+n,type=Path,required=True)
 args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 raw=(HERE/'basis_f64_preparer.py').read_bytes();assert hashlib.sha256(raw).hexdigest()==BASIS
 P=types.ModuleType('NG_whole_source_inverse_basis');P.__file__=str(HERE/'basis_f64_preparer.py');exec(compile(raw,P.__file__,'exec',dont_inherit=True,optimize=0),P.__dict__)
 report=dict(status='FAIL_SOURCE33_PREPARATION',native_executed=False,Torch_executed=False,full33_qualified=False)
 try:
  prior=args.v3.resolve(strict=True);gate=json.loads(P.read(prior/'source-gate.json',V3_GATE));assert gate['status']=='PASS_COMPLETE_NG_F64_SOURCE_ADMISSION_ONLY'and gate['source33_complete']is False
  previous=prior/'candidate';candidate=args.output/'candidate';shutil.copytree(previous,candidate,ignore=shutil.ignore_patterns('__pycache__'))
  here=candidate/'tools/current_runtime/successor_admission';oldhere=previous/'tools/current_runtime/successor_admission';cfg=json.loads(P.read(oldhere/'run-config.json'));deriv=json.loads(P.read(oldhere/'derivations.json',cfg['derivations_sha256']));original=json.loads(P.read(oldhere/'original-inputs.json'));registered={**original['original_files'],**cfg['additional_original_inputs']};assert len(registered)==206
  changes=[]
  def change(relative,edits):
   path=candidate/relative;before=path.read_bytes();assert before==P.read(previous/relative);after,inverse=P.derive(before,edits);P.write(args.output/'before'/relative,before);P.write(path,after,stat.S_IMODE(path.stat().st_mode),replace=True)
   if relative in registered:
    row=deriv['files'].setdefault(relative,dict(original_sha256=registered[relative],derived_sha256=registered[relative],stages=[]));assert row['derived_sha256']==P.sha(before);row['stages'].append(inverse);row['derived_sha256']=P.sha(after)
   changes.append(dict(path=relative,inverse=inverse))
  payload=json.loads(P.read(args.payload));assert payload['schema']=='heptatorch.NG.source33-FE-payload.v1'
  prefix='tools/current_runtime/successor_admission/ng_original35_source_v1'
  for relative,row in payload['files'].items():
   b=row['text'].encode();assert P.pin(b)=={k:row[k]for k in('bytes','sha256')};assert not Path(relative).is_absolute()and'..'not in Path(relative).parts
   P.write(candidate/prefix/relative,b)
  profile=json.loads(P.read(here/'actual-profile.json',cfg['actual_profile_sha256']));source=P.read(Path(profile['build_directory'])/'runtime.hepta',P.NEW_SOURCE);old=P.read(candidate/prefix/'basis/previous-runtime.hepta',P.OLD_SOURCE);A,O=P.definitions(source),P.definitions(old);assert(len(A),len(O))==(3747,3632)
  equality={}
  for relative in ('constructor-domain-pins.json','state_header_domain_v1/body-pins.json'):
   values=json.loads(P.read(here/relative));names=set()
   def collect(v):
    if isinstance(v,dict):
     for k,x in v.items():
      if k in A:names.add(k)
      collect(x)
    elif isinstance(v,list):
     for x in v:collect(x)
   collect(values);assert len(names)==(50 if relative.startswith('constructor')else 6);assert all(A[n]==O[n]for n in names);equality[relative]={n:P.pin(A[n])for n in sorted(names)}
  for relative in ('tests/current_runtime_generator_binding.py','tools/current_runtime/successor_admission/remaining33_domains_v1/generator.py','tools/current_runtime/successor_admission/remaining33_domains_v1/viewinfo_binding.py','tools/current_runtime/successor_admission/state_header_domain_v1/api.py'):
   before=P.read(previous/relative).decode();after=before.replace(P.OLD_SOURCE,P.NEW_SOURCE).replace(P.OLD_IMAGE,P.NEW_IMAGE).replace('3632','3747');assert before!=after
   change(relative,[P.edit('exact current profile identity; original predicates retained',before,after)])
  relative='tools/current_runtime/successor_admission/preflight_original.py'
  change(relative,[P.edit('exact actual function census',"proof['actual_functions'] == 3632","proof['actual_functions'] == 3747")])
  complete=P.read(candidate/prefix/'fe_complete_ng.py');complete_pin=P.sha(complete)
  for relative in ('tools/current_runtime/successor_admission/fe_routes.py','tools/current_runtime/retained800_owner_source_domains_v1/fe_routes.py'):
   text=P.read(previous/relative).decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='prove_bodies');before=ast.get_source_segment(text,node)
   after='''def prove_bodies(source, canonical, support, contract, tombstone, names, *, bind=None):
    path = HERE.parent / 'successor_admission/ng_original35_source_v1/fe_complete_ng.py'
    raw = bind(path) if bind is not None else path.read_bytes()
    need(len(raw) == COMPLETE_BYTES and sha(raw) == 'COMPLETE_SHA',
         'the entire current composed FE99 proof')
    module = types.ModuleType('NG_current_complete_FE99_domains')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module.prove_bodies(source, canonical, support, contract, tombstone, names,
                              repository=HERE.parents[2], bind=bind)'''.replace('COMPLETE_BYTES',str(len(complete))).replace('COMPLETE_SHA',complete_pin)
   change(relative,[P.edit('explicit current FE composition; all original owner obligations retained',before,after)])
  old_half="    original['f64_half_controls_reference'] = module(ROOT / 'tools/current_runtime/successor_admission/ng_original35_source_v1/reference_readers.py', 'NG_original_Half_reference_scope', inputs.bind).read_original('half', ROOT, inputs)"
  change('tests/f64_view/run.py',[P.edit('fresh same-candidate original Half reader',old_half,"    original['f64_half_controls_reference'] = half_reader.read_locator(ROOT, inputs)")])
  locator=candidate/'build/canonical933-f64-half-reference.json'
  if locator.exists():
   P.write(args.output/'excluded-prior-Half-locator.json',P.read(locator));locator.unlink()
  intent='continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json';intent_raw=P.read(args.original_candidate/intent,'2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8');assert len(intent_raw)==328866
  if (candidate/intent).exists():assert P.read(candidate/intent)==intent_raw
  else:P.write(candidate/intent,intent_raw)
  P.write(args.output/'owner-current-body-equality.json',dict(status='PASS_ALL50_CONSTRUCTOR_AND6_HEADER_WHOLE_BODIES_EQUAL',source=P.pin(source),previous=P.pin(old),bodies=equality,native_executed=False))
  P.write(here/'derivations.json',P.enc(deriv),replace=True);cfg['derivations_sha256']=P.sha(P.enc(deriv))
  for relative in list(cfg['helper_inputs']):cfg['helper_inputs'][relative]=P.sha(P.read(candidate/relative))
  for path in sorted((candidate/prefix).rglob('*')):
   if path.is_file():cfg['helper_inputs'][path.relative_to(candidate).as_posix()]=P.sha(P.read(path))
  cfg['helper_inputs'][intent]=P.sha(intent_raw)
  P.write(here/'run-config.json',P.enc(cfg),replace=True)
  P.write(args.output/'source-changes.json',dict(changes=changes,original_observers=206,full_file_inverses=True,original_numeric_assertions_changed=False,command_domain_pending=True,Half_locator_absent=not locator.exists()))
  report.update(status='PASS_SOURCE33_DIAGNOSTIC_CANDIDATE_PREPARATION_ONLY',candidate=str(candidate),changes=len(changes),profile_sha256=P.sha(P.read(here/'actual-profile.json')),source_sha256=P.NEW_SOURCE,preflight=str(here/'preflight_original.py'),command_domain_pending=True,all33_not_yet_executed=True)
 except BaseException:report['error']=traceback.format_exc()
 P.write(args.output/'preparation-report.json',dict(report,inputs=P.INPUTS));print(json.dumps(report),flush=True);return report['status'].startswith('FAIL')
if __name__=='__main__':raise SystemExit(main())
