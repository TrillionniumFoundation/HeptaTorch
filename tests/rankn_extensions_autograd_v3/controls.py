#!/usr/bin/env python3
"""Apply the unchanged independent protocol controls to the exact2506 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v2/controls.py"
OLD_SHA = "2585a9366f8e534f116a43c8c79956fbf4945901dfa7f697281de342096a8554"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
spec = importlib.util.spec_from_file_location("extensions2506_control_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a")
wrapper = utility.read(OLD, OLD_SHA)
spec = importlib.util.spec_from_file_location("extensions2506_complete_previous_controls", OLD)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
raw = previous.body
body, proof = utility.edited(raw, [
    (b"2455", b"2506", raw.count(b"2455"), "explicit actual selected profile labels"),
    (b"40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12",
     b"bf87548c47fb73661a9a51d11a4c5f340ed7ec9b49d5de10ec0544745b48e03e", 1,
     "the complete nine-stage2506 source and45-unit native admission"),
], allowed_functions={"reader", "main"})
proof.update(schema="heptatorch.extensions2506.protocol-profile-inverse.v1",
             preceding_complete_profile_inverse=previous.proof,
             previous_executed_wrapper=utility.identity(wrapper),
             original_control_population_and_expectations_unchanged=True,
             original_raw_Owner_and_wire_predicates_unchanged=True,
             counts_merged_into_original3292=False, inherited_PASS_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             PROFILE_INPUTS=(OLD, previous.ORIGINAL, UTILITY), PROFILE_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole2506",
             "exec", dont_inherit=True, optimize=0), scope)
