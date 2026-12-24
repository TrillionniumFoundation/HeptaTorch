#!/usr/bin/env python3
"""Complete fixed classifier equivalence; SOURCE only, no native execution."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

PREFIX = "continuation/joint_classifier_lazy_parse_v1/"
SCHEMA = "heptatorch.joint-classifier.lazy-parse-input.v1"
STATUS = "PASS_COMPLETE_CLASSIFIER_LIBRARY_EQUIVALENCE_SOURCE_ONLY"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def bootstrap(repository, input_path, input_sha256):
    root, ip = Path(repository).absolute(), Path(input_path).absolute()
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "actual isolated CPython3.12 SOURCE")
    need(root.resolve(strict=True) == root and root.is_dir() and Path.cwd() == root
         and ip == root / PREFIX / "input.json", "exact comparison repository/input")
    raw = ip.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "whole comparison input SHA")
    I = json.loads(raw)
    need(I["schema"] == SCHEMA, "fixed comparison input")
    p = I["programs"]["utility"]
    body = (root / p["path"]).read_bytes()
    need(identity(body) == {key: p[key] for key in ("blob_sha", "bytes", "sha256")},
         "complete original utility")
    A = module(body, root / p["path"], "_classifier_original_utility")
    custody = A.Custody()
    A.no_links(root)
    need(A.same(A.decode(custody.read(ip)), I), "strict complete input")
    files, compiled = {}, []
    for p in I["files"]:
        need(type(p) is dict and set(p) == {"path", "blob_sha", "bytes", "sha256"}
             and type(p["bytes"]) is int and 0 < p["bytes"] <= 1 << 20
             and p["path"] not in files, "one exact bounded whole source pin")
        body = custody.read(A.relative(root, p["path"]), p, 1 << 20)
        files[p["path"]] = body
        if p["path"].endswith(".py"):
            compile(body, str(root / p["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(p)
    need(list(files) == sorted(files) and len(files) == I["file_count"]
         and len(compiled) == I["python_count"]
         and sum(len(value) for value in files.values()) == I["full_file_bytes"],
         "whole comparison census")
    need(Path(__file__).absolute() == root / I["programs"]["compare"]["path"],
         "fixed comparison program")
    custody.stable()
    return A, custody, root, I, files, compiled


def function_source(raw, name):
    text = raw.decode("utf-8")
    start = text.index("def " + name + "(")
    end = text.find("\ndef ", start + 1)
    return text[start:len(text) if end < 0 else end + 1]


def verify_derivation(A, I, files):
    D = A.decode(files[I["derivation"]["path"]])
    before, after = files[I["programs"]["original"]["path"]], files[I["programs"]["candidate"]["path"]]
    need(A.same(D["before"], I["programs"]["original"])
         and A.same(D["after"], I["programs"]["candidate"]), "exact library identities")
    old, new = function_source(before, "classifier_case"), function_source(after, "classifier_case")
    need(old == D["complete_before_function"] and new == D["complete_after_function"]
         and A.same(A.identity(old.encode()), D["complete_before_identity"])
         and A.same(A.identity(new.encode()), D["complete_after_identity"]), "whole classifier functions")
    changed = old
    for row in D["edits"]:
        need(changed.count(row["old"]) == row["count"], "complete forward literal population")
        changed = changed.replace(row["old"], row["new"])
    need(changed == new and before.count(old.encode()) == 1
         and before.replace(old.encode(), new.encode()) == after, "sole complete classifier change")
    changed = new
    for row in reversed(D["edits"]):
        need(changed.count(row["new"]) == row["count"], "complete inverse literal population")
        changed = changed.replace(row["new"], row["old"])
    need(changed == old and after.replace(new.encode(), old.encode()) == before, "whole module inverse")
    guard = 'steps += 1\n            need(steps <= 20000000, "bounded exact HIA-source control execution")'
    need(guard in old and guard in new, "unchanged actual instruction-step bound")
    return D


def observe_classifier(A, library, blocks, plan, case, *, candidate):
    """Observe actual parsing; keep every instruction and original guard."""
    original_re, original_json = library.re, library.json
    match_counts, attribute_counts, attribute_objects = {}, {}, []
    def fullmatch(pattern, line):
        key = (pattern, line)
        match_counts[key] = match_counts.get(key, 0) + 1
        return original_re.fullmatch(pattern, line)
    def loads(text):
        attribute_counts[text] = attribute_counts.get(text, 0) + 1
        value = original_json.loads(text)
        if candidate:
            need(len(attribute_objects) < 4096, "finite candidate JSON observation roster")
            attribute_objects.append((value, copy.deepcopy(value)))
        return value
    library.re = types.SimpleNamespace(fullmatch=fullmatch)
    library.json = types.SimpleNamespace(loads=loads)
    result = error = position = None
    saved = copy.deepcopy((case, plan, blocks))
    try:
        result = library.classifier_case(blocks, plan, case)
    except Exception as caught:
        error = dict(type=type(caught).__name__, message=str(caught))
        frames, current = [], caught.__traceback__
        while current is not None:
            if current.tb_frame.f_code is library.classifier_case.__code__:
                frames.append(current.tb_frame)
            current = current.tb_next
        need(len(frames) == 1, "one actual classifier refusal frame")
        local = frames[0].f_locals
        position = {key: copy.deepcopy(local.get(key))
                    for key in ("steps", "label", "line", "visited", "calls", "dropped")}
    finally:
        library.re, library.json = original_re, original_json
    need(library.re is original_re and library.json is original_json, "observer proxies restored")
    need(all(A.same(left, right) for left, right in zip(saved, (case, plan, blocks))),
         "complete case, plan and blocks unchanged")
    need(all(A.same(value, frozen) for value, frozen in attribute_objects),
         "all retained JSON operands recursively type/value unchanged")
    matches = [dict(pattern=key[0], line=key[1], actual_parse_calls=count)
               for key, count in sorted(match_counts.items())]
    attributes = [dict(text=text, actual_parse_calls=count) for text, count in sorted(attribute_counts.items())]
    return dict(result=result, error=error, refusal_position=position), dict(
        complete_regex_calls=matches, complete_JSON_calls=attributes,
        total_regex_parse_calls=sum(match_counts.values()), total_JSON_parse_calls=sum(attribute_counts.values()),
        all_candidate_JSON_operands_unchanged=True, complete_case_plan_and_blocks_unchanged=True,
        original_stdlib_proxies_restored=True, observed_candidate=candidate)


def compare_one(A, original, candidate, blocks, plan, case, expected_error=None):
    old, old_calls = observe_classifier(A, original, blocks, plan, case, candidate=False)
    new, new_calls = observe_classifier(A, candidate, blocks, plan, case, candidate=True)
    need(A.same(old, new), "whole result or original refusal and exact execution position equal")
    if expected_error is None:
        need(old["error"] is None and old["result"]["status"] == "PASS", "complete classifier positive")
    else:
        need(old["error"] is not None and old["error"]["type"] == expected_error[0]
             and (expected_error[1] is None or old["error"]["message"] == expected_error[1]),
             "original exact classifier refusal")
    need({(row["pattern"], row["line"]) for row in old_calls["complete_regex_calls"]}
         == {(row["pattern"], row["line"]) for row in new_calls["complete_regex_calls"]},
         "same complete reached regex population")
    need({row["text"] for row in old_calls["complete_JSON_calls"]}
         == {row["text"] for row in new_calls["complete_JSON_calls"]},
         "same complete reached JSON population")
    need(all(row["actual_parse_calls"] == 1 for row in new_calls["complete_regex_calls"]),
         "each reached pattern/line parsed once per invocation")
    return old, new, dict(name=case["name"], original=old_calls, candidate=new_calls,
                          complete_result_equal=True, instruction_steps_and_visits_retained=True)


def original_mutations(raw):
    tree = ast.parse(raw.decode("utf-8"))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "run"]
    need(len(functions) == 1, "one whole original Owner SOURCE function")
    nodes = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Assign)
             and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
             and node.targets[0].id == "mutations"]
    need(len(nodes) == 1, "one unchanged original eight-mutation literal")
    value = ast.literal_eval(nodes[0].value)
    need(type(value) is tuple and len(value) == 8
         and [row[0] for row in value] == ["unsupported-dtype", "complex-requires-grad",
             "nonleaf-history", "whole-owner-byte", "drop-original", "return-trial", "query-mode", "record-tail"],
         "complete eight original Owner refusals")
    return value



def boundary_expectations():
    return (
        ("unexecuted-invalid-block", None),
        ("unexecuted-invalid-after-return", None),
        ("reached-invalid-instruction", ("ValueError", "parse every actual classifier instruction")),
        ("reached-malformed-JSON", ("JSONDecodeError", None)),
        ("missing-operand-precedes-malformed-JSON", ("KeyError", "'no_such_operand'")),
        ("nonboolean-branch", ("ValueError", "actual branch uses a Boolean")),
        ("unknown-opcode", ("ValueError", "unsupported actual source instruction: unknown.op")),
        ("missing-constant-value", ("KeyError", "'value'")),
        ("malformed-result-binding", ("ValueError", "too many values to unpack (expected 2)")),
        ("missing-return-operand", ("KeyError", "'absent'")),
        ("missing-block", ("ValueError", "classifier remains within its exact source control-flow subset")),
        ("double-owner-drop", ("ValueError", "one source-model Owner drop")),
        ("nested-JSON-retains-fresh-decode", None),
        ("second-invocation-has-fresh-local-cache", None),
    )


def boundary_controls(A, original, candidate, plan):
    """Synthetic parser controls; not native fixtures or numerical oracles."""
    parameters = ["packet", "old", "trial", "output", "work"]
    finish = ["_ = owner.drop(trial)", "ret(old,output)"]
    def blocks(lines, more=None):
        value = {"readonly_query_header": (list(parameters), list(lines))}
        value.update(more or {})
        return value
    fixtures = []
    def add(name, value, error=None):
        fixtures.append((name, value, error))
    add("unexecuted-invalid-block", blocks(finish, {"unreachable": ([], ["%%% invalid %%%"])}))
    add("unexecuted-invalid-after-return", blocks(finish + ['unused:f64 = const() {"value":}']))
    add("reached-invalid-instruction", blocks(["%%% invalid %%%"]),
        ("ValueError", "parse every actual classifier instruction"))
    add("reached-malformed-JSON", blocks(['unused:f64 = const() {"value":}']), ("JSONDecodeError", None))
    add("missing-operand-precedes-malformed-JSON",
        blocks(['unused:f64 = const(no_such_operand) {"value":}']), ("KeyError", "'no_such_operand'"))
    add("nonboolean-branch", blocks(['flag:u64 = const() {"value":1}',
        "branch flag done(old,trial,output,work) done(old,trial,output,work)"],
        {"done": (parameters[1:], finish)}), ("ValueError", "actual branch uses a Boolean"))
    add("unknown-opcode", blocks(['unused:f64 = unknown.op() {"value":1}']),
        ("ValueError", "unsupported actual source instruction: unknown.op"))
    add("missing-constant-value", blocks(["unused:f64 = const() {}"]), ("KeyError", "'value'"))
    add("malformed-result-binding", blocks(['bad:extra:field = const() {"value":1}']),
        ("ValueError", "too many values to unpack (expected 2)"))
    add("missing-return-operand", blocks(["_ = owner.drop(trial)", "ret(absent,output)"]),
        ("KeyError", "'absent'"))
    add("missing-block", blocks(["jump absent(old,trial,output,work)"]),
        ("ValueError", "classifier remains within its exact source control-flow subset"))
    add("double-owner-drop", blocks(["_ = owner.drop(trial)", "_ = owner.drop(trial)", "ret(old,output)"]),
        ("ValueError", "one source-model Owner drop"))
    nested = '{"value":{"nested":[1,2]}}'
    repeated = blocks(['index:u64 = const() {"value":0}', "jump loop(old,trial,output,work,index)"], {
        "loop": (["old", "trial", "output", "work", "index"], [
            "unused:f64 = const() " + nested,
            'one:u64 = const() {"value":1}', "next:u64 = int.add.wrap(index,one)",
            'limit:u64 = const() {"value":3}', "again:bool = compare.lt(next,limit)",
            "branch again loop(old,trial,output,work,next) done(old,trial,output,work)"]),
        "done": (parameters[1:], finish)})
    add("nested-JSON-retains-fresh-decode", repeated)
    add("second-invocation-has-fresh-local-cache", repeated)
    need(tuple((name, error) for name, value, error in fixtures) == boundary_expectations(),
         "exact independently declared parser-boundary order and expected refusals")
    rows = []
    for name, value, error in fixtures:
        case = dict(name="synthetic-" + name, commands=[], expected="preserve", original_length=4)
        old, new, calls = compare_one(A, original, candidate, value, plan, case, error)
        if name == "reached-malformed-JSON":
            need(calls["original"]["total_JSON_parse_calls"] == calls["candidate"]["total_JSON_parse_calls"] == 1,
                 "one actual failed JSON decode at the first reached instruction")
        if name == "missing-operand-precedes-malformed-JSON":
            need(calls["original"]["total_JSON_parse_calls"] == calls["candidate"]["total_JSON_parse_calls"] == 0,
                 "operand refusal precedes malformed JSON decoding")
        if name in ("nested-JSON-retains-fresh-decode", "second-invocation-has-fresh-local-cache"):
            def count(which):
                return {row["text"]: row["actual_parse_calls"]
                        for row in calls[which]["complete_JSON_calls"]}[nested]
            need(count("original") == count("candidate") == 3,
                 "mutable JSON freshly decoded on all three actual visits")
        rows.append(dict(name=name, synthetic=True, original=old, candidate=new, complete_parser_calls=calls))
    need(len(rows) == 14 and sum(row["original"]["error"] is None for row in rows) == 4,
         "four positive and ten rejection parser boundaries")
    need(A.same(rows[-2]["complete_parser_calls"]["candidate"],
                rows[-1]["complete_parser_calls"]["candidate"]),
         "two invocations have independent identical local parser activity")
    return rows


def compare(A, custody, root, I, files):
    verify_derivation(A, I, files)
    def load_role(role):
        pin = I["programs"][role]
        return module(files[pin["path"]], root / pin["path"], "_classifier_compare_" + role)
    original, candidate, builder = load_role("original"), load_role("candidate"), load_role("builder")
    old_plan, plan = (A.decode(files[I[role]["path"]]) for role in ("ancestor_plan", "current_plan"))
    need(len(old_plan["cases"]) == 138 and old_plan["positive_count"] == 27
         and old_plan["fallback_count"] == 111 and len(plan["cases"]) == 254
         and plan["positive_count"] == 80 and plan["fallback_count"] == 174
         and A.same(plan["predecessor_plan"], I["ancestor_plan"]), "all138 and254 original cases")
    old_raw, new_raw = files[I["ancestor_owner"]["path"]], files[I["current_owner"]["path"]]
    owner_before = builder.parse_source(old_raw, unit=True)
    owner_after = builder.parse_source(new_raw, unit=True)
    old_blocks, current_blocks = original.classifier_blocks(owner_before), original.classifier_blocks(owner_after)
    need(A.same(old_blocks, candidate.classifier_blocks(owner_before))
         and A.same(current_blocks, candidate.classifier_blocks(owner_after)), "both complete parsed owner block sets")
    originals, candidates, observations = [], [], []
    for domain, blocks, selected in (("original138", old_blocks, old_plan), ("current254", current_blocks, plan)):
        for case in selected["cases"]:
            old, new, calls = compare_one(A, original, candidate, blocks, selected, case)
            originals.append(dict(domain=domain, outcome=old))
            candidates.append(dict(domain=domain, outcome=new))
            observations.append(dict(domain=domain, parser_activity=calls))
    names = [case["name"] for case in plan["cases"]]
    for name, before, after, case_name in original_mutations(files[I["original_Owner_controls"]["path"]]):
        need(new_raw.count(before) == 1 and before != after, "one original mutant site")
        mutated = new_raw.replace(before, after)
        need(mutated.count(after) == 1 and mutated.replace(after, before) == new_raw, "whole original mutant inverse")
        parsed = builder.parse_source(mutated, unit=True)
        blocks = original.classifier_blocks(parsed)
        need(A.same(blocks, candidate.classifier_blocks(parsed)), "complete mutant source blocks")
        case = plan["cases"][names.index(case_name)]
        old, new, calls = compare_one(A, original, candidate, blocks, plan, case, ("ValueError", None))
        need(old["error"]["message"] in (
            "actual source classifier selects the expected original return path and output byte count",
            "exact source-model ownership result"), "same original final SOURCE refusal")
        fact = dict(domain="original-eight-refusals", mutation=name, whole_mutated_owner=A.identity(mutated))
        originals.append(dict(fact, outcome=old))
        candidates.append(dict(fact, outcome=new))
        observations.append(dict(domain="original-eight-refusals", mutation=name, parser_activity=calls))
    need(len(originals) == len(candidates) == len(observations) == 400
         and A.same(originals, candidates), "all400 complete outcomes, steps, visits and refusals equal")
    boundaries = boundary_controls(A, original, candidate, plan)
    custody.stable()
    return originals, candidates, observations, boundaries




def pack_observations(observations):
    """Losslessly store complete source text once, with every actual count."""
    regex = sorted({(item["pattern"], item["line"]) for row in observations
                    for version in ("original", "candidate")
                    for item in row["parser_activity"][version]["complete_regex_calls"]})
    attributes = sorted({item["text"] for row in observations
                         for version in ("original", "candidate")
                         for item in row["parser_activity"][version]["complete_JSON_calls"]})
    regex_ids, attribute_ids = {key: index for index, key in enumerate(regex)}, {
        key: index for index, key in enumerate(attributes)}
    rows = copy.deepcopy(observations)
    for row in rows:
        for version in ("original", "candidate"):
            activity = row["parser_activity"][version]
            activity["complete_regex_calls"] = [
                [regex_ids[(item["pattern"], item["line"])], item["actual_parse_calls"]]
                for item in activity["complete_regex_calls"]]
            activity["complete_JSON_calls"] = [
                [attribute_ids[item["text"]], item["actual_parse_calls"]]
                for item in activity["complete_JSON_calls"]]
    return dict(schema="heptatorch.classifier.complete-parser-observations.v1",
                complete_regex_catalog=[list(key) for key in regex],
                complete_JSON_catalog=attributes, complete_case_observations=rows)


def unpack_observations(A, packed):
    need(type(packed) is dict and set(packed) == {"schema", "complete_regex_catalog",
         "complete_JSON_catalog", "complete_case_observations"}
         and packed["schema"] == "heptatorch.classifier.complete-parser-observations.v1",
         "exact lossless parser-observation format")
    regex, attributes = packed["complete_regex_catalog"], packed["complete_JSON_catalog"]
    need(type(regex) is list and all(type(row) is list and len(row) == 2
         and all(type(value) is str for value in row) for row in regex)
         and type(attributes) is list and all(type(value) is str for value in attributes),
         "whole source pattern/line and JSON text catalogs")
    need([tuple(row) for row in regex] == sorted(set(tuple(row) for row in regex))
         and attributes == sorted(set(attributes)), "unique ordered complete source catalogs")
    rows = copy.deepcopy(packed["complete_case_observations"])
    need(type(rows) is list and len(rows) == 400, "all actual comparison observations")
    for row in rows:
        for version in ("original", "candidate"):
            activity = row["parser_activity"][version]
            for key, catalog in (("complete_regex_calls", regex), ("complete_JSON_calls", attributes)):
                values = activity[key]
                need(type(values) is list and all(type(item) is list and len(item) == 2
                     and type(item[0]) is type(item[1]) is int
                     and 0 <= item[0] < len(catalog) and 0 < item[1] <= 20000000 for item in values),
                     "complete actual parser IDs and bounded instruction counts")
                if key == "complete_regex_calls":
                    activity[key] = [dict(pattern=regex[index][0], line=regex[index][1],
                                          actual_parse_calls=count) for index, count in values]
                else:
                    activity[key] = [dict(text=attributes[index], actual_parse_calls=count)
                                     for index, count in values]
    need(A.same(pack_observations(rows), packed), "whole observation codec roundtrip without unused text")
    return rows


def validate_activity(A, activity, case_name):
    need(set(activity) == {"name", "original", "candidate", "complete_result_equal",
                           "instruction_steps_and_visits_retained"}
         and activity["name"] == case_name and activity["complete_result_equal"] is True
         and activity["instruction_steps_and_visits_retained"] is True,
         "complete parser observation names and successful comparison")
    for version in ("original", "candidate"):
        observed = activity[version]
        need(set(observed) == {"complete_regex_calls", "complete_JSON_calls",
              "total_regex_parse_calls", "total_JSON_parse_calls",
              "all_candidate_JSON_operands_unchanged", "complete_case_plan_and_blocks_unchanged",
              "original_stdlib_proxies_restored", "observed_candidate"}
             and observed["all_candidate_JSON_operands_unchanged"] is True
             and observed["complete_case_plan_and_blocks_unchanged"] is True
             and observed["original_stdlib_proxies_restored"] is True
             and observed["observed_candidate"] is (version == "candidate"),
             "complete actual parser observation scope")
        regex, attrs = observed["complete_regex_calls"], observed["complete_JSON_calls"]
        need(type(regex) is list and type(attrs) is list, "whole ordered parser tables")
        for row in regex:
            need(type(row) is dict and set(row) == {"pattern", "line", "actual_parse_calls"}
                 and type(row["pattern"]) is type(row["line"]) is str
                 and type(row["actual_parse_calls"]) is int and row["actual_parse_calls"] > 0,
                 "whole exact regex observation")
        for row in attrs:
            need(type(row) is dict and set(row) == {"text", "actual_parse_calls"}
                 and type(row["text"]) is str and type(row["actual_parse_calls"]) is int
                 and row["actual_parse_calls"] > 0, "whole exact JSON observation")
        regex_keys = [(row["pattern"], row["line"]) for row in regex]
        attribute_keys = [row["text"] for row in attrs]
        need(regex_keys == sorted(set(regex_keys)) and attribute_keys == sorted(set(attribute_keys)),
             "complete unique ordered actual parse populations")
        need(type(observed["total_regex_parse_calls"]) is int
             and type(observed["total_JSON_parse_calls"]) is int
             and observed["total_regex_parse_calls"] == sum(row["actual_parse_calls"] for row in regex)
             and observed["total_JSON_parse_calls"] == sum(row["actual_parse_calls"] for row in attrs),
             "complete actual parser count sums")
        if version == "candidate":
            need(all(row["actual_parse_calls"] == 1 for row in regex),
                 "each reached pattern parsed once in this invocation")
    need([(row["pattern"], row["line"]) for row in activity["original"]["complete_regex_calls"]]
         == [(row["pattern"], row["line"]) for row in activity["candidate"]["complete_regex_calls"]]
         and [row["text"] for row in activity["original"]["complete_JSON_calls"]]
         == [row["text"] for row in activity["candidate"]["complete_JSON_calls"]],
         "same complete reached parsing populations in both libraries")


def read_complete(A, custody, root, I, files, output):
    names = ["REPORT.json", "candidate-results.json", "original-results.json",
             "parser-observations.json", "synthetic-boundaries.json"]
    need(A.inventory(output) == sorted(names), "exact complete comparison output roster")
    report_raw = custody.read(output / "REPORT.json", limit=32 << 20)
    report = A.decode(report_raw)
    need(report["schema"] == "heptatorch.joint-classifier.lazy-parse-comparison.v1"
         and report["status"] == STATUS and report["primary_failure"] is None
         and report["retention_failures"] == []
         and report["actual_CPython"] is True and report["actual_HIA"] is False
         and report["actual_Torch"] is False and report["native_qualification"] is False
         and report["measured_performance_improvement"] is False
         and report["no_full_joint_verifier_qualification_claimed"] is True,
         "complete SOURCE-only comparison report")
    need(A.same(report["comparison_program"], I["programs"]["compare"])
         and A.same(report["original_program"], I["programs"]["original"])
         and A.same(report["candidate_program"], I["programs"]["candidate"])
         and report["complete_original_controls"] == 400
         and report["synthetic_boundary_controls"] == 14
         and set(report["complete_outputs"]) == set(names[1:]),
         "fixed distinct libraries and complete output population")
    verify_derivation(A, I, files)
    values = {}
    for name in names[1:]:
        pin = report["complete_outputs"][name]
        need(pin["path"] == str(output / name), "exact complete output path")
        values[name] = A.decode(custody.read(output / name, pin, 32 << 20))
    old, new = values["original-results.json"], values["candidate-results.json"]
    observations = unpack_observations(A, values["parser-observations.json"])
    boundaries = values["synthetic-boundaries.json"]
    need(A.same(old, new) and len(old) == len(new) == len(observations) == 400
         and len(boundaries) == 14, "whole saved comparison population")
    need([row["domain"] for row in old] == ["original138"] * 138
         + ["current254"] * 254 + ["original-eight-refusals"] * 8, "exact original result order")
    original_plan, current_plan = (A.decode(files[I[role]["path"]])
                                   for role in ("ancestor_plan", "current_plan"))
    cases_expected = original_plan["cases"] + current_plan["cases"]
    mutations = original_mutations(files[I["original_Owner_controls"]["path"]])
    current_owner = files[I["current_owner"]["path"]]
    for index, row in enumerate(old):
        activity = observations[index]["parser_activity"]
        need(observations[index]["domain"] == row["domain"], "complete parser observation domain")
        outcome = row["outcome"]
        need(type(outcome) is dict and set(outcome) == {"result", "error", "refusal_position"},
             "complete success or refusal outcome")
        if index < 392:
            case = cases_expected[index]
            result = outcome["result"]
            need(set(row) == {"domain", "outcome"} and outcome["error"] is None
                 and outcome["refusal_position"] is None and result["name"] == case["name"]
                 and result["status"] == "PASS" and result["selected"] == case["expected"]
                 and A.same(result["dropped"], ["trial"] if case["expected"] == "preserve" else ["original"])
                 and type(result["steps"]) is int and 0 < result["steps"] <= 20000000
                 and result["native_Owner_observed"] is False
                 and result["HIA_compiler_executed"] is False and result["native_executed"] is False
                 and result["Torch_executed"] is False and result["helper_replies_are_explicit_fixtures"] is True,
                 "each complete fixed original positive")
            validate_activity(A, activity, case["name"])
        else:
            mutation, before, after, case_name = mutations[index - 392]
            need(current_owner.count(before) == 1, "one retained original mutation")
            mutated = current_owner.replace(before, after)
            need(set(row) == {"domain", "mutation", "whole_mutated_owner", "outcome"}
                 and row["mutation"] == observations[index]["mutation"] == mutation
                 and A.same(row["whole_mutated_owner"], A.identity(mutated))
                 and mutated.count(after) == 1 and mutated.replace(after, before) == current_owner,
                 "complete eight original mutation associations and bytes")
            error = outcome["error"]
            need(outcome["result"] is None and error["type"] == "ValueError"
                 and error["message"] in (
                     "actual source classifier selects the expected original return path and output byte count",
                     "exact source-model ownership result"), "each complete original final refusal")
            validate_activity(A, activity, case_name)
        if outcome["error"] is not None:
            position = outcome["refusal_position"]
            need(type(position) is dict and set(position) == {"steps", "label", "line", "visited", "calls", "dropped"}
                 and type(position["steps"]) is int and 0 < position["steps"] <= 20000000,
                 "complete original refusal position")
    expectations = boundary_expectations()
    need([row["name"] for row in boundaries] == [name for name, error in expectations],
         "all fourteen exact synthetic boundaries in original order")
    for row, (name, expected_error) in zip(boundaries, expectations):
        need(row["synthetic"] is True and A.same(row["original"], row["candidate"]),
             "each complete original synthetic boundary")
        validate_activity(A, row["complete_parser_calls"], "synthetic-" + name)
        outcome = row["original"]
        if expected_error is None:
            need(outcome["error"] is None and outcome["refusal_position"] is None
                 and outcome["result"]["status"] == "PASS", "exact positive parser boundary")
        else:
            need(outcome["result"] is None and outcome["error"]["type"] == expected_error[0]
                 and (expected_error[1] is None or outcome["error"]["message"] == expected_error[1]),
                 "exact parser-boundary refusal")
        calls = row["complete_parser_calls"]
        if name == "reached-malformed-JSON":
            need(calls["original"]["total_JSON_parse_calls"] == calls["candidate"]["total_JSON_parse_calls"] == 1,
                 "the reached invalid JSON is parsed once by each library")
        if name == "missing-operand-precedes-malformed-JSON":
            need(calls["original"]["total_JSON_parse_calls"] == calls["candidate"]["total_JSON_parse_calls"] == 0,
                 "missing operand still refuses before JSON parsing")
        if name in ("nested-JSON-retains-fresh-decode", "second-invocation-has-fresh-local-cache"):
            for version in ("original", "candidate"):
                counts = {item["text"]: item["actual_parse_calls"]
                          for item in calls[version]["complete_JSON_calls"]}
                need(counts['{"value":{"nested":[1,2]}}'] == 3,
                     "mutable JSON retains all three original decode calls")
    need(A.same(boundaries[-2]["complete_parser_calls"]["candidate"],
                boundaries[-1]["complete_parser_calls"]["candidate"]),
         "separate calls retain fresh independent local cache activity")
    expected_inputs = {str(root / PREFIX / "input.json")} | {str(root / row["path"]) for row in I["files"]}
    need(set(report["complete_input_custody"]) == expected_inputs
         and A.same(report["compiled_python"], [row for row in I["files"] if row["path"].endswith(".py")]),
         "complete input custody and Python source population")
    for path, fact in report["complete_input_custody"].items():
        custody.read(Path(path), fact["identity"], 1 << 20)
        need(A.same(custody.files[path], fact), "whole original bytes and nine physical fields")
    custody.stable()
    return dict(schema="heptatorch.joint-classifier.lazy-parse-stopped-readback.v1",
                status="PASS_COMPLETE_STOPPED_CLASSIFIER_SOURCE_COMPARISON_ONLY",
                original_report=dict(path=str(output / "REPORT.json"), **A.identity(report_raw)),
                complete_report=report, complete_outputs=report["complete_outputs"],
                actual_interpreter_rerun=False, actual_HIA=False, actual_Torch=False,
                native_qualification=False, measured_performance_improvement=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, I, files, compiled = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output)
    need(output.parent.resolve(strict=True) == output.parent and not output.is_relative_to(root),
         "canonical external comparison output")
    if args.mode == "read":
        readback = read_complete(A, custody, root, I, files, output)
        print(json.dumps(dict(status=readback["status"], report=readback["original_report"],
                              actual_HIA=False, actual_Torch=False, native_qualification=False), sort_keys=True),
              flush=True)
        return 0
    need(not output.exists() and output.parent.is_dir(), "fresh external comparison output")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.joint-classifier.lazy-parse-comparison.v1", status="ENTERED_ONCE",
                  comparison_program=I["programs"]["compare"], original_program=I["programs"]["original"],
                  candidate_program=I["programs"]["candidate"], primary_failure=None,
                  retention_failures=[], complete_outputs={}, actual_CPython=True,
                  actual_HIA=False, actual_Torch=False, native_qualification=False,
                  measured_performance_improvement=False, complete_original_controls=400,
                  synthetic_boundary_controls=14, instruction_steps_and_all_whole_Owner_reads_retained=True,
                  no_full_joint_verifier_qualification_claimed=True, compiled_python=compiled)
    primary = None
    try:
        old, new, observations, boundaries = compare(A, custody, root, I, files)
        packed = pack_observations(observations)
        need(A.same(unpack_observations(A, packed), observations),
             "complete actual observation tables preserved by lossless source catalogs")
        for name, value in (("original-results.json", old), ("candidate-results.json", new),
                            ("parser-observations.json", packed), ("synthetic-boundaries.json", boundaries)):
            raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode() \
                if name == "parser-observations.json" else A.encode(value)
            report["complete_outputs"][name] = A.put(output / name, raw)
        report["status"] = STATUS
    except BaseException as error:
        primary = error
        import traceback
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc())
        report["status"] = "FAIL_COMPLETE_CLASSIFIER_LIBRARY_COMPARISON"
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = A.decode(A.encode(custody.files))
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error)))
            if primary is None:
                primary = error
            report["status"] = "FAIL_COMPLETE_CLASSIFIER_LIBRARY_COMPARISON"
        report_pin = A.put(output / "REPORT.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=report_pin,
                              actual_HIA=False, actual_Torch=False, native_qualification=False), sort_keys=True),
              flush=True)
    if primary is not None:
        raise primary
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
