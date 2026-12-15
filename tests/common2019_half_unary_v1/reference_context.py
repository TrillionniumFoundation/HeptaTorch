"""Explicitly scoped readers for the already executed original six-family cohort.

No original ROOT, argv, PID, input inventory, reference row or numeric predicate
is rewritten. The original physical reader is loaded at its actual producer
path after both complete package copies have been bound byte for byte.
"""
from contextlib import contextmanager
import importlib.util
from pathlib import Path
import stat
import sys
import types

ACTUAL_ROOT=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1/repository")
PACKAGES=("typed_relu","half_neg","wide_neg","half_mul","half_addsub","half_div","numeric_predicates","half_logical")
EXACT=("pytorch_oracle","pinned_reference_custody","current_runtime_half_div_controls",
       "current_runtime_typed_relu_controls","half_cohort_original_reader")
SUPPORT=("tests/pytorch_oracle.py","tests/pinned_reference_custody.py",
         "tests/current_runtime_half_div_controls.py","tests/current_runtime_typed_relu_controls.py")
def need(ok,message):
    if not ok:raise ValueError(message)
def selected(name):
    return name in EXACT or any(name==p or name.startswith(p+".") for p in PACKAGES)
def records(inputs):
    return inputs.records if hasattr(inputs,"records") else inputs.rows

def same_source_contents(inputs,old,new):
    left,right=records(inputs)[str(old)],records(inputs)[str(new)]
    base={"bytes","sha256","mode"}
    need(set(left) in(base,base|{"identity"}) and set(right)==set(left),
         "the complete original input-record schema is retained")
    need({k:left[k] for k in base}=={k:right[k] for k in base},
         "both whole copies have identical bytes, extent and mode")
    # The original Inputs.bind/unchanged continue to verify each separate
    # file's complete physical identity. Different files must not be required
    # to have the same inode or modification timestamp.
    return True

@contextmanager
def actual_reference(repository,inputs,family):
    repository=Path(repository).resolve(strict=True)
    actual=ACTUAL_ROOT.resolve(strict=True)
    need(family in PACKAGES[:6] and actual!=repository and sys.dont_write_bytecode
         and not sys.flags.optimize,"explicit original cohort and independent current native source")
    inputs.bind(Path(__file__).resolve())
    common={}
    for package in PACKAGES:
        before=actual/"tests"/package;after=repository/"tests"/package
        a={str(p.relative_to(before)) for p in before.rglob("*") if p.is_file() or p.is_symlink()}
        b={str(p.relative_to(after)) for p in after.rglob("*") if p.is_file() or p.is_symlink()}
        need(a==b,"entire original producer package census: "+package)
        for name in sorted(a):
            relative=Path("tests")/package/name
            old,new=actual/relative,repository/relative
            need(inputs.bind(old)==inputs.bind(new) and same_source_contents(inputs,old,new),
                 "complete physical producer bytes/mode/extent: "+str(relative))
            common[str(relative)]=dict(records(inputs)[str(old)])
    for relative in SUPPORT:
        old,new=actual/relative,repository/relative
        need(inputs.bind(old)==inputs.bind(new) and same_source_contents(inputs,old,new),
             "complete unchanged reference support: "+relative)
        common[relative]=dict(records(inputs)[str(old)])
    snapshot={name:module for name,module in sys.modules.items() if selected(name)}
    prior_path=sys.path[:]
    for name in list(sys.modules):
        if selected(name):sys.modules.pop(name)
    proof=dict(schema="heptatorch.half-cohort.actual-reference-context.v1",
        actual_reference_repository=str(actual),current_native_repository=str(repository),
        family=family,whole_source_entities_equal=common,
        original_ROOT_argv_PID_input_inventory_and_numerical_predicates_unchanged=True,
        all_scoped_modules_restored=False)
    try:
        sys.path.insert(0,str(actual/"tests"))
        path=actual/"tests"/family/"run.py"
        reader=types.ModuleType(EXACT[-1]);reader.__file__=str(path)
        sys.modules[EXACT[-1]]=reader
        exec(compile(inputs.bind(path),str(path),"exec",dont_inherit=True,optimize=0),reader.__dict__)
        need(reader.ROOT==actual,"unchanged original reader resolves its actual producer")
        for name,module in list(sys.modules.items()):
            if not selected(name) or name==EXACT[-1]:continue
            path=Path(module.__file__).resolve(strict=True)
            need(path.is_relative_to(actual/"tests") and str(path.relative_to(actual)) in common,
                 "every scoped reference import is fully bound at its actual producer: "+name)
        yield reader,proof
    finally:
        for name in list(sys.modules):
            if selected(name):sys.modules.pop(name)
        sys.modules.update(snapshot);sys.path[:]=prior_path
        need({name:module for name,module in sys.modules.items() if selected(name)}==snapshot
             and sys.path==prior_path,"exact caller module objects and search path restored")
        proof["all_scoped_modules_restored"]=True

def invoke(repository,inputs,family,function,directory,execution):
    need(function in ("read_reference","read_addsub_reference"),"explicit unchanged original reference entry")
    with actual_reference(repository,inputs,family) as (reader,proof):
        value=getattr(reader,function)(Path(directory).resolve(strict=True),Path(execution).resolve(strict=True),inputs)
    need(proof["all_scoped_modules_restored"],"complete scoped reference restoration")
    return value

class DivisionReference:
    """Only the physical reference-root admission changes; compare stays original."""
    def __init__(self,original,repository):
        self.original,self.repository=original,Path(repository)
    def __getattr__(self,name):
        return getattr(self.original,name)
    def read_reference(self,repository,directory,execution,inputs):
        need(Path(repository).resolve(strict=True)==self.repository.resolve(strict=True),
             "actual native source remains independently admitted")
        with actual_reference(repository,inputs,"half_div") as (reader,proof):
            path=ACTUAL_ROOT/"tests/current_runtime_half_div_controls.py"
            name="current_runtime_half_div_controls"
            module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
            exec(compile(inputs.bind(path),str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
            value=module.read_reference(ACTUAL_ROOT,Path(directory),Path(execution),inputs)
        need(proof["all_scoped_modules_restored"],"complete division reference context restored")
        return value

class TypedReluReference:
    """Original physical ReLU admission at the same recorded producer root."""
    def __init__(self,original,repository):
        self.original,self.repository=original,Path(repository)
    def __getattr__(self,name):
        return getattr(self.original,name)
    def read_reference(self,repository,directory,execution,inputs):
        need(Path(repository).resolve(strict=True)==self.repository.resolve(strict=True),
             "actual native source remains independently admitted")
        with actual_reference(repository,inputs,"typed_relu") as (reader,proof):
            path=ACTUAL_ROOT/"tests/current_runtime_typed_relu_controls.py"
            name="current_runtime_typed_relu_controls"
            module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
            exec(compile(inputs.bind(path),str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
            value=module.read_reference(ACTUAL_ROOT,Path(directory),Path(execution),inputs)
        need(proof["all_scoped_modules_restored"],"complete typed ReLU reference context restored")
        return value
