"""Reuse the entire original process/private/cold coordinator with an explicit comparison-only population."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "1ce8e8f0e053cdd5415a531e936a9620b9b800cc382d11ee184565ec9451c729"
ORIGINAL_SHA = "e15b0700f8686b3b5ab3fe7703c214a66c4aba3e65cddaba448e9cc69f1ac8ec"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    found = {}
    def visit(body,prefix):
        for node in body:
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                name = ".".join((*prefix,node.name))
                need(name not in found,"one complete declared function")
                found[name] = b"".join(lines[node.lineno-1:node.end_lineno])
                visit(node.body,(*prefix,node.name))
            elif isinstance(node,ast.ClassDef):
                visit(node.body,(*prefix,node.name))
    visit(ast.parse(raw).body,())
    return found


def apply(original, ledger):
    need(identity(original) == ledger["original"],"the entire fixed original coordinator")
    current,positions = original,[]
    for item in ledger["edits"]:
        a,b,count = item["before"].encode(),item["after"].encode(),item["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "every exact whole-coordinator source context")
        cursor = 0
        for _ in range(count):
            at = current.index(a,cursor)
            positions.append((at,a,b))
            current = current[:at]+b+current[at+len(a):]
            cursor = at+len(b)
    inverse = current
    for at,a,b in reversed(positions):
        need(inverse[at:at+len(b)] == b,"each complete original coordinator inverse offset")
        inverse = inverse[:at]+a+inverse[at+len(b):]
    need(inverse == original and identity(current) == ledger["derived"],
         "whole original source restored and exact independent comparison target reached")
    before,after = definitions(original),definitions(current)
    preserved = {}
    for name in ledger["preserved_complete_functions"]:
        need(before[name] == after[name],"entire original function retained: "+name)
        preserved[name] = identity(before[name])
    need(len(preserved) == 9,"all original supervision, diagnosis, private and file-custody helpers")
    compile(current,str(ROOT / ledger["original_path"])+":independent-comparison2444","exec",
            dont_inherit=True,optimize=0)
    return current,preserved


def derive():
    raw = (HERE / "source-edits.json").read_bytes()
    need(identity(raw)["sha256"] == LEDGER_SHA,"whole fixed independent population ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.compare2444.independent-coordinator-source.v1"
         and ledger["original"]["sha256"] == ORIGINAL_SHA
         and ledger["whole_original_source_inverse"]
         and ledger["whole_original_numerical_block_replaced_explicitly"]
         and not ledger["old_original_numerical_population_qualification_transferred"]
         and ledger["complete_comparison_stages"] == 12 and ledger["complete_private_gates"] == 2,
         "explicit twelve-stage scope without inheriting original numerical qualification")
    parent = ROOT / ledger["original_path"]
    original = parent.read_bytes()
    derived,preserved = apply(original,ledger)
    need(parent.read_bytes() == original and (HERE / "source-edits.json").read_bytes() == raw,
         "entire source and ledger stable throughout derivation")
    proof = dict(schema="heptatorch.compare2444.complete-coordinator-inverse.v1",
        original_path=ledger["original_path"],original=identity(original),derived=identity(derived),
        ledger=identity(raw),literal_edits=ledger["edits"],unchanged_complete_functions=preserved,
        complete_original_source_inverse=True,whole_original_stage_supervisor_retained=True,
        whole_original_private_census_and_before_after_gates_retained=True,
        whole_original_cold_pair_and_complete_inputs_finally_retained=True,
        independent_comparison_stages=12,private_reference_gates=2,
        other_original_numerical_populations_executed=False,
        original_numerical_qualification_transferred=False,source_only=True)
    return original,derived,proof


def module(location):
    location = Path(location).resolve(strict=True)
    _,derived,proof = derive()
    value = types.ModuleType("complete_independent_comparison2444")
    value.__file__ = str(location)
    value._COMPARISON_DRIVER_DERIVATION = proof
    exec(compile(derived,str(ROOT / proof["original_path"])+":independent-comparison2444","exec",
                 dont_inherit=True,optimize=0),value.__dict__)
    return value,proof


def execute(location):
    need(__debug__,"unoptimized complete independent coordinator")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output",type=Path,required=True)
    arguments,_ = parser.parse_known_args()
    location = Path(location).resolve(strict=True)
    original,derived,proof = derive()
    helper,wrapper = Path(__file__).read_bytes(),location.read_bytes()
    value,actual_proof = module(location)
    need(actual_proof == proof,"the actual complete executed driver equals the admitted derivation")
    try:
        value.main()
    finally:
        need(derive() == (original,derived,proof)
             and Path(__file__).read_bytes() == helper and location.read_bytes() == wrapper,
             "every original/derived coordinator byte stable through the complete run")
        if arguments.output.is_dir():
            for name,raw in (("original-coordinator.py",original),("derived-coordinator.py",derived),
                             ("coordinator-wrapper.py",wrapper),("coordinator-constructor.py",helper),
                             ("coordinator-source-inverse.json",
                              (json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())):
                with (arguments.output / name).open("xb") as stream:
                    stream.write(raw)
