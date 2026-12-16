#!/usr/bin/env python3
"""Whole-source preflight for the bounded HIA shared linker and real loader gate."""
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
CORE = ROOT / "tools/current_runtime/public_dtype_shared_linker_v1"
FILES = ("elf.py","cases.py","parent.py","readback.py","check.py")
PINS = json.loads(r'''{"tools/current_runtime/public_dtype_shared_linker_v1/build.py":{"bytes":21396,"sha256":"70c4d7bee0e94929f12dd55a6aedeb019ba9ca88fff4c2574b5a62b252fd2fbf"},"tests/public_dtype_shared_linker_v1/cases.py":{"bytes":16670,"sha256":"e5d2d99046a0b94095635e65032c2da373dbaa6b2d707fe7bb46032c47727d3d"},"tests/public_dtype_shared_linker_v1/elf.py":{"bytes":8403,"sha256":"c537c544a8e003edd3ee168b3ad6e3bcb1cfa90121107b83fcd5d8d4e6b35f0a"},"tests/public_dtype_shared_linker_v1/parent.py":{"bytes":3082,"sha256":"1f54aa327d6a1620a3e02224143f3858b87679e59be4f8917eaca3bf326200bf"},"tests/public_dtype_shared_linker_v1/readback.py":{"bytes":26927,"sha256":"b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"},"tools/current_runtime/public_dtype_shared_linker_v1/linker.hepta":{"bytes":52678,"sha256":"458b174010db1108cafcf7ec546c8ba8a7c30de2a81724246eb2ca4332ba5a11"},"tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json":{"bytes":19866,"sha256":"9738691e7cf695171218cab1f1a617e1e097b12f6d228bfca43aa175dc88afe8"},"tests/public_dtype_shared_linker_v1/source-edits.json":{"bytes":5021,"sha256":"5f56395e786bf8425815da67c6e5988313db041aa8889945a4345b16f49f7b7a"}}''')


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
    need(Path(path).read_bytes() == raw,"complete checked Python module unchanged")
    return value


