from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-optimizer-joint3836-workbench-v1/joint3837-consumer-prepared-v1/package/admission')
NATIVE=ROOT/'native-package-v3';OUT=ROOT/'admission-package-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(before,edits):
 value=before;rows=[]
 for old,new,count in edits:
  a,b=old.encode(),new.encode();assert value.count(a)==count,(old[:160],value.count(a),count);value=value.replace(a,b);rows.append(dict(before=old,after=new,count=count))
 after=value
 for row in reversed(rows):
  a,b=row['before'].encode(),row['after'].encode();assert value.count(b)==row['count'],row['after'][:160];value=value.replace(b,a)
 assert value==before;ast.parse(after);return after,dict(schema='heptatorch.joint3837.portable-whole-file-inverse.v1',original=pin(before),derived=pin(after),changes=rows,whole_forward=True,whole_reverse=True)
original={p.relative_to(OLD).as_posix():p.read_bytes()for p in OLD.rglob('*')if p.is_file()};assert len(original)==16
assert pin(original['admission.py'])==dict(bytes=37773,sha256='1d14166225ca91b21ebbe0aa1ed6764631a942559011acce868f8ac2d56dc039')
native={p.name:p.read_bytes()for p in NATIVE.iterdir()if p.is_file()};assert len(native)==19
files={'basis-original/'+n:b for n,b in original.items()}
for name in ('source_evidence.py','portable_binding.py','basis-lock.json','source-evidence-portable-inverse.json'):files[name]=native[name]
before=original['admission.py'];text=before.decode();edits=[]
def e(a,b,count=1):edits.append((a,b,count))
e("SOURCE_EVIDENCE={'bytes': 17931, 'sha256': 'c9ef8fcec0e9d7a5b5847cad20619a2bea792b3d6ec21733a16f2c9709b45bc4'}","SOURCE_EVIDENCE="+repr(pin(native['source_evidence.py'])))
e('LEGACY_BUILD_ROOT=Path("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/build")\nLINKER_DERIVATION=','LINKER_DERIVATION=')
start=text.index('CONTROLLERS=');stop=text.index('\ndef need',start)
e(text[start:stop],'CONTROLLERS='+repr({n:pin(b)for n,b in sorted(native.items())}))
e('source_package=Path(source_package).resolve(strict=True)if source_package is not None else source_root.parent.parent/"package"','source_package=Path(source_package).resolve(strict=True)if source_package is not None else None')
old=' E=module(HERE/"source_evidence.py","joint3837_complete_source_capacity_reader",SOURCE_EVIDENCE)\n phase_request=json.loads(R(source_root.parent/"control/request.json",dict(bytes=876,sha256="06fa8d29cd0e95a414f27757690f44ec7a0e9d5dfe0cf441c00f0aced8f549aa")))'
new=''' package_checker=module(HERE/"source_check.py","joint3837_portable_admission_source_check");package_info=package_checker.validate()
 for name,want in package_info["files"].items():R(HERE/name,want)
 head=json.loads(R(build_root.parent/"report.json"));head_argv=head["process"]["argv"]
 need(len(head_argv)==19 and head_argv[15]=="--projection-package" and head_argv[17]=="--canonical-source","entire portable paired argv")
 controller_root=Path(head_argv[4]).parent
 need(R(controller_root/"source_evidence.py",SOURCE_EVIDENCE)==R(HERE/"source_evidence.py",SOURCE_EVIDENCE),"entire same source/capacity verifier used by actual cold")
 need(R(controller_root/"portable_binding.py")==R(HERE/"portable_binding.py"),"entire same explicit physical binding verifier")
 E=module(controller_root/"source_evidence.py","joint3837_complete_source_capacity_reader",SOURCE_EVIDENCE)
 binding_raw=R(build_root.parent/"portable-inputs.json",head["portable_binding"]);binding=json.loads(binding_raw)
 if source_package is None:source_package=Path(binding["roots"]["source_package"]).resolve(strict=True)
 phase_request=json.loads(R(Path(binding["roots"]["source_control"])/"request-intent.json",binding["reports"]["source_phase_request"]))'''
e(old,new)
e('phase_argv[:4]==["/usr/bin/python3","-I","-S","-B"]','phase_argv[1:4]==["-I","-S","-B"] and Path(phase_argv[0]).is_absolute()')
old=' L=module(HERE/"basis-admission-v4/admission.py","joint3837_unchanged_complete_parent_retained_admission",dict(bytes=38153,sha256="19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c"))\n legacy=L.admit(Path(source_args["--parent-source-root"]),LEGACY_BUILD_ROOT,basis,ordinary_callback,source_package=Path(source_args["--parent-source-package"]))'
new=''' parent_admission_source=source_package/"parent-admission-retain800/admission.py"
 need(R(parent_admission_source,dict(bytes=38153,sha256="19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c"))==R(HERE/"basis-original/basis-admission-v4/admission.py"),"complete original v4 parent reader body at the actual stage path")
 L=module(parent_admission_source,"joint3837_unchanged_complete_parent_retained_admission",dict(bytes=38153,sha256="19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c"))
 legacy=L.admit(Path(source_args["--parent-source-root"]),Path(source_args["--parent-build-root"]),basis,ordinary_callback,source_package=Path(source_args["--parent-source-package"]))'''
