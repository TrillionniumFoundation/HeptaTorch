#!/usr/bin/env python3
"""Check the complete reference sources and input framing without running C10 or HIA."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LEDGER = HERE / "reference-source-edits.json"
LEDGER_PIN = {"bytes":194944,"sha256":"46b1150de07c9671e72363b9a902aaa836c0348a0390fe32275639fdbab28f1e"}
PINS = {
    "tests/autograd_boolean_state_v1/upstream-source-agreement.json": {
        "bytes": 102848,
        "sha256": "e24f921a4d802b610963b8107612c390d02e397368b0de2a604ad26d27be4f18"
    },
    "tests/autograd_boolean_state_v1/upstream.py": {
        "bytes": 7461,
        "sha256": "8cc59913ff3bad354bfaa98b00fb195804250aaec9b355f04e4abf73273933cf"
    },
    "tests/autograd_boolean_state_v1/reference_rows.py": {
        "bytes": 8205,
        "sha256": "9f41084ca350f818c40bb4200f0600ab8379257703859730e0b938d90042020b"
    },
    "tests/autograd_boolean_state_v1/reference-contract.json": {
        "bytes": 17685,
        "sha256": "2cb7d95adc4a07e3f0477bba6f487e55cfc9e232058db895a4a2e2842f79b399"
    },
    "tests/autograd_boolean_state_v1/reference.py": {
        "bytes": 22491,
        "sha256": "5b7712a24dfbde6ab6a6a6be9e3715db18edd8fc5024f938d6bf9b4d76e6a74d"
    },
    "tests/autograd_boolean_state_v1/reference_readback.py": {
        "bytes": 19379,
        "sha256": "05065be868d473de5abd43d478711ca9a0ecacab94835604082db52ee6c89ea4"
    },
    "tests/autograd_boolean_state_v1/cases.py": {
        "bytes": 3805,
        "sha256": "0b0c0d6b4528e3d5056bf894825053cdaaf30db537d53dd0dbd28a3d8f6db6d9"
    },
    "tests/autograd_boolean_state_v1/reference.cpp": {
        "bytes": 8630,
        "sha256": "ea35c544128c77f1c5c97854911407ae86dd598a816d2ecbd07307deb119f804"
    },
    "tests/autograd_boolean_state_v1/CMakeLists.txt": {
        "bytes": 2076,
        "sha256": "779aa9cd2a05af36763c4f50aa60ad1863e2be18854316cc78944e9c79d969b7"
    },
    "tests/autograd_boolean_state_v1/caller.c": {
        "bytes": 7614,
        "sha256": "a482ab3a12b911fab09352199cc33115ad42c02222ee899b3140506bb5d968dd"
    },
    "tests/rankn_float_copysign_v1/reference_environment.py": {
        "bytes": 7644,
        "sha256": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
    },
    "tests/pinned_reference_custody.py": {
        "bytes": 52536,
        "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
    },
    "tests/current_runtime_process.py": {
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    "tests/public_dtype_reference_v1/upstream.py": {
        "bytes": 6651,
        "sha256": "1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece"
    },
    "tests/public_dtype_reference_v1/upstream-source-agreement.json": {
        "bytes": 8192,
        "sha256": "38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23"
    },
    "compatibility/pytorch-oracle-lock.json": {
        "bytes": 5018,
        "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
    },
    "compatibility/pytorch-official-wheel-members.json": {
        "bytes": 2227036,
        "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
    },
    "tools/strict_private_reference_v1/prepare.py": {
        "bytes": 8270,
        "sha256": "e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d"
    },
    "tools/strict_private_reference_v1/dependencies.py": {
        "bytes": 8480,
        "sha256": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
    },
    "tools/strict_private_reference_v1/private-site-packages.pth": {
        "bytes": 31,
        "sha256": "586e739fb2f30a054df7954e630ead1d21d902186fcabb58dfd02eb309dc0f5d"
    },
    "tests/dtype_native_domain_v1/reference.py": {
        "bytes": 23509,
        "sha256": "0e7a11760f04a6384979266c02ad3db623385744904657f14c3fb40b2d062448"
    },
    "tests/dtype_properties_v1/reference.py": {
        "bytes": 15817,
        "sha256": "ff6553cfd7b98df67a2ef87001f13aee74606dbc812da1bd1057cb18ff108f34"
    },
    "tests/dtype_properties_v1/reference_rows.py": {
        "bytes": 10627,
        "sha256": "a0848e069d65fea87799ddc6ef7c2c8eca4a9b08ca6f4bfb711af1708d5d722d"
    },
    "tests/dtype_properties_v1/collect.py": {
        "bytes": 18351,
        "sha256": "4431b6ab3013fa40dda167bb7e9656242297eb05f06fcb8338a76ed55e819f9e"
    },
    "tests/dtype_properties_v1/common.py": {
        "bytes": 5265,
        "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
    },
    "tests/dtype_properties_v1/cases.py": {
        "bytes": 2366,
        "sha256": "21db4467669d7ba6ef8b3dbf84d6c3cf663722bd3a4f067f68ab9d2381b8f498"
    },
    "tests/dtype_properties_v1/upstream.py": {
        "bytes": 8655,
        "sha256": "182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a"
    },
    "tests/dtype_properties_v1/upstream-source-agreement.json": {
        "bytes": 8080,
        "sha256": "d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d"
    },
    "tests/dtype_properties_v1/reference-contract.json": {
        "bytes": 14762,
        "sha256": "c1cee74a067dcba3902c1f87b5a9afa433c27b7acbbb98a63ff4ec6bc71709b1"
    },
    "tests/dtype_native_domain_v1/CMakeLists.txt": {
        "bytes": 1751,
        "sha256": "ab1798b23030aad4ac447a469a5a63d4621674a5692d8d053475a372bd22a406"
    },
    "tests/dtype_native_domain_qualification_v1/reference.py": {
        "bytes": 19895,
        "sha256": "a980e565b4aa7ec13f566dc5fd8de8ce1ee57a5b9db5e93779c5102e89e6fb70"
    },
    "tests/dtype_native_domain_v1/reference.cpp": {
        "bytes": 8002,
        "sha256": "dc6161edbde4a65443920fa865ebb109313273907be6b398f4d87a849d435c22"
    },
    "tests/dtype_native_domain_v1/reference-contract.json": {
        "bytes": 9175,
        "sha256": "7b2b3bda8866ab7456f6db5b499894ebe0221116332100ab00231cfba709d0e2"
    },
    "tests/device_value_reference_v1/upstream.py": {
        "bytes": 8699,
        "sha256": "47be4428266d5f1f38004c4bd146c64830bf6e87a5cd247dc9cb4d7ac98ca7c8"
    },
    "tests/device_value_reference_v1/upstream-source-agreement.json": {
        "bytes": 2886,
        "sha256": "c70b071c30bfceae26ed8e51bcd8388e27df6b9b28361329888ce602b212d62d"
    },
    "tools/layout_memory_format_reference_v1/collect.py": {
        "bytes": 20521,
        "sha256": "4003fb34213733ba4b5a35dac2dd81bd84e9bbd70407a5fe4c1a93e71393f4c0"
    },
    "tests/layout_memory_format_reference_v1/cpp_readback.py": {
        "bytes": 19004,
        "sha256": "9b92fc1a460356205829fb81da1d7ace299cee764bf1a4e6631dbc9faac3d009"
    },
    "tests/layout_memory_format_reference_v1/upstream.py": {
        "bytes": 10576,
        "sha256": "a32afac1a948c4e780d2da817c4188399f5699a16c46c7ac765763ab3c421c3f"
    },
    "tests/layout_memory_format_reference_v1/reference-contract.json": {
        "bytes": 18102,
        "sha256": "649bee4ff2bf04a0e63f459e238892ca408f0bcf89c7a24cb448417d59769ac9"
    },
    "tools/current_runtime/autograd_boolean_state_v1/upstream-source.json": {
        "bytes": 102171,
        "sha256": "87486e51d28b53139ffaf32a251b28ec3ec6c1aa28b32e8e9ba061e2ce5bf834"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def definitions(raw):
    text = raw.decode("utf-8")
    tree = ast.parse(text)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique complete top-level source definition")
            result[node.name] = ast.get_source_segment(text, node).encode("utf-8")
    return result


def whole_inverse(row, original, current):
    need(identity(original) == row["original"]
         and original == row["original_text"].encode("utf-8")
         and identity(current) == row["current"],
         "both complete physical source files agree with the whole inverse")
    rebuilt = original
    for edit in row["edits"]:
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(before and after and identity(rebuilt) == edit["previous"]
             and rebuilt.count(before) == edit["count"], "complete forward literal source extent")
        positions, start = [], 0
        while True:
            found = rebuilt.find(before, start)
            if found < 0:
                break
            positions.append(found)
            start = found + len(before)
        need(positions == edit["positions"], "all complete source edit positions")
        rebuilt = rebuilt.replace(before, after)
        need(identity(rebuilt) == edit["result"], "whole intermediate source identity")
    need(rebuilt == current, "entire forward source derivation")
    global_inverse = positioned_inverse = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(global_inverse.count(after) == edit["count"], "unambiguous complete global source inverse")
        global_inverse = global_inverse.replace(after, before)
        positions = [point + index * (len(after) - len(before))
                     for index, point in enumerate(edit["positions"])]
        for point in reversed(positions):
            need(positioned_inverse[point:point + len(after)] == after,
                 "complete positioned inverse contains every selected replacement byte")
            positioned_inverse = positioned_inverse[:point] + before + positioned_inverse[point + len(after):]
        need(identity(global_inverse) == edit["previous"]
             and identity(positioned_inverse) == edit["previous"],
             "whole original intermediate source is restored both ways")
    need(global_inverse == positioned_inverse == original,
         "complete original source recovered through global and positioned inverses")
    protected = []
    if row["current_path"].endswith(".py"):
        first, last = definitions(original), definitions(current)
        for item in row["preserved_complete_definitions"] + row["preserved_complete_classes"]:
            name = item["name"]
            need(name in first and name in last and first[name] == last[name]
                 and identity(first[name]) == {key: item[key] for key in ("bytes", "sha256")},
                 "complete original protected definition or class: " + name)
            protected.append(dict(name=name, kind=item["kind"], **identity(last[name])))
    return dict(original_path=row["original_path"], current_path=row["current_path"],
                original=row["original"], current=row["current"], edits=len(row["edits"]),
                occurrences=sum(edit["count"] for edit in row["edits"]),
                entire_forward_equal=True, entire_positioned_inverse_equal=True,
                entire_global_inverse_equal=True, complete_protected_bodies=protected)


def check(inputs=None):
    need(__debug__ and "torch" not in sys.modules
         and not any(name.startswith("torch.") for name in sys.modules),
         "ordinary source-only check does not import Torch")
    complete = {}
    def get(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes() if inputs is None else inputs.read(path, expected)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "every exact complete fixed reference source: " + str(path))
        need(str(path) not in complete or complete[str(path)] == fact,
             "complete source input remains unchanged")
        complete[str(path)] = fact
        return raw
    self_raw = get(Path(__file__))
    raws = {path: get(ROOT / path, pin) for path, pin in PINS.items()}
    ledger = json.loads(get(LEDGER, LEDGER_PIN))
    need(ledger["schema"] == "heptatorch.autograd-boolean-state.reference-source-inverses.v1"
         and ledger["status"] == "SOURCE_ONLY_COMPLETE_REFERENCE_INVERSES"
         and len(ledger["records"]) == 4
         and ledger["actual_reference_execution_performed"] is False
         and ledger["actual_native_execution_performed"] is False,
         "complete four-file reference source inverse ledger")
    for key in ("current_sources", "frozen_support_sources"):
        need(all(PINS.get(path) == pin for path, pin in ledger[key].items()),
             "all whole current and original source identities are actually pinned")
    inverse = [whole_inverse(row, raws[row["original_path"]], raws[row["current_path"]])
               for row in ledger["records"]]
    need(sum(row["edits"] for row in inverse) == 42
         and sum(len(row["complete_protected_bodies"]) for row in inverse) == 17,
         "all complete inverse edits and protected helper/class bodies")
    caller_row = ledger["root_authored_caller_path_repair"]
    need(caller_row["original_path"] == caller_row["current_path"] ==
             "tests/autograd_boolean_state_v1/caller.c"
         and caller_row["original"] == dict(bytes=7281,
             sha256="d9f08595671fde7cb556d5bd3bc80bbfde5bd037bcd84eff64638c926ae0fca8")
         and caller_row["current"] == PINS[caller_row["current_path"]]
         and len(ledger["root_authored_complete_sources_unchanged"]) == 3
         and all(PINS[item["path"]] == {key: item[key] for key in ("bytes", "sha256")}
                 for item in ledger["root_authored_complete_sources_unchanged"]),
         "the original input generator and C10 reference are unchanged; the caller has its complete path-only inverse")
    caller_inverse = whole_inverse(caller_row, caller_row["original_text"].encode("utf-8"),
                                  raws[caller_row["current_path"]])
    need(caller_inverse["edits"] == caller_inverse["occurrences"] == 2,
         "both whole bounded-path changes retain complete forward and both reverse source checks")
    old_contract = json.loads(raws["tests/layout_memory_format_reference_v1/reference-contract.json"])
    contract = json.loads(raws["tests/autograd_boolean_state_v1/reference-contract.json"])
    need(contract["schema"] == "heptatorch.autograd-boolean-state.reference-contract.v1"
         and len(old_contract["support_sources"]) == 25
         and len(old_contract["required_official_members"]) == 42
         and len(contract["support_sources"]) == 28
         and len(contract["required_official_members"]) == 46
         and all(contract["support_sources"].get(path) == pin
                 for path, pin in old_contract["support_sources"].items())
         and all(contract["required_official_members"].get(path) == pin
                 for path, pin in old_contract["required_official_members"].items())
         and contract["official_wheel"] == old_contract["official_wheel"]
         and contract["official_wheel_anchor"] == old_contract["official_wheel_anchor"]
         and contract["process_budgets_seconds"] == old_contract["process_budgets_seconds"]
             == dict(configure=180, compile=180, observe=180),
         "complete original private environment, wheel members and three process limits are retained")
    anchor = json.loads(raws["compatibility/pytorch-official-wheel-members.json"])
    need(all(anchor["members"][path] == pin
             for path, pin in contract["required_official_members"].items()),
         "all 46 entire required installed inputs bind to the original whole wheel inventory")
    for group in ("support_sources", "reference_sources"):
        need(all(PINS.get(path) == pin for path, pin in contract[group].items()),
             "the collector loads only the actual whole frozen source closure")
    agreement = json.loads(raws["tests/autograd_boolean_state_v1/upstream-source-agreement.json"])
    original_upstream = json.loads(raws["tools/current_runtime/autograd_boolean_state_v1/upstream-source.json"])
    need(agreement["source_commit"] == original_upstream["commit"]
             == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and agreement["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and len(agreement["files"]) == len(agreement["source_texts"])
             == len(original_upstream["files"]) == 8,
         "all eight complete original source bodies at two fixed commits")
    texts = {row["path"]: row["text"].encode("utf-8") for row in agreement["source_texts"]}
    for row, original in zip(agreement["files"], original_upstream["files"]):
        need(row == {key: original[key] for key in ("path", "bytes", "sha256")}
             and texts[row["path"]] == original["text"].encode("utf-8")
             and identity(texts[row["path"]]) == {key: row[key] for key in ("bytes", "sha256")},
             "the whole actual upstream source is preserved without a modeled answer")
    compiled = []
    for path, raw in raws.items():
        if path.startswith("tests/autograd_boolean_state_v1/") and path.endswith(".py"):
            compile(raw, str(ROOT / path), "exec", dont_inherit=True, optimize=0)
            compiled.append(path)
    cases_path = "tests/autograd_boolean_state_v1/cases.py"
    rows_path = "tests/autograd_boolean_state_v1/reference_rows.py"
    cases = load(ROOT / cases_path, raws[cases_path], "autograd_boolean_result_free_source_check")
    rows = load(ROOT / rows_path, raws[rows_path], "autograd_boolean_complete_input_framing_check")
    raw_requests, population = cases.encoded()
    census = rows.counters(cases)
    expected = ledger["independent_input_census"]
    need(identity(raw_requests) == expected["input"]
         and population == {key: expected[key] for key in
             ("requests", "response_words", "native_export_calls", "groups")}
         and census["planned_candidate_native_export_calls"] == expected["native_export_calls"]
         and all(census[key] == expected[key] for key in
             ("requests", "response_words", "groups", "operations",
              "actual_C10_requests_by_operation", "raw_wrapper_refusals_by_operation",
              "actual_C10_requests", "raw_wrapper_refusals", "direct_reference_helper_and_scope_counters"))
         and census["raw_refusals_are_C10_API_results"] is False
         and census["planned_candidate_calls_are_actual_reference_calls"] is False,
         "the entire input-only generator and independent source-level call/framing census agree")
    upstream_path = "tests/autograd_boolean_state_v1/upstream.py"
    upstream = load(ROOT / upstream_path, raws[upstream_path], "autograd_boolean_source_agreement_check")
    source_profile, profile_raw = upstream.profile()
    need(source_profile == agreement and profile_raw ==
         raws["tests/autograd_boolean_state_v1/upstream-source-agreement.json"],
         "the actual source-capture definition loads the same complete agreement without network calls")
    readback_path = "tests/autograd_boolean_state_v1/reference_readback.py"
    readback = load(ROOT / readback_path, raws[readback_path], "autograd_boolean_reader_definition_check")
    need(readback.COLLECTOR == ROOT / "tests/autograd_boolean_state_v1/reference.py"
         and readback.CONTRACT == ROOT / "tests/autograd_boolean_state_v1/reference-contract.json"
         and readback.COLLECTOR_PIN == PINS["tests/autograd_boolean_state_v1/reference.py"]
         and readback.CONTRACT_PIN == PINS["tests/autograd_boolean_state_v1/reference-contract.json"],
         "the pure reader's actual loader constants bind the whole current collector and contract")
    tree = ast.parse(raws[readback_path])
    read_function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "read")
    need([item.arg for item in read_function.args.args] == ["directory", "inputs"]
         and all(not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
             and node.func.attr == "json") or (len(node.args) == 1 and not node.keywords)
             for node in ast.walk(read_function)),
         "the external original Inputs.json accepts exactly one path")
    proofs = [node.value for node in ast.walk(read_function)
              if isinstance(node, ast.Assign)
              and any(isinstance(target, ast.Name) and target.id == "proof" for target in node.targets)]
    need(len(proofs) == 1 and not any(isinstance(node, ast.Attribute)
         and isinstance(node.value, ast.Name) and node.value.id == "inputs"
         and node.attr in ("files", "rows", "records", "recheck")
         for node in ast.walk(proofs[0])),
         "the returned pure proof never depends on the external growing input registry")
    for path, pin in list(complete.items()):
        get(path, pin)
    need(get(Path(__file__)) == self_raw and "torch" not in sys.modules,
         "all complete reference source inputs remain unchanged; no Torch import")
    return dict(schema="heptatorch.autograd-boolean-state.reference-source-check.v1",
        status="PASS_COMPLETE_AUTOGRAD_BOOLEAN_REFERENCE_SOURCE_AND_INVERSES_ONLY",
        complete_source_inverses=inverse, source_inverse_files=4, source_edits=42,
        complete_native_caller_path_inverse=caller_inverse,
        protected_complete_bodies=17, complete_original_support_sources=25,
        complete_support_sources=28, complete_original_required_wheel_members=42,
        complete_required_wheel_members=46, complete_upstream_source_pairs=8,
        complete_current_python_sources_compiled=compiled, complete_input_census=census,
        complete_actual_request_identity=identity(raw_requests), complete_inputs=complete,
        private_environment_predicates_changed=False, process_limits_changed=False,
        actual_C10_executed=False, actual_HIA_executed=False, actual_processes=0,
        valid_reference_answers_modeled=False, runtime_qualification=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated standard-library source check")
    result = check()
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete source-check verdict")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as stream:
        stream.write(canonical(result) + "\n")
    print(canonical(dict(status=result["status"], source_inverse_files=4, source_edits=42,
        protected_complete_bodies=17, requests=result["complete_input_census"]["requests"],
        actual_processes=0)), flush=True)


if __name__ == "__main__":
    main()
