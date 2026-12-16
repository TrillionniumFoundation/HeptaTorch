#!/usr/bin/env python3
"""Apply the unchanged independent protocol controls to the exact2537 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_extensions_autograd_v3/controls.py"
OLD_SHA = "c8c6f29026b7e29755496ca7e191526a4621c6e260642eb818a5e3f06ff191f4"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
spec = importlib.util.spec_from_file_location("extensions2537_control_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a")
wrapper = utility.read(OLD, OLD_SHA)
spec = importlib.util.spec_from_file_location("extensions2537_complete_previous_controls", OLD)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
raw = previous.body
body, proof = utility.edited(raw, [
    (b"2506", b"2537", raw.count(b"2506"), "explicit actual selected profile labels"),
    (b"bf87548c47fb73661a9a51d11a4c5f340ed7ec9b49d5de10ec0544745b48e03e",
     b"3aeacb5ad2cefa71e5d84e04d4acec466949dcaf4656186dfd62ab5f863b4080", 1,
     "the complete eleven-stage2537 source and45-unit native admission"),
], allowed_functions={"reader", "main"})
proof.update(schema="heptatorch.extensions2537.protocol-profile-inverse.v1",
             preceding_complete_profile_inverse=previous.proof,
             previous_executed_wrapper=utility.identity(wrapper),
             original_control_population_and_expectations_unchanged=True,
             original_raw_Owner_and_wire_predicates_unchanged=True,
             counts_merged_into_original3292=False, inherited_PASS_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             PROFILE_INPUTS=(OLD, previous.OLD, previous.previous.ORIGINAL, UTILITY), PROFILE_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole2537",
             "exec", dont_inherit=True, optimize=0), scope)
