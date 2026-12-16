#!/usr/bin/env python3
"""Source-only full contracts, transport inverse and raw-reader controls."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "tools/current_runtime/public_dtype_sysv_v1"
FILES = ("cases.py","elf.py","transport.py","reference.py","readback.py","check.py")
PINS = json.loads(r'''{"tools/current_runtime/public_dtype_sysv_v1/native-contract.json":{"bytes":11772,"sha256":"406427fc04d1464f5ae96af459077b74ef348d5ce61839e944b0907de46b57a2"},"tools/current_runtime/public_dtype_sysv_v1/build.py":{"bytes":19879,"sha256":"c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"},"tests/public_dtype_sysv_v1/cases.py":{"bytes":3968,"sha256":"98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f"},"tests/public_dtype_sysv_v1/elf.py":{"bytes":6549,"sha256":"0d15d5ec87d6274b008582cc6925fffb0bc88e4e4f797761319aec67796e787b"},"tests/public_dtype_sysv_v1/transport.py":{"bytes":2116,"sha256":"51ffbce7ccb944c417211774232cb093dd99b7f70ee7bbaeb47a03cf317f1087"},"tests/public_dtype_sysv_v1/reference.py":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"tests/public_dtype_sysv_v1/readback.py":{"bytes":20103,"sha256":"fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55"}}''')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw),sha256=sha(raw))


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def module(path,raw,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(Path(path).read_bytes() == raw,"complete checked source unchanged during import")
    return value


def definition(raw,name):
    nodes = [node for node in ast.parse(raw).body
             if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name == name]
    need(len(nodes) == 1,"one complete original/current definition: "+name)
    node = nodes[0]
    return "".join(raw.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode()


def check(upstream=None):
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "whole fixed source: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,"complete repeated source stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    profile = json.loads(read(TOOLS / "native-contract.json",
                             PINS["tools/current_runtime/public_dtype_sysv_v1/native-contract.json"]))
    for path,fact in PINS.items():
        read(ROOT / path,fact)
    for group in ("repository_sources","frozen_reference_sources","reference_official_evidence"):
        for path,fact in profile[group].items():
            read(ROOT / path,fact)
    need(profile["exports"] == ["heptatorch_can_cast","heptatorch_promote_types"]
         and profile["functions"] == 12 and profile["cold_builds"] == 2
         and profile["valid_raw_calls"] == 4418 and profile["invalid_raw_calls"] == 2310
         and profile["total_raw_calls_per_caller"] == 6728
         and profile["foreign_languages"] == ["C11","C++17"],
         "complete scalar ABI domain and both original foreign languages")
    upstream = None if upstream is None else Path(upstream).resolve(strict=True)
    if upstream is not None:
        for path,fact in profile["upstream_sources"].items():
            read(upstream / path,fact)
        read(upstream / "examples/hia_bootstrap/selfhost.hepta",
             dict(sha256=profile["compiler_source"]))
    need({path.name for path in HERE.glob("*.py")} == set(FILES)
         and {path.name for path in TOOLS.glob("*.py")} == {"build.py"},
         "exact six test and one build Python source census")
    cli = {"check.py","reference.py","readback.py","build.py"}
    for path in [HERE / name for name in FILES]+[TOOLS / "build.py"]:
        raw = read(path)
        tree = ast.parse(raw,filename=str(path))
        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords,"every required condition has its real reason")
        if path.name in cli:
            guards = [node for node in tree.body if isinstance(node,ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node,ast.Call)
                and isinstance(node.func,ast.Name) and node.func.id == "main"
                for node in ast.walk(guards[0])),"every subprocess CLI really executes its main")
    transport = profile["transport"]
    original = transport["original_source"].encode()
    current = definition(read(HERE / "transport.py"),"execute")
    need(identity(original) == transport["original_function"]
         and identity(current) == transport["current_function"],
         "whole original/current actual exec transport identities")
    if upstream is not None:
        source = read(upstream / transport["original_file"]["path"],
                      {key:transport["original_file"][key] for key in ("bytes","sha256")})
        need(definition(source,"execute") == original,"exact complete frozen upstream exec/owner implementation")
    value = original
    for edit in transport["edits"]:
        before,after = edit["before"].encode(),edit["after"].encode()
        need(value.count(before) == 1,"one complete explicit transport dependency adaptation")
        value = value.replace(before,after)
    need(value == current and len(transport["edits"]) == 4,
         "only four dependency bindings; process, limits, stdin and actual raw outputs unchanged")
    for edit in reversed(transport["edits"]):
        before,after = edit["before"].encode(),edit["after"].encode()
        need(value.count(after) == 1,"one complete transport inverse location")
        value = value.replace(after,before)
    need(value == original,"entire original transport restored byte for byte")
    build = module(TOOLS / "build.py",read(TOOLS / "build.py"),"public_dtype_sysv_source_build")
    need(build.PROFILE_SHA == sha(read(TOOLS / "native-contract.json"))
         and build.CORE == ROOT / "tools/current_runtime/public_dtype_rules_v1",
         "real build entrypoint binds final complete contract and unchanged original HIA")
    kernels = read(build.CORE / "kernels.hepta")
    exports = read(build.CORE / "exports.hepta")
    need(exports == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_public_dtype_rules\n"
         b"exports(heptatorch_can_cast,heptatorch_promote_types)\n"+kernels,
         "every complete frozen native function enters the real scalar export compilation")
    names = re.findall(rb"^fn ([A-Za-z0-9_]+)\(",kernels,re.M)
    need(len(names) == len(set(names)) == 12
         and all(name.encode() in names for name in profile["exports"])
         and b"readbuf" not in kernels and b"mutbuf" not in kernels and b"owned" not in kernels,
         "pure scalar HIA bodies with no Tensor-owner ABI substitution")
    cases = module(HERE / "cases.py",read(HERE / "cases.py"),"public_dtype_sysv_source_cases")
    rows = cases.requests()
    need(len(rows) == 6728 and rows[:4418] ==
         [(api,a,b) for api in range(2) for a in range(47) for b in range(47)]
         and sum(a >= 47 or b >= 47 for _,a,b in rows) == 2310
         and len(cases.INVALID) == 11 and len(set(cases.INVALID)) == 11,
         "all ordered public pairs followed by every raw invalid boundary class")
    c = cases.caller()
    need(b'heptatorch_can_cast(r->left, r->right)' in c
         and b'heptatorch_promote_types(r->left, r->right)' in c
         and b'extern "C" uint64_t heptatorch_dtype_abi_probe(void);' in c
         and b'__asm__ volatile("syscall"' in c and b"expected" not in c,
         "independent real typed callers contain inputs and output transport, no mathematical oracle")
    need(cases.wire() == b"".join(struct.pack("<3Q",*row) for row in rows),
         "all complete raw inputs preserve64-bit identifiers without float conversion")
    synthetic = b"".join(struct.pack("<5Q",i,api,a,b,0 if a < 47 and b < 47 else 1 << 32)
                         for i,(api,a,b) in enumerate(rows))
    need(len(cases.decode(synthetic)) == 6728,
         "source-only valid record shape; synthetic zeros are never a math expectation")
    controls = []
    changed = bytearray(synthetic)
    struct.pack_into("<Q",changed,8,1)
    controls.append(("wrong-api-order",bytes(changed)))
    controls.append(("truncated",synthetic[:-1]))
    for label,index,word in (("unknown-status",0,8 << 32),("non-bool",0,2),
                             ("invalid-promotion",2209,47),("invalid-id-success",4418,0)):
        changed = bytearray(synthetic)
        struct.pack_into("<Q",changed,index*40+32,word)
        controls.append((label,bytes(changed)))
    refused = []
    for label,raw in controls:
        try:
            cases.decode(raw)
        except ValueError:
            refused.append(label)
        else:
            raise ValueError("source raw-reader control accepted: "+label)
    need(len(refused) == 6,"all raw ABI shape/status/error controls rejected by the actual decoder")
    reference = module(HERE / "reference.py",read(HERE / "reference.py"),"public_dtype_sysv_source_reference")
    need(canonical(reference.ARTIFACT) == canonical(profile["reference_artifact"])
         and set(reference.current_sources()) == set(profile["frozen_reference_sources"]),
         "one exact full actual30186 successful archive and all23 complete frozen source dependencies")
    original_check_path = ROOT / "tests/public_dtype_reference_v1/check.py"
    original_check = module(original_check_path,read(original_check_path),
                            "public_dtype_sysv_frozen_reference_check")
    original_proof = original_check.check()
    need(original_proof["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_REFERENCE_SOURCE_ONLY"
         and original_proof["complete_cases"] == 30186,
         "whole original35 observer edits and16 workflow edits re-executed without predicate changes")
    for path,fact in original_proof["inputs"].items():
        read(path,fact)
    readback = module(HERE / "readback.py",read(HERE / "readback.py"),"public_dtype_sysv_source_readback")
    need(readback.same({"large":2**64-1,"parts":(0,1)},{"parts":[0,1],"large":2**64-1})
         and not readback.same({"large":2**64-1},{"large":2**64-2})
         and not readback.same({"a":True},{"a":1})
         and not readback.same({"a":1},{"b":1}),
         "complete JSON tuple/list equivalence retains types, every field and all64 integer bits")
    workflow = workflow_check(read,profile)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact,"all complete source inputs unchanged")
    need("torch" not in sys.modules,"all source checks remain independent of Torch execution")
    return dict(schema="heptatorch.public-dtype.scalar-sysv.source.v1",
        status="PASS_COMPLETE_PUBLIC_DTYPE_SYSV_SOURCE_ONLY",
        original_transport_inverse=True,transport_dependency_edits=4,
        original_reference=original_proof,whole_Python_files=7,workflow=workflow,
        raw_cases_per_language=6728,valid_pairs=4418,invalid_raw_cases=2310,
        raw_decoder_refusals=refused,actual_reference_from_frozen_artifact_required=True,
        upstream_complete_pins_verified=upstream is not None,
        no_generated_valid_math_oracle=True,native_executed=False,Torch_executed=False,
        public_Python_API_qualified=False,inputs=inputs)


def workflow_check(read,profile):
    path = ROOT / ".github/workflows/hia-public-dtype-sysv.yml"
    raw = read(path)
    text = raw.decode()
    matches = re.findall(r"^          pins = (\{[^\n]+\})$",text,re.M)
    need(len(matches) == 1,"one complete current SysV workflow source map")
    actual = json.loads(matches[0])
    expected = {}
    for group in ("repository_sources","frozen_reference_sources","reference_official_evidence"):
        expected.update({path:fact["sha256"] for path,fact in profile[group].items()})
    expected.update({path:fact["sha256"] for path,fact in PINS.items()})
    expected["tests/public_dtype_sysv_v1/check.py"] = sha(read(Path(__file__)))
    need(actual == expected and len(actual) == 39,"every complete frozen and current workflow source pin")
    for name,digest in actual.items():
        read(ROOT / name,dict(sha256=digest))
    checkout = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout_paths = [line.strip().strip("/") for line in checkout.splitlines()]
    archive_lines = re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M)
    need(len(archive_lines) == 1,"one complete explicit current workflow archive source list")
    archive_paths = json.loads(archive_lines[0])
    required = set(actual) | {"tests/public_dtype_reference_v1/workflow-edits.json",
                             ".github/workflows/hia-public-dtype-sysv.yml"}
    def covers(path,entries):
        return any(path == entry or path.startswith(entry.rstrip("/")+"/") for entry in entries)
    need(all(covers(name,checkout_paths) and covers(name,archive_paths) for name in required),
         "every fixed source and actual official reference report checked out and archived")
    need(text.count("tools/current_runtime/public_dtype_sysv_v1/build.py \\") == 2
         and text.count('            --output "$RUNNER_TEMP/hia-public-dtype-sysv/cold-first"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-public-dtype-sysv/cold-second"') == 1
         and "tests/public_dtype_sysv_v1/reference.py capture" in text
         and "tests/public_dtype_sysv_v1/readback.py \\" in text
         and 'GH_TOKEN: ${{ github.token }}' in text
         and 'ref: f33d8da316de8fdf27b504371f1a5310997ff548' in text,
         "actual workflow invokes two distinct cold paths, authenticated original reference and complete final reader")
    return dict(explicit_source_pins=len(actual),complete_dependency_paths=len(required),
        checkout_and_archive_complete=True,independent_cold_invocations=2,
        frozen_reference_workflow_unchanged=True,workflow=identity(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    value = check(args.upstream)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(value)+"\n")
    print(canonical({key:value[key] for key in
        ("status","whole_Python_files","raw_cases_per_language","transport_dependency_edits")}),flush=True)


if __name__ == "__main__":
    main()
