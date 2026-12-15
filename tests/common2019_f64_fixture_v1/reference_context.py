"""Read every shared reference at its actual producer root without changing ROOT."""
from contextlib import contextmanager
import importlib,importlib.abc,importlib.machinery,importlib.util
from pathlib import Path
import sys
COHORT=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1/repository")
ARITHMETIC=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v4/repository")
VIEW=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
COMMON=("typed_relu","half_neg","wide_neg","half_mul","half_addsub","half_div","numeric_predicates","half_logical")
SUPPORT=("tests/pytorch_oracle.py","tests/pinned_reference_custody.py","tests/current_runtime_half_div_controls.py","tests/current_runtime_typed_relu_controls.py")
SPECS={
 "wide":(COHORT,COMMON,SUPPORT,"wide_neg.run"),
 "arithmetic":(ARITHMETIC,("public_f64_arithmetic","numeric_predicates","half_logical"),SUPPORT[:2],"public_f64_arithmetic.run"),
 "view":(VIEW,("f64_view","numeric_predicates","half_logical"),SUPPORT[:2],"f64_view.evidence")}
ALL_PACKAGES=("public_f64_arithmetic","f64_view")+COMMON
ALL_EXACT=tuple(Path(p).stem for p in SUPPORT)
def need(ok,message):
 if not ok:raise ValueError(message)
def rows(inputs):return inputs.records if hasattr(inputs,"records")else inputs.rows
def same_contents(inputs,a,b):
 x,y=rows(inputs)[str(a)],rows(inputs)[str(b)];keys={"bytes","sha256","mode"}
 need(set(x)in(keys,keys|{"identity"})and set(y)==set(x),"original complete input schema")
 need(all(x[k]==y[k]for k in("bytes","sha256")),"whole identical source content and extent")
 # Independent immutable source copies have separate recorded permissions.
 # Admit only these two actually observed original support-copy mode pairs.
 pairs={str(ARITHMETIC/"tests/pytorch_oracle.py"):(0o600,0o644),
        str(VIEW/"tests/pinned_reference_custody.py"):(0o644,0o600)}
 expected=pairs.get(str(a),(x["mode"],x["mode"]))
 need((x["mode"],y["mode"])==expected,"each original source mode remains exact in its own namespace")
 return True
def selected(name,packages,exact):
 return name in exact or any(name==p or name.startswith(p+".")for p in packages)
class Loader(importlib.machinery.SourceFileLoader):
 def get_code(self,fullname):
  path=self.get_filename(fullname)
  return self.source_to_code(self.get_data(path),path)
class Finder(importlib.abc.MetaPathFinder):
 def __init__(self,root,packages,exact):
  self.root,self.packages,self.exact=root,packages,exact
 def find_spec(self,fullname,path=None,target=None):
  if not selected(fullname,self.packages,self.exact):return None
  base=self.root/"tests"/Path(*fullname.split("."))
  candidate=base/"__init__.py"if base.is_dir()else base.with_suffix(".py")
  if base.is_dir()and not candidate.exists():
   spec=importlib.machinery.ModuleSpec(fullname,None,is_package=True)
   spec.submodule_search_locations=[str(base)];return spec
  need(candidate.is_file()and not candidate.is_symlink()and candidate.resolve()==candidate,"exact source-only selected import")
  return importlib.util.spec_from_file_location(fullname,candidate,loader=Loader(fullname,str(candidate)),submodule_search_locations=[str(base)]if base.is_dir()else None)
def inspect_modules(root,packages,exact,common=None):
 for name,value in tuple(sys.modules.items()):
  if not selected(name,packages,exact):continue
  filename=getattr(value,"__file__",None)
  if filename is None:
   need(name in packages and list(value.__path__)==[str(root/"tests"/name)],"only exact source namespace package")
  else:
   path=Path(filename).resolve(strict=True)
   need(path.is_relative_to(root/"tests"),"all selected imports belong to explicit source root")
   if common is not None:need(str(path.relative_to(root))in common,"every actual imported source was completely bound")
@contextmanager
def source_context(root,packages,exact):
 root=Path(root).resolve(strict=True)
 prior={n:m for n,m in tuple(sys.modules.items())if selected(n,packages,exact)}
 old_path=sys.path[:];old_meta=sys.meta_path[:];finder=Finder(root,packages,exact)
 proof=dict(all_scoped_module_objects_restored=False)
 try:
  for n in tuple(sys.modules):
   if selected(n,packages,exact):sys.modules.pop(n)
  sys.path.insert(0,str(root/"tests"));sys.meta_path.insert(0,finder)
  yield proof
 finally:
  for n in tuple(sys.modules):
   if selected(n,packages,exact):sys.modules.pop(n)
  sys.modules.update(prior);sys.path[:]=old_path;sys.meta_path[:]=old_meta
  need({n:m for n,m in sys.modules.items()if selected(n,packages,exact)}==prior
       and sys.path==old_path and sys.meta_path==old_meta,"exact original module objects and import paths restored")
  proof["all_scoped_module_objects_restored"]=True
