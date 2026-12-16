#!/usr/bin/env python3
"""Replay every original2193 classification predicate on the actual2699 image."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_typed_classify_replay_v2/replay.py"
ORIGINAL_SHA256 = "af3854ddd3295f7220c238f1da3b4703368457f16ee1a471192f6e3fc20dce57"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def original():
    need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA256, "entire successfully executed2678 pure-v2 wrapper")
    spec = importlib.util.spec_from_file_location("typed2699_entire_original2678_pure", ORIGINAL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    previous = original()
    complete, inherited = previous.derive()
    edits = (
        ("for name in ('native', 'reference', 'build-report', 'parent-source', 'output', 'donor-parent-source', 'temporary-root', 'base-build-report'):",
         "for name in ('native', 'reference', 'build-report', 'parent-source', 'output', 'donor-parent-source', 'temporary-root', 'base-build-report', 'common-build-report'):", 1),
        ('BASE_BUILD = args.base_build_report.absolute()\n',
         'BASE_BUILD = args.base_build_report.absolute()\nCOMMON_BUILD = args.common_build_report.absolute()\n', 1),
        ("SOURCE = '828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7'",
         "SOURCE = '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'", 1),
        ("ELF = '738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23'",
         "ELF = '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5'", 1),
        ("gate = load(ADAPTER / 'run.py', 'common2671_complete_original_gate')",
         "gate = load(SUCCESSOR / 'run.py', 'common2699_complete_classification_gate')", 1),
        ("sha((ADAPTER / 'binding.py').read_bytes()) == captured_inputs['sources']['tests/unified_typed_classify_v1/binding.py']",
         "sha((SUCCESSOR / 'binding.py').read_bytes()) == captured_inputs['sources']['tests/unified_typed_classify_successor_v1/binding.py']", 1),
        ("binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT, BASE_BUILD)",
         "binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT, BASE_BUILD, COMMON_BUILD)", 2),
        ("bound['functions'] == 2678 and bound['objects'] == 51",
         "bound['functions'] == 2699 and bound['objects'] == 52", 1),
        ("schema='heptatorch.common2678.classification2193.complete-independent-pure-review.v1'",
         "schema='heptatorch.common2699.classification2193.complete-independent-pure-review.v1'", 1),
    )
    source = complete
    for before, after, count in edits:
        need(source.count(before) == count and after not in source, "one complete binding-only pure substitution")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "one complete successor pure inverse site")
        inverse = inverse.replace(after, before)
    need(inverse == complete, "every byte of the successful complete2678 pure reader restores")
    proof = dict(schema="heptatorch.common2699.classification-complete-pure-whole-inverse.v1",
        original_wrapper_sha256=ORIGINAL_SHA256, original_effective_sha256=sha(complete.encode()),
        derived_effective_sha256=sha(source.encode()), complete_original_pure_reader_inverse=True,
        all_731_cases_2193_calls_468996_elements_and_predicates_unchanged=True,
        all_original_frame_raw_Owner_CAS_hash_CRC_EOF_and_population_predicates_unchanged=True,
        all_21_actual_failures_7_recovery_records_and_21_recovery_calls_predicates_unchanged=True,
        all_original_memory_workspace_and_output_limits_unchanged=True,
        old_numerical_qualification_transferred=False,
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits], inherited=inherited)
    return source, proof


def main():
    source, proof = derive()
    previous = original()
    scope = dict(__name__="__main__", __file__=str(ROOT / "tests/rankn_logical_not_v2/replay.py"),
        ADAPTER=ROOT / "tests/unified_typed_classify_v1", SUCCESSOR=HERE,
        CLASSIFICATION_PACKAGE=ROOT / "tests/rankn_typed_classify_v1",
        WORKSPACE=previous.original().previous().workspace, COMMON_REPLAY_DERIVATION=proof,
        PURE_REPAIR_PATH=ORIGINAL)
    exec(compile(source, str(HERE / "derived-complete2193-pure.py"), "exec"), scope)


if __name__ == "__main__":
    main()
