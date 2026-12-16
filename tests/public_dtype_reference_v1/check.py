#!/usr/bin/env python3
"""Full-source and CLI preflight; does not import Torch or execute native code."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "eb5a9176668efa214b4357f3b6f70c61a131a5b2cd69a06f0bcf490f259c0111"
ORIGINAL = dict(bytes=31798, sha256="fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63")
OLD_WORKFLOW = dict(bytes=14063, sha256="95a5bad9569508298dedb98cd4cc8c250d52694324e004173ac8dc3338e50f6a")
FILES = ("observe.py", "cases.py", "upstream.py", "check.py")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def module(path, raw):
    spec = importlib.util.spec_from_file_location("public_dtype_" + path.stem, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "entire source unchanged during source-only load")
    return value


def transform(raw, edits):
    original = raw
    for item in edits:
        before, after = item["before"].encode(), item["after"].encode()
        positions = []
        cursor = raw.find(before)
        while cursor >= 0:
            positions.append(cursor)
            cursor = raw.find(before, cursor + len(before))
        need(positions == item["positions"] and len(positions) == item["count"],
             "exact complete source edit locations: " + item["label"])
        raw = raw.replace(before, after)
    restored = raw
    for item in reversed(edits):
        before, after = item["before"].encode(), item["after"].encode()
        offsets = [position + index * (len(after) - len(before))
                   for index, position in enumerate(item["positions"])]
        for offset in reversed(offsets):
            need(restored[offset:offset + len(after)] == after,
                 "full inverse edit at its actual position: " + item["label"])
            restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == original, "entire source inverse, including all untouched bytes")
    return raw


def definitions(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            result[node.name] = "".join(lines[node.lineno-1:node.end_lineno])
    return result


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated source-only preflight")
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete required source identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "whole input unchanged")
        inputs[str(path)] = fact
        return raw
    ledger_raw = read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA))
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.public-dtype.reference-source.v1"
         and ledger["original"]["path"] == "tests/typed_triangle60011_version_probe_v1/observe.py"
         and {key: ledger["original"][key] for key in ORIGINAL} == ORIGINAL,
         "entire fixed private-reference observer ancestor")
    old = read(ROOT / ledger["original"]["path"], ORIGINAL)
    current = read(ROOT / ledger["current"]["path"],
                   {key: ledger["current"][key] for key in ("bytes", "sha256")})
    need(transform(old, ledger["edits"]) == current, "whole original observer forward/inverse")
    before_defs, after_defs = definitions(old), definitions(current)
    preserved = ("need", "canonical", "sha", "identity", "dump", "load", "Inputs", "completed")
    need(ledger["unchanged_helpers"] == list(preserved)
         and all(before_defs[name] == after_defs[name] for name in preserved),
         "all eight complete original identity/IO/custody definitions unchanged")
    for path, fact in ledger["files"].items():
        read(ROOT / path, fact)
    need({path.name for path in HERE.glob("*.py")} == set(FILES), "exact four Python source census")
    trees = {}
    for name in FILES:
        raw = read(HERE / name)
        trees[name] = ast.parse(raw, filename=name)
        compile(raw, name, "exec", dont_inherit=True, optimize=0)
        for node in ast.walk(trees[name]):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every need call has complete condition and reason")
        if name != "cases.py":
            guards = [node for node in trees[name].body if isinstance(node, ast.If)
                      and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'", mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name) and node.func.id == "main"
                 for node in ast.walk(guards[0])), "every direct CLI actually invokes main")
    cases = module(HERE / "cases.py", read(HERE / "cases.py"))
    planned = cases.recipes()
    need(len(planned) == 30186 and [row["index"] for row in planned] == list(range(30186))
         and cases.counts(planned) == {"pair":29768,"bad-value":256,"arity-keywords":26,
                                      "mode":56,"override":72,"mode-bad-value":8},
         "complete recipes, order, parser refusals and dispatch/mode population")
    domain = json.loads(read(ROOT / "tools/current_runtime/public_dtype_rules_v1/domain.json"))
    need(cases.DTYPES == [[row["id"], row["primary"], row["alias"]] for row in domain["types"]]
         and [list(value) for value in cases.BUILTINS] ==
             [[row["name"], row["id"]] for row in domain["builtin_types"]],
         "complete public ScalarType domain is separate from private Tensor dtype numbers")
    need(cases.DTYPES[7][1] == "float64" and cases.DTYPES[3][1] == "int32",
         "public Double7 and Int3 never conflated with private Int32 wire7")
    for function in cases.FUNCTIONS:
        for form in cases.FORMS:
            selected = [row for row in planned if row["kind"] == "pair"
                        and row["function"] == function and row["form"] == form]
            need(len(selected) == 3721 and {(row["left"],row["right"]) for row in selected}
                 == {(a,b) for a,_ in cases.tokens() for b,_ in cases.tokens()},
                 "all61 by61 actual names/builtin combinations in each public argument form")
    actual_defs = definitions(read(HERE / "cases.py"))
    need("function(*args, **kwargs)" in actual_defs["actual"]
         and "from torch.overrides import TorchFunctionMode" in actual_defs["actual"]
         and all(name in actual_defs["actual"] for name in
                 ("DtypeOverrideSubclass", "DtypeNotImplemented", "nested-delegate-return",
                  "nested-return-delegate", "DisableTorchFunction", "plain_before")),
         "actual requested public call and complete override/mode implementations present")
    agreement = json.loads(read(HERE / "upstream-source-agreement.json"))
    need(agreement["whole_files"] == len(agreement["files"]) == 15
         and agreement["source_commit"] == domain["upstream_commit"]
         and agreement["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and all(row["whole_bytes_equal"] is True for row in agreement["files"]),
         "two separately identified complete upstream versions; actual capture required later")
    for path, fact in domain["upstream_inputs"].items():
        item = next(row for row in agreement["files"] if row["path"] == path)
        need({key:item[key] for key in ("bytes","sha256")} == fact,
             "all original domain source identities retained in complete two-version agreement")
    workflow_proof = workflow_check(read)
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete source inputs unchanged")
    need("torch" not in sys.modules, "source-only preflight never imports Torch")
    return dict(status="PASS_COMPLETE_PUBLIC_DTYPE_REFERENCE_SOURCE_ONLY",
        complete_cases=30186, complete_pair_calls=29768, complete_parser_dispatch_cases=418,
        entire_original_observer_inverse=True, unchanged_custody_definitions=list(preserved),
        exact_Python_sources=4, workflow=workflow_proof, inputs=inputs,
        native_executed=False, Torch_executed=False, public_API_qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key:report[key] for key in ("status","complete_cases","exact_Python_sources")},
                     sort_keys=True))


WORKFLOW_TEMPLATE_EDITS = json.loads(r'''[
  {
    "label": "independent-workflow-and-evidence-namespace",
    "before": "hia-typed-triangle-version-probe",
    "after": "hia-public-dtype-reference",
    "count": 21,
    "positions": [
      181,
      713,
      1469,
      4302,
      4433,
      4515,
      5072,
      6330,
      6549,
      6775,
      7990,
      8506,
      9397,
      9811,
      10048,
      10212,
      10422,
      11419,
      11534,
      11956,
      12077
    ]
  },
  {
    "label": "current-source-directory",
    "before": "typed_triangle60011_version_probe_v1",
    "after": "public_dtype_reference_v1",
    "count": 6,
    "positions": [
      226,
      1507,
      3453,
      7994,
      9389,
      10397
    ]
  },
  {
    "label": "workflow-title",
    "before": "Actual private Torch typed triangle gradient Version observation",
    "after": "Actual private Torch complete public dtype argument and dispatch observation",
    "count": 1,
    "positions": [
      6
    ]
  },
  {
    "label": "job-name",
    "before": "complete-actual-version-observation:",
    "after": "complete-actual-dtype-observation:",
    "count": 1,
    "positions": [
      790
    ]
  },
  {
    "label": "public-observation-evidence-directory",
    "before": "version-observation",
    "after": "dtype-observation",
    "count": 2,
    "positions": [
      8195,
      9467
    ]
  },
  {
    "label": "actual-step-name",
    "before": "Observe all48 actual public graphs and384 backwards in a fresh supervised private process",
    "after": "Observe all30186 actual public dtype argument cases in a fresh supervised private process",
    "count": 1,
    "positions": [
      7745
    ]
  },
  {
    "label": "private-after-step-name",
    "before": "Recheck the complete private interpreter and dependencies after all48 actual public-graph observations",
    "after": "Recheck the complete private interpreter and dependencies after all30186 actual dtype calls",
    "count": 1,
    "positions": [
      8229
    ]
  },
  {
    "label": "reader-step-name",
    "before": "Reproduce every actual snapshot and bind full process and private-installation custody",
    "after": "Read every actual public result and exception with full process and private-installation custody",
    "count": 1,
    "positions": [
      9119
    ]
  },
  {
    "label": "preflight-source-label",
    "before": "PASS_COMPLETE_TYPED_TRIANGLE_VERSION_PRODUCER_SOURCE",
    "after": "PASS_COMPLETE_PUBLIC_DTYPE_REFERENCE_PRODUCER_SOURCE",
    "count": 1,
    "positions": [
      3911
    ]
  },
  {
    "label": "explicit-native-domain-trigger",
    "before": "      - tests/public_dtype_reference_v1/**\n",
    "after": "      - tests/public_dtype_reference_v1/**\n      - tools/current_runtime/public_dtype_rules_v1/**\n",
    "count": 1,
    "positions": [
      224
    ]
  },
  {
    "label": "complete-frozen-mothers-and-domain-checkout",
    "before": "            /tests/public_dtype_reference_v1/\n",
    "after": "            /tests/public_dtype_reference_v1/\n            /tests/typed_triangle60011_version_probe_v1/observe.py\n            /.github/workflows/hia-typed-triangle-version-probe.yml\n            /tools/current_runtime/public_dtype_rules_v1/\n",
    "count": 1,
    "positions": [
      1542
    ]
  },
  {
    "label": "complete-frozen-mothers-and-domain-archive",
    "before": "            --include workspace/tests/public_dtype_reference_v1 \\\n",
    "after": "            --include workspace/tests/public_dtype_reference_v1 \\\n            --include workspace/tests/typed_triangle60011_version_probe_v1/observe.py \\\n            --include workspace/.github/workflows/hia-typed-triangle-version-probe.yml \\\n            --include workspace/tools/current_runtime/public_dtype_rules_v1 \\\n",
    "count": 1,
    "positions": [
      10557
    ]
  },
  {
    "label": "retain-all-old-pins-and-add-current-complete-inputs",
    "before": "          pins = {\"tests/current_runtime_process.py\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"tools/strict_private_reference_v1/prepare.py\":\"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d\",\"tools/strict_private_reference_v1/dependencies.py\":\"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c\",\"tests/rankn_float_copysign_v1/reference_environment.py\":\"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1\",\"tests/layout_extensions_v1/oracle.py\":\"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566\",\"compatibility/pytorch-oracle-lock.json\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\",\"compatibility/pytorch-reference-requirements.txt\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\",\"tools/archive_evidence.py\":\"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796\",\"tests/rankn_expand_v1/reference.py\":\"37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd\",\"tests/rankn_triangle_autograd_v1/reference_rows.py\":\"ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df\",\"tests/pinned_reference_custody.py\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\",\"tests/public_dtype_reference_v1/observe.py\":\"fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63\"}",
    "after": "          pins = {\"tests/current_runtime_process.py\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"tools/strict_private_reference_v1/prepare.py\":\"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d\",\"tools/strict_private_reference_v1/dependencies.py\":\"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c\",\"tests/rankn_float_copysign_v1/reference_environment.py\":\"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1\",\"tests/layout_extensions_v1/oracle.py\":\"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566\",\"compatibility/pytorch-oracle-lock.json\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\",\"compatibility/pytorch-reference-requirements.txt\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\",\"tools/archive_evidence.py\":\"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796\",\"tests/rankn_expand_v1/reference.py\":\"37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd\",\"tests/rankn_triangle_autograd_v1/reference_rows.py\":\"ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df\",\"tests/pinned_reference_custody.py\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\",\"tests/typed_triangle60011_version_probe_v1/observe.py\":\"fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63\",\"tests/public_dtype_reference_v1/observe.py\":\"40b20cfee741cedff1e1dff71972892e7e0d217ebac302ea61ab4ce07dd5656b\",\"tests/public_dtype_reference_v1/cases.py\":\"b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40\",\"tests/public_dtype_reference_v1/upstream.py\":\"1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece\",\"tests/public_dtype_reference_v1/upstream-source-agreement.json\":\"38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23\",\"tools/current_runtime/public_dtype_rules_v1/domain.json\":\"3de92979559283c0b6ff2add04ea89f61263137477c667ccd89ebeb38bcd76e1\",\"tests/public_dtype_reference_v1/source-edits.json\":\"eb5a9176668efa214b4357f3b6f70c61a131a5b2cd69a06f0bcf490f259c0111\",\"tests/public_dtype_reference_v1/check.py\":\"0000000000000000000000000000000000000000000000000000000000000000\"}",
    "count": 1,
    "positions": [
      2451
    ]
  },
  {
    "label": "complete-source-preflight-and-two-upstream-captures",
    "before": "      - name: Prepare and verify every private Python support file, locked dependency and original wheel member\n",
    "after": "      - name: Replay the complete original source and workflow inverses before real observations\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B tests/public_dtype_reference_v1/check.py \\\n            --output \"$RUNNER_TEMP/hia-public-dtype-reference/evidence/source-preflight.json\"\n\n      - name: Capture both fixed upstream versions and compare all fifteen complete files\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B tests/public_dtype_reference_v1/upstream.py \\\n            --output \"$RUNNER_TEMP/hia-public-dtype-reference/evidence/upstream-source\"\n\n      - name: Prepare and verify every private Python support file, locked dependency and original wheel member\n",
    "count": 1,
    "positions": [
      5148
    ]
  },
  {
    "label": "artifact-summary",
    "before": "Actual typed triangle Version observation: artifact",
    "after": "Actual public dtype observation: artifact",
    "count": 1,
    "positions": [
      15081
    ]
  },
  {
    "label": "accurate-complete-observation-scope",
    "before": "          printf 'Scope requires every prior step: both actual Half/BFloat16 dtypes, direct leaf and explicit identity/nested3 views, tril/triu, six and33 elements, finite and IEEE words; all48 original public graphs and384 actual backwards, literal grad Versions and raw16 snapshots, complete old-gradient preservation after clear, original private interpreter and all immutable members/dependencies before/after, exact fresh-process receipt. No expected first Version is assumed, no direct Torch identity is inserted, and no native program is built, executed or qualified.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
    "after": "          printf 'Scope requires every prior step: all47 public dtype objects and ten aliases, four accepted Python builtin classes, all3721 ordered names/builtin pairs for each API in four argument forms, 29768 pair calls and418 argument/override/mode cases, exact returned values and unnormalized exceptions, dtype properties, complete two-commit source captures, original private interpreter and all immutable members/dependencies before/after, fresh-process receipt and full pure readback. The source and wheel Git identities remain distinct. No expected numeric or error values are assumed and no HIA/native/public frontend or all-Tensor-dtype qualification is asserted.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
    "count": 1,
    "positions": [
      15202
    ]
  }
]''')


def workflow_check(read):
    import re
    old_path = ROOT / ".github/workflows/hia-typed-triangle-version-probe.yml"
    current_path = ROOT / ".github/workflows/hia-public-dtype-reference.yml"
    old = read(old_path, OLD_WORKFLOW)
    current = read(current_path)
    edits = copy.deepcopy(WORKFLOW_TEMPLATE_EDITS)
    own_sha = sha(read(Path(__file__)))
    replacements = 0
    for item in edits:
        if item["label"] == "retain-all-old-pins-and-add-current-complete-inputs":
            need(item["after"].count("0" * 64) == 1, "single dynamic current checker source pin")
            item["after"] = item["after"].replace("0" * 64, own_sha)
            replacements += 1
    need(replacements == 1 and transform(old, edits) == current,
         "all sixteen exact workflow edits preserve the complete original private workflow")
    expected = dict(schema="heptatorch.public-dtype.reference-workflow-source.v1",
        original=dict(path=old_path.relative_to(ROOT).as_posix(), **identity(old)),
        current=dict(path=current_path.relative_to(ROOT).as_posix(), **identity(current)),
        edits=edits, whole_original_inverse=True, original_private_custody_retained=True,
        native_executed=False, Torch_executed=False)
    ledger = json.loads(read(HERE / "workflow-edits.json"))
    need(ledger == expected, "entire workflow inverse ledger equals the exact source transformation")
    text = current.decode()
    matches = re.findall(r"^          pins = (\{[^\n]+\})$", text, re.M)
    need(len(matches) == 1, "one complete explicit source-pin map")
    pins = json.loads(matches[0])
    need(len(pins) == 19 and pins["tests/public_dtype_reference_v1/check.py"] == own_sha,
         "all twelve original and seven new explicit source identities")
    for path, expected_sha in pins.items():
        read(ROOT / path, dict(sha256=expected_sha))
    checkout = text.split("          sparse-checkout: |\n", 1)[1].split("\n\n", 1)[0]
    paths = [line.strip().strip("/") for line in checkout.splitlines()]
    archive = re.findall(r"--include workspace/([A-Za-z0-9_.\-/]+)", text)
    required = set(pins) | {
        "tests/public_dtype_reference_v1/workflow-edits.json",
        ".github/workflows/hia-typed-triangle-version-probe.yml",
        ".github/workflows/hia-public-dtype-reference.yml"}
    def covered(path, entries):
        return any(path == item or path.startswith(item.rstrip("/") + "/") for item in entries)
    need(all(covered(path, paths) and covered(path, archive) for path in required),
         "all complete frozen/current sources and both workflows checked out and archived")
    return dict(whole_original_workflow_inverse=True, exact_edits=16,
                explicit_pins=19, complete_dependency_paths=len(required),
                checkout_and_archive_complete=True)


if __name__ == "__main__":
    main()
