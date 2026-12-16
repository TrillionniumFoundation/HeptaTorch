#!/usr/bin/env python3
"""Complete old property and new device source admission; no native or Torch execution."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "tools/current_runtime/device_value_runtime_v1/build.py"
CORE = ROOT / "tools/current_runtime/device_value_v1"
ORIGINAL_CHECK = ROOT / "tests/dtype_properties_qualification_v1/check.py"
ORIGINAL_CHECK_PIN = dict(bytes=29118, sha256="1fe09908bcbee5ad2dcf1670496743727e30f4916a286eec610b8e670c6cb168")
REFERENCE_CHECK = ROOT / "tests/device_value_reference_v1/check.py"
REFERENCE_CHECK_PIN = dict(bytes=19368, sha256="730625960fc37fbf027921b45318d0df7f5029f9969d3a757f846e24f70e57a5")
PYTHON_FILES = ("actual.py","raw_controls.py","cases.py","controls.py","loader.py",
                "parent.py","readback.py","check.py")
SOURCE_GROUPS = ("files","documents","frozen_support","immutable_core","reference_sources")
SCOPE_NAMES = {"string-parser":"parser","string-explicit-index":"explicit_index",
               "device-comparison":"value_comparison",
               "frontend-observation-only":"frontend_observation_only"}
RAW_PARTITIONS = {"state-precedence":45,"finish-invalid-state":5,"pending-error-preserved":18,"finish-pending-error":2,"invalid-byte":6,"empty-finish":1,"parts-type-precedence":792,"parts-mode":1386,"parts-negative-index":105,"parts-absent-ignores-index":231,"parts-c10-low8":63,"explicit-descriptor-precedence":792,"explicit-presence-mode":8316,"explicit-already-indexed":2310,"explicit-negative-index":105,"explicit-none-ignores-index":231,"property-descriptor-precedence":153,"format-descriptor-precedence":324,"property-operation":1008,"notice-kind-not-warning-state":126,"format-operation":3024,"format-outside-complete-string":504,"comparison-left-invalid":2025,"comparison-right-invalid":810,"comparison-ordering":144,"comparison-operation":324,"comparison-value-bits":72}


def need(ok,reason):
    if not ok:
        raise ValueError("device value runtime source: "+reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def census(raw, path):
    tree = ast.parse(raw, filename=path)
    compile(raw, path, "exec", dont_inherit=True, optimize=0)
    lines = raw.splitlines(keepends=True)
    definitions, torch_imports = [], []
    def visit(node, owners):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owners = (*owners, node.name)
            start = min([node.lineno] + [item.lineno for item in node.decorator_list])
            body = b"".join(lines[start-1:node.end_lineno]).rstrip(b"\n") + b"\n"
            definitions.append(dict(name=".".join(owners), kind=type(node).__name__, **identity(body)))
        if isinstance(node, ast.Import) and any(item.name == "torch" or item.name.startswith("torch.")
                                               for item in node.names):
            torch_imports.append(list(owners))
        if isinstance(node, ast.ImportFrom) and node.module is not None and (
                node.module == "torch" or node.module.startswith("torch.")):
            torch_imports.append(list(owners))
        for child in ast.iter_child_nodes(node):
            visit(child, owners)
    visit(tree, ())
    return dict(source=identity(raw), complete_definitions=definitions,
                direct_Torch_import_owners=torch_imports)


def definition(raw,name,c_source=False):
    if c_source:
        selected = re.findall(rb"^static [^\n]*\b"+re.escape(name.encode())+
            rb"\([^\n]*\) \{\n[\s\S]*?^\}\n",raw,re.M)
        need(len(selected) == 1,"one complete C helper: "+name)
        return selected[0]
    tree = ast.parse(raw)
    selected = [node for node in ast.walk(tree)
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))
                and node.name == name]
    need(len(selected) == 1,"one entire Python definition across all AST containers: "+name)
    node = selected[0]
    start = min([node.lineno]+[item.lineno for item in node.decorator_list])
    return b"".join(raw.splitlines(keepends=True)[start-1:node.end_lineno]).rstrip(b"\n")+b"\n"


def module(path,raw,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(Path(path).read_bytes() == raw,"entire loaded ordinary source remains unchanged")
    return value


def inverse(original,edits,wanted):
    current,journal = original,[]
    for edit in edits:
        before,after,count = edit["before"].encode("ascii"),edit["after"].encode("ascii"),edit.get("count",1)
        need(before and after and before != after and type(count) is int and count > 0
             and current.count(before) == count,"positive exact complete literal edit")
        positions,cursor = [],0
        for index in range(count):
            at = current.index(before,cursor)
            positions.append(at)
            cursor = at+len(before)
        changed = current.replace(before,after)
        journal.append(dict(before=edit["before"],after=edit["after"],count=count,
            positions_before=positions,
            positions_after=[at+index*(len(after)-len(before)) for index,at in enumerate(positions)],
            input=identity(current),output=identity(changed)))
        current = changed
    need(current == wanted,"whole literal edits produce exactly the complete receiving source")
    positioned,globally = current,current
    for edit in reversed(journal):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        for at in reversed(edit["positions_after"]):
            need(positioned[at:at+len(after)] == after,"entire original recorded-position inverse span")
            positioned = positioned[:at]+before+positioned[at+len(after):]
        need(globally.count(after) == edit["count"],"whole global inverse multiplicity")
        globally = globally.replace(after,before)
    need(positioned == original == globally,"both whole-source inverses recover every original byte")
    return journal


def retained(original,current,rows,c_source=False):
    for row in rows:
        old,new = definition(original,row["name"],c_source),definition(current,row["name"],c_source)
        need(old == new, "entire retained helper body: "+row["name"])
        need(type(row["trailing_newline"]) is bool,
             "the exact declared complete-definition final-newline boundary")
        if not row["trailing_newline"]:
            need(c_source and old.endswith(b"\n"), "only the four original C helper pins exclude their final LF")
            old = old[:-1]
        need(identity(old) == {key:row[key] for key in ("bytes","sha256")},
             "every byte of the declared protected complete helper: "+row["name"])
    return rows


def recorded_inverse(original,current,record):
    need(record["position_semantics"] == "after-each-complete-replacement-stage",
         "runtime journals use the declared after-stage coordinates")
    journal = inverse(original,record["edits"],current)
    need(len(journal) == len(record["edits"])
         and all(row["positions"] == actual["positions_after"]
                 for row,actual in zip(record["edits"],journal)),
         "every runtime recorded position is the full replacement's actual after-stage offset")
    return journal


def workflow_check(read,ledger):
    original_path = ".github/workflows/hia-dtype-properties-runtime.yml"
    current_path = ".github/workflows/hia-device-value.yml"
    inverse_path = HERE / "workflow-edits.json"
    record = json.loads(read(inverse_path))
    original,current = read(ROOT / original_path),read(ROOT / current_path)
    need(record["schema"] == "heptatorch.device-value.runtime-workflow-source-inverse.v1"
         and record["original_path"] == original_path and record["current_path"] == current_path
         and identity(original) == record["original"] and identity(current) == record["current"]
         and original == record["complete_original_text"].encode("ascii"),
         "both complete physical workflows and the whole original before-image")
    journal = recorded_inverse(original,current,record)
    old_text,text = original.decode("ascii"),current.decode("ascii")
    def steps(value):
        matches = list(re.finditer(r"^      - name: ([^\n]+)\n",value,re.M))
        result = {}
        for index,match in enumerate(matches):
            need(match.group(1) not in result, "every complete named workflow step is unique")
            end = matches[index+1].start() if index+1 < len(matches) else len(value)
            result[match.group(1)] = value[match.start():end]
        return result
    old_steps,new_steps = steps(old_text),steps(text)
    labels = list(old_steps)[:17]
    admission = "Bind the complete device source closure and both independent recipe partitions"
    added = [
        "Capture all45 original property and device source pairs at both fixed commits",
        "Observe every actual device descriptor parser and Python recipe in four independent children",
        "Build both complete fifteen-export HIA libraries and execute every original and device call",
        "Independently read all device calls actual parser dependencies and complete reference custody",
        "Recheck every original and device source after the complete pure readback",
    ]
    need(len(old_steps) == 21 and len(labels) == 17
         and all(old_steps[name] == new_steps[name] for name in labels)
         and record["complete_original_execution_steps"] == labels
         and record["complete_preserved_steps"] ==
             {name:identity(old_steps[name].encode("ascii")) for name in labels}
         and list(new_steps) == [*labels[:2],admission,*labels[2:],*added,*list(old_steps)[17:]],
         "all17 original whole execution steps remain verbatim and in their complete original order")
    for variable in ("pins","shared_pins","properties_runtime_pins"):
        pattern = r"^          "+variable+r" = (\{[^\n]+\})$"
        before,after = re.findall(pattern,old_text,re.M),re.findall(pattern,text,re.M)
        need(len(before) == len(after) == 1 and before == after,
             "every original whole source pin table remains unchanged: "+variable)
    groups = re.findall(r"^          device_runtime_pins = (\{[^\n]+\})$",text,re.M)
    expected = {path:fact["sha256"] for group in SOURCE_GROUPS
                for path,fact in ledger[group].items()}
    expected[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = \
        identity(read(HERE / "source-edits.json"))["sha256"]
    need(len(groups) == 1 and json.loads(groups[0]) == expected == record["complete_runtime_pins"],
         "one complete source pin map binds the entire checker and ledger without a hash cycle")
    for path,digest in expected.items():
        read(ROOT / path,dict(sha256=digest))
    initial = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout = [line.strip().strip("/") for line in initial.splitlines() if line.strip()]
    for marker in ("PROPERTY_PATHS","DEVICE_PATHS"):
        extra = re.findall(r"^          git sparse-checkout add --stdin <<'"+marker+
                           r"'\n([\s\S]*?)^          "+marker+r"$",text,re.M)
        need(len(extra) == 1, "one full additive checkout source block: "+marker)
        checkout.extend(line.strip().strip("/") for line in extra[0].splitlines() if line.strip())
    includes = []
    for raw in re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M):
        includes.extend(json.loads(raw))
    required = set(expected)|{current_path,inverse_path.relative_to(ROOT).as_posix()}
    def covers(path,entries):
        return any(path == item or path.startswith(item.rstrip("/")+"/") for item in entries)
    need(all(covers(path,checkout) and covers(path,includes) for path in required)
         and record["checkout_and_archive_complete"] is True,
         "all original new reference core and journal files are both checked out and wholly archived")
    entries = {
        "tests/device_value_qualification_v1/check.py":2,
        "tests/device_value_reference_v1/upstream.py":1,
        "tools/device_value_reference_v1/run.py":1,
        "tools/current_runtime/device_value_runtime_v1/build.py":1,
        "tests/device_value_qualification_v1/readback.py":1,
    }
    for path,count in entries.items():
        need(text.count("python3.12 -I -S -B "+path+" \\\n") == count,
             "each complete source reference producer and reader CLI occurs exactly as declared: "+path)
    need(text.count('            --device-reference "$RUNNER_TEMP/hia-device-value/evidence/device-reference"') == 2
         and text.count('            --output "$RUNNER_TEMP/hia-device-value/application"') == 1
         and text.count('            --application "$RUNNER_TEMP/hia-device-value/application"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-device-value/qualification.json"') == 1
         and '          includes += ["runner-temp/hia-device-value"]' in text
         and '--prefix "$property_root/private-reference"' in new_steps[added[1]]
         and '--copied-manifest "$property_root/evidence/private-copy-manifest.json"' in new_steps[added[1]]
         and '--source-evidence "$device_root/evidence/upstream-sources"' in new_steps[added[1]],
         "all full original and device evidence paths join to the same freshly prepared private installation")
    need(text.count("    timeout-minutes: 360\n") == 1
         and "  cancel-in-progress: false\n" in text
         and record["job_timeout_minutes"] == 360
         and record["host_compile_seconds"] == 120 and record["host_call_seconds"] == 15
         and record["original_deadlines_and_native_gates_unchanged"] is True
         and record["old_qualification_transferred"] is False
         and record["native_schema_promoted"] is False,
         "every original time budget and the bounded receiving qualification scope remain explicit")
    return dict(original=identity(original),workflow=identity(current),
        whole_inverse=identity(read(inverse_path)),whole_edits=len(journal),
        complete_original_steps=len(labels),complete_runtime_pins=len(expected),
        current_steps=len(new_steps),required_paths=len(required),
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        after_stage_positions=True,checkout_and_archive_complete=True)


def check(upstream=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "isolated unoptimized CPython3.12 source admission")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source admission imports no Torch")
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()
                                    if key in ("bytes","sha256")),
             "entire fixed source identity: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "every whole repeated source is stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    ledger = json.loads(read(HERE / "source-edits.json"))
    need(ledger["schema"] == "heptatorch.device-value.runtime-source-inverse.v1"
         and ledger["position_semantics"] == "after-each-complete-replacement-stage"
         and len(ledger["files"]) == 10 and len(ledger["documents"]) == 1
         and len(ledger["frozen_support"]) == 111 and len(ledger["immutable_core"]) == 9
         and len(ledger["reference_sources"]) == 23 and len(ledger["whole_source_inverses"]) == 8
         and ledger["scope_flags"]["compiler_or_supervisor_modified"] is False
         and ledger["scope_flags"]["old_image_qualification_transferred"] is False
         and ledger["scope_flags"]["native_schema_promoted"] is False
         and ledger["scope_flags"]["public_acceptance_promoted"] is False,
         "complete separate runtime core reference and frozen support source closure")
    sources = {}
    for group in SOURCE_GROUPS:
        for path,fact in ledger[group].items():
            need(path not in sources, "each physical source belongs to exactly one complete source group")
            sources[path] = read(ROOT / path,fact)
    need(set(ledger["files"]) ==
         {(HERE/name).relative_to(ROOT).as_posix() for name in (*PYTHON_FILES,"caller.c")} |
         {BUILD.relative_to(ROOT).as_posix()}
         and (HERE / "source-edits.json").relative_to(ROOT).as_posix() not in sources
         and ".github/workflows/hia-device-value.yml" not in sources
         and (HERE / "workflow-edits.json").relative_to(ROOT).as_posix() not in sources,
         "all ten complete current sources and no checker ledger or workflow hash cycle")

    original_gate = module(ORIGINAL_CHECK,read(ORIGINAL_CHECK,ORIGINAL_CHECK_PIN),
                           "device_runtime_whole_original_property_source_gate")
    original_result = original_gate.check(upstream)
    need(original_result["status"] == "PASS_COMPLETE_DTYPE_PROPERTIES_RUNTIME_SOURCE_ONLY"
         and original_result["current_Python_files"] == 9
         and original_result["planned_original_seven_export_calls"] == 592576
         and original_result["planned_actual_public_observations"] == 329
         and original_result["raw_property_controls"] == 11500,
         "the entire original property checker runs with every inherited scalar shared source and workflow gate")
    for path,fact in original_result["inputs"].items():
        read(path,fact)
    constructor = module(CORE / "compose.py",read(CORE / "compose.py"),
                         "device_runtime_whole_immutable47_constructor")
    source,core = constructor.compose()
    need(core["status"] == "PASS_COMPLETE_DEVICE_VALUE_SOURCE_ONLY"
         and core["current_functions"] == 47 and core["unchanged_original_functions"] == 25
         and core["added_functions"] == 22 and len(core["exports"]) == 15
         and source == read(CORE / "exports.hepta")
         and core["HIA_compiled"] is False and core["HIA_executed"] is False,
         "the entire immutable25-plus22 HIA constructor and all fifteen scalar export contracts")
    for path,fact in core["inputs"].items():
        read(path,fact)
    reference_gate = module(REFERENCE_CHECK,read(REFERENCE_CHECK,REFERENCE_CHECK_PIN),
                            "device_runtime_whole_independent_reference_source_gate")
    reference = reference_gate.check()
    need(reference["status"] == "PASS_COMPLETE_DEVICE_REFERENCE_SOURCE_AND_WORKFLOW_ONLY"
         and reference["complete_source_proof"]["status"] == "PASS_COMPLETE_DEVICE_REFERENCE_SOURCES_ONLY"
         and len(reference["complete_source_proof"]["whole_source_inverses"]) == 7
         and len(reference["complete_source_proof"]["complete_original_blocks"]) == 23
         and reference["reference_processes_executed"] == 0,
         "the whole independent reference checker replays all seven before-stage journals and its frozen workflow")
    for path,fact in reference["complete_inputs"].items():
        read(path,fact)

    records,retained_count,total_edits = [],0,0
    for row in ledger["whole_source_inverses"]:
        original = row["complete_original_text"].encode("ascii")
        current = read(ROOT / row["current_path"],row["current"])
        need(identity(original) == row["original"] and current == sources[row["current_path"]],
             "the full original before-image and complete receiving physical source")
        if row.get("original_embedded",False):
            need(row["original_path"] == row["current_path"] ==
                     "tests/device_value_qualification_v1/cases.py"
                 and row["original_git_blob"] == "de2ea125ee0ede079874d2795e5fc9708fb45f84"
                 and hashlib.sha1(b"blob "+str(len(original)).encode("ascii")+b"\0"+original).hexdigest() ==
                     row["original_git_blob"],
                 "whole frozen root draft before-image for the additive independent partition check")
        else:
            need(read(ROOT / row["original_path"],row["original"]) == original,
                 "every whole ancestor source still exists unchanged at its original path")
        journal = recorded_inverse(original,current,row)
        protected = retained(original,current,row["complete_preserved_definitions"],
                             row["current_path"].endswith(".c"))
        retained_count += len(protected)
        total_edits += len(journal)
        records.append(dict(path=row["current_path"],original_path=row["original_path"],
            original=identity(original),current=identity(current),edits=len(journal),
            complete_protected_definitions=protected,after_stage_positions=True,
            whole_forward=True,whole_position_inverse=True,whole_global_inverse=True))
    need(total_edits == 102 and retained_count == 43 and len(records) == 8,
         "all102 explicit complete source edits and all43 whole protected definitions")

    need({path.name for path in HERE.glob("*.py")} == set(PYTHON_FILES)
         and {path.name for path in BUILD.parent.glob("*.py")} == {"build.py"},
         "exact eight current test Python files and one distinct complete native builder")
    parsed = {}
    for path in [HERE/name for name in PYTHON_FILES]+[BUILD]:
        raw = read(path)
        parsed[path.relative_to(ROOT).as_posix()] = census(raw,str(path))
        tree = ast.parse(raw)
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords,
                     "every complete precondition has its explicit reason")
        if path in (HERE / "check.py",HERE / "readback.py",BUILD):
            guards = [node for node in tree.body if isinstance(node,ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node,ast.Call)
                and isinstance(node.func,ast.Name) and node.func.id == "main" for node in ast.walk(guards[0])),
                "each new actual CLI invokes its real complete main")
    need(all(not row["direct_Torch_import_owners"] for row in parsed.values()),
         "no candidate runtime source or pure reader imports Torch")
    modules = {name:module(HERE/(name+".py"),read(HERE/(name+".py")),"device_runtime_source_"+name)
               for name in ("actual","raw_controls","cases","controls","loader","parent","readback")}
    builder = module(BUILD,read(BUILD),"device_runtime_complete_builder_definitions")
    cases = modules["cases"]
    need(cases.SYMBOLS == tuple(core["exports"])
         and cases.SYMBOLS[:8] == cases.parent().SYMBOLS
         and cases.ARITIES == tuple(core["exports"].values()) ==
             (2,2,7,2,3,2,2,3,2,1,3,3,2,3,3)
         and cases.MAGIC == b"HIADEV01" and cases.ROW_LIMIT == 1000000
         and cases.CHAIN == 1 << 63 and cases.OPAQUE == 1 << 62,
         "all fifteen exact typed signatures preserve the complete original eight-export prefix")
    base = builder.bootstrap()
    need(builder.BASE == modules["readback"].BASE and builder.BASE_SHA == modules["readback"].BASE_SHA
         and builder.BASE_SHA == identity(read(builder.BASE))["sha256"]
         and list(inspect.signature(base.Inputs.json).parameters) == ["self","path"],
         "producer and reader retain the exact whole original Inputs API and process owner implementation")

    recipe_path = ROOT / "tests/device_value_reference_v1/cases.py"
    subset_path = ROOT / "tests/device_value_reference_v1/subset.py"
    recipes = module(recipe_path,read(recipe_path),"device_runtime_complete_result_free_recipes").requests()
    subset = module(subset_path,read(subset_path),"device_runtime_independent_result_free_scope")
    selected = modules["actual"].selection(recipes)
    independent = subset.partition(recipes)
    mapped = {row["index"]:SCOPE_NAMES[row["route"]] for row in selected["complete_partition"]}
    need(len(recipes) == selected["complete_recipe_count"] == 43688
         and len(selected["complete_partition"]) == len(mapped) == 43688
         and mapped == independent and set(mapped) == set(range(43688))
         and selected["selection_uses_actual_outcomes"] is False
         and selected["unselected_candidate_completion_credit"] == 0
         and selected["by_route"] == {"string-parser":6672,"string-explicit-index":5586,
                                     "device-comparison":29760,"frontend-observation-only":1670}
         and cases.SCOPE_NAMES == SCOPE_NAMES and cases.REFERENCE_SUBSET == subset_path
         and cases.REFERENCE_SUBSET_PIN == identity(read(subset_path)),
         "both full independent recipe-only partitions agree before any actual observations")
    partition = dict(complete_recipes=43688,complete_selection=selected,
        complete_independent_partition=[dict(index=index,route=independent[index]) for index in range(43688)],
        mapping=SCOPE_NAMES,actual_observations_read=0,selected_failures_removed=False)

    parent_records = []
    for phase in modules["parent"].PHASES:
        scalar,scalar_proof = modules["parent"].derive_scalar(phase)
        shared,shared_proof = modules["parent"].derive_shared(phase)
        for derived,proof,path in ((scalar,scalar_proof,modules["parent"].SCALAR),
                                   (shared,shared_proof,modules["parent"].SHARED)):
            original = read(path)
            need(identity(derived) == proof["receiving"] and proof["whole_inverse"] is True,
                 "complete original parent reader with only its declared distinct receipt transformation")
            inverse(original,proof["edits"],derived)
            ast.parse(derived)
            compile(derived,str(path),"exec",dont_inherit=True,optimize=0)
        need(('reference.read(args.reference,"device-value-arguments-'+phase+'")').encode("ascii") in scalar
             and ('"device-value-arguments-'+phase+'-original-pure.json"').encode("ascii") in scalar,
             "all three parent reader receipts use the independent device namespace")
        parent_records.append(shared_proof)
    specialized,control_proof = modules["controls"].derive()
    control_record = next(row for row in ledger["whole_source_inverses"]
                          if row["current_path"].endswith("/controls.py"))
    need(specialized == control_record["complete_receiving_41_control_body"].encode("ascii")
         and control_proof["original_controls"] == 41 and control_proof["actual_export_count"] == 15
         and control_proof["literal_edits"] == 3,
         "the whole original41 object-control function retains all predicates at the fifteen-export layout")
    inverse(control_record["complete_original_41_control_body"].encode("ascii"),
            modules["controls"].LEDGER["edits"],specialized)

    raw_rows,raw_population = modules["raw_controls"].fixtures()
    need(len(raw_rows) == raw_population["raw_ABI_controls"] == 22922
         and raw_population["by_partition"] == RAW_PARTITIONS
         and raw_population["raw_controls_passed_to_actual_Torch"] == 0
         and len({(row["symbol"],*row["args"]) for row in raw_rows}) == 22922
         and all(row["reference_index"] is None and row["device_reference"] is None
                 and row["expected_opaque_state"] is False and row["kind"].startswith("device/raw-")
                 for row in raw_rows),
         "all22922 distinct raw ABI controls remain separate from independent actual observations")
    for row in raw_rows:
        symbol,chained,opaque = cases.validate_row(row)
        need(8 <= symbol <= 14 and not chained and not opaque,
             "each complete raw ABI request has exactly its own actual typed arity")
    shape_controls = [
        ("symbol-bool",dict(symbol=True,args=[0,0],expected=0)),
        ("unknown-symbol",dict(symbol=15,args=[0],expected=0)),
        ("unknown-flag",dict(symbol=(1<<61)|8,args=[0,0],expected=0)),
        ("wrong-arity",dict(symbol=9,args=[0,0],expected=0)),
        ("argument-bool",dict(symbol=8,args=[False,0],expected=0)),
        ("argument-overflow",dict(symbol=8,args=[1<<64,0],expected=0)),
        ("expected-bool",dict(symbol=8,args=[0,0],expected=False)),
        ("opaque-nonbyte",dict(symbol=8|cases.OPAQUE,args=[0,256],expected=0)),
        ("opaque-state-placeholder",dict(symbol=8|cases.OPAQUE,args=[1,65],expected=0)),
        ("opaque-expectation-placeholder",dict(symbol=8|cases.OPAQUE,args=[0,65],expected=1)),
        ("opaque-wrong-symbol",dict(symbol=9|cases.OPAQUE,args=[0],expected=0)),
        ("chain-wrong-symbol",dict(symbol=8|cases.CHAIN,args=[0,65],expected=0)),
    ]
    refusals = []
    for label,row in shape_controls:
        try:
            cases.validate_row(row)
        except ValueError:
            refusals.append(label)
        else:
            raise ValueError("complete request shape accepted a changed source control: "+label)
    need(len(refusals) == 12, "all twelve complete source-only request-shape controls reject")
    valid_shapes = [
        (dict(symbol=8|cases.OPAQUE,args=[0,65],expected=0),(8,False,True)),
        (dict(symbol=8|cases.CHAIN|cases.OPAQUE,args=[0,255],expected=0),(8,True,True)),
        (dict(symbol=9|cases.CHAIN,args=[0],expected=0),(9,True,False)),
    ]
    need(all(cases.validate_row(row) == expected for row,expected in valid_shapes),
         "the exact local parser flag shapes have no synthetic intermediate expected state")

    caller = read(HERE / "caller.c")
    names = re.search(rb"static const char \*names\[15\] = \{([\s\S]*?)\};",caller)
    arities = re.search(rb"static const unsigned arities\[15\] = \{([^}]+)\};",caller)
    need(names is not None and tuple(value.decode("ascii") for value in
         re.findall(rb'"([^"]+)"',names[1])) == cases.SYMBOLS
         and arities is not None and tuple(int(value) for value in arities[1].split(b",")) == cases.ARITIES
         and b"typedef uint64_t (*function1)(uint64_t);" in caller
         and b"typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);" in caller
         and b"case 2: actual=bind(row[1],row[2],row[3],row[4],row[5],row[6],row[7]); break;" in caller
         and b"case 8: actual=parse_step(first_argument,row[2]); break;" in caller
         and b"case 9: actual=parse_finish(first_argument); break;" in caller
         and b"for (unsigned phase=0;phase<2;++phase)" in caller,
         "all fifteen actual typed C/C++ calls include the unchanged real seven-argument call")
    original_caller = read(ROOT / "tests/dtype_properties_qualification_v1/caller.c")
    for symbol in range(8):
        pattern = rb"^                case "+str(symbol).encode("ascii")+rb": [^\n]+\n"
        need(re.findall(pattern,caller,re.M) == re.findall(pattern,original_caller,re.M)
             and len(re.findall(pattern,caller,re.M)) == 1,
             "every original complete eight-export dispatch line remains byte-identical")
    builder_raw,reader_raw = read(BUILD),read(HERE / "readback.py")
    need(b'qualification_seconds=120)' in builder_raw and b'qualification_seconds=15)' in builder_raw
         and b'"device-value-fixture-before"' in builder_raw
         and b'"device-value-fixture-after"' in builder_raw
         and b'"device-value-fixture-final"' in reader_raw
         and reader_raw.count(b"phases,dependent = cases.replay(raw,requests)") == 1
         and b"cases.decode(raw,requests)" not in reader_raw
         and b"cases.decode_proof(raw,requests)" not in reader_raw,
         "unchanged host deadlines distinct fresh receipts and one complete replay per actual raw stream")
    for left,right,wanted in (({"value":2**64-1,"rows":(1,2)},{"value":2**64-1,"rows":[1,2]},True),
                             ({"value":True},{"value":1},False),({"a":1},{"b":1},False)):
        need(modules["readback"].same(left,right) is wanted,
             "all exact JSON values numeric types and complete field sets remain distinct")
    workflow = workflow_check(read,ledger)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete admitted source remains unchanged")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "the complete source preflight executes no Torch")
    return dict(schema="heptatorch.device-value.runtime-source.v1",
        status="PASS_COMPLETE_DEVICE_VALUE_RUNTIME_SOURCE_ONLY",
        complete_original_property_source=original_result,complete_device_source=core,
        complete_independent_reference_source=reference,complete_recipe_partition=partition,
        complete_source_inverses=records,complete_current_retained_helpers=retained_count,
        complete_source_edits=total_edits,complete_parent_receipt_inverses=parent_records,
        complete_object_control_inverse=control_proof,complete_Python_census=parsed,
        current_Python_files=9,actual_export_arities=list(cases.ARITIES),
        raw_device_controls=22922,raw_device_control_groups=raw_population["by_partition"],
        source_request_shape_controls=refusals,
        dependent_decoder_invoked_without_original_prefix=False,
        planned_original_eight_export_calls=688976,planned_actual_CPP_descriptors=5376,
        planned_actual_CPP_parser_inputs=1784,planned_actual_Python_observations=43688,
        expected_device_rows_generated_from_actual_records_only=True,
        actual_device_expectations_generated_here=0,workflow=workflow,inputs=inputs,
        native_executed=False,Torch_executed=False,shared_library_qualified=False,
        device_value_ABI_runtime_qualified=False,complete_device_frontend_qualified=False,
        old_image_qualification_transferred=False,native_schema_promoted=False,
        public_acceptance_promoted=False,public_qualification="HOLD")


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
        ("status","current_Python_files","raw_device_controls","planned_actual_Python_observations")}),
        flush=True)


if __name__ == "__main__":
    main()
