#!/usr/bin/env python3
"""Run complete original graph populations on the cumulative eleven-stage image."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tools/ci/composed2506_graph_v1.py"
ORIGINAL_SHA = "b2d462de3ff9a49f1879c8d25ff81105082119e2047acbfffb4f05da87eefc2f"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"

spec = importlib.util.spec_from_file_location("composed2537_ci_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
original = utility.read(ORIGINAL, ORIGINAL_SHA)
body, proof = utility.edited(original, [
    (b'e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14',
     b'a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a', 1,
     "complete cumulative2537 source"),
    (b'cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1',
     b'1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42', 1,
     "actual cumulative2537 native ELF"),
    (b'heptatorch.rankn-extensions.build.v4', b'heptatorch.rankn-extensions.build.v6', 1,
     "actual eleven-stage cumulative builder schema"),
    (b'nine-stage', b'eleven-stage', 1, "actual source composition diagnostic"),
    (b'tests/rankn_extensions_autograd_v3', b'tests/rankn_extensions_autograd_v4', 1,
     "complete same-image gate wrappers with checked whole predecessor inverses"),
    (b'inputs = [Path(__file__), collector, wheel,',
     b'inputs = [Path(__file__), ORIGINAL_COORDINATOR, INVERSE_UTILITY, collector, wheel,', 1,
     "the complete frozen original coordinator and inverse utility in before/after custody"),
    (b'plan=plan, inputs=before, processes=[], original_gates_modified=False,',
     b'plan=plan, inputs=before, processes=[], original_gates_modified=False,\n'
     b'                  complete_preceding_coordinator_inverse=WHOLE_COORDINATOR_INVERSE,', 1,
     "retain the whole file inverse in the execution receipt"),
    (b'2506', b'2537', original.count(b'2506'), "explicit selected final-image labels and count"),
], allowed_functions={"main"})
proof.update(schema="heptatorch.composed2537.whole-ci-coordinator-inverse.v1",
             original_population_counts_and_expectations_unchanged=True,
             original_native_and_raw_replay_predicates_unchanged=True,
             original_reference_custody_predicates_unchanged=True,
             inherited_runtime_qualification_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             ORIGINAL_COORDINATOR=ORIGINAL, INVERSE_UTILITY=UTILITY,
             WHOLE_COORDINATOR_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":complete-original-inverse",
             "exec", dont_inherit=True, optimize=0), scope)
