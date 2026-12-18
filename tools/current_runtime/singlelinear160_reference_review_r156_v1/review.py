"""Read-only source/data audit of the fixed215 single-gradient add/sub160 capsule."""
import argparse
import ast
import collections
import copy
import difflib
import hashlib
import json
from pathlib import Path
import stat
import sys

ATTEMPTS = {}
def audit(event, args):
    if event.startswith(("socket.", "subprocess.", "os.exec", "os.spawn")) or event in (
        "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp", "pty.spawn"
    ) or (event == "import" and str(args[0]).split(".")[0] == "torch"):
        ATTEMPTS[event] = ATTEMPTS.get(event, 0) + 1
        raise RuntimeError("this audit only reads source and recorded JSON")
sys.addaudithook(audit)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def compact(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def functions(text):
    return {n.name: ast.get_source_segment(text, n) for n in ast.parse(text).body
            if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def package(raw, count):
    value = json.loads(raw)
    need(len(value["files"]) == count, "complete frozen package population")
    for name, row in value["files"].items():
        need(Path(name).name == name and set(row) == {"text", "pin"}
             and pin(row["text"].encode()) == row["pin"], "whole source file: " + name)
    index_raw = value["files"]["source-index.json"]["text"].encode()
    need(pin(index_raw) == value["source_manifest"], "whole actual source index")
    index = json.loads(index_raw)
    need(set(index["files"]) | {"source-index.json"} == set(value["files"]),
         "closed source index and complete source capsule")
    for name, wanted in index["files"].items():
        need(value["files"][name]["pin"] == wanted, "whole indexed source identity: " + name)
    return value


def text(files, name):
    return files[name]["text"]


def parent_census(current, parent):
    files, old = current["files"], parent["files"]
    census = json.loads(text(files, "parent-source-census.json"))
    need(census["parent_frozen_packet"] == dict(
        git_blob="72df7349bf6a7d28e2060eead972695bdb07e5c4", bytes=532286,
        sha256="647cf8da96dddbd4ea1f3f94803889024f4d6840f1003e81b234f1ec389e6ea0"),
        "explicit immutable complete parent capsule")
    need(set(census["files"]) == set(old) and len(old) == 34,
         "all original thirty-four files")
    rows = {}
    for name, row in census["files"].items():
        need(row["path"] in files and row["pin"] == old[name]["pin"]
             and files[row["path"]] == old[name], "entire original parent bytes: " + name)
        rows[name] = dict(embedded_path=row["path"], whole_original=old[name]["pin"],
                          entire_bytes_equal=True)
    return rows


def inverse_chains(files):
    histories = (
        ("whole-source-inverses.json", ""),
        ("source-parent-inverses.json", ""),
        ("basis-singlediv80-source-parent-inverses.json", "basis-singlediv80-"),
        ("basis-div48-source-parent-inverses.json", "basis-div48-"),
    )
    results = []
    for ledger_name, prefix in histories:
        ledger = json.loads(text(files, ledger_name))
        expected = {"cases.py", "worker.py", "run.py"} if not prefix and ledger_name == "whole-source-inverses.json" else {
            "cases.py", "driver.py", "worker.py", "run.py", "source-proof.py"}
        need(set(ledger["files"]) == expected, "complete declared whole-source inverse population")
        for name, row in ledger["files"].items():
            before, after = text(files, row["basis"]), text(files, prefix + name)
            need(pin(before.encode()) == row["original"] and pin(after.encode()) == row["effective"],
                 "whole original and effective source endpoints")
            forward = before
            for edit in row["edits"]:
                need(forward.count(edit["before"]) == edit["count"], "exact whole forward cardinality")
                forward = forward.replace(edit["before"], edit["after"])
            need(forward == after, "entire derived source equals exact forward replay")
            reverse = after
            for edit in reversed(row["edits"]):
                need(reverse.count(edit["after"]) == edit["count"], "exact whole inverse cardinality")
                reverse = reverse.replace(edit["after"], edit["before"])
            need(reverse == before, "entire original source restored")
            results.append(dict(ledger=ledger_name, source=prefix + name, basis=row["basis"],
                original=row["original"], effective=row["effective"], edits=row["edits"],
                whole_forward_and_reverse_exact=True))
    need(len(results) == 18, "three original-root and five plus five plus five source chains")
    return results


def all_guards(source):
    rows = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
            rows.append(dict(line=node.lineno, test=ast.unparse(node.args[0]),
                label=ast.literal_eval(node.args[1]) if isinstance(node.args[1], ast.Constant) else ast.unparse(node.args[1]),
                syntax=ast.dump(node, include_attributes=False)))
    return rows


def source_guards(files, parent):
    changed_expected = {
        "cases.py": {"whole literal derived80 single-gradient division population", "one literal binary operation"},
        "driver.py": {"entire newly declared division domain"},
        "worker.py": {"fixed reference source contract", "all original-derived80 literal division inputs",
                      "whole source-bound actual80 observations",
                      "all240 actual events,204 backwards,24 mutations and20 genuine Saved or freed errors"},
        "run.py": {"all actual80 belong to the same complete original-provenance child",
                   "all actual graph cases and math-runtime identity",
                   "complete source-bound division observations in the same proven process",
                   "whole actual division case, original repeated backwards and literal lifetime"},
    }
    expected_counts = {"cases.py": 11, "driver.py": 5, "worker.py": 21, "run.py": 18}
    output = {}
    for name in ("cases.py", "driver.py", "worker.py", "run.py", "source-proof.py"):
        old, new = text(parent["files"], name), text(files, name)
        oldf, newf = functions(old), functions(new)
        row = dict(before=pin(old.encode()), after=pin(new.encode()),
                   complete_source_diff="".join(difflib.unified_diff(
                       old.splitlines(True), new.splitlines(True),
                       fromfile="original80/" + name, tofile="new160/" + name)),
                   complete_function_pins={key: dict(
                       before=pin(oldf[key].encode()) if key in oldf else None,
                       after=pin(newf[key].encode()) if key in newf else None,
                       unchanged=oldf.get(key) == newf.get(key))
                       for key in sorted(set(oldf) | set(newf))})
        if name in changed_expected:
            oc, nc = all_guards(old), all_guards(new)
            remaining = collections.Counter(x["syntax"] for x in nc)
            missing = []
            for value in oc:
                if remaining[value["syntax"]]:
                    remaining[value["syntax"]] -= 1
                else:
                    missing.append(value)
            need(len(oc) == len(nc) == expected_counts[name]
                 and {x["label"] for x in missing} == changed_expected[name],
                 "only exact reviewed source-domain and population guards differ")
            row.update(original_guards=oc, current_guards=nc,
                       changed_original_guards=missing)
        output[name] = row

    old_run, new_run = (text(f, "run.py") for f in (parent["files"], files))
    old_worker, new_worker = (text(f, "worker.py") for f in (parent["files"], files))
    def one(root, predicate):
        found = [n for n in ast.walk(ast.parse(root)) if predicate(n)]
        need(len(found) == 1, "one complete reviewed source block")
        return found[0]
    def whole_node(src, predicate):
        return ast.get_source_segment(src, one(src, predicate))
    lock = lambda n: isinstance(n, ast.With) and len(n.items) == 1 and ast.unparse(n.items[0].context_expr) == "lock_path.open('r+b')"
    streams = lambda n: isinstance(n, ast.For) and ast.unparse(n.target) == "channel"
    need(whole_node(old_run, lock) == whole_node(new_run, lock),
         "whole original lock, both custody reads, actual process and release scope unchanged")
    need(whole_node(old_run, streams) == whole_node(new_run, streams),
         "whole original stdout/stderr readback loop unchanged")
    strict_labels = (
        "whole actual child completed without cleanup or error",
        "exact whole actual request and process",
        "clean actual reference stderr",
        "same original actual private Python and all11 predicates",
    )
    old_g = {r["label"]:r for r in all_guards(old_run)}
    new_g = {r["label"]:r for r in all_guards(new_run)}
    for label in strict_labels:
        need(old_g[label]["syntax"] == new_g[label]["syntax"], "whole original process/provenance gate: " + label)
    worker_labels = (
        "real ordinary -B private Torch child",
        "original eleven observation precedes any Torch import",
        "whole unchanged original eleven collector",
        "actual original eleven predicates",
        "same actual process for original provenance and matmul",
        "all actual CPU RNG bytes unchanged",
        "original CPU capability and single thread",
        "both earliest source and original process audits",
        "all reference source files unchanged",
        "actual argv unchanged",
        "entire original provenance report unchanged",
    )
    ow = {r["label"]:r for r in all_guards(old_worker)}
    nw = {r["label"]:r for r in all_guards(new_worker)}
    for label in worker_labels:
        need(ow[label]["syntax"] == nw[label]["syntax"], "whole original worker predicate: " + label)
    for name in ("original-snapshot.py", "original-identity.py", "runtime-profile.py"):
        need(files[name] == parent["files"][name], "complete original snapshot/identity/CPU helper bytes")
    output["process_scope"] = dict(
        complete_lock_block=pin(whole_node(new_run, lock).encode()),
        complete_stream_loop=pin(whole_node(new_run, streams).encode()),
        whole_original_supervisor_guards=list(strict_labels),
        whole_original_worker_guards=list(worker_labels),
        actual_receipt_or_process_invoked=False)
    return output


def collector_source(files, existing_proof):
    driver_tree = ast.parse(text(files, "driver.py"))
    assignments = [n for n in driver_tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "EDITS" for t in n.targets)]
    need(len(assignments) == 1, "one declared complete collector derivation")
    edits = ast.literal_eval(assignments[0].value)
    need(len(edits) == 3, "exact three declared collector substitutions")
    source = text(files, "basis-f64-reference.py")
    original = functions(source)["collect"]
    effective = original
    for before, after, count in edits:
        need(effective.count(before) == count, "complete original collector replacement")
        effective = effective.replace(before, after)
    restored = effective
    for before, after, count in reversed(edits):
        need(restored.count(after) == count, "complete collector inverse cardinality")
        restored = restored.replace(after, before)
    need(restored == original, "whole original collector restored without executing it")
    proof = existing_proof["collector"]
    need(pin(original.encode()) == proof["original_collect"]
         and pin(effective.encode()) == proof["effective_collect"]
         and proof["edits"] == [dict(before=a,after=b,count=c) for a,b,c in edits],
         "actual source-admission collector identity independently reproduced")
    old_parent_driver = ast.parse(text(files, "basis-singlediv80-driver.py"))
    old_edits = ast.literal_eval(next(n.value for n in old_parent_driver.body
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EDITS" for t in n.targets)))
    old_effective = original
    for before, after, count in old_edits:
        need(old_effective.count(before) == count, "complete parent collector replacement")
        old_effective = old_effective.replace(before, after)
    need(edits[:2] == old_edits[:2]
         and edits[2] == (old_edits[2][0],
             'if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved"):',
             1), "new collector only adds the explicitly named no-Saved action")
    def nodes(s):
        main = ast.parse(s).body[0]
        return {n.name: ast.get_source_segment(s, n) for n in main.body if isinstance(n, ast.FunctionDef)}
    original_nested, current_nested = nodes(original), nodes(effective)
    unchanged = {}
    for name in ("make", "value", "subject", "state"):
        need(original_nested[name] == current_nested[name], "complete original input/None/lifetime observer: " + name)
        unchanged[name] = pin(current_nested[name].encode())

    def seed_branch(s):
        candidates = []
        for n in ast.walk(ast.parse(s)):
            if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and ast.unparse(n.test.left) == "action":
                if len(n.test.ops) == 1 and isinstance(n.test.ops[0], ast.In) and isinstance(n.test.comparators[0], ast.Tuple):
                    values = ast.literal_eval(n.test.comparators[0])
                    if "backward_saved_error" in values:
                        candidates.append(n)
        need(len(candidates) == 1, "one original backward seed/retain routing branch")
        return candidates[0]
    old_seed, new_seed = seed_branch(old_effective), seed_branch(effective)
    need([ast.unparse(n) for n in new_seed.body] == ["seed_index = 1", "retain = False"],
         "no-Saved action uses exactly original seed one and retain false")
    normalized_seed = copy.deepcopy(new_seed)
    normalized_seed.test = copy.deepcopy(old_seed.test)
    need(ast.dump(normalized_seed, include_attributes=False) == ast.dump(old_seed, include_attributes=False),
         "every other original seed/free/retain branch statement unchanged")
    old_actions = ast.literal_eval(old_seed.test.comparators[0])
    new_actions = ast.literal_eval(new_seed.test.comparators[0])
    need(tuple(new_actions) == tuple(old_actions) + ("backward_without_saved",),
         "no unrelated seed dispatch expansion")
    return dict(original=pin(original.encode()), parent80=pin(old_effective.encode()),
                effective=pin(effective.encode()), edits=proof["edits"],
                complete_new_collector_source=effective,
                complete_unchanged_None_and_input_functions=unchanged,
                complete_new_seed_branch=ast.get_source_segment(effective,new_seed),
                old_special_actions=list(old_actions), new_special_actions=list(new_actions),
                collector_compiled_or_executed=False,
                observed_RuntimeError_handler_and_final_error_count_check_unchanged=True)


def population(files, collector):
    old = json.loads(text(files, "basis-singlediv80-cases.json"))
    current = json.loads(text(files, "cases.json"))
    origin = json.loads(text(files, "population-origin.json"))
    need(len(old) == 80 and len(current) == 160 and [r["id"] for r in old] == list(range(80)),
         "complete original eighty and current one hundred sixty cases")
    all_expected, projection, routes = [], [], []
    allowed = {"id", "name", "operation", "operation_selector", "actions", "error_events"}
    differences = set()
    def route(action, specials):
        if action in specials:
            return dict(seed_index=1, retain_graph=False)
        if action == "backward_free":
            return dict(seed_index=0, retain_graph=False)
        head, value = action.rsplit("_", 1)
        need(head == "backward" and value in ("0", "1", "2"), "closed original numbered backward action")
        number = int(value)
        return dict(seed_index=number, retain_graph=number < 2)

    for operation, selector in (("add", 1), ("sub", 2)):
        for parent in old:
            index = len(all_expected)
            need(parent["operation"] == "div" and parent["operation_selector"] == 4
                 and parent["name"].startswith("div/"), "exact original operation source")
            expected = copy.deepcopy(parent)
            actions, changes = [], []
            for event, action in enumerate(parent["actions"]):
                new_action = "backward_without_saved" if action in ("backward_saved_error", "backward_freed_error") else action
                actions.append(new_action)
                if new_action != action:
                    changes.append(dict(event=event, original_action=action, action=new_action,
                                        seed_index=1, retain_graph=False))
                if action.startswith("backward_"):
                    before = route(action, collector["old_special_actions"])
                    after = route(new_action, collector["new_special_actions"])
                    need(before == after, "each complete original backward retains its exact seed and retain flag")
                    routes.append(dict(case=index, parent_case=parent["id"], operation=operation,
                                       event=event, before_action=action, after_action=new_action,
                                       before=before, after=after))
            need(len(changes) == parent["error_events"], "every original expected error explicitly mapped")
            expected.update(id=index, name=operation + "/" + parent["name"][4:],
                            operation=operation, operation_selector=selector,
                            actions=actions, error_events=0)
            need(current[index] == expected, "entire case equals exact parent projection")
            fields = {key for key in set(parent) | set(current[index]) if parent.get(key) != current[index].get(key)}
            need(fields <= allowed and set(parent) == set(current[index]),
                 "no undeclared field, geometry, gradient, retention or lifetime changes")
            differences.update(fields)
            projection.append(dict(id=index,parent_singlediv80_id=parent["id"],operation=operation,
                operation_selector=selector,gradient_flags=expected["requires_grad"],
                original_error_events=parent["error_events"],error_events=0,
                original_actions=parent["actions"],actions=actions,action_changes=changes,
                physical_inputs_unchanged=True,retained=expected["retained"],shared_parent=expected["shared_parent"]))
            all_expected.append(expected)
    need(differences == allowed and current == all_expected, "all and only six explicitly declared fields change")
    need(origin["projection"] == projection and set(origin["changed_fields_relative_to_singlediv80"]) == allowed,
         "all one hundred sixty complete declared projection rows")
    need(origin["parent_singlediv80"] == pin(text(files,"basis-singlediv80-cases.json").encode())
         and origin["effective"] == pin(text(files,"cases.json").encode())
         and origin["population_sha256"] == pin(compact(current))["sha256"],
         "whole parent fixture and current complete literal population hashes")
    counts = collections.Counter(a for row in current for a in row["actions"])
    need(sum(counts.values()) == 480 and len(routes) == 408
         and sum(v for k,v in counts.items() if k.startswith("mutate_")) == 48
         and sum(v for k,v in counts.items() if k.startswith("release_")) == 24
         and counts["backward_without_saved"] == 40
         and counts["backward_saved_error"] == counts["backward_freed_error"] == 0
         and sum(r["error_events"] for r in current) == 0,
         "complete literal action/expected-error counts")
    old_unsaved = [r["id"] for r in old if "backward_after_unsaved_mutation" in r["actions"]]
    new_unsaved = [r["id"] for r in current if "backward_after_unsaved_mutation" in r["actions"]]
    need(old_unsaved == [56,62,68,74] and new_unsaved == old_unsaved + [n+80 for n in old_unsaved],
         "all original80 after-unsaved-mutation actions remain intact in both operations")
    need(all(r["scope"] == "single_grad_same_shape" and r["shared_parent"] is False
             and r["requires_grad"] in ([True,False],[False,True])
             and all(type(v) is bool for v in r["requires_grad"]) for r in current),
         "unchanged fixed one-gradient distinct-leaf population")
    return dict(complete_projection=projection, complete_backward_seed_routes=routes,
        action_counts=dict(counts), changed_fields=sorted(differences),
        original_after_unsaved_mutation_cases=old_unsaved,
        current_after_unsaved_mutation_cases=new_unsaved,
        cases=160,events=480,backwards=408,expected_errors=0,mutations=48,releases=24,
        renamed_original_error_actions=40,actual_successes_observed=False)


def run(request_path):
    root = request_path.parent
    request_raw = request_path.read_bytes()
    request = json.loads(request_raw)
    need(pin(Path(__file__).read_bytes()) == request["code"], "whole frozen independent reviewer")
    config_raw = (root / "input-config.json").read_bytes()
    need(pin(config_raw) == request["config"], "whole frozen review configuration")
    config = json.loads(config_raw)
    raw = {}
    for name, wanted in config["inputs"].items():
        value = (root/name).read_bytes()
        need(pin(value) == wanted, "whole immutable review input: " + name)
        raw[name] = value
    current = package(raw["current-source-package.json"], 46)
    parent = package(raw["parent80-source-package.json"], 34)
    existing = json.loads(raw["existing-source-admission.json"])
    existing_report = json.loads(raw["existing-source-check-report.json"])
    files = current["files"]
    need(current["source_manifest"] == config["source_manifest"],
         "new source identity fixed before inspection")
    py = {}
    for name,row in files.items():
        if name.endswith(".py"):
            tree = ast.parse(row["text"])
            py[name] = dict(pin=row["pin"],syntax_tree_nodes=sum(1 for _ in ast.walk(tree)))
    need(len(py) == 27, "all twenty-seven complete Python syntax trees")
    subject = Path(config["read_only_subject_source"])
    need(set(p.name for p in subject.iterdir()) == set(files), "unchanged exact local source census")
    original_stat = {}
    for name,row in files.items():
        path=subject/name;st=path.lstat()
        need(stat.S_ISREG(st.st_mode) and not path.is_symlink()
             and path.read_bytes() == row["text"].encode(), "whole regular local subject source")
        original_stat[name] = [st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns]
    ancestry = parent_census(current,parent)
    chains = inverse_chains(files)
    guards = source_guards(files,parent)
    collector = collector_source(files,existing)
    cases = population(files,collector)
    need(existing["source_manifest"] == current["source_manifest"]
         and existing["population"] == files["cases.json"]["pin"]
         and [existing[k] for k in ("cases","events","backwards","errors","mutations","releases")]
            == [160,480,408,0,48,24]
         and existing["Torch_executed_here"] is False and existing["native_executed_here"] is False
         and existing["numerically_qualified"] is False,
         "existing source-admission data agrees with independent source reconstruction")
    need(existing_report["full_source_admission"] == pin(raw["existing-source-admission.json"])
         and existing_report["source_files"] == 46 and existing_report["python_asts"] == 27
         and len(existing_report["whole_source_inverses"]) == 18
         and existing_report["original_worker_run_or_collector_executed"] is False
         and existing_report["Torch_executed"] is False and existing_report["native_executed"] is False,
         "existing preparation report is source-scoped and bound to the full source proof")
    need(not ATTEMPTS, "no process, network or Torch attempts")
    need(set(p.name for p in subject.iterdir()) == set(files), "final unchanged local source census")
    for name,row in files.items():
        path=subject/name;st=path.lstat()
        need(path.read_bytes() == row["text"].encode()
             and [st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns] == original_stat[name],
             "every complete local subject file and metadata unchanged")
    for name,value in raw.items():
        need((root/name).read_bytes() == value, "every frozen review input reread unchanged")
    need(request_path.read_bytes() == request_raw and (root/"input-config.json").read_bytes() == config_raw
         and pin(Path(__file__).read_bytes()) == request["code"], "reviewer/request/config unchanged")
    details = dict(schema="heptatorch.singlelinear160.independent-source-review-details.r156.v1",
        source=current["source_manifest"],original34_parent_census=ancestry,
        complete18_source_chains=chains,complete27_python_ASTs=py,source_guards=guards,
        complete_collector_source_review=collector,complete160_case_projection=cases)
    details_raw=encode(details)
    report=dict(schema="heptatorch.singlelinear160.independent-source-review.r156.v1",
        status="PASS_COMPLETE_SOURCE_AND_LITERAL_PROJECTION_REVIEW",
        request=pin(request_raw),inputs=config["inputs"],source_manifest=current["source_manifest"],
        complete_source_files=46,complete_original_parent_files=34,whole_source_inverse_chains=18,
        complete_python_syntax_trees=27,immediate_derived_sources=["cases.py","driver.py","worker.py","run.py","source-proof.py"],
        current_cases=160,declared_events=480,declared_backwards=408,declared_errors=0,mutations=48,releases=24,
        mapped_original_error_actions=40,all408_original_seed_and_retain_routes_preserved=True,
        original_after_unsaved_mutation_parent_cases=[56,62,68,74],
        whole_original_None_and_snapshot_observer_functions_unchanged=True,
        complete_current11_PID_argv_lock_receipt_stream_guards_preserved_in_source=True,
        details=pin(details_raw),all_subject_source_bytes_and_stat_identity_unchanged=True,
        attempts=ATTEMPTS,subject_module_imports=0,source_proof_function_reexecuted=False,
        worker_run_COLLECT_Torch_H_native_or_observer_executed=False,
        current_private_environment_or_actual_reference_result_verified_here=False,
        actual_success_of_zero_error_expectations_observed=False,numeric_qualification_granted=False,
        full_pytorch_rewrite_complete=False)
    output=root/"actual-v1";output.mkdir(exist_ok=False)
    (output/"details.json").write_bytes(details_raw)
    report_raw=encode(report);(output/"report.json").write_bytes(report_raw)
    print(json.dumps(dict(status=report["status"],report=pin(report_raw),details=pin(details_raw),
                         source_files=46,parent_files=34,source_chains=18,python_ASTs=27,
                         cases=160,backward_routes=408,mapped_error_actions=40),sort_keys=True))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--request",type=Path,required=True)
    run(parser.parse_args().request)
