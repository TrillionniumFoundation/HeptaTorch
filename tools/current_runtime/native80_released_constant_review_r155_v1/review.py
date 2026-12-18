"""Independent source review and bounded metadata checks; no observer or native execution."""
import argparse
import ast
import base64
import collections
import copy
import difflib
import hashlib
import json
from pathlib import Path
import zlib

LABEL = "all complete internal constant fields equal the last actual reference snapshot"
IDS = (45, 46, 48, 49, 51, 52, 54, 55)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def syntax(text):
    return ast.parse(text)


def source_functions(text):
    return {n.name: ast.get_source_segment(text, n)
            for n in syntax(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def calls(text, name="need"):
    result = []
    for node in ast.walk(syntax(text)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name:
            label = (node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant)
                     else ast.unparse(node.args[1]) if len(node.args) > 1 else None)
            result.append(dict(line=node.lineno, label=label, test=ast.unparse(node.args[0]),
                               syntax=ast.dump(node, include_attributes=False)))
    return result


def missing_calls(before, after):
    remaining = collections.Counter(x["syntax"] for x in after)
    missing = []
    for row in before:
        if remaining[row["syntax"]]:
            remaining[row["syntax"]] -= 1
        else:
            missing.append(row)
    return missing


def compare_source(files):
    details = {}
    for name in ("physical_owner.py", "join_reports.py", "verify_physical.py", "control_frames.py"):
        old, new = (files[p + "/" + name]["text"] for p in ("basis", "reader"))
        of, nf = source_functions(old), source_functions(new)
        oc, nc = calls(old), calls(new)
        functions = {}
        for key in sorted(set(of) | set(nf)):
            functions[key] = dict(
                before=None if key not in of else pin(of[key].encode()),
                after=None if key not in nf else pin(nf[key].encode()),
                whole_equal=of.get(key) == nf.get(key))
        details[name] = dict(functions=functions, before_need_calls=len(oc),
            after_need_calls=len(nc), changed_original_need_calls=missing_calls(oc, nc),
            full_source_diff="".join(difflib.unified_diff(
                old.splitlines(True), new.splitlines(True),
                fromfile="basis/" + name, tofile="reader/" + name)))
    physical = details["physical_owner.py"]
    need(physical["before_need_calls"] == 59 and physical["after_need_calls"] == 71
         and physical["changed_original_need_calls"] == [],
         "all 59 original physical predicates occur unchanged in the new source")
    need(all(physical["functions"][name]["whole_equal"]
             for name in ("Owner", "physical_expected", "sha", "need")),
         "complete physical Owner class and original snapshot projection unchanged")
    need(files["basis/control_frames.py"]["text"] == files["reader/control_frames.py"]["text"],
         "whole original control-frame module unchanged")
    need({x["label"] for x in details["join_reports.py"]["changed_original_need_calls"]} == {
        "entire fixed population", "complete actual reference event and backward populations",
        "every original individual report", "complete exact division Saved/mutation/success populations",
        "complete bounded case status"}, "only the five reviewed report population/scope predicates change")
    need({x["label"] for x in details["verify_physical.py"]["changed_original_need_calls"]} == {
        "complete frozen artifact population and exact source/image", "complete artifact byte denominator",
        "complete exact tar block extent", "every full Owner image decompressed and checked",
        "three full original report byte strings equal complete tar members",
        "all 402 original input census records unchanged", "full original source/reference/cold input census",
        "all complete physical join populations"}, "only the eight reviewed physical identity/count predicates change")
    vf = details["verify_physical.py"]["functions"]
    need(all(vf[n]["whole_equal"] for n in (
        "census", "frames", "historical_custody", "main", "need", "owner_bytes", "pin", "read",
        "safe_relative", "sha", "unique", "valid_pin", "write")),
         "all other complete physical reader helpers retained")
    new_verify = source_functions(files["reader/verify_physical.py"]["text"])["verify"]
    call = [n for n in ast.walk(syntax(new_verify)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and ast.unparse(n.func) == "physical.join_reference_events"]
    need(len(call) == 1 and [ast.unparse(n) for n in call[0].args]
         == ["sample", "ref", "observations", "owner", "item['result']"],
         "complete result supplied to the new fifth argument")
    top = syntax(new_verify).body[0]
    prior_join = [n for n in ast.walk(top) if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Attribute) and ast.unparse(n.func) == "join.verify"]
    need(len(prior_join) == 1 and prior_join[0].lineno < call[0].lineno,
         "complete report-byte join precedes each physical event join")
    exact_calls = [
        'decoder.decompress(packed, 215009280 + 1)',
        'decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail',
        'len(archive_raw) == 215009280 and len(archive_raw) % 512 == 0',
    ]
    all_nodes = {ast.dump(n, include_attributes=False) for n in ast.walk(syntax(new_verify))}
    for expr in exact_calls:
        need(ast.dump(ast.parse(expr, mode="eval").body, include_attributes=False) in all_nodes,
             "exact reviewed gzip bound and full EOF/extent predicate: " + expr)
    helper = files["reader/exact_json.py"]
    need(helper["bytes"] == 6723 and helper["sha256"]
         == "42a0d16a11cc353ddd74af66f2ae301557bb70c97ae56e4e841fb910459ac7d9",
         "the previously completed exact integer/token-preserving JSON helper")
    for filename in ("join_reports.py", "verify_physical.py"):
        funcs = source_functions(files["reader/" + filename]["text"])
        need("exact_json.parse(raw)" in funcs["parse"] and "exact_json.encode(" in funcs["encode"],
             "both complete readers use the fixed exact JSON implementation")
    return details


def producer_review(package, files):
    entry = package["files"]["probe/engine.py"]
    text = entry["text"]
    need(pin(text.encode()) == {k: entry[k] for k in ("bytes", "sha256")}
         == dict(bytes=14086, sha256="500ab9be9a60333a1670bfdda2dff0eaf98d6687c0a839851a68bffd4e0e28bf"),
         "complete original native engine source from the fixed 59-file capsule")
    tree = syntax(text)
    execute = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "execute")
    nested = next(n for n in execute.body if isinstance(n, ast.FunctionDef) and n.name == "source_observation")
    nested_text = ast.get_source_segment(text, nested)
    need(LABEL in nested_text and "reference_private_snapshot_observed=False" in nested_text
         and "public_republish_claimed=False" in nested_text,
         "original producer labels internal observations without inventing private/public snapshots")
    loops = [n for n in execute.body if isinstance(n, ast.For)
             and ast.unparse(n.iter) == "enumerate(actual['results'])"]
    need(len(loops) == 1, "one complete original event loop")
    loop = loops[0]
    before, after, post = [], [], []
    for node in ast.walk(loop):
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Name) and node.func.id == "source_observation":
            phase = ast.literal_eval(node.args[1])
            (before if phase == "before" else after).append(node.lineno)
        if isinstance(node.func, ast.Name) and node.func.id == "check" and node.args:
            if "complete actual event%d" in ast.unparse(node.args[0]):
                post.append(node.lineno)
    actions = [n for n in loop.body if isinstance(n, ast.If)
               and isinstance(n.test, ast.Call)
               and ast.unparse(n.test) == "action.startswith('release_')"]
    need(len(before) == len(after) == len(post) == len(actions) == 1
         and before[0] < actions[0].lineno <= actions[0].end_lineno < after[0] < post[0],
         "complete original producer orders before/action/after/post-event observations")
    return dict(engine=pin(text.encode()), source_observation=pin(nested_text.encode()),
                complete_source_observation=nested_text,
                before_line=before[0], action_lines=[actions[0].lineno, actions[0].end_lineno],
                after_line=after[0], complete_post_event_line=post[0],
                observation_phase_binding="immutable original engine order and complete report identity",
                raw_frame_timestamp_claimed_for_each_constant_record=False)


