"""Separate source33 successor: exact historical proof roots and reference bytes.

No compiler, native image or Torch process is executed. Original populations,
numeric assertions and source33 stage assertions are unchanged.
"""
from pathlib import Path
import argparse,ast,hashlib,json,os,shutil,stat,sys,time,traceback,types
HERE=Path(__file__).resolve().parent
BASIS='f99c8fe04280d2a1306e6184c6b2daf1d945f94e7ef8dd9d96156b166f9bd0c1'
GATE='a23e93128bbf48d85b9dfbed0ff7d14d7c8494017c34cc61618a9726e5c5ec30'
WHEEL='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
ANCHOR='0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'

HALF_HISTORICAL_SOURCE='''    # This is a historical source proof, never a native observation reader.
    actual_source = current_admission.actual_source(inputs.bind)
    canonical, actual_inverse = current_admission.restore_canonical(actual_source, inputs.bind)
    relative = 'tools/current_runtime/half_addsub_fe_observer_transition.py'
    original_path = current_admission.original_path(relative, inputs.bind)
    original_root = original_path.parents[2]
    original_source = inputs.bind(original_root / 'tools/current_runtime/source/runtime.hepta')
    require(canonical == original_source,
            'whole actual source inverse equals the true physical canonical800 source')
    historical_reader = current_admission.historical_bind(inputs.bind)
    original_observers = {}
    for name in module.PATHS:
        restored = historical_reader(ROOT / name)
        physical = inputs.bind(original_root / name)
        require(restored == physical, 'every original Half observer byte at its true source path')
        original_observers[name] = sha(physical)
    historical = current_admission.historical_module(
        relative, 'original_physical_half_addsub_FE_source_inverse', inputs.bind)
    require(inputs.bind(path) == inputs.bind(original_path),
            'the entire original Half FE source-proof implementation is unchanged')
    parents, proof = historical.restore_observers(inputs.bind)
    proof = dict(proof, actual_current_source_inverse=actual_inverse,
                 current_source_sha256=sha(actual_source),
                 explicit_historical_source_path=str(original_root / 'tools/current_runtime/source/runtime.hepta'),
                 original_observer_source_sha256=original_observers,
                 historical_native_qualification_transferred=False)
'''

