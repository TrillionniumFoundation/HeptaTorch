from pathlib import Path
import ast,hashlib,json,os
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-contract-ad84-v1/joint3837-cold-preparation-v1/package')
OUT=ROOT/'native-package-v3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(before,edits):
 current=before;rows=[]
 for old,new,count in edits:
  a,b=old.encode(),new.encode();assert current.count(a)==count,(old[:160],current.count(a),count);current=current.replace(a,b);rows.append(dict(before=old,after=new,count=count))
 value=current
 for row in reversed(rows):
  a,b=row['before'].encode(),row['after'].encode();assert value.count(b)==row['count'],row['after'][:160];value=value.replace(b,a)
 assert value==before;ast.parse(current)
 return current,dict(schema='heptatorch.joint3837.portable-whole-file-inverse.v1',original=pin(before),derived=pin(current),changes=rows,whole_forward=True,whole_reverse=True)
source={p.name:p.read_bytes()for p in OLD.iterdir()if p.is_file()}
assert len(source)==11 and pin(source['source_evidence.py'])==dict(bytes=17931,sha256='c9ef8fcec0e9d7a5b5847cad20619a2bea792b3d6ec21733a16f2c9709b45bc4')
assert pin(source['guard.py'])==dict(bytes=7357,sha256='bfc0b5e473b70bab7128551b6d57b74ba8ed34380809530548a557e28fbab993')
for name in ['guard.py','source_evidence.py','source_check.py','source-lock.json']:source['basis-current-'+name]=source[name]
binding=(ROOT/'templates/portable_binding.py').read_bytes();source['portable_binding.py']=binding;binding_pin=repr(pin(binding))
before=source['source_evidence.py'];edits=[]
def e(a,b,count=1):edits.append((a,b,count))
e('import argparse,hashlib,importlib.util,json,re,stat,sys\n','import argparse,hashlib,importlib.util,json,re,stat,sys\nHERE=Path(__file__).resolve().parent\n')
e("SOURCE_LOCK=dict(bytes=5904,sha256='12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea')","SOURCE_LOCK=dict(bytes=8275,sha256='d7e1299b7f72bd0608407ad9847ad64d6b7650d6608058982c8f83a9694dfe0a')")
e("PREPARER_LOCK=dict(bytes=718,sha256='f097d79136ed23e0bf60621c72b610c15056ea5cbd7823c8804f1e7ed1844041')","PREPARER_LOCK=dict(bytes=1331,sha256='6dc250cdefce70886cd2e0b5abdc08d6db84dbbce13e3e619b325c2acd49b0dd')")
e("and len(p['inputs'])==654,","and len(p['inputs'])==702,")
e('def validate_preflight(p,outer):','def validate_preflight(p,outer,*,expected_preflight):')
e("outer['inner_report']==PREFLIGHT","outer['inner_report']==expected_preflight")
e('def admit(source_root,source_package,projection_package,preflight,basis,canonical,read=None):','def admit(source_root,source_package,projection_package,preflight,basis,canonical,read=None,*,binding):')
e(" closed(source_package,'stage-lock.json',SOURCE_LOCK,34);closed(projection_package,'source-lock.json',PROJECTION_LOCK,14)"," R(HERE/'portable_binding.py',"+binding_pin+");B=load(HERE/'portable_binding.py','joint3837_portable_exact_physical_bindings');bound=B.validate(binding,R)\n need({n:binding['roots'][n]for n in ('source_root','source_package','projection_package','preflight','basis','canonical')}==dict(source_root=str(source_root),source_package=str(source_package),projection_package=str(projection_package),preflight=str(preflight),basis=str(basis),canonical=str(canonical)),'every explicit physical binding matches the admission arguments')\n SOURCE_PROOF={k:binding['reports']['source_proof'][k]for k in ('bytes','sha256')};PREFLIGHT={k:binding['reports']['preflight'][k]for k in ('bytes','sha256')};SUPERVISED_PREFLIGHT={k:binding['reports']['supervised_preflight'][k]for k in ('bytes','sha256')}\n closed(source_package,'stage-lock.json',SOURCE_LOCK,46);closed(projection_package,'source-lock.json',PROJECTION_LOCK,14)")
e("request_path=source_root.parent/'control/request.json';request_raw=R(request_path,dict(bytes=876,sha256='06fa8d29cd0e95a414f27757690f44ec7a0e9d5dfe0cf441c00f0aced8f549aa'))","request_path=Path(binding['roots']['source_control'])/'request-intent.json';request_raw=R(request_path,binding['reports']['source_phase_request'])")
e("argv[:4]==['/usr/bin/python3','-I','-S','-B']","argv[1:4]==['-I','-S','-B']and argv[0]==bound['source_python']")
e("request['outer_timeout_seconds']==3600","binding['original_outer_timeout_seconds']==3600")
e('validate_preflight(p,outer)','validate_preflight(p,outer,expected_preflight=PREFLIGHT)')
e("prep=preflight.parent.parent.parent;preparer_package=prep.parent/'package';closed(preparer_package,'source-lock.json',PREPARER_LOCK,5)","prep=preflight.parent.parent.parent;preparer_package=Path(binding['roots']['preparer_package']);closed(preparer_package,'source-lock.json',PREPARER_LOCK,8)")
e("complete_source_phase_request=request,whole_component_and_parent_inverses=True","complete_source_phase_request=request,portable_binding=binding,portable_binding_validation=bound,whole_component_and_parent_inverses=True")
e("('source-root','source-package','projection-package','preflight','basis','canonical','output')","('source-root','source-package','projection-package','preflight','basis','canonical','binding','output')")
e('r=admit(a.source_root,a.source_package,a.projection_package,a.preflight,a.basis,a.canonical)','r=admit(a.source_root,a.source_package,a.projection_package,a.preflight,a.basis,a.canonical,binding=json.loads(a.binding.read_bytes()))')
source['source_evidence.py'],d=derive(before,edits);source['source-evidence-portable-inverse.json']=encode(d)
before=source['guard.py'];edits=[]
e('"projection-package","canonical-source"):','"projection-package","canonical-source","source-control","preparer-package","preparer-control"):')
e(' a=parser.parse_args()',' a=parser.parse_args()\n spec=importlib.util.spec_from_file_location("joint3837_portable_native_source_check",HERE/"source_check.py");C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);package=C.validate_package()')
e(' assert pin(source_report.read_bytes())==dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")',' binding_reader=HERE/"portable_binding.py";assert pin(binding_reader.read_bytes())=='+binding_pin+'\n spec=importlib.util.spec_from_file_location("joint3837_portable_bound_inputs",binding_reader);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)\n binding=B.capture(source_root=source_root,source_package=a.source_package,projection_package=projection_root,preflight=preflight,basis=BASE,canonical=canonical,source_control=a.source_control,preparer_package=a.preparer_package,preparer_control=a.preparer_control)\n assert pin(source_report.read_bytes())=={k:binding["reports"]["source_proof"][k]for k in("bytes","sha256")}')
e("{'bytes': 17931, 'sha256': 'c9ef8fcec0e9d7a5b5847cad20619a2bea792b3d6ec21733a16f2c9709b45bc4'}",repr(pin(source['source_evidence.py'])))
e('evidence=E.admit(source_root,a.source_package,projection_root,preflight,BASE,canonical)','evidence=E.admit(source_root,a.source_package,projection_root,preflight,BASE,canonical,binding=binding)')
e(' ledger[str(source_reader)]=pin(source_reader.read_bytes())',' ledger[str(source_reader)]=pin(source_reader.read_bytes())\n ledger.update({str(HERE/name):wanted for name,wanted in package["files"].items()})')
e(' save(out/"source-capacity-admission.json",evidence)',' save(out/"source-capacity-admission.json",evidence)\n save(out/"portable-inputs.json",binding)')
e('process=receipt,outer_timeout_seconds=3600','portable_binding=pin((out/"portable-inputs.json").read_bytes()),native_controller_source_lock=pin((HERE/"source-lock.json").read_bytes()),process=receipt,outer_timeout_seconds=3600')
source['guard.py'],d=derive(before,edits);source['guard-portable-inverse.json']=encode(d)
# Keep the entire original nineteen-case block. Only the report-binding call
# gains its explicit expected pin; the actual corruptions stay unchanged.
before=source['basis-current-source_check.py'];edits=[]
e('def main():',(ROOT/'templates/checker_package_helpers.py').read_text()+'def main():')
e("('source-proof','preflight','supervised-preflight','output')","('source-proof','preflight','supervised-preflight','binding','output')")
text=before.decode();start=text.index(" a=p.parse_args();lock=");stop=text.index(" spec=importlib.util.spec_from_file_location('joint3837_checked_source_evidence'",start)
e(text[start:stop]," a=p.parse_args();package=validate_package()\n")
e(" raw=a.source_proof.read_bytes();need(pin(raw)==E.SOURCE_PROOF,'entire actual source proof');source=json.loads(raw)"," spec=importlib.util.spec_from_file_location('portable_binding_source_check',HERE/'portable_binding.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B);binding=json.loads(a.binding.read_bytes());B.validate_shape(binding)\n source_pin={k:binding['reports']['source_proof'][k]for k in ('bytes','sha256')};preflight_pin={k:binding['reports']['preflight'][k]for k in ('bytes','sha256')};supervised_pin={k:binding['reports']['supervised_preflight'][k]for k in ('bytes','sha256')}\n need(str(a.source_proof.resolve())==binding['reports']['source_proof']['path']and str(a.preflight.resolve())==binding['reports']['preflight']['path']and str(a.supervised_preflight.resolve())==binding['reports']['supervised_preflight']['path'],'three complete actual report arguments')\n raw=a.source_proof.read_bytes();need(pin(raw)==source_pin,'entire actual source proof');source=json.loads(raw)")
e('pin(raw)==E.PREFLIGHT','pin(raw)==preflight_pin')
e('pin(raw)==E.SUPERVISED_PREFLIGHT','pin(raw)==supervised_pin')
e('E.validate_preflight(cap,outer)','E.validate_preflight(cap,outer,expected_preflight=preflight_pin)')
e('E.validate_preflight(y,z)','E.validate_preflight(y,z,expected_preflight=preflight_pin)')
e('source_files=11,complete_controller_inverses=2','source_files=19,complete_controller_inverses=2,portable_complete_inverses=3,whole_original_source_population=package["original_source_files"]')
e('source_proof=E.SOURCE_PROOF,preflight=E.PREFLIGHT','source_proof=source_pin,preflight=preflight_pin,complete_portable_binding=pin(a.binding.read_bytes())')
source['source_check.py'],d=derive(before,edits);source['source-check-portable-inverse.json']=encode(d)
for name,b in source.items():
 if name.endswith('.py'):ast.parse(b)
assert len(source)==19,len(source)
source['source-lock.json']=encode(dict(schema='heptatorch.joint3837.portable-native-source-lock.v1',files=[dict(path=n,**pin(b),mode=420)for n,b in sorted(source.items())if n!='source-lock.json']))
OUT.mkdir(parents=True,exist_ok=False)
for name,b in source.items():
 p=OUT/name;p.write_bytes(b);p.chmod(0o644);assert p.read_bytes()==b
(ROOT/'native-package-v3-prepared.json').write_bytes(encode(dict(status='SOURCE_ONLY_NOT_EXECUTED',files={n:pin(b)for n,b in source.items()},whole_source_evidence_edits=len(json.loads(source['source-evidence-portable-inverse.json'])['changes']),whole_guard_edits=len(json.loads(source['guard-portable-inverse.json'])['changes']),builder_unmodified=source['build.py']==(OLD/'build.py').read_bytes(),old_evidence_preserved=True)))
print(json.dumps(dict(status='PREPARED_SOURCE_ONLY',files=len(source),guard=pin(source['guard.py']),source_evidence=pin(source['source_evidence.py']),binding=pin(binding),source_lock=pin(source['source-lock.json'])),sort_keys=True))
