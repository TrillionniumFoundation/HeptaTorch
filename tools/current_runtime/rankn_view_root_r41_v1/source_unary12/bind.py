"""Explicit source derivation for the frozen ten unary and two sqrt controls.

This module grants no native or numeric qualification. It consumes the original
entire-file recipes, the already independently proved opcode125/127 source
policy, and the original two whole observers. The original files stay intact.
"""
import ast
import hashlib
import json
from pathlib import Path

PINS = {
    "source": (13116878, "9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324"),
    "native": (15040512, "d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a"),
    "basis": (806030, "c5125956d752c3f626e814b19b35b0d6ca0f175e57b3390d898efd4dbb85744e"),
    "typed": (5502, "8d6a953a8e9a2d0515e24d45edf319e7b1da1db0c5d0377e90569afae10f5dd2"),
    "sqrt": (10115, "8dccc416a5c980148a35f8b0f252b0e3ebf727a2bbd338c2691ad70b2cbd4069"),
    "typed_contract": (6351, "67e6309cc472bdd60228d5c877f6e33a3622d0eecef60c0afec102e2b1b5c95d"),
    "sqrt_contract": (2128, "5a55033790dbdde56868873b13e125b931971f15d3b6d5907843b62d80c81336"),
    "native_policy": (None, "516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"),
}
ORIGINAL = {
    "tests/wide_neg/run.py": (23821, "2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f"),
    "tests/typed_relu/run.py": (21343, "4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf"),
}
DERIVED = {
    "tests/wide_neg/run.py": "ab8c00367c8e5f21a7cb84a0b3e6306120b924a81fe8a8f0aa09a194464c9230",
    "tests/typed_relu/run.py": "0f1e787fbe7af3b2fdd66abe1c90620dec3637d2006ae384c8104e94da811788",
}
SCHEMAS = {
    "semantic": "heptatorch.canonical-current-explicit-semantic-stage.v1",
    "typed": "heptatorch.canonical-current-typed-control-stage.v1",
    "sqrt": "heptatorch.canonical-current-source-derivation.v1",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def need(value, message):
    if not value:
        raise ValueError("original unary12 source binding: " + message)


def checked(inputs, path, expected):
    raw = inputs.bind(Path(path), expected[1])
    need(expected[0] is None or len(raw) == expected[0], "complete input size: " + str(path))
    return raw


def transform(raw, stage, reverse=False):
    before_key, after_key = ("derived_sha256", "original_sha256") if reverse else ("original_sha256", "derived_sha256")
    need(sha(raw) == stage[before_key], "entire declared stage input")
    edits = list(reversed(stage["replacements"])) if reverse else stage["replacements"]
    current = raw
    for row in edits:
        before, after = row["before"].encode(), row["after"].encode()
        if reverse:
            before, after = after, before
        need(row["count"] == 1 and current.count(before) == 1,
             "one complete source replacement")
        current = current.replace(before, after, 1)
    need(sha(current) == stage[after_key], "entire declared stage output")
    return current


class Products:
    def __init__(self, consumer, native, output, Q, inputs, policy):
        self.consumer, self.native, self.output, self.Q = Path(consumer), Path(native), Path(output), Q
        self.here = self.consumer / "tools/current_runtime/successor_admission"
        self.source = checked(inputs, self.native / "runtime.hepta", PINS["source"])
        checked(inputs, self.native / "heptatorch", PINS["native"])
        # This is a fresh execution of the complete proved source policy. No old
        # PASS is loaded, no observed status selects the four refusal values.
        self.policy_proof = policy.verify_policy(self.source, self.consumer, inputs.bind)
        need(self.policy_proof["status"] == "PASS_ACTUAL_SUCCESSOR_PARAMETER_SOURCE_POLICY_ONLY"
             and self.policy_proof["source_sha256"] == PINS["source"][1]
             and self.policy_proof["functions"] == 3965
             and self.policy_proof["units"] == 42
             and self.policy_proof["command_whole_body_inverse_exact"] is True
             and self.policy_proof["original_parameter_admission_opcodes"] == [125, 127]
             and self.policy_proof["observed_status_used_to_select_expectations"] is False
             and self.policy_proof["native_execution_performed"] is False,
             "current exact parameter policy and original predicates")
        self.output.mkdir(parents=True, exist_ok=False)
        self.rows, self.T, self.S = self.load(inputs)
        proofs = {}
        for relative in ORIGINAL:
            original = checked(inputs, self.consumer / relative, ORIGINAL[relative])
            row = self.rows[relative]
            expected_order = [SCHEMAS["semantic"]]
            if relative == "tests/typed_relu/run.py":
                expected_order.append(SCHEMAS["typed"])
            expected_order.append(SCHEMAS["sqrt"])
            need([x["schema"] for x in row["stages"]] == expected_order,
                 "only the frozen refusal, unary and sqrt stages")
            need(row["original_sha256"] == ORIGINAL[relative][1]
                 and row["derived_sha256"] == DERIVED[relative], "both complete observer identities")
            current = original
            stage_proofs = []
            for stage in row["stages"]:
                direct = transform(current, stage)
                if stage["schema"] == SCHEMAS["semantic"]:
                    need(len(stage["replacements"]) == 2
                         and all(x["semantic_function"] == "compare"
                                 and x["before"].endswith(",refused,4)")
                                 and x["after"].endswith(",refused,7)")
                                 and "registered-conv125 successor:" in x["after"]
                                 for x in stage["replacements"]),
                         "two original opcode125 refusal sites per observer")
                    derived = direct
                    detail = dict(
                        status="SOURCE_POLICY_PROVED_NOT_NATIVE_REEXECUTED",
                        actual_source_sha256=PINS["source"][1],
                        original_refusal_status=4, explicit_successor_status=7,
                        original_request_unchanged=True,
                        complete_original_refusal_assertions_preserved_by_inverse=True,
                        source_policy=self.policy_proof,
                        original_refusal_pass_credited=False)
                elif stage["schema"] == SCHEMAS["typed"]:
                    derived, detail = self.T.apply(relative, current)
                    need(detail["explicit_successors"] == 10
                         and detail["original_numeric_cases"] == 776
                         and detail["original_protocol_control_positions"] == 90
                         and detail["whole_file_inverse_exact"] is True
                         and len(detail["unique_replacement_sites"]) == 6,
                         "unchanged complete original ten-control recipe")
                else:
                    derived, detail = self.S.apply(relative, current)
                    need(detail["original_case_counts"] == dict(wide_neg=405, typed_relu=776)
                         and detail["original_control_positions"] == dict(wide_neg=46, typed_relu=90)
                         and detail["strict_reference_rows"] == 2
                         and detail["whole_file_inverse_exact"] is True
                         and len(detail["unique_replacement_sites"]) == 7,
                         "unchanged complete original two-sqrt recipe")
                need(derived == direct, "independent recorded whole-stage reconstruction")
                need(transform(derived, stage, True) == current, "whole previous stage inverse")
                stage_proofs.append(dict(stage=stage, proof=detail))
                current = derived
            compile(current, relative, "exec", dont_inherit=True, optimize=0)
            name = relative.split("/")[1]
            for suffix, raw in (("original", original), ("derived", current)):
                path = self.output / (name + "-" + suffix + ".py")
                with path.open("xb") as stream:
                    stream.write(raw)
                inputs.bind(path, sha(raw))
            restored, inverse = self.restore_original(relative, current, inputs)
            need(restored == original and inverse["whole_file_inverse_exact"], "complete original observer restored")
            proofs[relative] = dict(original=pin(original), derived=pin(current), stages=stage_proofs,
                                    inverse=inverse, original_source_modified=False)
        self.proof = dict(
            schema="heptatorch.root64.unary12.source-derivation.v1",
            status="PASS_SOURCE_DERIVATION_ONLY",
            observers=proofs, actual_source_sha256=PINS["source"][1],
            actual_native_sha256=PINS["native"][1],
            original_numeric_cases=dict(wide_neg=405, typed_relu=776),
            original_protocol_control_positions=dict(wide_neg=46, typed_relu=90),
            typed_unary_successor_reference_rows_required=10,
            f64_sqrt_successor_reference_rows_required=2,
            native_execution_performed=False, numerical_qualification_transferred=False,
            strict_reference_still_required=True, full_pytorch_rewrite_complete=False)
        Q.save(self.output / "derivation-report.json", self.proof)

    def load(self, inputs):
        inputs.bind(Path(__file__).absolute())
        raw = checked(inputs, self.here / "remaining33_domains_v1/basis-current-derivations.json", PINS["basis"])
        full = json.loads(raw)
        rows = {name: full["files"][name] for name in ORIGINAL}
        typed_path = self.here / "recipes_typed_controls.py"
        sqrt_path = self.consumer / "tools/current_runtime/canonical972_admission/recipes_f64_sqrt_controls.py"
        T = self.Q.module(typed_path, checked(inputs, typed_path, PINS["typed"]), "_unary12_original_typed_recipe")
        S = self.Q.module(sqrt_path, checked(inputs, sqrt_path, PINS["sqrt"]), "_unary12_original_sqrt_recipe")
        raw = checked(inputs, self.consumer / "tests/typed_relu_controls/source-contract.json", PINS["typed_contract"])
        contract = json.loads(raw)
        for name, identity in contract["runtime_inputs"].items():
            body = inputs.bind(self.consumer / "tests/typed_relu_controls" / name, identity["sha256"])
            need(len(body) == identity["bytes"], "entire original unary control helper")
        checked(inputs, self.consumer / "tests/public_f64_sqrt_controls/source-contract.json", PINS["sqrt_contract"])
        for name in S.COMPANION_FILES:
            inputs.bind(self.consumer / "tests/public_f64_sqrt_controls" / name)
        return rows, T, S

    def read(self, relative, inputs):
        need(relative in ORIGINAL, "only two explicitly versioned observer paths")
        checked(inputs, self.consumer / relative, ORIGINAL[relative])
        path = self.output / (relative.split("/")[1] + "-derived.py")
        raw = inputs.bind(path, DERIVED[relative])
        self.restore_original(relative, raw, inputs)
        return raw

    def restore_original(self, relative, actual, inputs):
        need(relative in ORIGINAL and sha(actual) == DERIVED[relative],
             "complete derived observer before source checks")
        rows, T, S = self.load(inputs)
        row = rows[relative]
        current = actual
        inverse = []
        for stage in reversed(row["stages"]):
            recovered = transform(current, stage, True)
            if stage["schema"] == SCHEMAS["sqrt"]:
                prior, proof = S.restore(relative, current)
                need(prior == recovered and proof["whole_file_inverse_exact"],
                     "original entire sqrt reverse predicate")
            elif stage["schema"] == SCHEMAS["typed"]:
                prior, proof = T.restore(relative, current)
                need(prior == recovered and proof["whole_file_inverse_exact"],
                     "original entire unary reverse predicate")
            else:
                need(stage["schema"] == SCHEMAS["semantic"] and len(stage["replacements"]) == 2,
                     "only two declared refusal predecessors")
            inverse.append(dict(schema=stage["schema"], before=pin(current), after=pin(recovered)))
            current = recovered
        original = checked(inputs, self.consumer / relative, ORIGINAL[relative])
        need(current == original, "every original observer byte including refusal assertions")
        return original, dict(
            schema="heptatorch.root64.unary12.whole-observer-inverse.v1",
            whole_file_inverse_exact=True, original=pin(original), derived=pin(actual),
            source_stages=inverse, numerical_qualification_transferred=False,
            native_execution_performed=False, original_files_modified=False)


def bind_preflight(original):
    """Change only four source-provider calls inside two unchanged stage bodies."""
    lines = original.splitlines(keepends=True)
    tree = ast.parse(original)
    result = original
    changes = []
    for name in ("typed_unary_controls", "strict_f64_sqrt_source_controls"):
        found = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name]
        need(len(found) == 1, "one original source-stage function")
        node = found[0]
        before_function = b"".join(lines[node.lineno - 1:node.end_lineno])
        after_function = before_function
        edits = [
            ("actual = inputs.bind(ROOT / relative)",
             "actual = CURRENT_UNARY12_PRODUCTS.read(relative, inputs)"),
            ("original, whole_inverse = runtime.restore_observer(relative, actual, inputs.bind)",
             "original, whole_inverse = CURRENT_UNARY12_PRODUCTS.restore_original(relative, actual, inputs)"),
        ]
        for before, after in edits:
            need(after_function.count(before.encode()) == 1 and after.encode() not in after_function,
                 "one explicit source-provider interface")
            after_function = after_function.replace(before.encode(), after.encode(), 1)
        reverse = after_function
        for before, after in reversed(edits):
            need(reverse.count(after.encode()) == 1, "one inverse provider interface")
            reverse = reverse.replace(after.encode(), before.encode(), 1)
        need(reverse == before_function, "every original stage assertion remains")
        need(result.count(before_function) == 1, "one entire original stage body")
        result = result.replace(before_function, after_function, 1)
        changes.append(dict(function=name, before=before_function.decode(),
                            after=after_function.decode(), provider_edits=edits,
                            whole_function_inverse_exact=True))
    reverse = result
    for row in reversed(changes):
        need(reverse.count(row["after"].encode()) == 1, "one complete stage inverse")
        reverse = reverse.replace(row["after"].encode(), row["before"].encode(), 1)
    need(reverse == original, "complete original cumulative preflight restored")
    compile(result, "<unary12-preflight>", "exec", dont_inherit=True, optimize=0)
    return result, dict(original=pin(original), derived=pin(result), changes=changes,
                        changed_provider_sites=4, changed_stage_assertions=0,
                        whole_file_inverse_exact=True)
