#!/usr/bin/env python3
"""Entire104 direct-only source/Owner/wire admission plus complete frozen3104 regression controls."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = HERE.parent/"typed_triangle_direct_ieee_regression_v1"
FROZEN = HERE.parent/"typed_triangle60011_native_v1"
PARENT_PINS = {
    "observer.py": {
        "bytes": 24117,
        "sha256": "25c5f88ace762a5ca4611cfea6efc31c7ff7415d494fa86b1f47aa75556043fd"
    },
    "program.py": {
        "bytes": 35912,
        "sha256": "cf3601601e2438ee79cf6887e94b1ffa02545ff5829d2cf7c16f98148caf23a3"
    },
    "native.py": {
        "bytes": 11399,
        "sha256": "6b55cc40109fa5f0c2247f48a1826cd9a14484791e09d9113bb7f05a8c0c8eb4"
    },
    "replay.py": {
        "bytes": 11360,
        "sha256": "54cf8e6e669a3930e11df02976f52962c68f909c0bb77cba5cfe923a1e336113"
    },
    "launch.py": {
        "bytes": 5632,
        "sha256": "968da4f46c6cf3ff5dd4f6900fc92f04796850e6ecbca071192e0ac3e9e859b0"
    },
    "qualify.py": {
        "bytes": 19536,
        "sha256": "2a0237b51a27c42ea1c9c42a34288c13c39c2bbff4dad2e78b06cdfbdf88fe68"
    }
}
FILES = tuple(PARENT_PINS)
_ROUTES = ((221,1,7,7),(218,1,1,9),(2300,1,11,7),(2300,1,7,7),(217,3,7,7),(221,3,7,7))


def need(ok,reason):
    if not ok:
        raise ValueError("direct104 complete source: "+reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def module(path,label,expected=None):
    raw = path.read_bytes()
    need(expected is None or identity(raw) == expected,"whole pinned complete source")
    spec = importlib.util.spec_from_file_location(label,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes() == raw,"complete source unchanged during actual import")
    return value


def definitions(raw):
    tree = ast.parse(raw)
    return {node.name:b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
            for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}


def whole_inverses(ledger):
    need(ledger["schema"] == "heptatorch.typed-triangle-direct-ieee.native104-source.v1"
         and ledger["cases"] == 104 and ledger["sessions"] == 16 and ledger["backwards"] == 832
         and ledger["main_cases"] == 96 and ledger["migration_cases"] == 8
         and ledger["functions"] == 2462 and ledger["units_read_from_actual_planner"] is True
         and ledger["noncontiguous_public_view_refusals"] == 480
         and set(ledger["whole_files"]) == set(FILES),"complete declared new population and source census")
    proofs = {}
    for name in FILES:
        row = ledger["whole_files"][name]
        old,current = (FROZEN/name).read_bytes(),(HERE/name).read_bytes()
        need(row["original"]["path"] == (FROZEN/name).relative_to(ROOT).as_posix()
             and row["current"]["path"] == (HERE/name).relative_to(ROOT).as_posix()
             and identity(old) == PARENT_PINS[name] == {key:row["original"][key] for key in ("bytes","sha256")}
             and identity(current) == {key:row["current"][key] for key in ("bytes","sha256")},
             "entire actual parent and receiving file identities")
        value = old.decode()
        for edit in row["edits"]:
            need(set(edit) == {"before","after","count"} and edit["before"] and edit["after"]
                 and edit["before"] != edit["after"] and type(edit["count"]) is int and edit["count"] > 0
                 and value.count(edit["before"]) == edit["count"],"exact complete source forward census")
            value = value.replace(edit["before"],edit["after"])
        need(value.encode() == current,"every byte of actual current source reproduced")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"]) == edit["count"],"exact complete source inverse census")
            value = value.replace(edit["after"],edit["before"])
        need(value.encode() == old,"every complete original predicate recovered")
        compile(current,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        proofs[name] = dict(original=PARENT_PINS[name],current=identity(current),edits=len(row["edits"]),
                           whole_forward=True,whole_inverse=True)
    return proofs


def original_predicates():
    old = definitions((FROZEN/"program.py").read_bytes())
    current = definitions((HERE/"program.py").read_bytes())
    changed = {name for name in old if current.get(name) != old[name]}
    need(changed == {"setup","repeated_getters","backward","domain_controls","execute","predicate_modules"}
         and set(current)-set(old) == {"direct_public_view_controls"}
         and not set(old)-set(current),
         "only explicit direct graph, caller, route and population functions differ")
    old_observer = (FROZEN/"observer.py").read_bytes()
    new_observer = (HERE/"observer.py").read_bytes()
    previous,after = definitions(old_observer),definitions(new_observer)
    need(set(previous) == set(after) and all(previous[name] == after[name] for name in previous if name != "Memory"),
         "all complete eight-table ownership, snapshot comparison and102 corruption functions remain unchanged")
    def methods(raw):
        tree = ast.parse(raw)
        cls = next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name == "Memory")
        return {node.name:b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
                for node in cls.body if isinstance(node,ast.FunctionDef)}
    before,after = methods(old_observer),methods(new_observer)
    need(set(before) == set(after)
         and {name for name in before if before[name] != after[name]} == {"layout","validate_descriptor"},
         "only explicit complete geometry projection and role admission change; all raw Owner methods retained")
    return dict(whole_program_functions_unchanged=sorted(set(old)-changed),
                explicit_changed_program_functions=sorted(changed),
                whole_Owner_functions_unchanged=sorted(set(previous)-{"Memory"}),
                whole_Owner_methods_unchanged=sorted(set(before)-{"layout","validate_descriptor"}),
                complete_102_actual_byte_controls_unchanged=True)


def wire_abi(program):
    need(program.wire is program.original_replay.s.wire
         and program.wire.Payload is program.original.s.wire.Payload,
         "one complete original live/replay Payload class")
    records,bytes_count,payloads,public_views = [],0,0,0
    for row in program.fixtures.cases():
        commands = [program.s.create(row["input"]),(202,1,1,program.wire.reference(1),0,0,0,0)]
        commands.extend(program.s.create(value) for value in [*row["seeds"],row["compat_seed"]])
        commands.extend((60011,2,value["action"],101,int(value["diagonal"])&program.MASK,0,0,0)
                        for value in row["triangles"])
        commands.extend((row["backward_opcodes"][index],3,1,303,202,1,0,0) for index in range(8))
        nonC = row["layout"] not in ("contiguous_exact","contiguous_offset")
        if nonC:
            geometry = program.geometry(row,row["input"])
            commands.extend((opcode,version,action,101,program.wire.Payload(geometry),len(geometry),0,0)
                            for opcode,version,action,status in _ROUTES)
            public_views += len(_ROUTES)
        items = [value for command in commands for value in command if isinstance(value,program.wire.Payload)]
        need(len(items) == 8+6*int(nonC)
             and all(isinstance(value,program.original_replay.s.wire.Payload) for value in items),
             "every complete source, seed and public geometry uses the actual shared Payload ABI")
        packet = program.wire.packet(commands)
        need(packet == program.original_replay.s.wire.packet(commands),
             "entire original request serializer without a projection")
        records.append(dict(id=row["id"],packet=identity(packet)))
        bytes_count += len(packet)
        payloads += len(items)
    need(len(records) == 104 and public_views == 480,"all104 raw input packets and480 distinct-domain controls")
    return dict(cases=104,complete_request_bytes=bytes_count,actual_payload_instances=payloads,
                full_packet_identities_sha256=program.fixtures.digest(records),public_view_controls=480,
                expected_public_view_routes=_ROUTES,host_opcode_translation=False)


def workflow_inverse():
    path = HERE/"native-workflow-edits.json"
    raw = path.read_bytes()
    ledger = json.loads(raw)
    base_path = ROOT/".github/workflows/hia-nested-options-int32-public-ad-direct-ieee.yml"
    old_path = ROOT/".github/workflows/hia-typed-triangle-native.yml"
    current_path = ROOT/".github/workflows/hia-typed-triangle-direct-ieee-native.yml"
    base,old,current = base_path.read_bytes(),old_path.read_bytes(),current_path.read_bytes()
    need(identity(base) == dict(bytes=270244,sha256="198e692ab4eefc5ce2f43207f2e0b9ef9ad6b70c5ce0322dff148701b93452cf")
         and identity(old) == dict(bytes=226438,sha256="5dbf72358e84080b5c3741e3b446bc2c7446c744fa58b5f2cccabcac8c5e0d21")
         and ledger["schema"] == "heptatorch.directieee2462.complete-native-workflow-inverse.v1"
         and ledger["original"] == identity(base) and ledger["current"] == identity(current)
         and ledger["original_assertions"] == 1835,
         "entire current2462 mapped/CFG cold workflow and frozen complete3104 workflow")
    def edited(source,edits,inverse=False):
        for edit in reversed(edits) if inverse else edits:
            before,after = edit["before"].encode(),edit["after"].encode()
            if inverse:
                before,after = after,before
            need(before and after and before != after and type(edit["count"]) is int
                 and edit["count"] > 0 and source.count(before) == edit["count"],
                 "whole workflow literal edit census")
            source = source.replace(before,after)
        return source
    need(edited(base,ledger["edits"]) == current and edited(current,ledger["edits"],True) == base,
         "all1835 original cold/source assertions and every inherited statement recover byte-for-byte")
    components = {}
    for name,row in ledger["original_native_components"].items():
        before,after = row["before"].encode(),row["after"].encode()
        need(old.count(before) == current.count(after) == 1
             and edited(before,row["edits"]) == after and edited(after,row["edits"],True) == before,
             "entire original private reference/numerical/process component recovered: "+name)
        components[name] = dict(original=identity(before),current=identity(after),edits=len(row["edits"]),
                               whole_forward=True,whole_inverse=True)
    need(set(components) == {"source_preflights","numeric_private_and_final_steps"}
         and path.read_bytes() == raw and base_path.read_bytes() == base
         and old_path.read_bytes() == old and current_path.read_bytes() == current,
         "all complete source, bootstrap, archive and private/numerical workflow bytes unchanged")
    return dict(original=identity(base),current=identity(current),outer_edits=len(ledger["edits"]),
                original_assertions=1835,original_native_components=components,whole_source_inverses=True)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"unoptimized host Python -I -S -B")
    path = HERE/"native-source-edits.json"
    raw = path.read_bytes()
    ledger = json.loads(raw)
    whole = whole_inverses(ledger)
    workflow = workflow_inverse()
    preserved = original_predicates()
    rejected = []
    for name in FILES:
        bad = copy.deepcopy(ledger)
        bad["whole_files"][name]["current"]["sha256"] = "0"*64
        try:
            whole_inverses(bad)
        except ValueError:
            rejected.append(name)
        else:
            raise ValueError("corrupt full receiving source was accepted")
    need(len(rejected) == 6,"all six entire execution/Owner source corruptions rejected")
    regression = module(COMMON/"native_check.py","direct104_complete_regression_source_check",
        dict(bytes=13685,sha256="8552d618811f86bf1e051f6f42c711bcf009c6fc7f943a9a8c3635142509abfe"))
    original = regression.check()
    reference = module(HERE.parent/"typed_triangle_direct_ieee_reference_v1/reference_check.py",
        "direct104_entire_current_and_frozen_reference_source_check",
        dict(bytes=8283,sha256="7ff106361fb575bd6e1625f8526cc6c28ab105279d2de36da6fa5cfe995b437d"))
    actual_reference = reference.check()
    need(actual_reference["status"] == "PASS_COMPLETE_DIRECT_IEEE104_REFERENCE_SOURCE_AND_MODEL_CONTROLS",
         "all published reference sources, entire original192 inputs and every independent raw16 model control")
    native = module(HERE/"native.py","direct104_actual_native_preflight")
    program,admission = native.program,native.program.admission
    census = program.predicate_census(program)
    inputs = admission.reference.Inputs()
    producers = admission.source_inventory(inputs)
    for source in admission.producer_paths():
        if source.suffix == ".py":
            compile(inputs.read(source),str(source),"exec",dont_inherit=True,optimize=0)
    source_wire = admission.leaf_wire_abi(inputs)
    need(source_wire["opcode"] == 202 and source_wire["host_opcode_translation_used"] is False,
         "complete original source and actual raw wire202 without a logical164 adapter")
    wire = wire_abi(program)
    recipes = program.fixtures.cases()
    plan = program.fixtures.session_plan()
    need(len(recipes) == 104 and len(plan) == 16 and [len(row) for row in plan] == [8]*12+[2]*4
         and sum(plan,[]) == list(range(104)) and program.fixtures.coverage(recipes)["backward_calls"] == 832,
         "every declared actual native case belongs to exactly one current child")
    for name in ("result_name","target_name","terminal_names","phase_names"):
        need(getattr(program.fixtures,name) is getattr(program.fixtures.original,name),
             "the actual unchanged whole original recipe/lifetime callable remains bound")
    node = next(node for node in ast.parse((HERE/"program.py").read_bytes()).body
                if isinstance(node,ast.FunctionDef) and node.name == "direct_public_view_controls")
    route_node = next(node.value for node in ast.walk(node) if isinstance(node,ast.Assign)
                      and len(node.targets) == 1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id == "routes")
    need(ast.literal_eval(route_node) == _ROUTES,
         "actual public-view command table preserves the distinct218 status9 and all five status7 entries")
    frozen_check = regression.module(FROZEN/"native_check.py","direct104_original_actual_CodeType_controls",
        dict(bytes=20561,sha256="082ff6d1c9292a85b9c4ff9c1d5f1770edad537959ea960091664d4660a93e0a"))
    replacements = frozen_check.changed_code_controls(program)
    constants = program.predicates.code_constant_controls()
    stability = program.predicates.code_reference_stability()
    modules = {name:module(HERE/(name+".py"),"direct104_actual_"+name)
               for name in ("replay","launch","qualify")}
    entries = {name:program.predicates.assert_actual_module(value)
               for name,value in dict(native=native,**modules).items()}
    stages = modules["launch"].stages(Path("/binary"),Path("/candidate"),Path("/reference"),Path("/output"))
    need([row[0] for row in stages] == ["native","replay"] and [row[3] for row in stages] == [7200,7200],
         "complete live and pure replay entries with explicit original host process limits")
    need(program.predicate_census(program) == census and path.read_bytes() == raw
         and inputs.recheck() == {str((ROOT/path).resolve(strict=True)):fact for path,fact in producers.items()},
         "all complete actual source bytes and every real predicate remain unchanged")
    return dict(status="PASS_COMPLETE_DIRECT_IEEE2462_104_AND_OLD3104_NATIVE_SOURCE_CONTROLS",
        cases=104,direct_cases=96,migration_cases=8,native_sessions=16,backwards=832,lifetime_phases=1664,
        noncontiguous_public_view_refusals=480,remaining_original_refusals=16,
        full_regression_source_controls=original,full_reference_source_controls=actual_reference,
        whole_current_source_inverses=whole,complete_workflow_inverse=workflow,
        complete_original_predicate_regions=preserved,
        actual_source_corruptions_rejected=rejected,actual_wire=wire,actual_leaf_wire_source=source_wire,
        actual_predicates=census,actual_entry_predicates=entries,real_CodeType_replacement_controls=replacements,
        complete_CodeType_constant_controls=constants,complete_CodeType_reference_stability=stability,
        complete_producers=producers,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,
        public_noncontiguous_view_success_qualified=False,numerical_qualification_transferred=False,
        entire_native_and_physical_and_private_reference_gates_still_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in ("status","cases","native_sessions","backwards",
        "lifetime_phases","noncontiguous_public_view_refusals","remaining_original_refusals",
        "native_executed","Torch_executed")},sort_keys=True))


if __name__ == "__main__":
    main()
