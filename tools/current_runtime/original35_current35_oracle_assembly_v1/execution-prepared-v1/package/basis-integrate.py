"""Copy the complete prior candidate and bind one explicit original control successor."""
import argparse,hashlib,json,shutil,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v2/candidate')
CANDIDATE=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
PRIOR=Path('/tmp/HeptaTorch-original35-retain800-ai395-remaining33-header-source-v3/actual-v1')
FAILED=Path('/tmp/HeptaTorch-original35-retain800-ai395-original-F64-execution-v1/actual-v1')
REL='tools/current_runtime/successor_admission'
NS='tests/f64_grad_factory_control'
HALF_LOCATOR='build/canonical933-f64-half-reference.json'
RUNTIME='9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a'
SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def identity(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')}
def facts(p):
 before=identity(p);need(stat.S_ISREG(before['st_mode'])and not p.is_symlink()and before['st_nlink']==1,'whole independent regular file')
 h=hashlib.sha256();count=0
 with p.open('rb')as f:
  while b:=f.read(1<<20):h.update(b);count+=len(b)
 need(identity(p)==before and count==before['st_size'],'stable entire physical input')
 return dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(before['st_mode']))
def catalog(root):
 ps=sorted(root.rglob('*'));need(not any(p.is_symlink()for p in ps),'no mutable source links')
 return{p.relative_to(root).as_posix():facts(p)for p in ps if p.is_file()}
