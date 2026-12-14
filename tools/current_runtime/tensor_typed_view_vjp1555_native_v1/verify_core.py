#!/usr/bin/env python3
"""Read and compile the frozen producer core; do not import/execute its modules."""
import ast
import hashlib
import json
from pathlib import Path
import sys

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def main():
    root = Path(sys.argv[1]).absolute()
    contract = json.loads((root/"producer-core-contract.json").read_bytes())
    need(contract["status"] == "INACTIVE_COMPLETE_CORE_REQUIRES_ACTUAL_ADMISSION",
         "inactive original source contract")
    bodies = {}
    python = []
    for relative, row in contract["files"].items():
        path = root/relative
        need(path.is_file() and not path.is_symlink(), "complete ordinary file "+relative)
        raw = path.read_bytes()
        need(identity(raw) == row, "whole frozen identity "+relative)
        bodies[relative] = raw
        if relative.endswith(".py"):
            tree = ast.parse(raw, filename=relative)
            compile(tree, relative, "exec", dont_inherit=True, optimize=0)
            python.append(dict(path=relative, top_level_functions=sum(
                isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) for node in tree.body),
                top_level_classes=sum(isinstance(node,ast.ClassDef) for node in tree.body)))
    for row in contract["whole_retained_files"]:
        need(identity(bodies[row["after_path"]]) == row["before_identity"]
             == row["after_identity"], "complete unchanged source "+row["after_path"])
    recipe_raw = bodies["frozen-recipes24.jsonl"]
    recipes = [json.loads(line) for line in recipe_raw.splitlines()]
    need(len(recipes) == 24 and [r["index"] for r in recipes] == list(range(24)),
         "whole original24 recipes")
    need(sum(r["implementation_domain"]=="supported" for r in recipes)==12
         and sum(r["implementation_domain"]=="unsupported" for r in recipes)==12,
         "original domain split")
    large = []
    def numbers(value, path):
        if isinstance(value,dict):
            for key,item in value.items():
                numbers(item,path+"."+key)
        elif isinstance(value,list):
            for index,item in enumerate(value):
                numbers(item,path+"["+str(index)+"]")
        elif type(value) is int and value > (1<<53):
            need(value == 9223372036854775807, "exact original64-bit stride, no float roundtrip")
            large.append(path)
    numbers(recipes,"recipes")
    need(large, "original large integer values are still present")
    for relative, raw in bodies.items():
        need((root/relative).read_bytes() == raw,
             "complete final source physical reread "+relative)
    report = dict(schema="heptatorch.typed-vjp1555.producer-core-local-parse.v1",
        status="PASS_WHOLE_FROZEN_BYTES_AND_PYTHON_COMPILE_ONLY",
        files=len(bodies), python=python, retained_whole_files=len(contract["whole_retained_files"]),
        original_recipes=24, exact_large_integer_locations=large,
        source_modules_imported_or_executed=False, Tensor=False, Torch=False,
        compiler=False, native=False, protocol_counts_executed=False)
    print(json.dumps(report,sort_keys=True,allow_nan=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
