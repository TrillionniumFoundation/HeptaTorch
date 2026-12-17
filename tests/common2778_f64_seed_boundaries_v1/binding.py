"""Complete existing-eight-cold binding and one-to-one physical source custody."""
import hashlib,importlib.util,json,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
NATIVE=None
OWN=("binding.py","derive.py","run.py","check.py","source-lock.json")
_CONTEXT=None
_SHARED=None
_SELF=None
_CAPTURE=None

def _need(value,message):
    if not value:raise ValueError(message)

def _identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def _load(path,name):
    before=_identity(path)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    _need(_identity(path)==before,"complete imported source unchanged")
    return value

def fixed_inputs():
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    _need(lock["schema"]=="heptatorch.common2778.direct10.inputs.v1" and lock["source_sha256"]==SOURCE,
          "explicit exact2778 existing-eight-cold profile")
    rows={}
    for group in ("original_prototypes","shared_eight_build_binding"):
        for relative,pin in lock[group].items():
            path=ROOT/relative
            _need(path.is_file() and not path.is_symlink() and _identity(path)==pin,
                  "entire fixed producer "+relative)
            rows[relative]=path
    return lock,rows

def configure(args,self_module=None):
    global _CONTEXT,_SHARED,_SELF
    if self_module is not None:
        _need(self_module.__dict__ is globals(),"actual successor module identity")
        _SELF=self_module
    _need(_SELF is not None,"explicit actual successor module before any driver import")
    lock,rows=fixed_inputs()
    if _SHARED is None:
        _SHARED=_load(ROOT/"tests/common2778_native_v1/binding.py","direct10_complete_actual_eight_build_binding")
    context=_SHARED.configure(args)
    _need(_SHARED.SOURCE==SOURCE and context.baseline_root!=context.candidate_root,
          "exact distinct original physical source roots")
    for relative,pin in lock["original_prototypes"].items():
        original=context.baseline_root/relative
        _need(_identity(original)==pin and original.read_bytes()==rows[relative].read_bytes(),
              "entire physical baseline prototype equals fixed copy")
    helpers=("need","sha","identity","bytes_identity","save","load","Inputs","census")
    globals().update({name:getattr(context.base,name) for name in helpers})
    _CONTEXT=context
    return context

def source_paths():
    _need(_CONTEXT is not None,"configure all thirteen actual build paths")
    unused,rows=fixed_inputs()
    return sorted(set(_SHARED.source_paths())|set(_CONTEXT.base.source_paths())|
                  set(rows.values())|{HERE/name for name in OWN})

def set_capture_paths(paths):
    global _CAPTURE
    paths={Path(p).resolve(strict=True) for p in paths}
    declared={Path(p).resolve(strict=True) for p in source_paths()}
    _need(paths==declared,"entire explicit physical source closure, with no extra or omitted path")
    original=_SHARED.capture_map()
    inverse={Path(value).resolve(strict=True):"eight-build/"+key for key,value in original.items()}
    unused,fixed=fixed_inputs()
    prototypes={p.resolve(strict=True):"prototype/"+name for name,p in fixed.items()}
    result={}
    for path in sorted(paths):
        if path.is_relative_to(HERE):key="successor/"+path.relative_to(HERE).as_posix()
        elif path in inverse:key=inverse[path]
        elif path in prototypes:key=prototypes[path]
        elif path.is_relative_to(_CONTEXT.baseline_root):
            key="baseline-extra/"+path.relative_to(_CONTEXT.baseline_root).as_posix()
        else:raise ValueError("undeclared physical capture root "+str(path))
        _need(key not in result,"unique complete physical capture name")
        result[key]=path
    _need(len(result)==len(paths)==len(set(result.values())),"no physical path or field projection")
    _CAPTURE=result
    return result

def capture_name(path):
    _need(_CAPTURE is not None,"complete source capture mapping fixed first")
    path=Path(path).resolve(strict=True)
    matches=[name for name,value in _CAPTURE.items() if value==path]
    _need(len(matches)==1,"one whole physical producer")
    return Path(matches[0])

def capture_path(name):
    key=str(name)
    _need(_CAPTURE is not None and key in _CAPTURE,"exact captured source mapping")
    return _CAPTURE[key]

def execution():
    value=_SHARED.execution()
    _need(value["source_sha256"]==SOURCE and value["functions"]==2778,
          "complete actual2778 observation")
    return value

def driver():
    _need(_CONTEXT is not None and _SELF is not None,"configured actual full driver")
    path=_CONTEXT.baseline_root/"tests/common2764_f64_seed_boundaries_v1/adapter.py"
    adapter=load(path,"direct10_whole_original_four_case_adapter")
    source,proof=adapter.derive()
    value=types.ModuleType("common2778_whole_original_f64_factory_driver")
    value.__file__=str(_CONTEXT.baseline_root/"tests/common2699_f64_factory_successor_v1/run.py")
    value.__dict__["_SUCCESSOR_BINDING"]=_SELF
    exec(compile(source,str(path)+":same-whole-driver","exec",dont_inherit=True,optimize=0),value.__dict__)
    _need(value.binding is _SELF,"complete actual successor binding installed before original module execution")
    return value,dict(original_complete_driver_inverse=proof,
        entire_effective_original_four_case_driver_unchanged=True,
        only_external_full_existing_eight_build_binding_is_successor=True)

def bind(args):
    global NATIVE
    configure(args)
    before={str(path):_identity(path) for path in source_paths()}
    result=_SHARED.bind(args)
    observed=execution();NATIVE=observed["native_sha256"]
    _need(result["source_sha256"]==SOURCE and result["native_sha256"]==NATIVE
          and result["total_actual_cold_builds"]==8
          and result["all_physical_inputs_unchanged"] is True,
          "complete actual final image and all seven original physical builds")
    original=result["complete_original_seven_build_binding"]
    _need(original["functions"]==2764 and original["explicit_f64_factory_model_source_contract"]
          ["all84_descriptor_words_and_all8_live_tables_required"] is True,
          "complete original model contract remains an explicit ancestor, never projected current state")
    _need(before=={str(path):_identity(path) for path in source_paths()},
          "all shared, baseline, candidate and successor source bytes unchanged")
    result["direct10_successor_source_contract"]=dict(
        full_original_direct10_model_and_engine_bytes_unchanged=True,
        current_image_proved_by_complete_existing_eight_cold_binding=True,
        original_model_contract_ancestor=original["explicit_f64_factory_model_source_contract"],
        complete_current_composition_proof_retained=True,
        all84_descriptor_words_and_all8_live_tables_required=True,
        no_state_projection=True,actual_native10_and_full_pure_still_required=True)
    result["direct10_physical_source_mapping"]={k:str(v) for k,v in (_CAPTURE or {}).items()}
    result["direct10_successor_sources"]=before
    return result
