#!/usr/bin/env python3
"""Complete source admission for real device objects; no compiler, native image or Torch runs."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from types import CodeType

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "tools/public_device_object_v1"
BUILD = ROOT / "tools/current_runtime/public_device_object_runtime_v1/build.py"
CORE = ROOT / "tools/current_runtime/public_device_object_v1"
ORIGINAL_CHECK = ROOT / "tests/device_value_qualification_v1/check.py"
GROUPS = ("files", "documents", "native_core", "frozen_support")
CODE_FIELDS = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount",
    "co_nlocals", "co_stacksize", "co_flags", "co_code", "co_consts", "co_names",
    "co_varnames", "co_filename", "co_name", "co_qualname", "co_firstlineno",
    "co_linetable", "co_lnotab", "co_exceptiontable", "co_freevars", "co_cellvars")
SHAPES = {"one-device/str":7329, "type-and-index/none":72,
    "type-and-index/int":5596, "argument-refusal":201, "one-device/int":5,
    "one-device/str_subclass":1, "one-device/bytes":1,
    "one-device/int_subclass":1, "type-and-index/int_subclass":2,
    "one-device/device_ref":120, "comparison":30360}
ADMISSION = "Admit the complete real device object sources and all original gates"
EXECUTION = "Build both sixteen-export libraries and execute every device object request and lifetime control"
READBACK = "Independently replay both complete device object streams and all original native evidence"
RECHECK = "Recheck all device object sources after the entire pure readback"
ARCHIVE = "Archive every source, original ZIP and actual cold stream with mode-preserving complete readback"


def need(ok, reason):
    if not ok:
        raise ValueError("public device object source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def module(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "the whole ordinary module remains unchanged while loaded")
    return value


def definitions(raw, path):
    tree = ast.parse(raw, filename=path)
    compiled = compile(raw, path, "exec", dont_inherit=True, optimize=0)
    lines = raw.splitlines(keepends=True)
    result, imports = {}, []
    def visit(node, owners):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owners = (*owners, node.name)
            start = min([node.lineno] + [part.lineno for part in node.decorator_list])
            name = ".".join(owners)
            need(name not in result, "one entire lexically qualified definition: " + name)
            body = b"".join(lines[start-1:node.end_lineno]).rstrip(b"\n") + b"\n"
            result[name] = dict(node=node, body=body, line=start,
                kind=type(node).__name__, identity=identity(body))
        if isinstance(node, ast.Import):
            imports.extend(item.name for item in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imports.append(node.module)
        # All containers are visited; only lexical function/class owners extend
        # the path. A preceding sibling never becomes an enclosing scope.
        for child in ast.iter_child_nodes(node):
            visit(child, owners)
    visit(tree, ())
    return compiled, result, imports


def codes(code):
    result = {}
    def visit(value):
        if isinstance(value, CodeType):
            name = value.co_qualname.replace(".<locals>", "")
            key = (name, value.co_firstlineno)
            if not value.co_name.startswith("<"):
                need(key not in result, "one complete named code object per qualified position")
                result[key] = value
            for item in value.co_consts:
                visit(item)
        elif isinstance(value, (tuple, frozenset)):
            for item in value:
                visit(item)
    visit(code)
    return result


def code_identity(code, shift):
    def value(item):
        if isinstance(item, CodeType):
            return tuple((field, value(getattr(item, field) - shift
                         if field == "co_firstlineno" else getattr(item, field)))
                         for field in CODE_FIELDS)
        if isinstance(item, tuple):
            return ("tuple", tuple(value(part) for part in item))
        if isinstance(item, frozenset):
            return ("frozenset", frozenset(value(part) for part in item))
        return (type(item).__name__, item)
    return value(code)


def c_definition(raw, name, trailing):
    pattern = (rb"^static [^\n]*\b" + re.escape(name.encode("ascii")) +
               rb"\([^\n]*\) \{\n[\s\S]*?^\}\n")
    matches = re.findall(pattern, raw, re.M)
    if name == "native_word":
        matches = re.findall(rb"^static int\nnative_word\([\s\S]*?^\}\n", raw, re.M)
    need(len(matches) == 1, "one entire C definition: " + name)
    return matches[0] if trailing else matches[0][:-1]


def retained(original, current, record):
    rows = record["complete_preserved_definitions"]
    if record["current_path"].endswith(".c"):
        for row in rows:
            old = c_definition(original, row["name"], row["trailing_newline"])
            new = c_definition(current, row["name"], row["trailing_newline"])
            need(old == new and identity(old) == {key:row[key] for key in ("bytes","sha256")},
                 "every byte of the complete retained C helper: " + row["name"])
        return dict(definitions=len(rows), CodeType_fields=0)
    old_code, old, _ = definitions(original, record["original_path"])
    new_code, new, _ = definitions(current, record["original_path"])
    old_codes, new_codes = codes(old_code), codes(new_code)
    checked = []
    for row in rows:
        name = row["name"]
        need(name in old and name in new
             and old[name]["kind"] in ("FunctionDef","AsyncFunctionDef")
             and old[name]["body"] == new[name]["body"]
             and old[name]["identity"] == {key:row[key] for key in ("bytes","sha256")},
             "every byte of the complete retained Python definition: " + name)
        selected_old = [value for (label,line),value in old_codes.items()
                        if label == name and line == old[name]["line"]]
        selected_new = [value for (label,line),value in new_codes.items()
                        if label == name and line == new[name]["line"]]
        need(len(selected_old) == len(selected_new) == 1,
             "one compiled whole definition at its actual source position")
        shift = new[name]["line"] - old[name]["line"]
        need(code_identity(selected_old[0],0) == code_identity(selected_new[0],shift),
             "all19 fields and all nested code; only the declared absolute line shift is normalized")
        checked.append(dict(name=name,original_line=old[name]["line"],
            current_line=new[name]["line"],uniform_line_shift=shift,
            complete_source=old[name]["identity"]))
    return dict(definitions=len(rows),CodeType_fields=len(CODE_FIELDS),complete_functions=checked)


def inverse(original, current, record):
    need(record["position_semantics"] == "after-each-complete-replacement-stage",
         "declared after-stage source coordinates")
    value, journal = original, []
    for edit in record["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        count = edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and value.count(before) == count, "complete forward replacement multiplicity")
        positions, cursor = [], 0
        for number in range(count):
            at = value.index(before,cursor)
            positions.append(at + number*(len(after)-len(before)))
            cursor = at+len(before)
        next_value = value.replace(before,after)
        need(edit["positions"] == positions and edit["input"] == identity(value)
             and edit["output"] == identity(next_value),
             "every recorded position and complete intermediate identity")
        journal.append(dict(before=before,after=after,count=count,positions=positions))
        value = next_value
    need(value == current, "the entire receiving file equals the full forward derivation")
    positioned, globally = current, current
    for edit in reversed(journal):
        for at in reversed(edit["positions"]):
            need(positioned[at:at+len(edit["after"])] == edit["after"],
                 "entire positioned reverse span")
            positioned = positioned[:at]+edit["before"]+positioned[at+len(edit["after"]):]
        need(globally.count(edit["after"]) == edit["count"], "whole global reverse multiplicity")
        globally = globally.replace(edit["after"],edit["before"])
    need(positioned == globally == original, "both whole inverses recover every original byte")
    return dict(edits=len(journal),positions=sum(item["count"] for item in journal),
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True)


def workflow_check(read, ledger):
    old_path = ".github/workflows/hia-device-value.yml"
    path = ".github/workflows/hia-public-device-object.yml"
    inverse_path = HERE / "workflow-edits.json"
    old, current = read(ROOT / old_path), read(ROOT / path)
    record = json.loads(read(inverse_path))
    need(record["schema"] == "heptatorch.public-device-object.workflow-source-inverse.v1"
         and record["path"] == record["original_path"] == old_path
         and record["current_path"] == path and record["original"] == identity(old)
         and record["current"] == identity(current)
         and record["complete_original_text"].encode("ascii") == old,
         "complete physical workflows, original before-image and exact path contract")
    proof = inverse(old,current,record)
    def steps(raw):
        text = raw.decode("ascii")
        matches = list(re.finditer(r"^      - name: ([^\n]+)\n",text,re.M))
        result = {}
        for index,match in enumerate(matches):
            need(match[1] not in result, "unique whole named workflow step")
            end = matches[index+1].start() if index+1 < len(matches) else len(text)
            result[match[1]] = text[match.start():end]
        return result
    old_steps,new_steps = steps(old),steps(current)
    need(len(old_steps) == 27 and len(new_steps) == 31
         and list(new_steps) == [*list(old_steps)[:3],ADMISSION,*list(old_steps)[3:23],
                                EXECUTION,READBACK,RECHECK,*list(old_steps)[23:]],
         "all27 original whole steps and four explicit new steps in their declared order")
    replacements = [
        ('$RUNNER_TEMP/hia-device-value', '$RUNNER_TEMP/hia-public-device-object'),
        ('"hia-device-value"', '"hia-public-device-object"'),
        ('runner-temp/hia-device-value', 'runner-temp/hia-public-device-object'),
        ('name: hia-device-value-', 'name: hia-public-device-object-'),
    ]
    need(record["preserved_step_replacements"] == [list(pair) for pair in replacements],
         "only four explicit temporary/artifact name replacements affect inherited steps")
    for name,before in old_steps.items():
        wanted = before
        for left,right in replacements:
            wanted = wanted.replace(left,right)
        actual = new_steps[name]
        if name == ARCHIVE:
            extra = record["complete_archive_addition"]
            need(extra and actual.count(extra) == 1,
                 "one complete declared additional source archive selection")
            actual = actual.replace(extra,"")
        need(actual == wanted, "every complete old workflow step remains exact: "+name)
    need(record["complete_original_steps"] == list(old_steps)
         and record["original_steps_fully_preserved_by_inverse"] == 27
         and record["unchanged_execution_steps_except_temporary_paths"] == 23,
         "every original source, reference, native, reader and transport assertion is retained")
    text = current.decode("ascii")
    pins = re.findall(r"^          object_runtime_pins = (\{[^\n]+\})$",text,re.M)
    expected = {name:fact for group in GROUPS for name,fact in ledger[group].items()}
    expected[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = identity(read(HERE / "source-edits.json"))
    need(len(pins) == 1 and json.loads(pins[0]) == expected == record["complete_source_pins"],
         "all source bytes and SHA256 values are pinned without a workflow/ledger hash cycle")
    checkout = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    selected = [line.strip().strip("/") for line in checkout.splitlines() if line.strip()]
    for marker in ("PROPERTY_PATHS","DEVICE_PATHS","OBJECT_PATHS"):
        matches = re.findall(r"^          git sparse-checkout add --stdin <<'"+marker+
                             r"'\n([\s\S]*?)^          "+marker+r"$",text,re.M)
        need(len(matches) == 1, "one complete additive sparse checkout block: "+marker)
        selected.extend(line.strip().strip("/") for line in matches[0].splitlines() if line.strip())
    archived = []
    for value in re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M):
        archived.extend(json.loads(value))
    need(len(archived) == len(set(archived))
         and not any(a != b and a.startswith(b.rstrip("/")+"/") for a in archived for b in archived),
         "all complete workspace archive selections are disjoint")
    required = set(expected) | {path,inverse_path.relative_to(ROOT).as_posix()}
    def covers(name,choices):
        return any(name == item or name.startswith(item.rstrip("/")+"/") for item in choices)
    need(all(covers(name,selected) and covers(name,archived) for name in required),
         "every current, parent, reference, contract and ledger input is checked out and archived")
    for name,fact in expected.items():
        read(ROOT / name,fact)
    for entry,count in (("tests/device_object_qualification_v1/check.py",2),
                        ("tools/current_runtime/public_device_object_runtime_v1/build.py",1),
                        ("tests/device_object_qualification_v1/readback.py",1)):
        need(text.count("python3.12 -I -S -B "+entry+" \\\n") == count,
             "one complete producer and final reader, with full source admission before and after")
    need('--output "$RUNNER_TEMP/hia-public-device-object/public-device-objects"' in new_steps[EXECUTION]
         and '--application "$RUNNER_TEMP/hia-public-device-object/public-device-objects"' in new_steps[READBACK]
         and '--output "$RUNNER_TEMP/hia-public-device-object/device-object-qualification.json"' in new_steps[READBACK]
         and all('--device-reference "$RUNNER_TEMP/hia-public-device-object/evidence/device-reference"' in new_steps[name]
                 for name in (EXECUTION,READBACK))
         and text.count("    timeout-minutes: 360\n") == 1
         and "  cancel-in-progress: false\n" in text
         and record["original_process_budgets_unchanged"] is True
         and record["old_qualification_transferred"] is False,
         "same independent actual reference, distinct application and all original execution budgets")
    return dict(**proof,original=identity(old),current=identity(current),
        journal=identity(read(inverse_path)),original_steps=27,current_steps=31,
        complete_pins=len(expected),checkout_and_archive_paths=len(required),
        complete_old_assertions_preserved=True,original_process_budgets_unchanged=True)


def check(upstream=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "isolated unoptimized CPython3.12")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no actual Torch is imported by source admission")
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
        fact = identity(raw)
        need(path.is_file() and len(raw) == before.st_size
             and all(getattr(before,key) == getattr(after,key) for key in fields),
             "whole ordinary stable source input: "+str(path))
        need(expected is None or all(fact[key] == expected[key] for key in ("bytes","sha256")
                                    if key in expected), "complete fixed source pin: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "every repeated complete source is stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    ledger = json.loads(read(HERE / "source-edits.json"))
    need(ledger["schema"] == "heptatorch.public-device-object.runtime-source-inverse.v1"
         and len(ledger["files"]) == 21 and len(ledger["documents"]) == 1
         and len(ledger["native_core"]) == 7 and len(ledger["frozen_support"]) == 161
         and len(ledger["whole_source_inverses"]) == 10
         and ledger["original_fifteen_export_prefix_preserved"] is True
         and ledger["old_qualification_transferred"] is False
         and ledger["public_qualification"] == "HOLD",
         "entire separate source/native/frozen-parent closure and complete source journals")
    all_sources = {}
    for group in GROUPS:
        for path,fact in ledger[group].items():
            need(path not in all_sources, "one complete input group per physical source")
            all_sources[path] = read(ROOT / path,fact)
    need((HERE / "source-edits.json").relative_to(ROOT).as_posix() not in all_sources
         and (HERE / "workflow-edits.json").relative_to(ROOT).as_posix() not in all_sources
         and ".github/workflows/hia-public-device-object.yml" not in all_sources,
         "source/workflow journals have no circular embedded hash")
    original = module(ORIGINAL_CHECK,read(ORIGINAL_CHECK),"public_device_object_entire_old_runtime_guard")
    old = original.check(upstream)
    need(old["status"] == "PASS_COMPLETE_DEVICE_VALUE_RUNTIME_SOURCE_ONLY"
         and old["current_Python_files"] == 9 and old["raw_device_controls"] == 22922
         and old["planned_original_eight_export_calls"] == 688976
         and old["planned_actual_CPP_descriptors"] == 5376
         and old["planned_actual_CPP_parser_inputs"] == 1784
         and old["planned_actual_Python_observations"] == 43688
         and len(old["source_request_shape_controls"]) == 12
         and old["dependent_decoder_invoked_without_original_prefix"] is False,
         "the entire original device/property/native/scalar/reference/source/workflow gate is rerun")
    for path,fact in old["inputs"].items():
        read(path,fact)
    constructor = module(CORE / "compose.py",read(CORE / "compose.py"),
                         "public_device_object_entire_48_source_constructor")
    source,core = constructor.compose()
    need(source == read(CORE / "exports.hepta")
         and core["status"] == "PASS_COMPLETE_PUBLIC_DEVICE_OBJECT_SOURCE_ONLY"
         and core["current_functions"] == 48 and core["unchanged_original_functions"] == 47
         and core["added_functions"] == 1 and len(core["exports"]) == 16
         and core["HIA_compiled"] is core["HIA_executed"] is False
         and core["inherited_native_qualification_transferred"] is False,
         "whole immutable47 source proof plus one additive actual-order registration export")
    for path,fact in core["inputs"].items():
        read(path,fact)
    records,body_count,edit_count,position_count = [],0,0,0
    for record in ledger["whole_source_inverses"]:
        old_raw = read(ROOT / record["original_path"],record["original"])
        new_raw = read(ROOT / record["current_path"],record["current"])
        need(old_raw == record["complete_original_text"].encode("ascii"),
             "entire physical original source equals the frozen complete before-image")
        proof = inverse(old_raw,new_raw,record)
        preserved = retained(old_raw,new_raw,record)
        body_count += preserved["definitions"]
        edit_count += proof["edits"]
        position_count += proof["positions"]
        records.append(dict(original_path=record["original_path"],current_path=record["current_path"],
            original=identity(old_raw),current=identity(new_raw),inverse=proof,retained=preserved))
    for record in ledger["borrowed_complete_helpers"]:
        old_raw = read(ROOT / record["original_path"],record["original"])
        new_raw = read(ROOT / record["current_path"],record["current"])
        preserved = retained(old_raw,new_raw,record)
        body_count += preserved["definitions"]
        records.append(dict(original_path=record["original_path"],current_path=record["current_path"],
            retained=preserved,whole_file_derivation_claimed=False))
    need(body_count == 63 and len(ledger["borrowed_complete_helpers"]) == 1,
         "all63 complete old helpers:54 derived Python, four borrowed Python and five C bodies")
    parsed = {}
    for path,fact in ledger["files"].items():
        raw = all_sources[path]
        if path.endswith(".py"):
            _,functions,imports = definitions(raw,path)
            need(not any(name == "torch" or name.startswith("torch.") for name in imports),
                 "new native object producers and readers do not import the reference implementation")
            parsed[path] = dict(source=fact,complete_definitions={
                name:dict(kind=item["kind"],**item["identity"]) for name,item in functions.items()})
    need(len(parsed) == 18, "all18 complete new Python producers/readers are compiled as source")
    frontend = json.loads(read(HERE / "frontend-contract.json"))
    need(frontend["schema"] == "heptatorch.public-device-object.frontend-source-contract.v1"
         and frontend["upstream_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and len(frontend["complete_upstream_sources"]) == 14
         and frontend["original_reference_requests"] == 43688
         and frontend["formerly_frontend_only_requests"] == 1670
         and frontend["no_host_DeviceType_or_name_table"] is True
         and frontend["no_fixture_or_reference_lookups_in_producer"] is True,
         "all14 complete primary contracts and the entire original public population")
    for path,row in frontend["complete_upstream_sources"].items():
        raw = row["complete_source"].encode("utf-8")
        need(identity(raw) == {key:row[key] for key in ("bytes","sha256")}
             and hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest() == row["blob"]
             and row["path"] == path, "entire primary-source byte and Git object identity: "+path)
    cases = module(HERE / "cases.py",read(HERE / "cases.py"),"device_objects_all_native_fixtures")
    protocol = module(HERE / "protocol.py",read(HERE / "protocol.py"),"device_objects_pure_request_shapes")
    controls = module(HERE / "controls.py",read(HERE / "controls.py"),"device_objects_original41_controls")
    parent = module(HERE / "parent.py",read(HERE / "parent.py"),"device_objects_receipt_only_parent")
    object_rows = module(HERE / "object_rows.py",read(HERE / "object_rows.py"),
                         "device_objects_complete_process_local_argument_controls")
    argument_controls = object_rows.process_local_argument_controls()
    need(argument_controls["actual_host_memoryviews"] == 3 and argument_controls["refused_mutations"] == 28,
         "actual host pointer representations and every malformed argument field are checked")
    recipes_path = ROOT / "tests/device_value_reference_v1/cases.py"
    recipes = module(recipes_path,read(recipes_path),"device_objects_unchanged_all43688_recipes")
    rows,shapes = recipes.requests(),{}
    need(len(rows) == 43688 and len(recipes.cpp_parser_inputs()) == 1784,
         "the entire result-free fixed request population")
    for index,row in enumerate(rows):
        need(row["index"] == index, "all request indices remain complete and ordered")
        selected = protocol.shape(row)
        label = ("comparison" if row["operation"] != "construct" else
                 "argument-refusal" if selected is None else
                 "one-device/"+selected["argument"]["kind"] if selected["first"] else
                 "type-and-index/"+selected["index"]["kind"])
        shapes[label] = shapes.get(label,0)+1
    need(shapes == SHAPES and sum(shapes.values()) == 43688,
         "every request, including all1670 formerly frontend-only observations, has an explicit caller path")
    need(list(core["exports"]) == list(cases.SYMBOLS) and tuple(core["exports"].values()) == cases.ARITIES
         and cases.MAGIC == b"HIADOB01" and cases.ROW_LIMIT == 1000000
         and cases.ARITIES == (2,2,7,2,3,2,2,3,2,1,3,3,2,3,3,2),
         "one exact16-symbol ABI and unchanged complete native-row ceiling")
    for symbol,arity in enumerate(cases.ARITIES):
        need(cases.validate_row(dict(symbol=symbol,args=[0]*arity,expected=0)) == (symbol,False,False),
             "each exact exported scalar signature is accepted without native execution")
    raw,control = controls.derive()
    need(control["original_controls"] == 41 and control["actual_export_count"] == 16
         and control["whole_inverse"] is True, "all41 original object controls and metadata-only full function inverse")
    compile(raw,str(controls.ORIGINAL),"exec",dont_inherit=True,optimize=0)
    parent_proofs = []
    for phase in parent.PHASES:
        scalar,scalar_proof = parent.derive_scalar(phase)
        shared,shared_proof = parent.derive_shared(phase)
        need(('public-device-object-arguments-'+phase).encode("ascii") in scalar
             and scalar_proof["whole_inverse"] is shared_proof["whole_inverse"] is True
             and shared_proof["scalar_adapter"] == scalar_proof,
             "each whole parent reader receives a distinct fresh scalar-reference label")
        compile(scalar,str(parent.SCALAR),"exec",dont_inherit=True,optimize=0)
        compile(shared,str(parent.SHARED),"exec",dont_inherit=True,optimize=0)
        parent_proofs.append(dict(scalar=scalar_proof,shared=shared_proof))
    caller = read(HERE / "caller.c")
    names = re.search(rb"static const char \*names\[16\] = \{([\s\S]*?)\};",caller)
    arities = re.search(rb"static const unsigned arities\[16\] = \{([^}]+)\};",caller)
    need(names is not None and tuple(name.decode("ascii") for name in re.findall(rb'"([^"]+)"',names[1])) == cases.SYMBOLS
         and arities is not None and tuple(map(int,arities[1].split(b","))) == cases.ARITIES,
         "actual C11/C++17 lookup order and all16 exact function signatures")
    expected_cpp = [
        'static_assert(std::is_same<decltype(&'+name+'), function'+str(arity)+
        '>::value, "exact header ABI: '+name+'");'
        for name,arity in zip(cases.SYMBOLS,cases.ARITIES)]
    expected_c = [
        '_Static_assert(_Generic(&'+name+', function'+str(arity)+
        ': 1, default: 0), "exact header ABI: '+name+'");'
        for name,arity in zip(cases.SYMBOLS,cases.ARITIES)]
    header_checks = "\n".join([
        "/* Unevaluated declaration checks bind every real dlsym call type to the public header. */",
        "#ifdef __cplusplus",*expected_cpp,"#else",*expected_c,"#endif\n"]).encode("ascii")
    last_typedef = (b"typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,"
                    b"uint64_t,uint64_t,uint64_t,uint64_t);\n")
    need(caller.count(last_typedef+b"\n"+header_checks+b"\n") == 1
         and caller.count(b"#ifdef __cplusplus\n#include <type_traits>\n") == 1
         and caller.count(b'#include "heptatorch_public_device_object.h"\n') == 1
         and len(expected_cpp) == len(expected_c) == 16,
         "all16 header declarations are exact compile-time C11/C++17 function-pointer checks in the actual caller")
    header_admission = core["header_source_admission"]
    need(header_admission["status"] == "PASS_COMPLETE_SELF_CONTAINED_HEADER_SOURCE_INVERSES"
         and header_admission["current"] == identity(read(CORE / "heptatorch_public_device_object.h"))
         and header_admission["exports"] == core["exports"]
         and len(header_admission["original_headers"]) == 5
         and header_admission["repository_local_includes"] == 0
         and header_admission["standard_includes"] == ["stdint.h","stdint.h"]
         and header_admission["actual_C11_and_CPP17_type_checks_required"] is True
         and header_admission["C_CPP_compiled_here"] is False,
         "the complete fixed old-header inverses bind the self-contained header consumed by both actual compilers")
    old_caller = read(ROOT / "tests/device_value_qualification_v1/caller.c")
    for symbol in range(15):
        pattern = rb"^                case "+str(symbol).encode("ascii")+rb": [^\n]+\n"
        need(len(re.findall(pattern,caller,re.M)) == 1
             and re.findall(pattern,caller,re.M) == re.findall(pattern,old_caller,re.M),
             "every original actual fifteen-export native call is preserved")
    need(b"case 15: actual=registration(row[1],row[2]); break;" in caller
         and b"*count<=1000000" in caller and b"phase<2" in caller,
         "real new function call with unchanged full-row bound and two reload phases")
    builder,reader = read(BUILD),read(HERE / "readback.py")
    need(b"qualification_seconds=120)" in builder and b"qualification_seconds=15)" in builder
         and b'len(candidate["native_cases"]) == 49' in builder
         and b'actual_flat_native_calls=100,actual_owned_stage_invocations=14' in builder
         and b'"public-device-object-fixture-before"' in builder
         and b'"public-device-object-fixture-after"' in builder
         and b'"public-device-object-fixture-final"' in reader
         and b'phases,dependent = cases.replay(raw,requests)' in reader
         and b'object_runtime.produce(' in builder and b'object_runtime.verify(' in reader,
         "all original process/control budgets plus real object production and full independent replay")
    workflow = workflow_check(read,ledger)
    for path,fact in list(inputs.items()):
        read(path,fact)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "complete source admission performed no actual Torch execution")
    return dict(schema="heptatorch.public-device-object.runtime-source.v1",
        status="PASS_COMPLETE_PUBLIC_DEVICE_OBJECT_RUNTIME_SOURCE_ONLY",
        complete_original_device_source=old,complete_current_HIA_source=core,
        whole_source_inverses=records,complete_preserved_definitions=body_count,
        complete_source_edits=edit_count,complete_source_positions=position_count,
        compared_CodeType_fields=list(CODE_FIELDS),complete_current_Python_census=parsed,
        current_Python_files=len(parsed),complete_frontend_contract=identity(read(HERE / "frontend-contract.json")),
        complete_request_shape_census=shapes,complete_parent_receipt_inverses=parent_proofs,
        complete_process_local_argument_controls=argument_controls,
        complete_object_control_inverse=control,actual_export_arities=list(cases.ARITIES),
        complete_public_header_source=header_admission,
        actual_C11_CPP17_header_checks_per_compilation=16,planned_header_checked_compilations=4,
        planned_original_public_requests_per_cold=43688,planned_public_object_requests=87376,
        planned_additional_operational_controls=39,planned_original_native_prefix_per_load=932600,
        planned_registration_calls_per_load=441,all_native_counts_recomputed_from_actual_references=True,
        source_request_shape_control_census_only=True,actual_expected_values_generated_here=0,
        workflow=workflow,inputs=inputs,native_executed=False,Torch_executed=False,
        shared_library_runtime_qualified=False,complete_device_API_qualified=False,
        old_qualification_transferred=False,public_qualification="HOLD")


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
        ("status","current_Python_files","complete_preserved_definitions","planned_public_object_requests")}),flush=True)


if __name__ == "__main__":
    main()