def definition(raw,name):
    nodes = [node for node in ast.parse(raw).body
             if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name == name]
    need(len(nodes) == 1,"one complete original/current definition: "+name)
    node = nodes[0]
    return "".join(raw.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode()


def replace_inverse(original,edits):
    current,positions = original,[]
    for edit in edits:
        before,after = edit["before"].encode(),edit["after"].encode()
        need(current.count(before) == 1,"one whole explicit source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at]+after+current[at+len(before):]
    reverse = current
    for edit,at in reversed(list(zip(edits,positions))):
        before,after = edit["before"].encode(),edit["after"].encode()
        need(reverse[at:at+len(after)] == after,"one complete positioned source inverse")
        reverse = reverse[:at]+before+reverse[at+len(after):]
    need(reverse == original,"all original source bytes recovered")
    return current


def native_source(raw,contract,upstream_raw):
    bodies = re.findall(rb"(?m)^fn [A-Za-z0-9_]+\([^\n]*\n[\s\S]*?^end\n",raw)
    need(len(bodies) == 27 and raw ==
         b"hia-asm.v1 hepta.hia.program.v8 public_dtype_shared_linker\n"+b"".join(bodies),
         "entire exact native source framing and every complete function")
    names = [re.match(rb"fn ([A-Za-z0-9_]+)\(",body).group(1).decode() for body in bodies]
    need(len(set(names)) == 27 and set(names) == set(contract["functions"]),
         "all native function identities without shadowing")
    signatures,whole = {},dict(zip(names,bodies))
    for name,body in whole.items():
        need(identity(body) == contract["functions"][name],"whole native body identity: "+name)
        declaration = re.match(rb"fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\)",body)
        need(declaration is not None,"native declaration bounded by its real argument-list terminator")
        arguments = declaration.group(2)
        signatures[name] = 0 if not arguments else len(arguments.split(b","))
        need(signatures[name] <= 16,"stock native ABI parameter bound")
    calls = 0
    for body in bodies:
        for actual,properties in re.findall(rb" = call\(([^)]*)\) (\{[^\n]+\})",body):
            target = json.loads(properties)["function"]
            count = 0 if not actual else len(actual.split(b","))
            need(target in signatures and signatures[target] == count,
                 "every whole native direct call resolves with exact ABI arity")
            calls += 1
    facts = dict(functions=27,blocks=len(re.findall(rb"(?m)^block ",raw)),
        instructions=len(re.findall(rb"(?m)^  [A-Za-z0-9_]+(?::[A-Za-z0-9_]+)? = ",raw)),
        calls=calls,edges=2*len(re.findall(rb"(?m)^  branch ",raw))+len(re.findall(rb"(?m)^  jump ",raw)))
    need(facts == {key:contract["static_hia"][key] for key in facts}
         and facts == dict(functions=27,blocks=100,instructions=1207,calls=210,edges=90),
         "whole frozen native instruction/call/edge population")
    originals = contract["original_whole_functions"]
    need(set(originals) == {"f10","f11","f12","f13","f14","f16"},
         "all six complete original linker helpers")
    upstream_bodies = {} if upstream_raw is None else {
        re.match(rb"fn ([A-Za-z0-9_]+)\(",body).group(1).decode():body
        for body in re.findall(rb"(?m)^fn [A-Za-z0-9_]+\([^\n]*\n[\s\S]*?^end\n",upstream_raw)}
    for name,row in originals.items():
        original = row["whole_body"].encode()
        need(identity(original) == {key:row[key] for key in ("bytes","sha256")}
             and whole[name] == original and row["whole_bytes_unchanged"] is True,
             "every original complete extent/alignment/byte-load/store/copy helper unchanged")
        if upstream_raw is not None:
            need(upstream_bodies[name] == original,"complete actual fixed upstream helper body")
    return facts


def check(upstream=None):
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "whole fixed shared/original input: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,"complete repeated source stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    for path,fact in PINS.items():
        read(ROOT / path,fact)
    old_check_path = ROOT / "tests/public_dtype_sysv_v1/check.py"
    old_raw = read(old_check_path,dict(bytes=15554,
        sha256="b76f1bd37f3ed905e3c72d21025a5470c50a320cf64bf05c959ba20612b31879"))
    old = module(old_check_path,old_raw,"shared_whole_original_source_gate")
    original = old.check(upstream)
    need(original["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SYSV_SOURCE_ONLY"
         and original["whole_Python_files"] == 7 and original["raw_cases_per_language"] == 6728
         and len(original["raw_decoder_refusals"]) == 6
         and original["original_transport_inverse"] is True,
         "entire original SysV source/caller/reference/transport/controls gate preserved")
    for path,fact in original["inputs"].items():
        read(path,fact)
    need({path.name for path in HERE.glob("*.py")} == set(FILES)
         and {path.name for path in CORE.glob("*.py")} == {"build.py"},
         "exact five current test and one current builder Python files")
    parsed = {}
    for path in [HERE / name for name in FILES]+[CORE / "build.py"]:
        raw = read(path)
        tree = ast.parse(raw,filename=str(path))
        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        parsed[path] = tree
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords,"every actual precondition includes its reason")
        if path.name in ("check.py","readback.py","build.py"):
            guards = [node for node in tree.body if isinstance(node,ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node,ast.Call)
                and isinstance(node.func,ast.Name) and node.func.id == "main" for node in ast.walk(guards[0])),
                "every direct subprocess script invokes its real main")
    contract = json.loads(read(CORE / "source-contract.json"))
    ledger = json.loads(read(HERE / "source-edits.json"))
    need(contract["schema"] == "heptatorch.public-dtype.bounded-shared-linker.source.v1"
         and ledger["schema"] == "heptatorch.public-dtype.shared.receiving-source-inverses.v1"
         and contract["runtime_contract"] == dict(entry="f0",params=["readbuf","mutbuf","mutbuf"],
            result="u32",invalid=4294967295,no_space=4294967294,workspace_bytes=128,
            object_bytes_max=524288,text_bytes_min=1,text_bytes_max=262144,exports_min=1,
            exports_max=32,symbol_string_bytes_max=2048,output_bytes_max=270784,
            output_failure_atomic=True,scratch_may_change_on_refusal=True,caller_buffers_separate=True),
         "entire explicit bounded HIA input/output and scratch ABI")
    upstream_raw = None
    if upstream is not None:
        upstream = Path(upstream).resolve(strict=True)
        source = contract["upstream"]
        upstream_raw = read(upstream / source["source"],{key:source[key] for key in ("bytes","sha256")})
        for key in ("original_owner","original_flat_invocation"):
            row = ledger[key]
            read(upstream / row["path"],{name:row[name] for name in ("bytes","sha256")})
    native = native_source(read(CORE / "linker.hepta"),contract,upstream_raw)
    parent = module(HERE / "parent.py",read(HERE / "parent.py"),"shared_whole_parent_variants")
    original_source = read(ROOT / ledger["parent"]["path"],
                          {key:ledger["parent"][key] for key in ("bytes","sha256")})
    need(parent.ORIGINAL == ROOT / ledger["parent"]["path"]
         and parent.ORIGINAL_SHA == sha(original_source)
         and set(parent.DERIVED) == set(ledger["parent"]["variants"]) == {"before","after","final"},
         "every source-exact parent qualifier and distinct before/after/final receipt")
    variants = {}
    for phase,row in ledger["parent"]["variants"].items():
        current,proof = parent.derive(phase)
        wanted = replace_inverse(original_source,row["edits"])
        need(current == wanted and identity(current) == {key:row[key] for key in ("bytes","sha256")}
             and proof["literal_edits"] == 2 and proof["full_inverse"] is True
             and proof["native_numerical_Owner_private_and_raw_predicates_unchanged"] is True,
             "complete original parent qualifier with only two fresh receipt names")
        ast.parse(current)
        compile(current,str(parent.ORIGINAL),"exec",dont_inherit=True,optimize=0)
        for name in ledger["parent"]["unchanged_functions"]:
            need(definition(current,name) == definition(original_source,name),
                 "entire original parent predicate helper unchanged: "+name)
        variants[phase] = proof
    need(ledger["parent"]["unchanged_functions"] ==
         ["need","sha","same","module","public_word","cold","flat_receipt","main"],
         "all eight complete parent helpers remain whole-byte identical")
    cases = module(HERE / "cases.py",read(HERE / "cases.py"),"shared_whole_foreign_source")
    caller,caller_proof = cases.caller()
    need(cases.CALLER_IDENTITIES == ledger["caller"]["identities"]
         and cases.CALLER_EDITS == ledger["caller"]["edits"]
         and identity(caller) == ledger["caller"]["identities"]["whole"]
         and caller_proof["original_loop_inverse"] is True
         and caller_proof["original_raw_cases"] == 6728
         and caller_proof["actual_calls_per_process"] == 13456
         and caller_proof["expected_type_rule_results_generated"] is False,
         "all complete original foreign-loop bytes and exact typed-pointer receiving edits")
    raw_original = read(ROOT / ledger["caller"]["source_path"],ledger["caller"]["source"])
    need(sha(raw_original) == cases.BASE_SHA,"whole unchanged original raw-input/caller source")
    changed = replace_inverse(cases.original().caller(),
        [{"before":row["old"],"after":row["new"]} for row in ledger["caller"]["edits"]])
    need(cases.PREFIX.encode()+changed+cases.MAIN.encode() == caller
         and cases.MAIN.count("dlopen(library,RTLD_LOCAL|RTLD_NOW)") == 1
         and cases.MAIN.count("dlclose(handle)") == 1
         and 'for (unsigned phase=0;phase<2;phase++)' in cases.MAIN
         and 'heptatorch_dtype_abi_probe()' in cases.MAIN
         and 'actual_can_cast=NULL;' in cases.MAIN and 'actual_promote_types=NULL;' in cases.MAIN
         and b"expected" not in caller,
         "real loader/symbol/call/unload source contains no native mathematical oracle")
    requests = cases.original().requests()
    synthetic = b"".join(struct.pack("<5Q",i,api,a,b,0 if a < 47 and b < 47 else 1 << 32)
                         for i,(api,a,b) in enumerate(requests))
    need(len(cases.decode(synthetic+synthetic)) == 2,
         "source-only complete two-phase record framing; zeros are never numerical expectations")
    corrupt = bytearray(synthetic+synthetic)
    struct.pack_into("<Q",corrupt,len(synthetic)+32,1)
    refused = []
    for label,raw in (("missing-entire-load",synthetic),("truncated-last-word",(synthetic+synthetic)[:-1]),
                      ("different-real-phase-word",bytes(corrupt))):
        try:
            cases.decode(raw)
        except ValueError:
            refused.append(label)
        else:
            raise ValueError("source shared decoder control accepted: "+label)
    need(len(refused) == 3,"all extra complete shared reader controls reject")
    reader = module(HERE / "readback.py",read(HERE / "readback.py"),"shared_complete_pure_reader_source")
    build = module(CORE / "build.py",read(CORE / "build.py"),"shared_complete_native_producer_source")
    need(reader.ORIGINAL == build.BASE_BUILD == ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
         and reader.ORIGINAL_SHA == build.BASE_SHA ==
             "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"
         and build.SOURCE_SHA == sha(read(CORE / "linker.hepta"))
         and build.CONTRACT_SHA == sha(read(CORE / "source-contract.json")),
         "actual native build and complete pure reader bind the same unchanged full parent")
    need(reader.same({"integer":2**64-1,"pairs":(0,1)},{"pairs":[0,1],"integer":2**64-1})
         and not reader.same({"integer":2**64-1},{"integer":2**64-2})
         and not reader.same({"integer":1},{"integer":True})
         and not reader.same({"a":1},{"b":1}),
         "complete JSON readback preserves every field, type and64-bit integer without float coercion")
    workflow = workflow_check(read)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact,"all complete source inputs remain unchanged")
    need("torch" not in sys.modules,"shared source preflight never runs Torch or retained native code")
    return dict(schema="heptatorch.public-dtype.shared.source.v1",
        status="PASS_COMPLETE_PUBLIC_DTYPE_SHARED_SOURCE_ONLY",native=native,
        whole_original_source=original,original_complete_native_helpers=6,
        whole_parent_receipt_inverses=variants,unchanged_parent_helpers=8,
        foreign_caller_inverse=caller_proof,source_decoder_controls=refused,
        current_Python_files=6,workflow=workflow,inputs=inputs,
        native_executed=False,Torch_executed=False,shared_library_qualified=False,
        public_Python_API_qualified=False,registry_changed=False)


