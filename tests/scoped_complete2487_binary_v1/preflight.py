#!/usr/bin/env python3
"""Check complete binary source inverses and every original geometry before native execution."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def functions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name:b"".join(lines[node.lineno-1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}


def check(inputs=None):
    source = load(HERE / "sources.py","complete_binary_preflight_sources")
    proof = source.check(inputs)
    need = source.need
    frozen2483_path = ROOT / "tests/canonical_leaf2483_binary_v1/preflight.py"
    need(source.identity(frozen2483_path.read_bytes()) == dict(bytes=12808,
         sha256="804ada615c35b1e9679a188ca6ae86365aa7f54817128fbbbcd3742e204be16d"),
         "the entire immutable original2483 binary preflight")
    frozen2483 = load(frozen2483_path, "legacy_session_complete_original2483_binary_preflight")
    frozen2483_check = frozen2483.check(inputs)
    need(frozen2483_check["complete_source_proof"] == proof["complete_frozen2483_source_proof"]
         and frozen2483_check["Python_sources"] == 21
         and len(frozen2483_check["source_controls_rejected"]) == 32
         and len(frozen2483_check["receiving_source_controls_rejected"]) == 44
         and len(frozen2483_check["complete_CLI_main_guards"]) == 16
         and not frozen2483_check["native_executed"] and not frozen2483_check["actual_Torch_executed"],
         "every complete immediately preceding binary source, input population and source-damage control executes")
    legacy_path = ROOT / "tests/legacy_autograd_session_binary_v1/preflight.py"
    need(source.identity(legacy_path.read_bytes()) == dict(bytes=14034,
         sha256="539f0fc0857bbf22c45b0e270099e3af997c083c73729085f9e8e27b95661e14"),
         "the entire immutable immediate legacy2487 binary preflight")
    legacy_module = load(legacy_path, "guarded2487_complete_original_legacy_binary_preflight")
    legacy_check = legacy_module.check(inputs)
    need(legacy_check["complete_source_proof"] == proof["complete_frozen_legacy2487_source_proof"]
         and legacy_check["complete_frozen2483_source_preflight"] == frozen2483_check
         and legacy_check["Python_sources"] == 21
         and len(legacy_check["source_controls_rejected"]) == 32
         and len(legacy_check["receiving_source_controls_rejected"]) == 44
         and len(legacy_check["complete_CLI_main_guards"]) == 16
         and legacy_check["input_pairs_per_dtype"] == 2559
         and legacy_check["binary_calls_per_dtype"] == 7677
         and not legacy_check["native_executed"] and not legacy_check["actual_Torch_executed"],
         "every complete legacy binary population, original source control and entire historical source preflight")
    frozen2440 = load(ROOT / "tests/typed_triangle_int32_binary_v1/preflight.py",
                      "canonical2483_full_original2440_binary_preflight")
    frozen2440_check = frozen2440.check(inputs)
    need(frozen2440_check["complete_source_proof"] == proof["complete_frozen2440_source_proof"]
         and len(frozen2440_check["source_controls_rejected"]) == 32
         and len(frozen2440_check["receiving_source_controls_rejected"]) == 42
         and len(frozen2440_check["complete_CLI_main_guards"]) == 15,
         "every complete original2440 numerical/Owner source predicate and original rejection control executes")
    old = load(ROOT / "tests/rankn_i64_default_binary/cases.py","complete_binary_original_recipes")
    new = load(HERE / "cases.py","complete_binary_int32_recipes")
    originals,derived = old.cases(),new.cases()
    need(len(originals) == len(derived) == 2559
         and old.ACTIONS == new.ACTIONS == {1:"add",2:"sub",3:"mul"},
         "every original2559 paired fixture and all three operations")
    need(old.MASK == new.MASK == (1 << 64)-1
         and (old.MIN,old.MAX) == (-(1 << 63),(1 << 63)-1)
         and (new.MIN,new.MAX) == (-(1 << 31),(1 << 31)-1)
         and new.GEOMETRY_MAX == (1 << 63)-1,
         "signed Int32 numerical boundaries and intact64bit wire and geometry")
    boundaries = {-(1 << 63):-(1 << 31),-(1 << 63)+1:-(1 << 31)+1,
                  (1 << 63)-1:(1 << 31)-1,(1 << 63)-2:(1 << 31)-2}
    words = 0
    widest_stride = 0
    for original,current in zip(originals,derived):
        need(set(original) == set(current)
             and {k:v for k,v in original.items() if k not in ("left","right")} ==
                 {k:v for k,v in current.items() if k not in ("left","right")},
             "complete original pair ids, rank, pattern, mode and alias relation retained")
        for side in ("left","right"):
            a,b = original[side],current[side]
            need(set(a) == set(b)
                 and {k:v for k,v in a.items() if k not in ("dtype","width","physical_hex")} ==
                     {k:v for k,v in b.items() if k not in ("dtype","width","physical_hex")},
                 "every original operand shape, stride, offset and physical extent retained")
            need((a["dtype"],a["width"],b["dtype"],b["width"]) == (2,8,7,4),
                 "only data dtype and element width change")
            raw_a,raw_b = bytes.fromhex(a["physical_hex"]),bytes.fromhex(b["physical_hex"])
            need(len(raw_a) == 8*a["storage_elements"]
                 and len(raw_b) == 4*b["storage_elements"],"complete physical input Storage at both widths")
            expected = bytearray()
            for at in range(0,len(raw_a),8):
                value = int.from_bytes(raw_a[at:at+8],"little",signed=True)
                value = boundaries.get(value,value)
                expected.extend((value & ((1 << 32)-1)).to_bytes(4,"little"))
                words += 1
            need(bytes(expected) == raw_b,"every physical input word follows the explicit signed boundary map")
            wa,wb = old.geometry(a),new.geometry(b)
            need(wa[8:] == wb[8:] and wa[:8] == (2).to_bytes(8,"little")
                 and wb[:8] == (7).to_bytes(8,"little"),
                 "all original64bit geometry bytes preserved except dtype")
            widest_stride = max([widest_stride,*b["strides"]])
    need({r["rank"] for r in derived} == set(range(65))
         and widest_stride == (1 << 63)-1
         and sum(r["id"].startswith("extra-") for r in derived) == 158,
         "all ranks0through64, all158 layout additions and full signed64bit stride boundary")
    old_huge = load(ROOT / "tests/rankn_i64_default_binary/huge_empty_reference.py","binary_original_huge_recipes")
    new_huge = load(HERE / "huge_empty_reference.py","binary_int32_huge_recipes")
    need(old_huge.CASES == new_huge.CASES and len(new_huge.CASES) == 6,
         "all six original huge-empty input constructions and their exact64bit strides")
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    preserved = {}
    for name in ("i64_qualify.py","i64_geometry_control.py"):
        entry = ledger["files"][name]
        before = functions((ROOT / entry["path"]).read_bytes())
        after = functions((HERE / name).read_bytes())
        need(set(before) == set(after),"all original I64 function entries remain present")
        matches = {}
        for function in before.keys()-{"main"}:
            need(before[function] == after[function],"complete original I64 numerical/Owner body: "+function)
            matches[function] = source.identity(before[function])
        preserved[name] = matches
    live = {}
    selected = {
        "int32_native":HERE / "qualify.py",
        "i64_native_current_admission":HERE / "i64_qualify.py",
        "int32_replay":HERE / "replay.py",
        "i64_replay":ROOT / "tests/rankn_i64_default_binary/replay.py",
        "int32_support":HERE / "support.py",
        "i64_support":ROOT / "tests/rankn_i64_reduce/qualify.py",
        "int32_wire":HERE / "wire.py",
        "i64_wire":ROOT / "tests/rankn_i64_reduce/replay.py",
        "int32_geometry":HERE / "geometry_control.py",
        "i64_geometry":HERE / "i64_geometry_control.py",
        "int32_geometry_comparison":HERE / "compare_huge_empty.py",
        "i64_geometry_comparison":HERE / "i64_compare_huge_empty.py",
        "original_tensor_support":ROOT / "tests/rankn_tensor/qualify.py",
    }
    for name,path in selected.items():
        value = load(path,"binary_complete_live_"+name)
        live[name] = source.live_code(value,path)
    controls = []
    def reject(label,call):
        try:
            call()
        except (AssertionError,ValueError,KeyError,SyntaxError):
            controls.append(label)
        else:
            raise AssertionError("changed full producer admitted: "+label)
    for name,item in ledger["files"].items():
        a,b = (ROOT / item["path"]).read_bytes(),(HERE / name).read_bytes()
        reject(name+":changed-original",lambda a=a,b=b,item=item:source.verify_derivation(a+b"\n",b,item))
        reject(name+":changed-derived",lambda a=a,b=b,item=item:source.verify_derivation(a,b+b"\n",item))
    observer = ledger["observer"]
    a,b = (ROOT / observer["original_path"]).read_bytes(),(ROOT / observer["path"]).read_bytes()
    reject("observer:changed-original",lambda:source.verify_derivation(a+b"\n",b,observer))
    reject("observer:changed-derived",lambda:source.verify_derivation(a,b+b"\n",observer))
    need(len(controls) == len(set(controls)) == 32,"all32 complete-source mutation controls rejected")
    receiver_ledger = json.loads((HERE / "receiver-edits.json").read_bytes())
    receiving_controls = []
    for name,item in receiver_ledger["files"].items():
        a,b = (ROOT / item["path"]).read_bytes(),(HERE / name).read_bytes()
        for side in ("original","derived"):
            try:
                source.verify_derivation(a + (b"\n" if side == "original" else b""),
                                         b + (b"\n" if side == "derived" else b""),item)
            except (AssertionError,ValueError,KeyError,SyntaxError):
                receiving_controls.append(name + ":" + side)
            else:
                raise AssertionError("changed full receiving source admitted: " + name)
    need(len(receiving_controls) == len(set(receiving_controls)) == 44,
         "all twenty-one complete receiving producers and their whole ledger reject both alterations")
    guard = ast.dump(ast.parse('if __name__ == "__main__":\n    main()\n').body[0],include_attributes=False)
    cli = {}
    for name in ledger["required_python"]:
        path = HERE / name
        tree = ast.parse(path.read_bytes())
        if not any(isinstance(node,ast.FunctionDef) and node.name == "main" for node in tree.body):
            continue
        need(isinstance(tree.body[-1],ast.If)
             and ast.dump(tree.body[-1],include_attributes=False) == guard,
             "every command-line producer actually invokes its full main: " + name)
        cli[name] = source.identity(path.read_bytes())
    need(len(cli) == 16,"all sixteen complete main-bearing binary scripts have effective CLI guards")
    frozen2378 = load(ROOT / "tests/rankn_int32_binary_layout_v1/preflight.py",
                      "complete_frozen2378_binary_preflight")
    frozen2378_check = frozen2378.check(inputs)
    need(frozen2378_check["complete_source_proof"] == proof["frozen2378_complete_source_proof"]
         and len(frozen2378_check["source_controls_rejected"]) == 32
         and len(frozen2378_check["receiving_source_controls_rejected"]) == 42,
         "all complete frozen2378 numerical source inverses and original controls remain active")
    frozen2379 = load(ROOT / "tests/rankn_int32_binary_empty_layout_v1/preflight.py",
                      "complete_frozen2379_binary_preflight")
    frozen2379_check = frozen2379.check(inputs)
    need(frozen2379_check["complete_source_proof"] == proof["frozen2379_complete_source_proof"]
         and len(frozen2379_check["source_controls_rejected"]) == 32
         and len(frozen2379_check["receiving_source_controls_rejected"]) == 42
         and len(frozen2379_check["complete_CLI_main_guards"]) == 15,
         "the entire frozen2379 admission, all complete inverses and all original controls remain active")
    frozen2413 = load(ROOT / "tests/capacity_layout_int32_binary_v1/preflight.py",
                      "complete_frozen2413_binary_preflight")
    frozen2413_check = frozen2413.check(inputs)
    need(frozen2413_check["complete_source_proof"] == proof["frozen2413_complete_source_proof"]
         and len(frozen2413_check["source_controls_rejected"]) == 32
         and len(frozen2413_check["receiving_source_controls_rejected"]) == 42
         and len(frozen2413_check["complete_CLI_main_guards"]) == 15,
         "the entire frozen2413 admission and all original numeric/Owner/geometry/resource controls remain active")
    need(source.check(inputs) == proof,"all complete original/derived sources unchanged after every import and control")
    return dict(schema="heptatorch.scoped-complete2487.binary-complete-source-preflight.v1",
        status="PASS_COMPLETE_INT32_AND_I64_BINARY_SOURCE_PREFLIGHT",
        complete_source_proof=proof,Python_sources=21,complete_live_producers=live,
        complete_original_I64_nonmain_functions_preserved=preserved,
        input_pairs_per_dtype=2559,binary_calls_per_dtype=7677,
        original_geometry_pairs_preserved=2559,physical_input_words_checked=words,
        huge_empty_inputs_preserved=new_huge.CASES,full64bit_wire_and_geometry_preserved=True,
        source_controls_rejected=controls,receiving_source_controls_rejected=receiving_controls,
        complete_CLI_main_guards=cli,full_binary_compatibility_contract="HOLD",
        complete_frozen2378_source_preflight=frozen2378_check,
        complete_frozen2379_source_preflight=frozen2379_check,
        complete_frozen2413_source_preflight=frozen2413_check,
        complete_frozen2440_source_preflight=frozen2440_check,
        complete_frozen2483_source_preflight=frozen2483_check,
        complete_frozen_legacy2487_source_preflight=legacy_check,
        guarded_parent_and_candidate_four_cold_admission_required=True,
        every_current_local_physical_admission_retained=True,
        original_and_repaired_four_cold_admission_required=True,
        original2483_numerical_qualification_transferred=False,
        native_executed=False,actual_Torch_executed=False,
        old_numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    value = check()
    raw = json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(raw)
    print(json.dumps({key:value[key] for key in
        ("status","Python_sources","input_pairs_per_dtype","binary_calls_per_dtype",
         "original_geometry_pairs_preserved","physical_input_words_checked",
         "native_executed","actual_Torch_executed")},sort_keys=True))


if __name__ == "__main__":
    main()