e(old,new)
e('preflight_path=actual_projection_root.parent/"actual-preflight/preflight/report.json"','preflight_path=Path(binding["roots"]["preflight"]);need(preflight_path==actual_projection_root.parent/"actual-preflight/preflight/report.json","actual bound preflight layout")')
e('evidence=E.admit(source_root,source_package,actual_projection_root,preflight_path,basis,actual_canonical,ordinary_callback)','evidence=E.admit(source_root,source_package,actual_projection_root,preflight_path,basis,actual_canonical,ordinary_callback,binding=binding)')
e('source_report=json.loads(R(source_root/"source-admission.json",E.SOURCE_PROOF));candidate=R(source_root/"grafted/aggregate.hepta",SOURCE)','source_report=json.loads(R(source_root/"source-admission.json",evidence["source_proof"]));candidate=R(source_root/"grafted/aggregate.hepta",SOURCE)\n legacy_raw=R(source_root/"parent-admission.json",source_report["parent_original_admission"])\n need(json.loads(legacy_raw)==legacy and (json.dumps(legacy,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()==legacy_raw,"entire original parent admission independently regenerated without physical identity normalization")')
e('"complete11 current cold sources"','"complete19 portable cold sources"')
old=' for name in("build","guard"):\n  whole_inverse(R(controller_root/("basis-retain800-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/(name+"-inverse.json"))))'
new=''' for name in("build","guard"):
  actual_name="basis-current-guard.py"if name=="guard"else"build.py"
  whole_inverse(R(controller_root/("basis-retain800-"+name+".py")),R(controller_root/actual_name),json.loads(R(controller_root/(name+"-inverse.json"))))
 for name,record in(("guard","guard-portable-inverse.json"),("source_evidence","source-evidence-portable-inverse.json"),("source_check","source-check-portable-inverse.json")):
  whole_inverse(R(controller_root/("basis-current-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/record)))
 need(head["native_controller_source_lock"]==CONTROLLERS["source-lock.json"],"actual cold freezes the complete portable controller lock")'''
e(old,new)
e('|{Path(path)for path in evidence["physical_inputs"]}','|{Path(path)for path in evidence["physical_inputs"]}|{controller_root/name for name in CONTROLLERS}')
e('preflight_raw=R(preflight_path,E.PREFLIGHT)','preflight_raw=R(preflight_path,evidence["preflight"])')
e('R(preflight_path.parent.parent/"report.json",E.SUPERVISED_PREFLIGHT)','R(preflight_path.parent.parent/"report.json",evidence["supervised_preflight"])')
e('E.validate_preflight(preflight,supervised_preflight)','E.validate_preflight(preflight,supervised_preflight,expected_preflight=evidence["preflight"])')
e('schema="heptatorch.joint3837-retain800.complete-read-only-native-admission.v1"','schema="heptatorch.joint3837-retain800.complete-read-only-portable-native-admission.v1"')
e('complete_source_capacity_evidence_pin=pin(evidence_raw),new_native_executed=False','complete_source_capacity_evidence_pin=pin(evidence_raw),portable_input_binding=pin(binding_raw),complete_portable_source_package=package_info,original_parent_admission_raw=pin(legacy_raw),new_native_executed=False')
files['admission.py'],d=derive(before,edits);files['admission-portable-inverse.json']=encode(d)
files['run_admission.py']=original['run_admission.py']
files['source_check.py']=(ROOT/'templates/admission_source_check.py').read_bytes()
assert len(files)==24,len(files)
files['source-lock.json']=encode(dict(schema='heptatorch.joint3837.portable-admission-source-lock.v1',files=[dict(path=n,**pin(b),mode=420)for n,b in sorted(files.items())]))
OUT.mkdir(parents=True,exist_ok=False)
for n,b in files.items():
 q=OUT/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(0o644);assert q.read_bytes()==b
 if n.endswith('.py'):ast.parse(b)
print(json.dumps(dict(status='PREPARED_COMPLETE_PORTABLE_ADMISSION_SOURCE_ONLY',files=len(files),admission=pin(files['admission.py']),lock=pin(files['source-lock.json']),whole_admission_edits=len(d['changes'])),sort_keys=True))
