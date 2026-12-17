"""Binding and physical capture adaptation of both complete frozen clone populations."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHARED = ROOT / "tests/common2778_native_v1/binding.py"
POPULATIONS = {
    "single": "tests/f64_clone_autograd_smoke_v1",
    "chain": "tests/f64_clone_chain_v1",
}
OWN = ("adapter.py", "single.py", "chain.py", "source-lock.json")
_BIND_TAIL = '''
_STANDALONE_SOURCE_PATHS = source_paths
SOURCE = _SHARED.SOURCE


def source_paths():
    return _BOUND_PATHS(_STANDALONE_SOURCE_PATHS())


def source_capture_map():
    return _BOUND_CAPTURE_MAP(source_paths())


def bind(binary, build_report, parent_source):
    _SHARED.need(tuple(Path(p).resolve(strict=True) for p in (binary, build_report, parent_source))
                 == tuple(Path(getattr(_ARGS, k)).resolve(strict=True)
                          for k in ("binary", "build_report", "parent_source")),
                 "all original forwarded clone-gate arguments equal the complete bound physical arguments")
    result = _SHARED.bind(_ARGS)
    result["complete_original_clone_binding_source_inverse"] = _BINDING_DERIVATION
    return result
'''
_CAPTURE = '''def capture_sources(output):
    result={}
    for name,physical in binding.source_capture_map().items():
        path=Path(physical);raw=binding.read(path);target=output/"producer"/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(raw)
        result[name]=dict(absolute_source_path=str(path),bytes=len(raw),sha256=binding.sha(raw))
    return result


def check_sources(output,records):
    mapping=binding.source_capture_map()
    binding.need(set(records)==set(mapping),"entire unchanged physical producer census")
    for name,record in records.items():
        binding.need(set(record)=={"absolute_source_path","bytes","sha256"}
                     and record["absolute_source_path"]==mapping[name],
                     "complete original physical source mapping without root projection")
        pin={key:record[key] for key in ("bytes","sha256")}
        binding.need(binding.identity(mapping[name])==pin==binding.identity(output/"producer"/name),
                     "all complete before/after physical source and captured bytes")

'''


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    before = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == before, "whole actual imported producer unchanged")
    return value


def fixed():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2778.complete-clone-populations.binding-lock.v1",
         "explicit original twelve-chain and two-single profiles")
    captured = {}
    for group in ("complete_original_sources", "complete_shared_binding_sources"):
        for relative, pin in lock[group].items():
            path = ROOT / relative
            raw = path.read_bytes()
            need(dict(bytes=len(raw), sha256=sha(raw)) == pin,
                 "whole fixed original or shared producer: " + relative)
            captured[path] = raw
    return lock, captured


def shared():
    fixed()
    return load(SHARED, "clone_populations_common2778_shared_complete_binding")


def install(population, args):
    need(population in POPULATIONS, "one complete original population, without case selection")
    lock, captured = fixed()
    common = shared()
    common.configure(args)
    package = ROOT / POPULATIONS[population]
    binding_path = package / "binding.py"
    original = captured[binding_path]
    old = "def bind(binary,build_report,parent_source):"
    new = "def standalone_original_bind(binary,build_report,parent_source):"
    source = original.decode()
    need(source.count(old) == 1 and new not in source and _BIND_TAIL not in source,
         "one complete original binding declaration")
    derived = source.replace(old, new, 1) + _BIND_TAIL
    need(derived.endswith(_BIND_TAIL) and
         derived[:-len(_BIND_TAIL)].replace(new, old, 1).encode() == original,
         "every original complete binding byte recovered")
    binding_proof = dict(original=lock["complete_original_sources"][str(binding_path.relative_to(ROOT))],
        effective_sha256=sha(derived.encode()), entire_original_file_inverse=True,
        original_complete_bind_retained_as="standalone_original_bind",
        only_complete_image_admission_and_physical_source_capture_redirected=True,
        original_population=population, no_standalone_numeric_qualification_transferred=True)

    def bound_paths(original_paths):
        need(set(original_paths) <= set(captured),
             "every original physical clone producer remains explicitly pinned")
        return tuple(sorted(set(original_paths) | set(captured) | set(common.source_paths()) |
                            {HERE / name for name in OWN}))

    def source_map(paths):
        result = dict(common.capture_map())
        assigned = set(result.values())
        for path in paths:
            text = str(path)
            if text in assigned:
                continue
            need(path.is_relative_to(ROOT), "extra clone source belongs to its actual current physical root")
            name = "clone/" + path.relative_to(ROOT).as_posix()
            need(name not in result, "one unique complete producer capture name")
            result[name] = text
            assigned.add(text)
        need(set(result.values()) == {str(path) for path in paths} and
             len(result) == len(paths), "all original and both shared physical roots captured one-to-one")
        return dict(sorted(result.items()))

    binding = types.ModuleType("binding")
    binding.__file__ = str(binding_path)
    binding.__dict__.update(_SHARED=common, _ARGS=args, _BOUND_PATHS=bound_paths,
                            _BOUND_CAPTURE_MAP=source_map, _BINDING_DERIVATION=binding_proof)
    exec(compile(derived, str(binding_path) + ":complete-common2778-binding",
                 "exec", dont_inherit=True, optimize=0), binding.__dict__)
    sys.path.insert(0, str(package))
    sys.modules["binding"] = binding
    for name in ("cases", "model", "reader", "engine"):
        sys.modules.pop(name, None)
    driver_path = package / "run.py"
    original_driver = captured[driver_path]
    driver = load(driver_path, "common2778_whole_original_" + population + "_driver")
    if population == "chain":
        effective = driver._source
        inherited = driver.DRIVER_DERIVATION
    else:
        effective = original_driver.decode()
        inherited = None
    first = effective.index("def capture_sources(output):\n")
    last = effective.index("\ndef transport(native):\n", first)
    old_capture = effective[first:last]
    need(effective.count(old_capture) == 1 and _CAPTURE not in effective,
         "one whole original pair of capture functions")
    adapted = effective[:first] + _CAPTURE + effective[last:]
    need(adapted.replace(_CAPTURE, old_capture, 1) == effective,
         "whole original complete native/replay driver inverse")
    before_functions = {node.name: ast.dump(node, include_attributes=False)
                        for node in ast.parse(effective).body if isinstance(node, ast.FunctionDef)}
    after_functions = {node.name: ast.dump(node, include_attributes=False)
                       for node in ast.parse(adapted).body if isinstance(node, ast.FunctionDef)}
    need(set(before_functions) == set(after_functions) and
         {name for name in before_functions if before_functions[name] != after_functions[name]}
         == {"capture_sources", "check_sources"},
         "all complete main, transport and numerical/native/pure definitions unchanged")
    driver_proof = dict(original_wrapper_sha256=sha(original_driver),
        original_effective_sha256=sha(effective.encode()), effective_sha256=sha(adapted.encode()),
        inherited_complete_population_derivation=inherited,
        complete_original_effective_file_inverse=True,
        only_changed_definitions=["capture_sources", "check_sources"],
        complete_original_main_and_transport_definitions_unchanged=True,
        all_original_cases_reference_engine_model_rollback_and_raw_replay_predicates_preserved=True)
    scope = dict(__name__="common2778_complete_" + population + "_driver", __file__=str(driver_path))
    exec(compile(adapted, str(driver_path) + ":physical-source-capture",
                 "exec", dont_inherit=True, optimize=0), scope)
    need(all(path.read_bytes() == raw for path, raw in captured.items()),
         "every frozen original source unchanged after actual imports")
    return scope["main"], dict(binding=binding_proof, driver=driver_proof,
                               complete_physical_source_map=binding.source_capture_map())


def main(population):
    common = shared()
    parser = common.arguments(argparse.ArgumentParser(
        description="Run the entire frozen " + population + " clone population on actual common2778.",
        allow_abbrev=False))
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    original_main, proof = install(population, args)
    forwarded = [sys.argv[0], "--mode", args.mode]
    for name in ("binary", "build_report", "parent_source", "reference", "output"):
        forwarded += ["--" + name.replace("_", "-"), str(getattr(args, name))]
    if args.evidence is not None:
        forwarded += ["--evidence", str(args.evidence)]
    before = sys.argv
    try:
        sys.argv = forwarded
        code = original_main()
        common.save(args.output / "complete-binding-only-adaptation.json", proof)
        if args.mode == "replay":
            common.need(json.loads(common.read(args.evidence / "complete-binding-only-adaptation.json")) == proof,
                        "entire original/native and pure binding-only adaptation identical")
        return code
    finally:
        sys.argv = before