def stage_reference(P,reference,candidate,output):
 reference=reference.resolve(strict=True)
 anchor_raw=P.read(candidate/'compatibility/pytorch-official-wheel-members.json',ANCHOR)
 assert anchor_raw==P.read(reference/'compatibility/pytorch-official-wheel-members.json',ANCHOR)
 anchor=json.loads(anchor_raw);record=anchor['captured_core_members']['original-wheel-RECORD']
 members={n:r for n,r in anchor['members'].items()if r['kind']=='file'and n!=record};assert len(members)==12567
 required=209530490+sum(r['bytes']for r in members.values());assert shutil.disk_usage(candidate).free>required+64*1024**2
 rows=[]
 def transfer(relative,expected_bytes,expected_sha,mode):
  source=reference/relative;target=candidate/relative
  assert source.resolve(strict=True)==source and not source.is_symlink()and stat.S_ISREG(source.stat().st_mode)
  before=source.stat();assert before.st_size==expected_bytes and stat.S_IMODE(before.st_mode)==mode
  target.parent.mkdir(parents=True,exist_ok=True);digest=hashlib.sha256();total=0
  with source.open('rb')as incoming,target.open('xb')as outgoing:
   while True:
    block=incoming.read(1024*1024)
    if not block:break
    digest.update(block);total+=len(block);outgoing.write(block)
   outgoing.flush();os.fsync(outgoing.fileno())
  assert(total,digest.hexdigest())==(expected_bytes,expected_sha)
  after=source.stat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
  assert fields(before)==fields(after)
  target.chmod(mode);h=hashlib.sha256();size=0
  with target.open('rb')as stream:
   for block in iter(lambda:stream.read(1024*1024),b''):h.update(block);size+=len(block)
  assert(size,h.hexdigest())==(expected_bytes,expected_sha)and target.stat().st_nlink==1
  assert target.resolve(strict=True)==target and stat.S_IMODE(target.stat().st_mode)==mode
  rows.append(dict(path=relative,source=str(source),bytes=expected_bytes,sha256=expected_sha,mode=mode,source_inode=after.st_ino,source_device=after.st_dev,source_nlink=after.st_nlink,source_metadata_unchanged=True,whole_copy_readback=True))
 transfer('build/pytorch-reference-wheel.whl',209530490,WHEEL,stat.S_IMODE((reference/'build/pytorch-reference-wheel.whl').stat().st_mode))
 for name,row in sorted(members.items()):
  assert not Path(name).is_absolute()and'..'not in Path(name).parts
  transfer('build/pytorch-reference-installed/'+name,row['bytes'],row['sha256'],row['mode']&~0o022)
 report=dict(schema='heptatorch.NG.complete-reference-materials.v1',status='PASS_COMPLETE_PHYSICAL_COPY',source=str(reference),candidate=str(candidate),wheel_sha256=WHEEL,anchor_sha256=ANCHOR,installed_members=12567,installed_bytes=required-209530490,files=rows,source_entities_unmodified=True,all_destination_entities_single_link=True,Torch_executed=False,native_executed=False)
 raw=P.write(output/'complete-reference-materials.json',report)
 return dict(status=report['status'],installed_members=12567,installed_bytes=report['installed_bytes'],report_sha256=P.sha(raw),wheel_sha256=WHEEL)

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('previous','original-candidate','output','payload'):p.add_argument('--'+n,type=Path,required=True)
 args=p.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 raw=(HERE/'basis_f64_preparer.py').read_bytes();assert hashlib.sha256(raw).hexdigest()==BASIS
 P=types.ModuleType('NG_exact_derivation_basis');P.__file__=str(HERE/'basis_f64_preparer.py');exec(compile(raw,P.__file__,'exec',dont_inherit=True,optimize=0),P.__dict__)
 report=dict(schema='heptatorch.NG.source33.candidate-preparation.v2',status='FAIL_PREPARATION',native_executed=False,Torch_executed=False,full33_qualified=False)
 started=time.monotonic()
 try:
  prior=args.previous.resolve(strict=True);gate=json.loads(P.read(prior/'source-gate-v1/report.json',GATE))
  assert len(gate['stages'])==33 and len(gate['failures'])==11 and gate['status']=='FAIL_SOURCE_PREFLIGHT'
  previous=prior/'candidate';candidate=args.output/'candidate';shutil.copytree(previous,candidate,ignore=shutil.ignore_patterns('__pycache__'))
  here=candidate/'tools/current_runtime/successor_admission';cfg=json.loads(P.read(here/'run-config.json'));deriv=json.loads(P.read(here/'derivations.json',cfg['derivations_sha256']));original=json.loads(P.read(here/'original-inputs.json'));registered={**original['original_files'],**cfg['additional_original_inputs']};assert len(registered)==206
  changes=[]
  def change(relative,edits):
   path=candidate/relative;before=path.read_bytes();assert before==P.read(previous/relative);after,inverse=P.derive(before,edits);P.write(args.output/'before'/relative,before);P.write(path,after,stat.S_IMODE(path.stat().st_mode),replace=True)
   if relative in registered:
    row=deriv['files'].setdefault(relative,dict(original_sha256=registered[relative],derived_sha256=registered[relative],stages=[]));assert row['derived_sha256']==P.sha(before);row['stages'].append(inverse);row['derived_sha256']=P.sha(after)
   changes.append(dict(path=relative,inverse=inverse))
  relative='tests/qualify_current_runtime.py';text=P.read(previous/relative).decode();functions={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
  cat=functions['cat_source_binding'];newcat=cat.replace('FUNCTIONS == 3632','FUNCTIONS == 3747').replace('functions=3632,','functions=3747,');assert cat!=newcat
  half=functions['half_addsub_observer_binding']
  marker='    parents, proof = module.restore_observers(current_admission.historical_bind(inputs.bind))\n'
  assert half.count(marker)==1
  newhalf=half.replace(marker,HALF_HISTORICAL_SOURCE)
  change(relative,[P.edit('exact current function census; all historical cat inverse assertions retained',cat,newcat),P.edit('explicit physical canonical800 source proof after whole current inverse',half,newhalf)])
  payload=json.loads(P.read(args.payload));assert payload['schema']=='heptatorch.NG.original76-transport.payload.v1'
  helper=payload['helper'];helper_raw=helper['text'].encode();assert P.pin(helper_raw)=={k:helper[k]for k in('bytes','sha256')}
  assert helper['sha256']=='5c6fc1086bf3b89478b78cfae118c622e28a780efa174fed8f43861c659552f7'
  helper_relative='tools/current_runtime/successor_admission/original76_observer_transport_v3.py';P.write(candidate/helper_relative,helper_raw)
  legacy='tests/current_runtime_legacy/run.py';expected=payload['entry'];new_entry,inverse=P.derive(P.read(previous/legacy),payload['edits'])
  assert P.pin(new_entry)=={k:expected[k]for k in('bytes','sha256')} and new_entry==expected['text'].encode()
  assert len(payload['edits'])==2 and expected['sha256']=='c1181a8f4bd3625a9d4c059bce7a34e104b64bdd96984a0d03ba94d2da2293c3'
  change(legacy,payload['edits'])
  cfg['helper_inputs'][helper_relative]=P.sha(helper_raw)
  assert not(candidate/'build/canonical933-f64-half-reference.json').exists()
  P.write(here/'derivations.json',P.enc(deriv),replace=True);cfg['derivations_sha256']=P.sha(P.enc(deriv))
  for relative in list(cfg['helper_inputs']):cfg['helper_inputs'][relative]=P.sha(P.read(candidate/relative))
  P.write(here/'run-config.json',P.enc(cfg),replace=True)
  P.write(args.output/'source-changes.json',dict(changes=changes,original_observers=206,whole_file_inverses=True,original_numeric_assertions_changed=False,original_reference_assertions_changed=False,command_domain_pending=True,original76_transport_numerical_qualification_transferred=False))
  # Copy complete immutable reference bytes, retaining source inodes and metadata.
  reference=stage_reference(P,args.original_candidate,candidate,args.output)
  report.update(status='PASS_SEPARATE_SOURCE33_CANDIDATE_PREPARATION_ONLY',candidate=str(candidate),changes=len(changes),helper_sha256=P.sha(helper_raw),original76_entry_sha256=expected['sha256'],reference=reference,all33_not_yet_executed=True,command_domain_pending=True,elapsed_seconds=time.monotonic()-started)
 except BaseException:report['error']=traceback.format_exc()
 P.write(args.output/'preparation-report.json',dict(report,inputs=P.INPUTS));print(json.dumps(report),flush=True);return report['status'].startswith('FAIL')

if __name__=='__main__':raise SystemExit(main())