def workflow_check(read):
    old_path = ROOT / ".github/workflows/hia-public-dtype-sysv.yml"
    original = read(old_path,dict(bytes=18268,
        sha256="6ec0ad8cb9ccb2e5cbd482805926915e321b68273f722f919f0fc72a99cc154d"))
    ledger_path = HERE / "workflow-edits.json"
    ledger = json.loads(read(ledger_path))
    need(ledger["schema"] == "heptatorch.public-dtype.shared.workflow-inverse.v1"
         and ledger["original"] == identity(original)
         and ledger["original_path"] == old_path.relative_to(ROOT).as_posix(),
         "whole original scalar workflow preserved as a fixed source input")
    path = ROOT / ledger["current_path"]
    raw = read(path)
    need(ledger["current"] == identity(raw)
         and replace_inverse(original,ledger["edits"]) == raw,
         "every current shared workflow byte restores the whole original workflow")
    text = raw.decode()
    old_maps = re.findall(r"^          pins = (\{[^\n]+\})$",original.decode(),re.M)
    current_maps = re.findall(r"^          pins = (\{[^\n]+\})$",text,re.M)
    shared_maps = re.findall(r"^          shared_pins = (\{[^\n]+\})$",text,re.M)
    need(len(old_maps) == len(current_maps) == len(shared_maps) == 1
         and current_maps[0] == old_maps[0],"all39 original source pins remain byte-for-byte intact")
    expected = {path:fact["sha256"] for path,fact in PINS.items()}
    expected["tests/public_dtype_shared_linker_v1/check.py"] = sha(read(Path(__file__)))
    shared = json.loads(shared_maps[0])
    need(shared == expected and len(shared) == 9,"all nine exact new HIA, reader, build and source-ledger pins")
    for name,digest in shared.items():
        read(ROOT / name,dict(sha256=digest))
    original_steps = original.decode().split("\n      - name: ")
    for label in (
        "Bind all exact source identities and parse every direct Python entry",
        "Authenticate the entire original30186 ZIP and re-evaluate its complete frozen pure qualifier",
        "First fresh stock native compiler chain and real HIA-linked C11 and C++17 callers",
        "Second independent cold compiler chain and all13456 actual foreign calls again",
        "Re-read every native byte and original raw reference after both cold C and C++ executions",
    ):
        selected = [step for step in original_steps if step.startswith(label+"\n")]
        need(len(selected) == 1 and "\n      - name: "+selected[0] in text,
             "entire original execution/reference/readback workflow step unchanged: "+label)
    checkout = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout_paths = [line.strip().strip("/") for line in checkout.splitlines()]
    archive_lines = re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M)
    need(len(archive_lines) == 2,"both complete original and additive shared source archive lists")
    archived = [path for raw_list in archive_lines for path in json.loads(raw_list)]
    required = set(json.loads(old_maps[0])) | set(shared) | {
        ".github/workflows/hia-public-dtype-sysv.yml",
        ledger["current_path"],ledger_path.relative_to(ROOT).as_posix()}
    def covers(path,entries):
        return any(path == entry or path.startswith(entry.rstrip("/")+"/") for entry in entries)
    need(all(covers(name,checkout_paths) and covers(name,archived) for name in required),
         "every complete source, workflow, ledger and frozen actual-reference report is checked out and archived")
    need(text.count("tools/current_runtime/public_dtype_shared_linker_v1/build.py \\") == 1
         and text.count("tests/public_dtype_shared_linker_v1/readback.py \\") == 1
         and text.count("tests/public_dtype_shared_linker_v1/check.py \\") == 1
         and text.count('            --output "$RUNNER_TEMP/hia-public-dtype-shared/application"') == 1
         and text.count('            --application "$RUNNER_TEMP/hia-public-dtype-shared/application"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-public-dtype-shared/qualification.json"') == 1
         and '          includes += ["runner-temp/hia-public-dtype-shared"]' in text,
         "real shared producer/final reader and complete output archive are reachable exactly once")
    return dict(workflow=identity(raw),whole_original_inverse=True,
        original_pins=39,new_pins=9,required_paths=len(required),
        checkout_and_archive_complete=True,original_complete_steps_unchanged=5,
        whole_ledger=identity(read(ledger_path)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in
        ("status","current_Python_files","original_complete_native_helpers","unchanged_parent_helpers")}),flush=True)


if __name__ == "__main__":
    main()
