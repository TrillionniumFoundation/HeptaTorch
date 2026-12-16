#!/usr/bin/env python3
"""Run the whole original extra protocol/lifetime controls on exact 2455."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_autograd_v1/controls.py"
ORIGINAL_SHA = "b1c27c84946de44b6ef0e54b3731760c22cb7badbbff8a3d0f41f8a508c9336f"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
spec = importlib.util.spec_from_file_location("extensions2455_protocol_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
raw = utility.read(ORIGINAL, ORIGINAL_SHA)
body, proof = utility.edited(raw, [
    (b"2431", b"2455", raw.count(b"2431"), "only the explicit selected profile labels"),
    (b"82b3b5b5a7e65ac67710d7db71865c1fea1e8b9758711f0e30514ba9e99a0261",
     b"40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12", 1,
     "pin the entire actual six-stage build and original paired ancestry reader"),
    (b"    sources = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}",
     b"    paths.update(PROFILE_INPUTS)\n"
     b"    sources = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}", 1,
     "bind the complete original control wrapper and inverse utility before and after execution"),
    (b"            raw_reader_derivation=transport_proof, sources=sources, session=session,",
     b"            whole_profile_adapter_inverse=PROFILE_INVERSE,\n"
     b"            raw_reader_derivation=transport_proof, sources=sources, session=session,", 1,
     "retain the whole profile adapter inverse with the actual control result"),
], allowed_functions={"reader", "main"})
proof.update(schema="heptatorch.extensions2455.protocol-profile-inverse.v1",
             original_control_population_and_expectations_unchanged=True,
             original_raw_Owner_and_wire_predicates_unchanged=True,
             counts_merged_into_original3292=False, inherited_PASS_transferred=False)
scope = dict(__name__=__name__, __file__=str(Path(__file__).resolve()),
             PROFILE_INPUTS=(ORIGINAL, UTILITY), PROFILE_INVERSE=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":whole2455",
             "exec", dont_inherit=True, optimize=0), scope)
