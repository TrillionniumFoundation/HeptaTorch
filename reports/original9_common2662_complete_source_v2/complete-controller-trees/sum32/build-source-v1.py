#!/usr/bin/env python3
"""Whole-source common2662 successor for all original Sum32 cases and both-Owner replay."""
import ast,hashlib,importlib.util,json,re,stat
from pathlib import Path
spec=importlib.util.spec_from_file_location('original9_counted_editor','/home/agent/heptatorch-port-six-original-groups-r3.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
OLD=Path('/home/agent/heptatorch-nine-frozen343f-source-v1/repository/tests/triangle_integrated_original_sum32_v1')
OUT=Path('/home/agent/heptatorch-original9-sum32-common2662-v1')
PACKAGE=OUT/'source/tests/original9_sum32_unified2662_v1'
REMOTE=Path('/data/heptatorch-26f138-original9-unified2662-sum32-v1')
HERE_REMOTE=REMOTE/'source/tests/original9_sum32_unified2662_v1'
BASIS=Path('/data/heptatorch-26f138-original9-common2662-basis-v2/repository')
COMMON=BASIS/'tests/triangle_integrated_original35_v1'
LOCAL_COMMON=Path('/home/agent/heptatorch-nine-original-basis79-v1/tests/triangle_integrated_original35_v1')
OBS=json.loads(Path('/home/agent/heptatorch-original9-external-source-mode-observation-v1.json').read_bytes())
MEASURED={x['path']:x['actual'] for x in OBS['files']}
IMAGE=prior.IMAGE/'image.py'
GUARD=prior.SHARED/'source_guard.py'
CHECKER=prior.SHARED/'check_build.py'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def record(p):return dict(**pin(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def bootstrap(alias):
 return f'''import importlib.util
_guard_path=Path({str(GUARD)!r})
_guard_spec=importlib.util.spec_from_file_location('sum32_complete_current_source_guard',_guard_path)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
_image_path=Path({str(IMAGE)!r})
_image_spec=importlib.util.spec_from_file_location('sum32_actual_common2662_complete_image',_image_path)
{alias}=importlib.util.module_from_spec(_image_spec);sys.modules[_image_spec.name]={alias};_image_spec.loader.exec_module({alias})
'''
def main():
 OUT.mkdir(exist_ok=False)
 for p in sorted(OLD.iterdir()):
  if p.is_file():save(PACKAGE/'predecessor-integrated2322'/p.name,p.read_bytes(),record(p)['mode'])
 derived={}
 for name in ('source.py','worker.py','read.py','suite.py'):
  original=(OLD/name).read_bytes();edit=prior.Edit(original)
  if '2322' in edit.text:
   hashes=re.findall(r'[0-9a-f]{64}',edit.text);edit.replace('2322','2662','explicit same actual common2662 image identity and original Owner profile count')
   assert hashes==re.findall(r'[0-9a-f]{64}',edit.text)
  if name=='source.py':
   old='COMMON = HERE.parent / "triangle_integrated_original35_v1"\nsys.path.insert(0, str(COMMON))\nimport admission\n'
   new='COMMON = Path('+repr(str(COMMON))+')\n'+bootstrap('image')+'admission = image.base\n'
   edit.replace(old,new,'bind the whole unchanged current image6 and all exact original common producers before source preparation',1)
   edit.replace('admission.IMAGE','image.IMAGE','explicit current image in the unchanged original fixture/final functions')
   before='''    legacy = admission.module(admission.read(legacy_path, COMMON_PINS["legacy76.py"]),
                              legacy_path, "original_sum32_complete_legacy_build_helper")
    helper, profile = legacy.setup(config_path)
'''
   after='''    legacy_raw = admission.read(legacy_path, COMMON_PINS["legacy76.py"])
    legacy_body, legacy_inverse = admission.edited(legacy_raw, [
        (b"sys.path.insert(0, str(Path(__file__).resolve().parent))\\nimport admission\\n",
         b"admission = EXACT_CURRENT_COMMON_ADMISSION\\n", 1,
         "select the unchanged full20 common2662 Profile before defining the complete original legacy helper")],
         allowed_functions=set())
    legacy = admission.module(legacy_body, legacy_path, "original_sum32_complete_legacy_build_helper",
                              dict(EXACT_CURRENT_COMMON_ADMISSION=image.install(config_path)))
    helper, profile = legacy.setup(config_path)
    profile.retain("sum32-complete-legacy-admission.py", legacy_body)
    profile.retain("sum32-complete-legacy-admission-inverse.json", (json.dumps(legacy_inverse,sort_keys=True,indent=2)+"\\n").encode())
'''
   edit.replace(before,after,'retain the full original legacy76 module with only its top-level admission import explicitly rebound',1)
   edit.replace('image_identity_bound_by_complete_default_chain=True','image_identity_bound_by_complete20_current_chain=True','no historical default2322 promotion is claimed',1)
  elif name in ('worker.py','read.py'):
   old='COMMON = HERE.parent / "triangle_integrated_original35_v1"\nsys.path.insert(0, str(COMMON))\nimport ci_admission\n'
   edit.replace(old,bootstrap('ci_admission'),'actual common2662 image install before any original worker or pure reader import',1)
   if name=='read.py':edit.replace('import argparse\n',prior.early_audit()+'import argparse\n','earliest strict no-process and no-Torch pure replay audit',1)
  else:
   edit.replace('sys.path.insert(0, str(source.COMMON))\nimport ci_admission\n','ci_admission = source.image\n','same explicit actual full20 image reader as source and pure',1)
   for token,target in [('SOURCE_READER',PACKAGE/'source.py'),('WORKER',PACKAGE/'worker.py'),('READER',PACKAGE/'read.py')]:
    line=next(x for x in edit.text.splitlines(keepends=True) if x.startswith(token+' = '))
    edit.replace(line,token+' = '+repr(pin(target.read_bytes())['sha256'])+'\n','whole current '+token+' source identity',1)
   old='''        for name in ("source.py", "worker.py", "read.py", "suite.py"):
            path = HERE / name
            raw = inputs.bind(path, pins.get(name))
            producers[str(path)] = admission.identity(raw)
            (output / "producers" / name).write_bytes(raw)
'''
   new='''        for name in source.SOURCE_GUARD.verify(HERE)["files"]:
            path = HERE / name
            raw = inputs.bind(path, pins.get(name))
            producers[str(path)] = admission.identity(raw)
            target = output / "producers" / name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        for dependency in source.SOURCE_GUARD.dependencies(HERE):
            path=Path(dependency);raw=inputs.bind(path)
            producers[str(path)]=admission.identity(raw)
'''
   edit.replace(old,new,'bind every complete current and frozen predecessor source and all shared physical dependencies',1)
   edit.replace('rechecker = repository / "tools/current_runtime/triangle_integrated_v1/recheck.py"','rechecker = Path('+repr(str(CHECKER))+')','fixed unchanged actual zero-process complete20 reader',1)
   edit.replace('"--native-sha256", admission.IMAGE, "--output"','"--source-sha256", source.image.SOURCE, "--native-sha256", source.image.IMAGE, "--output"','same complete current source and ELF in before/after reader commands',2)
   edit.replace('ci_admission.validate_default(','ci_admission.validate(','current full20 exact paired build validator',2)
   edit.replace('schema="heptatorch.integrated2662.original35-admission-config.v1",\n            ci_admission=ci_admission.KIND,','schema=ci_admission.CONFIG_SCHEMA,\n            image_admission=ci_admission.KIND,','explicit actual common2662 config schema and full reader kind',1)
   edit.replace('source_sha256=admission.SOURCE, native_sha256=admission.IMAGE,','source_sha256=source.image.SOURCE, native_sha256=source.image.IMAGE,','record actual qualified source and ELF',1)
   for line in list(dict.fromkeys(edit.text.splitlines(keepends=True))):
    if re.search(r'\],\s*(300|3600)\)',line):
     newer=re.sub(r'(\],\s*)(300|3600)(\))',lambda m:m[1]+('2400' if m[2]=='300' else '10800')+m[3],line)
     edit.replace(line,newer,'outer full20 and full native/pure process budgets; every original case budget unchanged')
   edit.replace('default_parent_admission=contract','current_complete20_admission=contract','explicit current qualification does not promote historical default parent',1)
  current,rows=edit.done();save(PACKAGE/name,current)
  before_defs={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  after_defs={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(current).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  derived[name]=dict(original_path='predecessor-integrated2322/'+name,edits=rows,
      changed_complete_definitions=sorted(n for n in before_defs if before_defs[n]!=after_defs[n]),
      additional_definitions=sorted(set(after_defs)-set(before_defs)),whole_original_inverse_exact=True)
  if name=='read.py':assert set(after_defs)-set(before_defs)=={'_original9_earliest_pure_audit'}
 external={p:row for p,row in MEASURED.items() if '/unified_sqrt_l9_original_groups_image_v1/' in p or '/original9_unified2662_common_v1/' in p}
 assert len(external)==9
 for name in ('admission.py','ci_admission.py','legacy76.py'):external[str(COMMON/name)]=record(LOCAL_COMMON/name)
 save(PACKAGE/'README.md',b'''# Original Sum32 on actual common2662

All original32 cases,626 actual reference events, complete SumCase functions,
original final qualifier, original source/reference admission, and both whole
Owner endpoints per native frame are retained. The complete original eight-file
package is preserved. source-inverse.json declares every whole-file transition.
Only explicit current image/source identity, full20 build admission, full source
custody, the original legacy helper's admission import, outer process budgets,
and the earliest zero-process pure audit change. The native worker's original
case-level budgets, numerical comparisons and Owner predicates are unchanged.
The fixed existing actual Torch reference is reused without a fresh Torch claim.
Source preparation is not native qualification; the full project remains HOLD.
''')
 files={p.relative_to(PACKAGE).as_posix():record(p) for p in sorted(PACKAGE.rglob('*')) if p.is_file()}
 proof=dict(schema='heptatorch.original9.common2662.full-wrapper-inverse.v1',group='sum32',cases=32,reference_events=626,
  source_sha256=prior.SOURCE,native_sha256=prior.ELF,actual_functions=2662,actual_units=51,files=files,derivations=derived,external_inputs=external,
  native_executed=False,Torch_executed=False,historical_image_PASS_transferred=False,original_comparison_predicates_modified=False,
  original_owner_predicates_modified=False,original_case_budgets_modified=False,full_project_status='HOLD')
 save(PACKAGE/'source-inverse.json',encoded(proof))
 print(json.dumps(dict(files=len(files)+1,source=record(PACKAGE/'source.py'),worker=record(PACKAGE/'worker.py'),reader=record(PACKAGE/'read.py'),suite=record(PACKAGE/'suite.py'),inverse=record(PACKAGE/'source-inverse.json')),sort_keys=True))
if __name__=='__main__':main()