@contextmanager
def current_imports(repository):
 with source_context(repository,ALL_PACKAGES,ALL_EXACT)as proof:yield proof
@contextmanager
def actual_reference(repository,inputs,family):
 repository=Path(repository).resolve(strict=True)
 need(family in SPECS and sys.dont_write_bytecode and not sys.flags.optimize,"fixed scoped source and enabled complete predicates")
 actual,packages,support,entry=SPECS[family];actual=actual.resolve(strict=True)
 need(actual!=repository,"reference producer is explicitly separate from actual native source")
 inputs.bind(Path(__file__).resolve());common={};current_only={}
 for package in packages:
  a,b=actual/"tests"/package,repository/"tests"/package
  left={str(p.relative_to(a))for p in a.rglob("*")if p.is_file()or p.is_symlink()}
  right={str(p.relative_to(b))for p in b.rglob("*")if p.is_file()or p.is_symlink()}
  extra={"run.py"}if package=="half_logical"and family in("wide","arithmetic")else set()
  need(bool(left)and right==left|extra and not left&extra,
       "whole exact producer package and separately named native-only runner census")
  for name in sorted(extra):
   relative=Path("tests")/package/name;path=repository/relative
   data=inputs.bind(path,"f358bc08f4d35ad48c16ebd024f2341fb4bde8a8f58cab2746635912a0fc7199")
   need(len(data)==9964 and rows(inputs)[str(path)]["mode"]==0o644,
        "whole original current-only Half-logical runner, never a producer source")
   current_only[str(relative)]=dict(rows(inputs)[str(path)])
  for name in sorted(left):
   relative=Path("tests")/package/name;x,y=actual/relative,repository/relative
   need(inputs.bind(x)==inputs.bind(y)and same_contents(inputs,x,y),"whole physical source copies agree")
   common[str(relative)]=dict(rows(inputs)[str(x)])
 for name in support:
  x,y=actual/name,repository/name
  need(inputs.bind(x)==inputs.bind(y)and same_contents(inputs,x,y),"whole original support copies agree")
  common[name]=dict(rows(inputs)[str(x)])
 exact=tuple(Path(p).stem for p in support)
 proof=dict(schema="heptatorch.current2019.f6448.actual-reference-context.v1",family=family,
  actual_reference_repository=str(actual),current_native_repository=str(repository),
  whole_producer_copies=common,current_only_nonproducer_sources=current_only,
  actual_producer_package_population_complete=True,
  absent_arithmetic_cohort_packages_not_used_as_reference_sources=True,
  original_ROOT_argv_PID_source_inventory_and_reference_predicates_unchanged=True,
  separate_original_physical_identity_rechecks_preserved=True,
  only_two_named_support_copy_mode_pairs_admitted=True,
  actual_support_modes={name:rows(inputs)[str(actual/name)]["mode"]for name in support},
  native_support_modes={name:rows(inputs)[str(repository/name)]["mode"]for name in support},
  no_source_permission_modified_or_normalized=True,all_scoped_module_objects_restored=False)
 with source_context(actual,packages,exact)as internal:
  reader=importlib.import_module(entry)
  need(reader.ROOT==actual and Path(reader.__file__).resolve()==actual/"tests"/Path(*entry.split(".")).with_suffix(".py"),
       "unchanged original reader at its actual producer path")
  inspect_modules(actual,packages,exact,common)
  try:yield reader,proof
  finally:inspect_modules(actual,packages,exact,common)
 need(internal["all_scoped_module_objects_restored"],"complete actual-reference module restoration")
 proof["all_scoped_module_objects_restored"]=True
def invoke(repository,directory,execution,inputs,family):
 with actual_reference(repository,inputs,family)as(reader,proof):
  result=reader.read_reference(Path(directory).resolve(strict=True),Path(execution).resolve(strict=True),inputs)
 need(proof["all_scoped_module_objects_restored"],"all reference identities restored after the full original reader")
 log=getattr(inputs,"_current2019_f6448_reference_contexts",None)
 if log is None:log={};setattr(inputs,"_current2019_f6448_reference_contexts",log)
 need(family not in log or log[family]==proof,"same complete actual reference source context")
 log[family]=proof
 return result
def wide_reference(repository,directory,execution,inputs):
 return invoke(repository,directory,execution,inputs,"wide")
def arithmetic_reference(repository,directory,execution,inputs):
 return invoke(repository,directory,execution,inputs,"arithmetic")