def module(path,b,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(b,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def inverse(after,recipe):
 need(sha(after)==recipe['derived_sha256'],'entire declared inverse output');current=after
 for e in reversed(recipe['replacements']):
  a,b=e['after'].encode(),e['before'].encode();need(current.count(a)==e['count'],'unique declared inverse anchors');current=current.replace(a,b,e['count'])
 need(sha(current)==recipe['original_sha256'],'entire original inverse input');return current
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unchanged exact isolated CPython3.12.16')
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False);package=HERE/'constructor-control'
 lockraw=(package/'source-lock.json').read_bytes();lock=json.loads(lockraw)
 need(sha(lockraw)=='ed6e18ed1362fd9552f4d969fd60814ff0cbe7b2cacc612ffa1c80ccfb4dcbab','complete frozen constructor source v2')
 need({p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}==set(lock['files'])|{'source-lock.json'},'whole30 source population')
 owned={}
 for rel,want in lock['files'].items():need(facts(package/rel)==want,'every whole constructor helper byte and mode');owned[rel]=(package/rel).read_bytes()
 owned['source-lock.json']=lockraw
 priorlock=json.loads(owned['basis-v1-source-lock.json'])
 for rel,want in priorlock['files'].items():
  key='basis-v1-native.py'if rel=='native.py'else rel;need(facts(package/key)==want,'all27 prior prepared source originals retained')
 need(inverse(owned['native.py'],json.loads(owned['native-v2-inverse.json']))==owned['basis-v1-native.py'],'complete one-line actual tuple API binding inverse')
 for name,basis in [('reference','basis-reference'),('reader','basis-reader'),('run','basis-reference-run'),('derived-native','basis-native'),('derived-run','basis-run')]:
  need(inverse(owned[name+'.py'],json.loads(owned[name+'-inverse.json']))==owned[basis+'.py'],'complete previous producer or observer body preserved: '+name)
 terminal_raw=(PRIOR/'report.json').read_bytes();need(pin(terminal_raw)==dict(bytes=3698,sha256='5234ff53dccb315bb8b74663ba8ce152091f235aa4f47d80f76a95af375334f3'),'complete preceding actual33 terminal')
 terminal=json.loads(terminal_raw);need(terminal['status']=='PASS_ALL_ORIGINAL33_SOURCE_GATES_ONLY'and terminal['original_stage_count']==33 and terminal['failures']==[]and terminal['all_candidate_files_unchanged']is True,'prior complete33 passed on its own unchanged candidate')
 original33raw=(PRIOR/'original33/report.json').read_bytes();need(pin(original33raw)==terminal['original33_report'],'whole previous33 report')
 priorraw=(PRIOR/'integrated/report.json').read_bytes();need(pin(priorraw)==dict(bytes=13774505,sha256='2d856d1e00e367a21324adcd05579ea473dfe79c856623e2e078fc0726bf2084'),'complete previous18807 source/reference catalog')
 prior=json.loads(priorraw);registered_prior=prior['derived_files'];need(len(registered_prior)==18807,'unchanged prior full source population')
 failedraw=(FAILED/'native/report.json').read_bytes();need(pin(failedraw)==dict(bytes=5552485,sha256='192766e921645ed3f7a8523564c3a93596ded655e408d5d331d870f7b7544d3f'),'whole original1124/1175 actual failure retained')
 failed=json.loads(failedraw);need(failed['status']=='FAIL'and failed['cases']==1124 and failed['native_sessions']==1175 and failed['failures']==['packet-controls']and failed['frames']==55570 and failed['checks']==392232,'only the original reported packet control failed')
 allbasis=catalog(BASIS);need(set(allbasis)==set(registered_prior)|{HALF_LOCATOR},'only the separately produced original98e1 reference locator was added after source qualification')
 for rel,want in registered_prior.items():need(allbasis[rel]==want,'every preceding registered source and reference file unchanged')
 locatorraw=(BASIS/HALF_LOCATOR).read_bytes();need(allbasis[HALF_LOCATOR]==failed['inputs'][str(BASIS/HALF_LOCATOR)],'whole dynamic reference locator bound by the original failed execution')
 locator=json.loads(locatorraw);need(locator['reference_directory']==str(FAILED/'strict-two-controls/reference')and locator['cases']==2,'original two-control reference remains associated with its own execution')
 put(out/'basis-failed-execution-locator.json',locatorraw)
 need(not CANDIDATE.parent.exists(),'fresh physical successor candidate');CANDIDATE.parent.mkdir()
 for rel,want in registered_prior.items():
  source=BASIS/rel;target=CANDIDATE/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
  x,y=identity(source),identity(target);need((x['st_dev'],x['st_ino'])!=(y['st_dev'],y['st_ino']),'no mutable predecessor inode aliases')
 before=catalog(CANDIDATE);need(before==registered_prior and not(CANDIDATE/HALF_LOCATOR).exists(),'all18807 source files copied; prior dynamic locator preserved separately, no stale reference authority reused')
 previous_copy_raw=(PRIOR/'integrated/copied-original-reference-snapshots.json').read_bytes();need(pin(previous_copy_raw)==prior['new_reference_copy_proof'],'whole preceding12567 physical snapshot record')
 previous_copy=json.loads(previous_copy_raw);need(len(previous_copy['files'])==12567,'complete original immutable snapshot denominator')
 copied={}
 for rel,row in previous_copy['files'].items():
  old=BASIS/'build/pytorch-reference-installed'/rel;new=CANDIDATE/'build/pytorch-reference-installed'/rel
  need(identity(old)==row['candidate']['physical'],'preceding snapshot unchanged in every physical field')
  expected={k:row['candidate'][k]for k in('bytes','sha256','mode')};need(before[str(new.relative_to(CANDIDATE))]==expected,'complete copied original wheel or support bytes')
  x,y=identity(new),identity(old);need(x['st_nlink']==y['st_nlink']==1 and (x['st_dev'],x['st_ino'])!=(y['st_dev'],y['st_ino']),'new independently owned immutable snapshot')
  copied[rel]=dict(source=row['source'],previous_candidate=row['candidate'],candidate=dict(**expected,physical=x))
 put(out/'copied-original-reference-snapshots.json',enc(dict(schema='heptatorch.original35.independent-reference-candidate-copy.v1',installed_members=12567,installed_bytes_per_copy=751277549,files=copied,every_link_count_one=True,every_predecessor_candidate_inode_distinct=True,previous_copy=pin(previous_copy_raw),Torch_executed=False,native_executed=False)))
 cfgraw=(CANDIDATE/REL/'run-config.json').read_bytes();derivraw=(CANDIDATE/REL/'derivations.json').read_bytes()
 need(pin(cfgraw)==prior['configuration']and pin(derivraw)==prior['derivations']and sha((CANDIDATE/REL/'runtime.py').read_bytes())==RUNTIME,'whole preceding config and52 inverse ledger')
 cfg=json.loads(cfgraw);deriv=json.loads(derivraw);oldcfg=json.loads(cfgraw);oldderiv=json.loads(derivraw)
 inventory=json.loads((CANDIDATE/REL/'original-inputs.json').read_bytes());registered={**inventory['original_files'],**cfg['additional_original_inputs']}
 need(len(registered)==206 and len(deriv['files'])==52,'all original source denominators unchanged')
 changes={}
 for stem,relative in [('native','tests/f64_view/native.py'),('run','tests/f64_view/run.py')]:
  previous=(CANDIDATE/relative).read_bytes();recipe=json.loads(owned['derived-'+stem+'-inverse.json']);new=owned['derived-'+stem+'.py']
  need(previous==owned['basis-'+stem+'.py']and inverse(new,recipe)==previous,'entire previous F64 observer and every unmodified assertion')
  row=deriv['files'][relative];need(row['derived_sha256']==sha(previous),'whole previous ledger entry');row['stages'].append(recipe);row['derived_sha256']=sha(new);changes[relative]=recipe
  put(out/('basis-f64-'+stem+'.py'),previous);(CANDIDATE/relative).write_bytes(new)
 requested={NS+'/'+n:b for n,b in owned.items()}
 for rel,b in requested.items():put(CANDIDATE/rel,b);cfg['helper_inputs'][rel]=sha(b)
 newderiv=enc(deriv);(CANDIDATE/REL/'derivations.json').write_bytes(newderiv);cfg['derivations_sha256']=sha(newderiv);newcfg=enc(cfg);(CANDIDATE/REL/'run-config.json').write_bytes(newcfg)
 recovered=json.loads(newderiv)
 for relative,recipe in changes.items():need(recovered['files'][relative]['stages'].pop()==recipe,'whole appended observer stage');recovered['files'][relative]['derived_sha256']=recipe['original_sha256']
 need(recovered==oldderiv,'complete preceding52 source inverse ledger restored')
 recovered=json.loads(newcfg);recovered['derivations_sha256']=oldcfg['derivations_sha256']
 for rel in requested:del recovered['helper_inputs'][rel]
 need(recovered==oldcfg,'entire previous config restored without replacing native or source pins')
 put(out/'basis-current-config.json',cfgraw);put(out/'basis-current-derivations.json',derivraw)
 commonpath=HERE/'basis-common3700-profile.py';common=module(commonpath,commonpath.read_bytes(),'constructor_original_inputs');inputs=common.Inputs()
 rp=CANDIDATE/REL/'runtime.py';runtime=module(rp,inputs.bind(rp,RUNTIME),'constructor_unchanged_runtime');runtime.configuration(inputs.bind);proofs={}
 for rel,expected in registered.items():
  current=inputs.bind(CANDIDATE/rel)
  if rel in deriv['files']:
   recovered,proof=runtime.restore_observer(rel,current,inputs.bind);need(sha(recovered)==expected and proof['whole_file_inverse_exact']is True,'every complete original observer inverse')
  else:
   need(inputs.bind(runtime.original_path(rel,inputs.bind),expected)==current,'all unchanged original source bytes');proof=dict(original_sha256=expected,derived_sha256=expected,whole_file_inverse_exact=True,stages=0)
  proofs[rel]=proof
 sys.path.insert(0,str(CANDIDATE/'tests'))
 helperpath=CANDIDATE/NS/'native.py';helper=module(helperpath,inputs.bind(helperpath),'constructor_actual_source_admission');constructorproof=helper.admit(inputs)
 halfpath=CANDIDATE/'tests/f64_half_controls/successor_native.py';half=module(halfpath,inputs.bind(halfpath),'constructor_prior_Half_source_admission');halfproof=half.admit(inputs)
 inputs.recheck();actual=catalog(CANDIDATE);changed=set(changes)|{REL+'/derivations.json',REL+'/run-config.json'}
 need(set(actual)==set(before)|set(requested),'complete explicit new namespace and all prior files retained')
 for rel,want in before.items():
  if rel not in changed:need(actual[rel]==want,'all original case data, numeric expected and other observer bytes unchanged')
 need(catalog(BASIS)==allbasis and(FAILED/'native/report.json').read_bytes()==failedraw and(PRIOR/'report.json').read_bytes()==terminal_raw and(PRIOR/'original33/report.json').read_bytes()==original33raw and(PRIOR/'integrated/report.json').read_bytes()==priorraw,'all previous actual successes and complete failed execution remain unchanged')
 for rel,row in copied.items():need(identity(CANDIDATE/'build/pytorch-reference-installed'/rel)==row['candidate']['physical'],'all12567 copied original snapshot identities stable')
 report=dict(schema='heptatorch.original35.f64-grad-factory-complete-integration.v1',status='PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY',candidate=str(CANDIDATE),basis_candidate=str(BASIS),basis_files=registered_prior,basis_physical_files=allbasis,root_basis_files=prior['root_basis_files'],before_files=before,derived_files=actual,all206_original_files_verified=True,actual_original_runtime_inverses_executed=52,unchanged_original_files=154,whole_original_source_inverses=proofs,explicit_changed_observers=sorted(changes),all_original_case_expected_and_other_assertion_bytes_unchanged=True,prior_complete_integration=pin(priorraw),prior_complete33=pin(original33raw),prior_complete_F64_failure=pin(failedraw),prior_dynamic_reference_locator_preserved_separately=pin(locatorraw),new_reference_copy_proof=pin((out/'copied-original-reference-snapshots.json').read_bytes()),frozen_domain_lock=pin(lockraw),prior_configuration=pin(cfgraw),configuration=pin(newcfg),prior_derivations=pin(derivraw),derivations=pin(newderiv),source_sha256=SOURCE,native_sha256=IMAGE,constructor_source_admission=constructorproof,unchanged_prior_Half_source_admission=halfproof,Torch_executed=False,native_executed=False,numerical_qualification=False)
 raw=enc(report);put(out/'report.json',raw);print(json.dumps(dict(status=report['status'],report=pin(raw),files=len(actual),original_sources=206,immutable_reference_members=12567)),flush=True)
if __name__=='__main__':main()
