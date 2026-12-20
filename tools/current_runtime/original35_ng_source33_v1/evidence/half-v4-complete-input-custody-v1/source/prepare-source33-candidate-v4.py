"""Restore a complete explicit canonical800 source-proof root, without observations."""
from pathlib import Path
import argparse,ast,hashlib,json,os,shutil,stat,sys,traceback,types
HERE=Path(__file__).resolve().parent
BASIS='f99c8fe04280d2a1306e6184c6b2daf1d945f94e7ef8dd9d96156b166f9bd0c1'
GATE='ad430545b89d808213e15044922c89a03cf790a57d1f7dd07cac84d7962e69a0'
PREFIX='tools/current_runtime/successor_admission/ng_original35_source_v1/half-canonical800-source-proof'
OLD="""    historical = current_admission.historical_module(
        relative, 'original_physical_half_addsub_FE_source_inverse', inputs.bind)
"""
NEW="""    proof_root = ROOT / 'tools/current_runtime/successor_admission/ng_original35_source_v1/half-canonical800-source-proof'
    closure = json.loads(inputs.bind(proof_root / 'source-closure.json'))
    require(closure['canonical_source_sha256'] == sha(canonical),
            'explicit complete canonical800 source-proof closure')
    for name, record in closure['files'].items():
        raw = inputs.bind(proof_root / name, record['sha256'])
        require(len(raw) == record['bytes'], 'entire historical source-proof dependency')
    require(inputs.bind(proof_root / 'tools/current_runtime/source/runtime.hepta') == canonical,
            'historical proof source equals the full current inverse')
    for name in module.PATHS:
        require(inputs.bind(proof_root / name) == inputs.bind(original_root / name),
                'every original observer copied exactly into the source-proof closure')
    proof_path = proof_root / relative
    historical_raw = inputs.bind(proof_path)
    require(historical_raw == inputs.bind(original_path),
            'unchanged complete historical proof helper at its true new path')
    historical_spec = importlib.util.spec_from_file_location(
        'complete_canonical800_half_addsub_FE_source_inverse', proof_path)
    historical = importlib.util.module_from_spec(historical_spec)
    exec(compile(historical_raw, str(proof_path), 'exec', dont_inherit=True, optimize=0), historical.__dict__)
"""
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('previous','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 raw=(HERE/'basis_f64_preparer.py').read_bytes();assert hashlib.sha256(raw).hexdigest()==BASIS
 P=types.ModuleType('NG_source_derivation_basis');P.__file__=str(HERE/'basis_f64_preparer.py');exec(compile(raw,P.__file__,'exec',dont_inherit=True,optimize=0),P.__dict__)
 report=dict(status='FAIL_HALF_HISTORICAL_SOURCE_PREPARATION',native_executed=False,Torch_executed=False,full33_qualified=False)
 try:
  previous=a.previous/'candidate';prior=json.loads(P.read(a.previous/'source-gate-v2/report.json',GATE));assert len(prior['stages'])==33 and len(prior['failures'])==5
  candidate=a.output/'candidate';shutil.copytree(previous,candidate,ignore=shutil.ignore_patterns('__pycache__'))
  here=candidate/'tools/current_runtime/successor_admission';cfg=json.loads(P.read(here/'run-config.json'));original=json.loads(P.read(here/'original-inputs.json'));deriv=json.loads(P.read(here/'derivations.json',cfg['derivations_sha256']));registered={**original['original_files'],**cfg['additional_original_inputs']}
  frozen=Path(cfg['original_repository']);proof=candidate/PREFIX;proof.mkdir(parents=True);files={}
  def copy(relative,source,digest=None):
   b=P.read(source,digest);target=proof/relative
   if target.exists():assert target.read_bytes()==b;return
   P.write(target,b,stat.S_IMODE(source.stat().st_mode));files[relative]=dict(P.pin(b),mode=stat.S_IMODE(source.stat().st_mode),source=str(source))
  for relative,digest in sorted(registered.items()):copy(relative,frozen/relative,digest)
  relative='tools/current_runtime/source/runtime.hepta';copy(relative,frozen/relative)
  copy('tools/current_runtime/source/manifest.json',HERE/'canonical800-manifest.json','a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85')
  # The original206 snapshot omitted non-observer source dependencies. Fill only
  # missing proof-source files from the frozen candidate, never its native outputs.
  base=previous/'tools/current_runtime'
  for path in sorted(base.rglob('*')):
   if not path.is_file():continue
   rel=path.relative_to(base)
   if rel.parts[0]in('source','successor_admission')or'__pycache__'in rel.parts:continue
   if path.suffix not in('.py','.json','.hepta','.txt'):continue
   relative=path.relative_to(previous).as_posix()
   if not(proof/relative).exists():copy(relative,path)
  closure=dict(schema='heptatorch.NG.half-canonical800.source-proof-closure.v1',canonical_source_sha256=P.sha(P.read(proof/'tools/current_runtime/source/runtime.hepta')),original206_verified=True,files=files,native_output_or_reference_data_included=False,qualification_transferred=False)
  P.write(proof/'source-closure.json',closure)
  relative='tests/qualify_current_runtime.py';before=P.read(previous/relative);text=before.decode();fn=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='half_addsub_observer_binding');body=ast.get_source_segment(text,fn);assert body.count(OLD)==1
  after_body=body.replace(OLD,NEW).replace("explicit_historical_source_path=str(original_root / 'tools/current_runtime/source/runtime.hepta')","explicit_historical_source_path=str(proof_root / 'tools/current_runtime/source/runtime.hepta')")
  after,inverse=P.derive(before,[P.edit('explicit complete canonical800 source-proof closure; all original comparisons retained',body,after_body)])
  P.write(a.output/'before'/relative,before);P.write(candidate/relative,after,replace=True)
  row=deriv['files'][relative];assert row['derived_sha256']==P.sha(before);row['stages'].append(inverse);row['derived_sha256']=P.sha(after)
  P.write(here/'derivations.json',P.enc(deriv),replace=True);cfg['derivations_sha256']=P.sha(P.enc(deriv));cfg['helper_inputs'][PREFIX+'/source-closure.json']=P.sha(P.read(proof/'source-closure.json'));P.write(here/'run-config.json',P.enc(cfg),replace=True)
  P.write(a.output/'source-change.json',dict(path=relative,inverse=inverse,source_closure_members=len(files),source_closure_sha256=cfg['helper_inputs'][PREFIX+'/source-closure.json'],native_or_reference_assertions_changed=False))
  assert not(candidate/'build/canonical933-f64-half-reference.json').exists()
  report.update(status='PASS_HALF_HISTORICAL_SOURCE_PREPARATION_ONLY',candidate=str(candidate),source_closure_members=len(files),coordinator=P.pin(after),command_domain_pending=True,original33_not_executed=True)
 except BaseException:report['error']=traceback.format_exc()
 P.write(a.output/'preparation-report.json',dict(report,inputs=P.INPUTS));print(json.dumps(report),flush=True);return report['status'].startswith('FAIL')
if __name__=='__main__':raise SystemExit(main())
