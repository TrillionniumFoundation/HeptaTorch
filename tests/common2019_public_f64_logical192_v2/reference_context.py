"""Load the unchanged view reference reader from its actual recorded producer root.

The current native/source admission remains in its independent staged repository.
No ROOT constant, argv, reference data, environment predicate or input inventory is
rewritten. Every imported old producer entity is bound and compared byte-for-byte
with the independently staged producer before loading.
"""
from contextlib import contextmanager
import importlib
import importlib.util
from pathlib import Path
import sys
import types

REFERENCE_ROOT=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
RUNNER_SHA="8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5"
PACKAGES=("f64_view","numeric_predicates","half_logical")
EXACT=("pinned_reference_custody","pytorch_oracle","public192_actual_original_f64_runner")

def require(ok,message):
    if not ok:raise ValueError(message)

def selected(name):
    return name in EXACT or any(name==p or name.startswith(p+".")for p in PACKAGES)

@contextmanager
def actual_reference(repository,inputs):
    repository=Path(repository).resolve(strict=True)
    actual=REFERENCE_ROOT.resolve(strict=True)
    require(repository!=actual and sys.dont_write_bytecode and not sys.flags.optimize,
            "independent current source and exact unchanged actual reference producer")
    common={}
    for family in PACKAGES:
        old=actual/"tests"/family;new=repository/"tests"/family
        old_paths={str(p.relative_to(old))for p in old.rglob("*")if p.is_file()or p.is_symlink()}
        new_paths={str(p.relative_to(new))for p in new.rglob("*")if p.is_file()or p.is_symlink()}
        require(old_paths==new_paths,"whole original/current producer package census: "+family)
        for name in sorted(old_paths):
            relative=Path("tests")/family/name
            a=inputs.bind(actual/relative);b=inputs.bind(repository/relative)
            require(a==b and inputs.records[str(actual/relative)]==inputs.records[str(repository/relative)],
                    "whole source bytes/mode/extent agree at both exact producer roots: "+str(relative))
            common[str(relative)]=dict(inputs.records[str(actual/relative)])
    for name in ("tests/pinned_reference_custody.py","tests/pytorch_oracle.py"):
        old,new=actual/name,repository/name
        require(inputs.bind(old)==inputs.bind(new)and inputs.records[str(old)]==inputs.records[str(new)],
                "complete identical original reference support: "+name)
        common[name]=dict(inputs.records[str(old)])
    inputs.bind(actual/"tests/f64_view/run.py",RUNNER_SHA)
    snapshot={name:module for name,module in sys.modules.items()if selected(name)}
    prior_path=sys.path[:]
    for name in list(sys.modules):
        if selected(name):sys.modules.pop(name)
    proof=dict(actual_reference_repository=str(actual),current_native_repository=str(repository),
        whole_source_entities_equal=common,original_predicate_source_bytes_modified=False,
        original_ROOT_assignment_unchanged=True,original_complete_argv_and_PID_predicates_unchanged=True,
        original_complete_reference_input_set_predicate_unchanged=True,
        original_full_reference_custody_predicates_unchanged=True,
        all_scoped_module_objects_restored=False)
    try:
        sys.path.insert(0,str(actual/"tests"))
        path=actual/"tests/f64_view/run.py"
        value=types.ModuleType(EXACT[-1]);value.__file__=str(path);sys.modules[EXACT[-1]]=value
        exec(compile(inputs.bind(path,RUNNER_SHA),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
        for name,module in list(sys.modules.items()):
            if not selected(name)or name==EXACT[-1]:continue
            path=Path(module.__file__).resolve(strict=True)
            require(path.is_relative_to(actual/"tests")and str(path.relative_to(actual))in common,
                    "every scoped imported reference module is a completely bound actual producer")
        require(value.ROOT==actual and Path(value.native.__file__).resolve()==actual/"tests/f64_view/native.py"
                and importlib.import_module("f64_view.evidence").ROOT==actual,
                "unchanged original reader resolves its own actual source root")
        yield value,proof
    finally:
        for name in list(sys.modules):
            if selected(name):sys.modules.pop(name)
        sys.modules.update(snapshot);sys.path[:]=prior_path
        require({name:module for name,module in sys.modules.items()if selected(name)}==snapshot
                and sys.path==prior_path,"all original current module identities and import paths restored")
        proof["all_scoped_module_objects_restored"]=True
