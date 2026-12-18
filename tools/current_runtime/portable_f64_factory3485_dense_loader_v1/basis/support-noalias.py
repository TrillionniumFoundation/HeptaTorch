#!/usr/bin/env python3
"""Bind exact training dense support, its full typed-owner inverse, and every3478 unit."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
SOURCE = {"bytes":11598882,"sha256":"e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"}
OLD = {
  "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
    "bytes": 6372,
    "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
    "bytes": 19708,
    "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
  },
  "tools/current_runtime/linker_image16_v1/portable.py": {
    "bytes": 3844,
    "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
  },
  "tools/current_runtime/linker_image16_v1/native-lock.json": {
    "bytes": 1029,
    "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
  },
  "tools/current_runtime/linker_input32_v1/portable.py": {
    "bytes": 18771,
    "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  }
}
DENSE = {
  "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
    "bytes": 20509,
    "sha256": "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
    "bytes": 7800,
    "sha256": "b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/linker_image16_v1/native-lock.json": {
    "bytes": 1029,
    "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
  },
  "tools/current_runtime/linker_image16_v1/portable.py": {
    "bytes": 3844,
    "sha256": "26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c"
  },
  "tools/current_runtime/linker_input32_v1/portable.py": {
    "bytes": 18771,
    "sha256": "1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  }
}
EVIDENCE = {
  "partition-inverse.json": {
    "bytes": 6067,
    "sha256": "e58c9fbc8014daacd20f1c5c581a13b0f3651ee039b0dfb5aee61ace476e1b74"
  },
  "owners-inverse.json": {
    "bytes": 2226,
    "sha256": "d6886546f3d72187c3af5625c5b2f9a2be47fc3a8adc486be03ec9a75df535a1"
  },
  "scalartype-valid-size.hepta": {
    "bytes": 6240,
    "sha256": "d71ce674b700c8ffa60c04692d6e96f5139fee2b414c8c66b6048990f3487941"
  }
}
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
OWNERS = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
RNG = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
INPUT32 = "tools/current_runtime/linker_input32_v1/portable.py"
IMAGE16 = "tools/current_runtime/linker_image16_v1/portable.py"
PREFIX = "hiafactory3485noalias"
CHECKER = {"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}


def signature(value):
    return tuple(getattr(value, k) for k in
                 ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))


def read(path):
    path=Path(path)
    need(path.is_absolute() and path==path.resolve(strict=True), "canonical whole source "+str(path))
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(), "regular unique source")
    raw=path.read_bytes()
    need(len(raw)==a.st_size and signature(a)==signature(path.lstat()), "complete source changed")
    return raw


def load(path, name):
    raw=read(path)
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(read(path)==raw,"loaded support changed")
    return result


def source_paths(parent_support, native_support):
    parent_support=Path(parent_support).resolve(strict=True)
    native_support=Path(native_support).resolve(strict=True)
    result=[Path(__file__).resolve(),HERE/"basis-source-checker.py"]
    result += [parent_support/n for n in OLD]
    result += [native_support/n for n in DENSE]
    result += [HERE/"support-evidence"/n for n in EVIDENCE]
    need(len(result)==len(set(result))==21,"all twenty-one complete support inputs")
    return result


def inverse(original, generated, proof):
    need(pin(original)==proof["original"] and pin(generated)==proof["generated"],
         "whole original and derived support identities")
    reverted=generated
    for row in reversed(proof["edits"]):
        offset=row["offset"]
        before,after=row["before"].encode(),row["after"].encode()
        need(type(offset) is int and 0<=offset<=len(reverted)
             and reverted[offset:offset+len(after)]==after,"exact whole source inverse at offset")
        reverted=reverted[:offset]+before+reverted[offset+len(after):]
    need(reverted==original and proof["whole_original_inverse"] is True,
         "complete original source inverse")
    return True


def bind(parent_support,native_support,runtime):
    parent_support=Path(parent_support).resolve(strict=True)
    native_support=Path(native_support).resolve(strict=True)
    runtime=Path(runtime).resolve(strict=True)
    paths=source_paths(parent_support,native_support)
    loaded={str(p):read(p) for p in paths}
    originals={n:loaded[str(parent_support/n)] for n in OLD}
    actual={n:loaded[str(native_support/n)] for n in DENSE}
    for n,want in OLD.items():
        need(pin(originals[n])==want,"complete typed2962 support "+n)
    for n,want in DENSE.items():
        need(pin(actual[n])==want,"complete training3368 dense support "+n)
    docs={n:loaded[str(HERE/"support-evidence"/n)] for n in EVIDENCE}
    for n,want in EVIDENCE.items():
        need(pin(docs[n])==want,"complete original support derivation "+n)
    need(pin(loaded[str(HERE/"basis-source-checker.py")])==CHECKER,"whole original SSA checker")
    source=read(runtime)
    need(pin(source)==SOURCE,"entire new3478 aggregate")
    owner_inverse=json.loads(docs["owners-inverse.json"])
    partition_inverse=json.loads(docs["partition-inverse.json"])
    inverse(originals[OWNERS],actual[OWNERS],owner_inverse)
    inverse(originals[PARTITION],actual[PARTITION],partition_inverse)
    a,b=ast.parse(originals[PARTITION]),ast.parse(actual[PARTITION])
    def outside_partition(tree):
        tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=="partition")]
        return ast.dump(tree,include_attributes=False)
    need(outside_partition(a)==outside_partition(b),"all original non-partition code unchanged")
    pin_only={}
    for relative,before,after in (
        (PARSER,OLD[OWNERS]["sha256"],DENSE[OWNERS]["sha256"]),
        (INPUT32,OLD[OWNERS]["sha256"],DENSE[OWNERS]["sha256"]),
        (IMAGE16,OLD[INPUT32]["sha256"],DENSE[INPUT32]["sha256"])):
        x,y=before.encode(),after.encode()
        need(originals[relative].count(x)==1 and actual[relative].count(y)==1
             and actual[relative].replace(y,x,1)==originals[relative],
             "whole support pin propagation inverse "+relative)
        pin_only[relative]={"before":before,"after":after,"whole_original_recovered":True}
    unchanged=[n for n in OLD if n not in (OWNERS,PARTITION,PARSER,INPUT32,IMAGE16)]
    need(len(unchanged)==3 and all(originals[n]==actual[n] for n in unchanged),
         "whole unchanged RNG, image lock and stack inspector")
    dense=load(native_support/PARTITION,"training3478_frozen_dense_partition")
    old=load(parent_support/PARTITION,"training3478_complete_original_partition")
    parser=dense.build
    need(parser.LIMITS==old.build.LIMITS,"every original pinned compile and link limit")
    need(set(parser.SUPPORT)=={"rng03","owners"} and parser.SUPPORT["rng03"]==old.build.SUPPORT["rng03"]
         and parser.SUPPORT["owners"]==DENSE[OWNERS]["sha256"]
         and old.build.SUPPORT["owners"]==OLD[OWNERS]["sha256"],"exact support binding")
    old_owners=old.build.parse_source(originals[OWNERS],unit=True)
    new_owners=parser.parse_source(actual[OWNERS],unit=True)
    need(set(old_owners["definitions"])==set(new_owners["definitions"])
         and len(new_owners["definitions"])==10,"all ten complete Owner definitions")
    changed=[n for n in old_owners["definitions"] if old_owners["definitions"][n]!=new_owners["definitions"][n]]
    need(changed==["step_impl"] and owner_inverse["changed_functions"]==changed
         and set(owner_inverse["unchanged_complete_functions"])==set(old_owners["definitions"])-{"step_impl"},
         "one explicit Owner body extension and nine complete unchanged bodies")
    need(set(new_owners["imports"])-set(old_owners["imports"])=={"scalartypereply3323_valid_size"}
         and set(old_owners["imports"])<=set(new_owners["imports"])
         and all(new_owners["imports"][n]==s for n,s in old_owners["imports"].items()),
         "all old external signatures plus one explicit ScalarType diagnostic reader")
    core=parser.parse_source(source)
    need(core["functions"]==3485 and core["definitions"]["scalartypereply3323_valid_size"]==
         docs["scalartype-valid-size.hepta"],"whole actual diagnostic helper from the training parent")
    checker=load(HERE/"basis-source-checker.py","training3478_support_ssa")
    for population in (old_owners,new_owners):
        for name,body in population["definitions"].items():
            checker.check_function(name,body)
    units=dense.partition(source,actual[RNG],actual[OWNERS],PREFIX)
    manifest={"schema":"heptatorch.complete-runtime-source.v1","name":"f64-autograd-factory3485-noalias-v1",
              "runtime":{"path":"runtime.hepta","sha256":SOURCE["sha256"],
                         **{k:core[k] for k in ("functions","blocks","instructions")}},
              "units":[{"name":n,"path":"units/"+n+".hepta","sha256":pin(raw)["sha256"]} for n,raw in units]}
    virtual=HERE/"source-only-support-bind"
    memory={"runtime.hepta":source,**{"units/"+n+".hepta":raw for n,raw in units}}
    def fetch(path,expected=None):
        raw=memory[path.relative_to(virtual).as_posix()]
        if expected is not None:
            need(pin(raw)["sha256"]==expected,"complete in-memory unit identity")
        return raw
    _,checked,summary=parser.check_sources(manifest,virtual,fetch)
    need(len(checked)==len(units) and summary["complete_core_bodies_matched"]==3485,
         "whole aggregate, every complete unit, all imports and the module DAG")
    rows=[]
    for name,raw in units:
        parsed=parser.parse_source(raw,unit=True)
        rows.append({"name":name,"source":pin(raw),"functions":parsed["functions"],
                     "signatures":len(parsed["signatures"]),"instructions":parsed["instructions"],
                     "blocks":parsed["blocks"]})
    old_units=old.partition(source,originals[RNG],originals[OWNERS],PREFIX)
    need(all(read(Path(p))==raw for p,raw in loaded.items()) and read(runtime)==source,
         "every full support input and runtime unchanged after independent reconstruction")
    return {
        "schema":"heptatorch.noalias3485.complete-dense-support.v1",
        "status":"PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL3485_UNITS_SOURCE_ONLY",
        "source":SOURCE,"inputs":{p:pin(raw) for p,raw in loaded.items()},
        "whole_original_partition_inverse":True,"whole_original_owner_inverse":True,
        "whole_pin_propagation_inverses":pin_only,"unchanged_support_files":unchanged,
        "all_non_partition_code_unchanged":True,"old_owner_functions":10,
        "unchanged_owner_functions":owner_inverse["unchanged_complete_functions"],
        "changed_owner_functions":changed,"diagnostic_helper":pin(docs["scalartype-valid-size.hepta"]),
        "owner_scope":"The complete original step_impl is recovered by the two recorded edits. The added branch only preserves an already-produced matching ScalarType61100/61101 error reply; original retry/commit/failure blocks and all other nine Owner bodies remain byte-identical. Runtime equivalence and numerical qualification are not claimed.",
        "original_object_limit":parser.LIMITS["objects"],"legacy_partition_units":len(old_units),
        "dense_partition_units":len(units),"every_original_limit":parser.LIMITS,
        "all_owner_SSA_checks":20,"all3485_complete_unit_bodies_and_signatures":True,
        "all_external_signatures_and_module_DAG":True,"source_summary":summary,"units":rows,
        "all_inputs_unchanged":True,"compiler_executed":False,"native_application_executed":False,
        "Torch_executed":False,"runtime_qualified":False,"qualification_transferred":False}
