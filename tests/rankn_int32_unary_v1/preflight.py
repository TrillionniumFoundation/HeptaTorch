#!/usr/bin/env python3
"""Check whole-source inverses and preserved geometry without executing Torch or HIA."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check(inputs=None):
    source = load(HERE / "sources.py", "unary_preflight_complete_sources")
    proof = source.check(inputs)
    need = source.need
    old = load(ROOT / "tests/rankn_i64_unary/cases.py", "unary_original_i64_input_population")
    new = load(HERE / "cases.py", "unary_extended_int32_input_population")
    original, derived = old.cases(), new.cases()
    need(len(original) == len(derived) == 1295
         and old.ACTIONS == new.ACTIONS == {1:"neg",2:"abs",3:"sign",4:"bitwise_not"},
         "both complete input populations and all four original operations")
    need(old.MASK == new.MASK == (1 << 64)-1
         and old.MIN == -(1 << 63) and old.MAX == (1 << 63)-1
         and new.MIN == -(1 << 31) and new.MAX == (1 << 31)-1,
         "only numerical values narrow; command and geometry words remain full64bit")
    numerical_boundaries = {
        -(1 << 63):-(1 << 31), -(1 << 63)+1:-(1 << 31)+1,
        (1 << 63)-1:(1 << 31)-1, (1 << 63)-2:(1 << 31)-2,
    }
    words = 0
    huge = []
    for left, right in zip(original, derived):
        need(set(left) == set(right), "complete original recipe field census")
        need({key:value for key,value in left.items() if key not in ("dtype","width","physical_hex")} ==
             {key:value for key,value in right.items() if key not in ("dtype","width","physical_hex")},
             "every original id/order/rank/layout/shape/stride/offset/Storage extent retained")
        need((left["dtype"],left["width"],right["dtype"],right["width"]) == (2,8,7,4),
             "explicit numerical dtype transition only")
        before, after = bytes.fromhex(left["physical_hex"]), bytes.fromhex(right["physical_hex"])
        need(len(before) == 8*left["storage_elements"]
             and len(after) == 4*right["storage_elements"], "complete physical Storage in both widths")
        expected = bytearray()
        for at in range(0,len(before),8):
            value = int.from_bytes(before[at:at+8],"little",signed=True)
            mapped = numerical_boundaries.get(value,value)
            expected.extend((mapped & ((1 << 32)-1)).to_bytes(4,"little"))
            words += 1
        need(bytes(expected) == after, "all physical input words narrow with declared numerical extrema")
        left_wire,right_wire = old.geometry(left),new.geometry(right)
        need(left_wire[8:] == right_wire[8:]
             and left_wire[:8] == (2).to_bytes(8,"little")
             and right_wire[:8] == (7).to_bytes(8,"little"),
             "entire original64bit wire geometry unchanged except dtype")
        if left["layout"] == "huge-empty":
            huge.append(left["id"])
    need(len(huge) == 32
         and {len(row["shape"]) for row in derived} == set(range(65))
         and any((1 << 63)-1 in row["strides"] for row in derived),
         "all original ranks0through64, maximum strides and32 huge-empty layouts")
    live = {}
    module_paths = {
        "i64_native":ROOT / "tests/rankn_i64_unary/run.py",
        "i64_replay":ROOT / "tests/rankn_i64_unary/replay.py",
        "i64_controls":ROOT / "tests/rankn_i64_unary/reader_controls.py",
        "i64_support":ROOT / "tests/rankn_i64_reduce/qualify.py",
        "i64_wire":ROOT / "tests/rankn_i64_reduce/replay.py",
        "int32_native":HERE / "run.py", "int32_replay":HERE / "replay.py",
        "int32_controls":HERE / "reader_controls.py",
        "int32_support":HERE / "support.py", "int32_wire":HERE / "wire.py",
    }
    for name,path in module_paths.items():
        module = load(path,"unary_complete_live_"+name)
        live[name] = source.live_code(module,path)
    need(live["i64_native"]["source"] ==
         proof["complete_original_I64_sources"]["tests/rankn_i64_unary/run.py"],
         "real original I64 numerical entry remains the entire physical original")
    ledger = json.loads((HERE / "source-edits.json").read_text())
    controls = []
    def reject(label, thunk):
        try:
            thunk()
        except (AssertionError, ValueError, KeyError, SyntaxError):
            controls.append(label)
        else:
            raise AssertionError("whole-source admission accepted changed producer: "+label)
    for name,item in ledger["files"].items():
        original_raw = (ROOT / item["path"]).read_bytes()
        derived_raw = (HERE / name).read_bytes()
        reject(name+":changed-original",
               lambda original_raw=original_raw,derived_raw=derived_raw,item=item:
                   source.verify_derivation(original_raw+b"\n",derived_raw,item))
        reject(name+":changed-derived",
               lambda original_raw=original_raw,derived_raw=derived_raw,item=item:
                   source.verify_derivation(original_raw,derived_raw+b"\n",item))
    observer = ledger["observer"]
    a = (ROOT / observer["original_path"]).read_bytes()
    b = (ROOT / observer["path"]).read_bytes()
    reject("observer:changed-original",lambda:source.verify_derivation(a+b"\n",b,observer))
    reject("observer:changed-derived",lambda:source.verify_derivation(a,b+b"\n",observer))
    need(len(controls) == 20 and len(set(controls)) == 20,
         "all twenty original/derived whole-source mutation controls rejected")
    need(source.check(inputs) == proof, "complete source proof remains stable after all imports and controls")
    return dict(schema="heptatorch.int32-unary.source-preflight.v1",
        status="PASS_COMPLETE_INT32_AND_I64_UNARY_SOURCE_PREFLIGHT",
        complete_source_proof=proof, Python_sources=14,
        complete_live_producers=live, inputs_per_dtype=1295, unary_calls_per_dtype=5180,
        original_geometry_recipes_preserved=1295, physical_input_words_checked=words,
        huge_empty_inputs_preserved=huge, full64bit_wire_and_geometry_preserved=True,
        source_controls_rejected=controls, native_executed=False,
        actual_Torch_executed=False, old_numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    result = check()
    raw = json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(raw)
    print(json.dumps(result,sort_keys=True,allow_nan=False))


if __name__ == "__main__":
    main()
