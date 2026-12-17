#!/usr/bin/env python3
"""Run complete original graph populations on the twelve-stage2544 image."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = ROOT / "tools/ci/composed2537_graph_v1.py"
PREVIOUS_SHA = "46604c6c0333d772100d5d9d9fcb1f724de785cfd877e5f1897dc8455ac35fb5"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"

spec = importlib.util.spec_from_file_location("composed2544_ci_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
wrapper = utility.read(PREVIOUS, PREVIOUS_SHA)
spec = importlib.util.spec_from_file_location("composed2544_previous_complete_ci", PREVIOUS)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
original = previous.body
body, proof = utility.edited(original, [
    (b'a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a',
     b'7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e', 1,
     "complete cumulative2544 source"),
    (b'1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42',
     b'7ac28346edef60e064a6ededc3ecc3c9b4088d5590473dedb879b06eddce62b5', 1,
     "actual cumulative2544 native ELF"),
    (b'heptatorch.rankn-extensions.build.v6', b'heptatorch.rankn-extensions.build.v7', 1,
     "actual twelve-stage cumulative builder schema"),
    (b'build["units"] == 45', b'build["units"] == 46', 1,
     "actual46-unit outer build receipt"),
    (b'bound["complete_native_artifacts"]["units"] == 45',
     b'bound["complete_native_artifacts"]["units"] == 46', 1,
     "complete same-image full native admission"),
    (b'actual45-unit ELF', b'actual46-unit ELF', 1, "exact current unit diagnostic"),
    (b'all45 native units', b'all46 native units', 1, "exact full-reader unit diagnostic"),
    (b'eleven-stage', b'twelve-stage', 1, "actual source composition diagnostic"),
    (b'tests/rankn_extensions_autograd_v4', b'tests/rankn_extensions_autograd_v5', 1,
     "complete same-image gate wrappers with whole predecessor inverses"),
    (b'inputs = [Path(__file__), ORIGINAL_COORDINATOR, INVERSE_UTILITY, collector,',
     b'inputs = [Path(__file__), PREVIOUS_COORDINATOR, ORIGINAL_COORDINATOR, INVERSE_UTILITY, collector,', 1,
     "both complete predecessor coordinators remain in before/after custody"),
    (b'2537', b'2544', original.count(b'2537'), "explicit selected final-image labels and function count"),
], allowed_functions={"main"})
proof.update(schema="heptatorch.composed2544.whole-ci-coordinator-inverse.v1",
             preceding_complete_coordinator_inverse=previous.proof,
             previous_executed_wrapper=utility.identity(wrapper),
             original_population_counts_and_expectations_unchanged=True,
             original_native_and_raw_replay_predicates_unchanged=True,
             original_reference_custody_predicates_unchanged=True,
             inherited_runtime_qualification_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             PREVIOUS_COORDINATOR=PREVIOUS, ORIGINAL_COORDINATOR=previous.ORIGINAL,
             INVERSE_UTILITY=UTILITY, WHOLE_COORDINATOR_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":complete-original-inverse",
             "exec", dont_inherit=True, optimize=0), scope)