def fixed_reference(files, config):
    encoded = files["reference.json.gz.base64"]["text"]
    need(encoded.endswith("\n") and encoded.count("\n") == 1, "complete canonical base64 line")
    packed = base64.b64decode(encoded[:-1], validate=True)
    need(pin(packed) == config["reference_gzip"], "whole previously reconstructed fixed reference gzip")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(packed, config["reference_raw"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "one complete reference gzip, without appended or unfinished data")
    raw += decoder.flush()
    need(pin(raw) == config["reference_raw"], "whole original fixed reference JSON")
    return raw


def finite_cases(cases, reference, prior, original_contract, exact):
    need(len(cases) == len(reference["rows"]) == 80, "complete fixed index for selecting bounded cases")
    need(all(s["shared_parent"] is False and len(s["requires_grad"]) == 2
             and all(type(v) is bool for v in s["requires_grad"]) and sum(s["requires_grad"]) == 1
             for s in cases), "fixed case source lies in the one-gradient population")
    prior_rows = prior["original_released_constant_None"]
    need(tuple(x["case"] for x in prior_rows) == IDS, "eight original released-constant entries")
    expected_total, post_total = 0, 0
    rows, fixtures = [], {}

    def clean(value):
        need(type(value) is dict and set(value) == {
            "snapshot", "identity", "raw_version_before_snapshot", "raw_version_after_snapshot"},
            "whole finite reference observation")
        need(value["raw_version_before_snapshot"] == value["raw_version_after_snapshot"]
             == value["identity"]["version"] == value["snapshot"]["version"],
             "finite reference exact Version consistency")
        return {k: value[k] for k in ("snapshot", "identity")}

    def same(a, b):
        return exact["encode"](a) == exact["encode"](b)

    for index in (*IDS, 0, 1, 2, 3, 4, 5, 6, 7):
        sample, row = cases[index], reference["rows"][index]
        need(sample["id"] == row["id"] == index, "selected original identities")
        need(row["input_sha256"] == pin(exact["encode"](sample))["sha256"],
             "entire selected original case bytes")
        need([v["action"] for v in row["results"]] == sample["actions"], "exact selected action order")
        last = {role: row["initial"][role] for role in ("left", "right")}
        expected, snapshots, absent = [], [], []
        for event_index, event in enumerate(row["results"]):
            for phase in ("before", "after"):
                for side, role in enumerate(("left", "right")):
                    value = event[phase][role]
                    if value is not None:
                        if phase == "before":
                            need(same(clean(value), clean(last[role])), "finite whole pre-event reference relation")
                        else:
                            last[role] = value
                        continue
                    need(sample["requires_grad"][side] is False
                         and event["public_variables_" + phase][side] is False
                         and last[role]["identity"]["requires_grad"] is False
                         and event[phase][role + "_gradient"] is None,
                         "actual selected None is only an unpublished nongradient operand")
                    expected.append(dict(event=event_index, phase=phase, owner=role,
                        last_actual_reference_snapshot=clean(last[role]),
                        actual_public_reference_observation=None,
                        reference_private_snapshot_observed=False,
                        native_internal_invariance_checked=True, public_republish_claimed=False))
                    if phase == "after":
                        snapshots.append(dict(event=event_index, owner=role))
                    absent.append(dict(event=event_index, phase=phase, side=side, role=role))
        if index in IDS:
            need(len(expected) == 7 and len(snapshots) == 4,
                 "one release-after and three before/after backward pairs")
            need(sample["actions"][0].startswith("release_")
                 and sample["actions"][1:] == ["backward_0", "backward_1", "backward_2"],
                 "original eight-case release and backward schedule")
            old = next(x for x in prior_rows if x["case"] == index)
            need(absent[0] == dict(event=old["event"], phase="after", side=old["side"],
                                   role=("left", "right")[old["side"]]),
                 "first actual None matches the preserved original lossless report")
        else:
            need(expected == snapshots == [], "eight ordinary fixed cases have no released-constant metadata")
        result = dict(
            new_private_reference_observations_for_released_constants_claimed=False,
            released_constant_internal_invariance_observations=copy.deepcopy(expected),
            complete_owner_contract=dict(observations=[dict(label=LABEL) for _ in expected]))
        actual = original_contract(sample, row, result)
        need(same(actual, expected), "unchanged extracted data helper agrees on the bounded actual reference cases")
        fixtures[index] = (copy.deepcopy(sample), copy.deepcopy(row), result)
        rows.append(dict(case=index, action_order=sample["actions"], absent_reference_values=absent,
                         internal_metadata_rows=expected, expected_postevent_internal_snapshots=snapshots,
                         supplied_metadata_is_constructed_test_data=True,
                         actual_native_result_metadata_read=False))
        expected_total += len(expected)
        post_total += len(snapshots)
    need(expected_total == 56 and post_total == 32, "exact selected 56 checks and 32 separate snapshots")

    controls = []
    def control(name, mutate):
        sample, row, result = copy.deepcopy(fixtures[45])
        mutate(sample, row, result)
        try:
            original_contract(sample, row, result)
        except ValueError as error:
            controls.append(dict(name=name, rejected=True, exception="ValueError", message=str(error)))
        else:
            raise ValueError("metadata control was accepted: " + name)

    control("private_reference_claim", lambda s,r,v: v.__setitem__(
        "new_private_reference_observations_for_released_constants_claimed", True))
    control("both_operands_require_gradient", lambda s,r,v: s.__setitem__("requires_grad", [True, True]))
    control("constant_still_public", lambda s,r,v: r["results"][0]["public_variables_after"].__setitem__(0, True))
    control("constant_has_gradient", lambda s,r,v: r["results"][0]["after"].__setitem__(
        "left_gradient", copy.deepcopy(r["initial"]["left"])))
    control("last_reference_Version_disagrees", lambda s,r,v: r["initial"]["left"].__setitem__(
        "raw_version_after_snapshot", r["initial"]["left"]["raw_version_after_snapshot"] + 1))
    control("metadata_record_omitted", lambda s,r,v: v["released_constant_internal_invariance_observations"].pop())
    control("metadata_phase_wrong", lambda s,r,v: v["released_constant_internal_invariance_observations"][0].__setitem__(
        "phase", "before"))
    control("metadata_last_snapshot_changed", lambda s,r,v: v["released_constant_internal_invariance_observations"][0][
        "last_actual_reference_snapshot"]["snapshot"].__setitem__("physical_hex", "0000000000000000"))
    control("public_republish_claim", lambda s,r,v: v["released_constant_internal_invariance_observations"][0].__setitem__(
        "public_republish_claimed", True))
    control("private_reference_snapshot_claim", lambda s,r,v: v["released_constant_internal_invariance_observations"][0].__setitem__(
        "reference_private_snapshot_observed", True))
    control("internal_observation_omitted", lambda s,r,v: v["complete_owner_contract"]["observations"].pop())
    control("extra_internal_metadata", lambda s,r,v: v["released_constant_internal_invariance_observations"].append(
        copy.deepcopy(v["released_constant_internal_invariance_observations"][-1])))
    need(len(controls) == 12, "all twelve bounded metadata-only rejection checks completed")
    return dict(cases=rows, negative_metadata_controls=controls,
                missing_public_reference_phase_observations=expected_total,
                postevent_internal_snapshots=post_total,
                actual_owner_or_native_report_inputs_used=False)


def run(request_path):
    request_raw = request_path.read_bytes()
    request = json.loads(request_raw)
    root = request_path.parent
    need(pin(Path(__file__).read_bytes()) == request["review_code"], "whole frozen independent review code")
    config_raw = (root / "input-config.json").read_bytes()
    need(pin(config_raw) == request["config"], "whole frozen review configuration")
    config = json.loads(config_raw)
    capsule_raw = (root / "input-capsule.json").read_bytes()
    need(pin(capsule_raw) == config["capsule"], "whole fixed input capsule")
    capsule = json.loads(capsule_raw)
    files = capsule["files"]
    need(set(files) == set(config["files"]), "complete fifteen-file input census")
    for name, row in files.items():
        need(set(row) == {"text", "bytes", "sha256"}
             and pin(row["text"].encode()) == {k:row[k] for k in ("bytes","sha256")}
             == config["files"][name], "whole input: " + name)
    need(len(files) == 15, "fifteen complete bounded inputs")
    # This is the already completed pure JSON helper, not an observer module.
    exact = {"__name__": "independent_review_exact_json"}
    exec(compile(files["reader/exact_json.py"]["text"], "fixed_exact_json.py", "exec"), exact)
    source = compare_source(files)
    package = exact["parse"](files["native-package.json"]["text"])
    producer = producer_review(package, files)
    module = syntax(files["reader/join_reports.py"]["text"])
    chosen = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == "released_constant_contract"]
    need(len(chosen) == 1, "one whole pure data helper")
    chosen_source = ast.get_source_segment(files["reader/join_reports.py"]["text"], chosen[0])
    need(pin(chosen_source.encode()) == dict(bytes=2362,
        sha256="c525ffe1f1f095914830302d82360da29877b916ba62bd4926e00e40e50a1eb6"),
        "complete reviewed released-constant data function")
    need(not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(chosen[0])),
         "no imports in the extracted data helper")
    scope = {"need": need, "same": lambda a,b: exact["encode"](a) == exact["encode"](b)}
    exec(compile(ast.Module(body=chosen, type_ignores=[]), "whole_released_constant_contract.py", "exec"), scope)
    reference_raw = fixed_reference(files, config)
    finite = finite_cases(exact["parse"](files["cases.json"]["text"]),
                          exact["parse"](reference_raw),
                          exact["parse"](files["reference-lossless-report.json"]["text"]),
                          scope["released_constant_contract"], exact)
    for name, row in files.items():
        need(pin(row["text"].encode()) == config["files"][name], "immutable input after pure review: " + name)
    need((root / "input-capsule.json").read_bytes() == capsule_raw
         and (root / "input-config.json").read_bytes() == config_raw
         and request_path.read_bytes() == request_raw
         and pin(Path(__file__).read_bytes()) == request["review_code"],
         "whole complete local inputs unchanged")
    details = dict(schema="heptatorch.native80.released-constant-independent-review-details.r155.v1",
                   source=source, producer=producer, bounded_actual_reference_data=finite,
                   whole_extracted_data_function=dict(pin=pin(chosen_source.encode()), text=chosen_source))
    details_raw = exact["encode"](details, pretty=True) + b"\n"
    report = dict(schema="heptatorch.native80.released-constant-independent-review.r155.v1",
        status="PASS_SOURCE_REVIEW_AND_BOUNDED_REFERENCE_METADATA_CHECKS",
        request=pin(request_raw), complete_input_capsule=pin(capsule_raw),
        complete_inputs=config["files"], details=pin(details_raw),
        original_physical_predicates_preserved=59, resulting_physical_predicates=71,
        complete_Owner_class_unchanged=True, complete_physical_expected_unchanged=True,
        whole_control_frames_unchanged=True, unchanged_control_frames=config["files"]["reader/control_frames.py"],
        selected_actual_reference_cases=list(IDS), additional_ordinary_cases=list(range(8)),
        internal_invariance_metadata_rows=56, separately_classified_postevent_internal_snapshots=32,
        data_only_negative_controls=12, whole_reference_json=config["reference_raw"],
        subject_observer_modules_imported=False, original_physical_join_executed=False,
        subject_complete_report_join_executed=False, native_or_Torch_executed=False,
        actual_native_result_metadata_read=False, actual_physical_Owner_or_tar_read=False,
        constructed_metadata_fixtures_used_only_for_function_checks=True,
        original_engine_read_as_source_only=True,
        new_private_reference_observations_claimed=False,
        runtime_or_numeric_qualification_transferred=False,
        family_source_universal_proof="UNRESOLVED",
        no_implementation_changes_to_subject=True,
        all_frozen_inputs_reread_unchanged=True)
    output = root / "actual-v1"
    output.mkdir(exist_ok=False)
    (output / "details.json").write_bytes(details_raw)
    report_raw = exact["encode"](report, pretty=True) + b"\n"
    (output / "report.json").write_bytes(report_raw)
    print(json.dumps(dict(status=report["status"], report=pin(report_raw), details=pin(details_raw),
                          old_physical_guards=59, selected_cases=8, phase_checks=56,
                          internal_postevent_snapshots=32, negative_controls=12), sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    run(args.request)
