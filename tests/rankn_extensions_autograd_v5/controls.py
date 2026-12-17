#!/usr/bin/env python3
"""Apply all unchanged original protocol controls to the exact2544 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v4/controls.py"
OLD_SHA = "a0ec881da4de2d525d6c57459dab391054a6c7c229eff9afeb1b9fe5cf70a4c0"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
spec = importlib.util.spec_from_file_location("extensions2544_control_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a")
wrapper = utility.read(OLD, OLD_SHA)
spec = importlib.util.spec_from_file_location("extensions2544_complete_previous_controls", OLD)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
raw = previous.body
body, proof = utility.edited(raw, [
    (b"2537", b"2544", raw.count(b"2537"), "explicit actual selected final-image labels"),
    (b"3aeacb5ad2cefa71e5d84e04d4acec466949dcaf4656186dfd62ab5f863b4080",
     b"048eb6a491227f0c199b407f166f45ee2e095215bfa2b06f52f767b4b662d778", 1,
     "the complete twelve-stage2544 source and46-unit native admission"),
], allowed_functions={"reader", "main"})
proof.update(schema="heptatorch.extensions2544.protocol-profile-inverse.v1",
             preceding_complete_profile_inverse=previous.proof,
             previous_executed_wrapper=utility.identity(wrapper),
             original_control_population_and_expectations_unchanged=True,
             original_raw_Owner_and_wire_predicates_unchanged=True,
             counts_merged_into_original3292=False, inherited_PASS_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             PROFILE_INPUTS=tuple(dict.fromkeys((OLD, *previous.scope["PROFILE_INPUTS"], UTILITY))),
             PROFILE_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole2544",
             "exec", dont_inherit=True, optimize=0), scope)
