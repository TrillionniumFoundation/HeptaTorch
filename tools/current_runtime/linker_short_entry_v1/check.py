#!/usr/bin/env python3
"""Execute only fixed source derivation and whole-source inverses before native discovery."""
import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for key,value in pairs:
        need(key not in result,"duplicate complete JSON key")
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode),"complete ordinary source file")
    raw = path.read_bytes()
    after = path.lstat()
    facts = {key:str(getattr(before,key)) for key in FIELDS}
    need(facts == {key:str(getattr(after,key)) for key in FIELDS}
         and len(raw)==before.st_size,"whole source EOF and unchanged physical identity")
    if expected is not None:
        need(identity(raw)==expected,"whole fixed source identity: "+str(path))
    return raw,facts


def write(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"complete exclusive source evidence write")
    need(path.read_bytes()==raw,"complete source evidence readback")
    return identity(raw)


def dump(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")


def module(path, raw):
    ast.parse(raw,filename=str(path))
    compiled = compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    result = types.ModuleType("complete_short_entry_source_check")
    result.__file__ = str(path)
    exec(compiled,result.__dict__)
    return result


def definitions(raw):
    matches = list(re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
    value = {m[1].decode("ascii"):m[0] for m in matches}
    need(len(value)==len(matches)==len(re.findall(rb"^fn ",raw,re.M)),"whole unique HIA definition inventory")
    return value


def replay(original, edits, current, before_key, after_key):
    value = original
    stages = []
    for row in edits:
        old,new = row[before_key].encode("ascii"),row[after_key].encode("ascii")
        count = row.get("count",1)
        need(type(count) is int and count>0 and value.count(old)==count
             and identity(value)==row["input"],"whole literal forward input and occurrence count")
        prior = value
        value = value.replace(old,new)
        need(identity(value)==row["output"] and value.count(new)==count
             and value.replace(new,old)==prior,"whole literal stage and global inverse")
        stages.append(dict(input=identity(prior),output=identity(value),occurrences=count))
    need(value==current,"complete derived source equality")
    for row in reversed(edits):
        old,new = row[before_key].encode("ascii"),row[after_key].encode("ascii")
        need(identity(value)==row["output"] and value.count(new)==row.get("count",1),
             "complete reverse stage")
        value = value.replace(new,old)
        need(identity(value)==row["input"],"complete reverse source identity")
    need(value==original,"whole original source byte inverse")
    return stages


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal isolated Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output==output.resolve() and not output.exists(),"fresh complete source evidence directory")
    output.mkdir(parents=True,exist_ok=False)
    contract_raw,contract_physical = read(HERE/"source-contract.json")
    contract = parse(contract_raw)
    need(contract["schema"]=="heptatorch.linker-short-entry.source-contract.v1"
         and contract["repository"]=="TrillionniumFoundation/HeptaTorch",
         "exact short-entry source contract")
    need(contract["input_bytes"]==32<<20 and contract["image_bytes"]==16<<20
         and contract["workspace_bytes"]==32<<20 and contract["stack_bytes"]==8<<20
         and contract["allowed_entry_names"]==["coexist60028_short32_step","coexist60028_short63_step"],
         "exact original limits and two explicit diagnostic entry names")
    facts = {"tools/current_runtime/linker_short_entry_v1/source-contract.json":
             dict(identity=identity(contract_raw),physical=contract_physical)}
    originals = {"tools/current_runtime/linker_short_entry_v1/source-contract.json":contract_raw}
    try:
        for name,expected in contract["fixed_inputs"].items():
            relative = PurePosixPath(name)
            need(str(relative)==name and not relative.is_absolute() and ".." not in relative.parts
                 and "\\" not in name and name not in originals,"ordinary unique complete fixed source path")
            raw,physical = read(ROOT/relative,expected)
            originals[name] = raw
            facts[name] = dict(identity=identity(raw),physical=physical)
            if name.endswith(".py"):
                ast.parse(raw,filename=name)
                compile(raw,name,"exec",dont_inherit=True,optimize=0)
        ledger = parse(originals[contract["ledger_path"]])
        source_module = module(HERE/"source.py",originals[contract["source_helper_path"]])
        original_entropy = originals[contract["original_entropy_path"]]
        current,source_proof = source_module.transform(original_entropy)
        need(identity(current)==contract["dedicated_hia_source"]
             and identity(original_entropy)=={key:ledger["original_entropy"][key] for key in ("bytes","sha256")},
             "whole current HIA and physical original entropy identities")
        hia = ledger["dedicated_hia"]
        parent_source = hia["original_source"].encode("ascii")
        parent_helper = module(ROOT/contract["image16_helper_path"],originals[contract["image16_helper_path"]])
        actual_parent,parent_proof = parent_helper.transform(original_entropy)
        need(parent_source==actual_parent and identity(parent_source)==hia["original"]
             and identity(current)==hia["current"],"whole physical original image16 derivation")
        guard = originals[contract["guard_path"]]
        need(guard==hia["appended_complete_guard"].encode("ascii") and current.endswith(guard),
             "whole exact appended guard")
        hia_stages = replay(parent_source,hia["edits"],current[:-len(guard)],"old","new")
        old_defs,new_defs = definitions(parent_source),definitions(current)
        need(len(old_defs)==44 and set(new_defs)==set(old_defs)|{"f44"}
             and new_defs["f44"]==guard
             and [name for name in old_defs if new_defs[name]!=old_defs[name]]==["f0"],
             "exact two-context f0 refinement and all43 complete unaffected image16 functions")
        bootstrap = ledger["bootstrap"]
        parent_build = originals[contract["original_build_path"]]
        need(parent_build==bootstrap["original_source"].encode("ascii")
             and identity(parent_build)==bootstrap["original"],"whole physical original image16 bootstrap")
        build_raw = originals[contract["build_path"]]
        build_stages = replay(parent_build,bootstrap["edits"],build_raw,"before","after")
        need(identity(build_raw)==bootstrap["current"],"whole dedicated bootstrap wrapper")
        build_module = module(HERE/"build.py",build_raw)
        derived_build,build_proof = build_module.derive()
        ast.parse(derived_build,filename="derived-build.py")
        compile(derived_build,"derived-build.py","exec",dont_inherit=True,optimize=0)
        need(build_proof["complete_original_source_inverse"] is True
             and build_proof["original_tool_process_and_input_predicates_preserved"] is True,
             "complete original bootstrap inverse and process predicates")
        write(output/"linker.hepta",current)
        write(output/"image16-parent.hepta",actual_parent)
        write(output/"derived-build.py",derived_build)
        for name,raw in originals.items():
            write(output/"sources"/PurePosixPath(name),raw)
        for name,raw in originals.items():
            after,physical = read(ROOT/PurePosixPath(name))
            need(after==raw and physical==facts[name]["physical"],"all whole source inputs unchanged after pure derivation")
        report = dict(schema="heptatorch.linker-short-entry.complete-source-check.v1",
            status="PASS_COMPLETE_SHORT_ENTRY_SOURCE_DERIVATION_ONLY",complete_inputs=facts,
            complete_source=identity(current),complete_original_image16_source=identity(actual_parent),
            complete_derived_bootstrap=identity(derived_build),complete_source_derivation=source_proof,
            complete_original_image16_derivation=parent_proof,complete_bootstrap_derivation=build_proof,
            complete_hia_inverse_stages=hia_stages,complete_bootstrap_inverse_stages=build_stages,
            whole_guard_inverse=True,original_function_count=44,current_function_count=45,
            unchanged_image16_functions=[name for name in old_defs if new_defs[name]==old_defs[name]],
            all_inputs_unchanged=True,Python_source_derivation_executed=True,
            native_executed=False,compiler_executed=False,Torch_executed=False,
            application_qualified=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")
        write(output/"source-check.json",dump(report))
        print(json.dumps(dict(status=report["status"],complete_source=report["complete_source"],
                              complete_input_files=len(facts),native_executed=False,
                              public_qualification="HOLD"),sort_keys=True),flush=True)
        return 0
    except BaseException:
        write(output/"source-check-failure.json",dump(dict(
            status="FAIL_COMPLETE_SHORT_ENTRY_SOURCE_DERIVATION",complete_inputs=facts,
            traceback=traceback.format_exc(),native_executed=False,application_qualified=False)))
        raise


if __name__=="__main__":
    raise SystemExit(main())
