#!/usr/bin/env python3
"""Keep the second cold-build receipt independent of Threshold case selectors.

The frozen observer binds ``second`` to a build dictionary and later reuses
that name for an activation selector.  This explicit source successor renames
only the build binding and its four reads.  The original numerical matrix,
composition loop and final complete build comparison remain in force.
"""
import ast
import copy
import hashlib
import json

ORIGINAL_SHA256 = "22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"
RECEIPT = "second_build_receipt"
EDITS = (
    ("second-build-binding",
     '        second, _ = common.admit_build(args.repository, second_build)\n',
     '        second_build_receipt, _ = common.admit_build(args.repository, second_build)\n'),
    ("second-build-source-and-image-check",
     '        assert second["source_sha256"] == built["source_sha256"] and second["native_sha256"] == built["native_sha256"]\n',
     '        assert second_build_receipt["source_sha256"] == built["source_sha256"] and second_build_receipt["native_sha256"] == built["native_sha256"]\n'),
    ("second-build-object-order-check",
     '        assert [(u["name"], u["object_sha256"]) for u in second["units"]] == [\n',
     '        assert [(u["name"], u["object_sha256"]) for u in second_build_receipt["units"]] == [\n'),
    ("second-build-final-whole-receipt-check",
     '        assert common.admit_build(args.repository, second_build)[0] == second\n',
     '        assert common.admit_build(args.repository, second_build)[0] == second_build_receipt\n'),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def inverse(raw, edits):
    value = raw
    for item in reversed(edits):
        before, after = item["before"].encode(), item["after"].encode()
        need(value.count(after) == 1, "unique complete observer inverse site: " + item["label"])
        value = value.replace(after, before, 1)
    return value


def verify_alpha_equivalence(before, after):
    old_tree, new_tree = ast.parse(before), ast.parse(after)
    need(not any(isinstance(n, ast.Name) and n.id == RECEIPT for n in ast.walk(old_tree)),
         "new receipt name must be absent from the complete original observer")
    uses = [n for n in ast.walk(new_tree) if isinstance(n, ast.Name) and n.id == RECEIPT]
    need(len(uses) == 5 and sum(isinstance(n.ctx, ast.Store) for n in uses) == 1,
         "exactly one build binding and four build reads; no selector may overwrite it")

    class RestoreName(ast.NodeTransformer):
        def visit_Name(self, node):
            if node.id == RECEIPT:
                node.id = "second"
            return node

    restored = RestoreName().visit(copy.deepcopy(new_tree))
    need(ast.dump(restored, include_attributes=False) == ast.dump(old_tree, include_attributes=False),
         "complete observer AST differs only in the five explicit build-bound names")
    old_asserts = [ast.dump(n, include_attributes=False) for n in ast.walk(old_tree)
                  if isinstance(n, ast.Assert)]
    restored_asserts = [ast.dump(n, include_attributes=False) for n in ast.walk(restored)
                       if isinstance(n, ast.Assert)]
    need(old_asserts == restored_asserts, "every original assertion remains after bound-name restoration")
    old_functions = {n.name: ast.get_source_segment(before.decode(), n)
                     for n in old_tree.body if isinstance(n, ast.FunctionDef)}
    new_functions = {n.name: ast.get_source_segment(after.decode(), n)
                     for n in new_tree.body if isinstance(n, ast.FunctionDef)}
    need(old_functions.keys() == new_functions.keys()
         and {n for n in old_functions if old_functions[n] != new_functions[n]} == {"qualify"},
         "only the original qualifier's receipt-local binding may change")
    qualify = next(n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == "qualify")
    composition = [n for n in qualify.body if isinstance(n, ast.Try)]
    loops = [n for n in ast.walk(qualify) if isinstance(n, ast.For)
             and ast.dump(n.target, include_attributes=False)
             == ast.dump(ast.parse("first, second = (0, 2)").body[0].targets[0], include_attributes=False)]
    need(len(loops) == 1 and ast.literal_eval(loops[0].iter) == ((0, 2), (2, 0)),
         "the two original composed-and-mutated-output controls retain their selector bindings")
    need(composition and len([n for n in ast.walk(qualify) if isinstance(n, ast.Name)
                            and n.id == RECEIPT and isinstance(n.ctx, ast.Store)]) == 1,
         "the saved build identity is never rebound by runtime controls")
    final = ast.parse(EDITS[-1][2].strip()).body[0]
    need(sum(isinstance(n, ast.Assert) and ast.dump(n, include_attributes=False)
             == ast.dump(final, include_attributes=False) for n in ast.walk(qualify)) == 1,
         "one unchanged whole-dictionary build reread equality remains mandatory")
    compile(after, "<threshold-second-build-receipt-successor>", "exec", dont_inherit=True, optimize=0)
    return dict(renamed_name_uses=5, renamed_store_bindings=1,
        restored_entire_AST_identical=True, preserved_assertions=len(old_asserts),
        final_whole_build_dictionary_equality_preserved=True,
        original_composition_selector_loop_preserved=True,
        unchanged_function_sha256={n:sha(body.encode()) for n,body in old_functions.items() if n != "qualify"})


def finish_derivation(original, tail_derived, tail_report):
    """Compose the frozen two-slot tail derivation with the receipt-name repair."""
    need(sha(original) == ORIGINAL_SHA256, "complete frozen original Threshold observer identity")
    need(tail_report["schema"] == "heptatorch.threshold-empty-observer-derivation.v1"
         and tail_report["original_sha256"] == ORIGINAL_SHA256
         and tail_report["original_bytes"] == len(original)
         and tail_report["derived_sha256"] == sha(tail_derived)
         and tail_report["derived_bytes"] == len(tail_derived)
         and tail_report["whole_file_inverse_exact"] is True
         and tail_report["original_matrix_cases"] == 9680
         and tail_report["original_controls"] == 158
         and tail_report["original_control_slots_replaced"] == 2,
         "the complete frozen tail derivation and original matrix denominator are required")
    need(inverse(tail_derived, tail_report["edits"]) == original,
         "the entire tail observer physically reverses to every original observer byte")
    value, edits = tail_derived, []
    for label, before, after in EDITS:
        old, new = before.encode(), after.encode()
        need(value.count(old) == 1 and new not in value,
             "one unambiguous receipt-binding source site: " + label)
        value = value.replace(old, new, 1)
        edits.append(dict(label=label, before=before, after=after))
    need(inverse(value, edits) == tail_derived, "whole receipt-name inverse restores the original tail derivative")
    semantic = verify_alpha_equivalence(tail_derived, value)
    complete_edits = tail_report["edits"] + edits
    need(inverse(value, complete_edits) == original,
         "complete composed inverse recovers the entire frozen original observer")
    proof = dict(schema="heptatorch.threshold-second-build-receipt.derivation.v1",
        status="PASS_SOURCE_DERIVATION_ONLY", original_sha256=ORIGINAL_SHA256,
        tail_derived_sha256=sha(tail_derived), derived_sha256=sha(value),
        tail_derivation_sha256=sha(encoded(tail_report)), edits=edits,
        whole_receipt_inverse_exact=True, whole_original_observer_inverse_exact=True,
        original_matrix_cases=9680, original_controls=158, **semantic,
        original_numerical_predicates_modified=False, original_failure_reclassified=False,
        native_execution_performed=False, Torch_executed=False)
    report = copy.deepcopy(tail_report)
    report.update(derived_bytes=len(value), derived_sha256=sha(value), edits=complete_edits,
        assertions_outside_replaced_tail_byte_identical=False,
        assertions_outside_tail_and_receipt_binding_byte_identical=True,
        all_original_assertion_ASTs_preserved_after_bound_name_restoration=True,
        second_build_receipt_binding=proof)
    return value, report
